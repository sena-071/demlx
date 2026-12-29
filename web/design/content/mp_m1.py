"""Models That Survive Contact, module 1: Why the score lied.

Rewrites mp-l1 and mp-l2 with the same ids and module id (mp-m1).
"""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('mp-m1', 'Why the Score Lied')

L1 = lesson(
    'mp-l1', 'Leakage, the Four Ways It Happens', 'mp-m1',
    objectives=[
        'Classify a leak as target leakage, train-test contamination, preprocessing leakage or temporal leakage',
        'Audit every feature for its time of availability relative to the prediction',
        'Detect leaks with permutation importance, ablation and adversarial validation',
        'Rebuild a leaky workflow so that its evaluation matches what the model will face in use',
    ],
    prerequisites=[
        'Training Your First Model: pipelines, cross-validation and the basic idea of leakage',
        'Classification metrics, including ROC AUC',
    ],
    references=[
        ('sklearn-pitfalls', '11.2 Data leakage'),
        ('sklearn-permutation', '5.2 Permutation feature importance'),
        ('sklearn-preprocessing', 'Target encoder: cross fitting'),
        ('google-rules-ml', 'Rule #29 and Rule #32: training-serving skew'),
        ('esl', 'Section 7.10.2, The wrong and right way to do cross-validation'),
    ],
    blocks=[
        P('''A leak is any path by which the evaluation sees information the model will not have when it is used.
           The model learns from that information, the evaluation rewards it, and the score you report describes a
           situation that will never occur. Leaks are the main reason a model that scored brilliantly offline
           disappoints in production, and they are hard to see precisely because they corrupt the very numbers you
           would use to notice them.'''),
        P('''Training Your First Model introduced leakage through pipelines. This lesson goes further: a taxonomy of
           four kinds, a realistic example of each, and three detection techniques that work even when you did not
           build the dataset yourself and cannot see where it came from.'''),
        H('The four kinds'),
        TABLE(['Kind', 'What leaks', 'Typical source'], [
            ['Target leakage', 'A feature that is a consequence of the label, or recorded after it', 'Columns filled in by later business processes: refunds, collections, retention offers, diagnoses'],
            ['Train-test contamination', 'The same or related rows on both sides of a split', 'Duplicates, several rows per person, near-identical images'],
            ['Preprocessing leakage', 'Statistics computed with the validation rows or their labels', 'Scaling, imputation, selection or target encoding fitted before splitting'],
            ['Temporal leakage', 'Information from after the prediction moment', 'Random splits of time series, rolling features that include the future, labels defined over a window that overlaps the features'],
        ]),
        H('Target leakage: a feature that knows the answer'),
        P('''A telecom company wants to predict which customers will cancel. Its customer table has a column
           retention_offer, set to 1 when the retention team made an offer. The team makes offers to customers who
           have called to cancel. So the column is mostly a record that the customer had already decided to leave.
           The synthetic data below has 3,000 customers and that structure.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from sklearn.ensemble import HistGradientBoostingClassifier
            from sklearn.model_selection import StratifiedKFold, cross_val_score

            rng = np.random.default_rng(42)
            n = 3000
            tenure = rng.integers(1, 72, n)
            monthly = rng.normal(65, 20, n).clip(15, 140).round(2)
            support_calls = rng.poisson(1.5, n)
            contract_monthly = rng.random(n) < 0.55
            logit = -1.2 + 0.5 * support_calls - 0.04 * tenure + 1.1 * contract_monthly + 0.01 * (monthly - 65)
            churn = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
            # set by the retention team after a customer asks to leave
            retention_offer = np.where(churn == 1, rng.random(n) < 0.85, rng.random(n) < 0.03).astype(int)
            df = pd.DataFrame({"tenure": tenure, "monthly": monthly, "support_calls": support_calls,
                               "contract_monthly": contract_monthly.astype(int),
                               "retention_offer": retention_offer, "churn": churn})
            print(df.shape, f"churn rate {df.churn.mean():.3f}")

            X, y = df.drop(columns="churn"), df["churn"]
            cv = StratifiedKFold(5, shuffle=True, random_state=0)
            model = HistGradientBoostingClassifier(random_state=0)
            with_leak = cross_val_score(model, X, y, cv=cv, scoring="roc_auc").mean()
            without = cross_val_score(model, X.drop(columns="retention_offer"), y, cv=cv, scoring="roc_auc").mean()
            print(f"with retention_offer:    AUC {with_leak:.3f}")
            print(f"without retention_offer: AUC {without:.3f}")
            ''', result='''
            (3000, 6) churn rate 0.262
            with retention_offer:    AUC 0.937
            without retention_offer: AUC 0.716
            ''', run=True, chain=True),
        P('''Cross-validation was done correctly, with a pipeline-free model and stratified folds, and it still
           reports 0.937. Nothing in the procedure can catch this leak, because the leak is in the data: in
           production, at the moment the model must score a customer, nobody has made them a retention offer yet.
           The honest model, without the column, has an AUC of 0.716. That is the number the business should plan
           around, and it is lower than anyone hoped. This is the usual shape of a target leak: a large gap, and an
           uncomfortable truth.'''),
        H('Audit when each feature becomes known'),
        P('''The defence is a time-of-availability audit. For every feature, write down when its value is recorded
           relative to the prediction moment, and keep only those recorded before it. Ask the people who own the
           source systems, not only the data dictionary; a column named application_date can be overwritten when an
           application is edited.'''),
        TABLE(['Question for each column', 'Red flags'], [
            ['When is it first recorded, and can it be updated later?', 'Columns updated by later processes (status, last_contact, notes)'],
            ['Who or what writes it?', 'Teams that act after the outcome: collections, retention, claims'],
            ['Would it exist for a brand-new case at prediction time?', 'Empty for new cases, filled for old ones'],
            ['Is it derived from the label, even indirectly?', 'Reason codes, outcome flags, totals that include the outcome period'],
        ]),
        H('Detecting a leak you did not know about'),
        P('''Audits depend on documentation that is often missing. Three empirical checks find most leaks anyway.
           First, permutation importance: shuffle one column at a time in held-out data and measure how much the
           score drops. A leak usually stands out as a single feature that carries almost all the importance.'''),
        CODE('python', '''
            from sklearn.inspection import permutation_importance
            from sklearn.model_selection import train_test_split

            X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)
            fitted = HistGradientBoostingClassifier(random_state=0).fit(X_tr, y_tr)
            pi = permutation_importance(fitted, X_te, y_te, scoring="roc_auc", n_repeats=10, random_state=0)
            print(pd.Series(pi.importances_mean, index=X.columns).sort_values(ascending=False).round(3).to_string())
            ''', result='''
            retention_offer     0.317
            tenure              0.018
            support_calls       0.007
            contract_monthly    0.004
            monthly            -0.005
            ''', run=True, chain=True),
        P('''Shuffling retention_offer costs 0.317 of AUC; shuffling any genuine driver costs under 0.02. One feature
           doing seventeen times more work than the next is not proof of a leak, since some problems really do have
           one dominant signal, but it is the cue to audit that feature first. Second, ablation: drop the suspect
           and re-score, as the previous example did. A collapse from 0.937 to 0.716 says the model was leaning on
           that column almost entirely.'''),
        H('Preprocessing leakage that hides in an encoder'),
        P('''Target encoding replaces each category with the average label of its rows. It is a strong technique for
           columns with many categories, such as merchants or postcodes, and an easy one to leak with. If the
           averages are computed on all rows, each row's own label is part of its feature. With many rare
           categories, that is enough to "predict" pure noise.'''),
        CODE('python', '''
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import TargetEncoder

            rng = np.random.default_rng(7)
            merchants = pd.DataFrame({"merchant": rng.integers(0, 400, 1000).astype(str)})
            y_noise = rng.integers(0, 2, 1000)

            naive = merchants["merchant"].map(pd.Series(y_noise).groupby(merchants["merchant"]).mean()).to_frame()
            leaky = cross_val_score(LogisticRegression(), naive, y_noise, cv=cv, scoring="roc_auc").mean()
            honest = cross_val_score(make_pipeline(TargetEncoder(random_state=0), LogisticRegression()),
                                     merchants, y_noise, cv=cv, scoring="roc_auc").mean()
            print(f"naive target encoding on all rows: AUC {leaky:.3f}")
            print(f"TargetEncoder inside the pipeline: AUC {honest:.3f}")
            ''', result='''
            naive target encoding on all rows: AUC 0.843
            TargetEncoder inside the pipeline: AUC 0.477
            ''', run=True, chain=True),
        P('''The labels are random, yet the naive encoding scores 0.843. With 1,000 rows over 400 merchants, most
           merchants have two or three rows, so a row's encoded value is largely its own label. scikit-learn's
           TargetEncoder cross-fits: during fit_transform it encodes each training row with averages computed from
           the other folds only, and inside a cross-validated pipeline it never sees the validation labels. The
           honest score of 0.477 is chance, as it must be.'''),
        H('Train-test contamination and adversarial validation'),
        P('''Contamination is the same information on both sides of a split. Duplicated records are the simplest
           case: a nearest-neighbour model finds the copy and scores well on noise. Exact duplicates are easy to
           drop; near-duplicates, such as the same customer under two ids or the same photo resized, need a key
           that identifies the underlying entity, and a grouped split on it.'''),
        P('''The third detection technique, adversarial validation, asks whether the test data looks like the
           training data at all. Label every training row 0 and every test row 1, and train a classifier to tell
           them apart. If it cannot (AUC near 0.5), the two sets come from the same distribution. If it can, the
           features it uses show what differs: a time trend, a new data source, or an identifier that leaks the
           split.'''),
        CODE('python', '''
            from sklearn.ensemble import RandomForestClassifier

            rng = np.random.default_rng(3)
            n = 2000
            month = np.repeat(np.arange(1, 11), n // 10)
            tx = pd.DataFrame({
                "amount": rng.lognormal(3.5 + 0.06 * month, 0.5).round(2),          # prices creep up
                "age": rng.integers(18, 70, n),
                "channel_app": (rng.random(n) < 0.2 + 0.05 * month).astype(int),   # app use grows
                "month": month,
            })
            features = ["amount", "age", "channel_app"]
            forest = RandomForestClassifier(n_estimators=200, min_samples_leaf=10, random_state=0)

            by_time = pd.concat([tx[tx.month <= 7].assign(is_test=0), tx[tx.month > 7].assign(is_test=1)])
            at_random = tx.sample(frac=1, random_state=0).assign(is_test=[0] * 1400 + [1] * 600)
            for name, d in [("split by time", by_time), ("split at random", at_random)]:
                auc = cross_val_score(forest, d[features], d["is_test"], cv=cv, scoring="roc_auc").mean()
                print(f"adversarial AUC, {name}: {auc:.3f}")
            ''', result='''
            adversarial AUC, split by time: 0.688
            adversarial AUC, split at random: 0.520
            ''', run=True, chain=True),
        P('''When the last three months form the test set, the classifier separates training from test with AUC
           0.688: amounts and app use have drifted upwards. With a random split it cannot (0.520). Adversarial
           validation does not say the time split is wrong; for a model that predicts the future, it is the right
           split. It says that a random split would hide a real difference, and it tells you which features carry
           the change, so you can decide whether they will keep changing after deployment.'''),
        P('''When the adversarial classifier does succeed, you have three options. If a feature differs only
           because of how it was collected, such as a new form field or a changed unit, fix the data. If it differs
           because the world is changing, such as rising prices, consider a version that changes less, like a price
           relative to the month's median instead of the raw price. And if neither is possible, keep the feature,
           evaluate on the most recent period as the test set does, and plan to monitor that feature closely after
           release.'''),
        H('Leaks in the label and in the identifiers'),
        P('''Two quieter sources deserve a mention. The first is the label definition. Churn is often defined as
           "no activity in the 60 days after the snapshot date". If any feature is computed over a window that
           reaches past the snapshot, such as "logins in the last 30 days" calculated on the day the table was
           built rather than on the snapshot date, the feature overlaps the label window and partly measures the
           outcome. Fix the snapshot date first, compute every feature strictly before it and the label strictly
           after it, and write both windows into the dataset's documentation.'''),
        P('''The second is identifiers and row order. Sequential ids, file names and row positions often encode when
           or where a record was created. If one hospital's patients were added after another's, the patient id
           tells the model which hospital it is looking at; if the export was sorted by outcome, the row number
           tells it the label. Models are very good at finding such shortcuts. Never feed raw ids or positions to a
           model, and use adversarial validation to catch the cases where they slipped in through a derived
           column.'''),
        H('What to do when you find a leak'),
        LIST(
            'Remove the leaking feature, or rebuild it from data available before the prediction moment.',
            'Re-run the whole evaluation, including any tuning, because settings chosen with the leak are suspect too.',
            'Tell everyone who saw the old number, with the new one and the reason. A quiet correction erodes trust more than the leak did.',
            'Add a guard that fails loudly if the leak returns: a test that the feature list excludes the column, or that every feature timestamp precedes the prediction timestamp.',
            'Record the leak in the project\'s documentation so the next person does not reintroduce it.',
        ),
        H('Temporal leakage'),
        P('''The fourth kind, information from the future, is subtle enough to have a lesson of its own: lesson 3
           covers random splits of time series, rolling features that peek ahead, and label windows. For now, note
           the common thread across all four kinds. In each case the fix is not a cleverer model. It is making the
           evaluation reproduce, as exactly as possible, the moment of prediction: what is known, about whom, and
           when.'''),
        WARN('''A leak found after deployment is expensive twice: the model must be rebuilt, and every decision made
                with it must be reviewed. The cheapest time to look is when the score first seems too good. Treat an
                unexpectedly high score as a bug report.'''),
        H('Common mistakes'),
        LIST(
            'Trusting a column because its name sounds harmless, without asking when and by whom it is written.',
            'Fitting a target encoder, imputer or selector on all rows before cross-validation.',
            'Removing exact duplicates but leaving the same entity under different ids on both sides of the split.',
            'Explaining away one hugely dominant feature as "the model found a strong signal" without an audit.',
            'Fixing a leak in the training code but not in the evaluation that is reported.',
        ),
        EX('ex1', 'A time-of-availability audit',
           'Turn the audit into code that separates usable features from leaks.',
           '''A loan model scores applications at the moment "application submitted". features maps each column to
              when it is recorded, and order lists the moments from earliest to latest:
              ["before application", "application submitted", "30 days after approval", "after first missed payment"].
              Keep the columns recorded at or before the prediction moment. Print "usable:" and the list of usable
              columns in their original order, then "leaky: " (with a space after the colon to align) and the rest.''',
           solution='''
            prediction_time = "application submitted"
            features = {
                "requested_amount": "application submitted",
                "monthly_income": "application submitted",
                "credit_bureau_score": "before application",
                "first_payment_late": "30 days after approval",
                "collections_calls": "after first missed payment",
                "branch": "application submitted",
            }
            order = ["before application", "application submitted", "30 days after approval",
                     "after first missed payment"]
            cutoff = order.index(prediction_time)
            usable = [f for f, when in features.items() if order.index(when) <= cutoff]
            leaky = [f for f in features if f not in usable]
            print("usable:", usable)
            print("leaky: ", leaky)
            ''',
           expected='''
            usable: ['requested_amount', 'monthly_income', 'credit_bureau_score', 'branch']
            leaky:  ['first_payment_late', 'collections_calls']
            ''',
           hint='Compare positions in the order list rather than the strings themselves.',
           hints=['order.index(when) gives the position of a moment; a column is usable when its position is at most the position of the prediction moment.'],
           checks=['order.index(prediction_time)', 'order.index(when) <= cutoff', 'print("leaky: ", leaky)'],
           starter='''
            prediction_time = "application submitted"
            features = {
                "requested_amount": "application submitted",
                "monthly_income": "application submitted",
                "credit_bureau_score": "before application",
                "first_payment_late": "30 days after approval",
                "collections_calls": "after first missed payment",
                "branch": "application submitted",
            }
            order = ["before application", "application submitted", "30 days after approval",
                     "after first missed payment"]
            ''',
           explanation='''first_payment_late and collections_calls are consequences of the outcome a loan model
              predicts, recorded weeks after the decision. They would make the offline score excellent and are
              unavailable when an application is scored. In a real project the dictionary comes from interviews
              with the owners of each source system.'''),
        EX('ex2', 'Repair a leaky target encoding',
           'Measure the leak, then move the encoding inside the pipeline.',
           '''rng = np.random.default_rng(11); shop = pd.DataFrame({"shop_id": rng.integers(0, 300, 900).astype(str)});
              y = rng.integers(0, 2, 900). With cv = StratifiedKFold(5, shuffle=True, random_state=0) and
              scoring="roc_auc", first cross-validate LogisticRegression() on the naive encoding (each shop_id
              replaced by the mean of y over all rows of that shop) and print "naive:  " with the mean to three
              decimals. Then cross-validate make_pipeline(TargetEncoder(random_state=0), LogisticRegression()) on
              shop and print "honest: " the same way.''',
           solution='''
            import numpy as np
            import pandas as pd
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import StratifiedKFold, cross_val_score
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import TargetEncoder

            rng = np.random.default_rng(11)
            shop = pd.DataFrame({"shop_id": rng.integers(0, 300, 900).astype(str)})
            y = rng.integers(0, 2, 900)
            cv = StratifiedKFold(5, shuffle=True, random_state=0)

            naive = shop["shop_id"].map(pd.Series(y).groupby(shop["shop_id"]).mean()).to_frame()
            print(f"naive:  {cross_val_score(LogisticRegression(), naive, y, cv=cv, scoring='roc_auc').mean():.3f}")
            honest = make_pipeline(TargetEncoder(random_state=0), LogisticRegression())
            print(f"honest: {cross_val_score(honest, shop, y, cv=cv, scoring='roc_auc').mean():.3f}")
            ''',
           expected='''
            naive:  0.816
            honest: 0.493
            ''',
           hint='pd.Series(y).groupby(shop["shop_id"]).mean() gives the mean label per shop; map it back onto the column.',
           hints=['The honest version passes the raw shop column to the pipeline, so the encoder is refitted inside each fold.'],
           checks=['groupby(shop["shop_id"]).mean()', 'make_pipeline(TargetEncoder(', 'scoring=\'roc_auc\''],
           starter='''
            import numpy as np
            import pandas as pd
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import StratifiedKFold, cross_val_score
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import TargetEncoder

            rng = np.random.default_rng(11)
            shop = pd.DataFrame({"shop_id": rng.integers(0, 300, 900).astype(str)})
            y = rng.integers(0, 2, 900)
            cv = StratifiedKFold(5, shuffle=True, random_state=0)
            ''',
           explanation='''With 900 rows over 300 shops, each shop has about three rows, so the naive encoding mostly
              repeats each row's own label: AUC 0.816 on random labels. Inside the pipeline the encoder only sees
              training folds and cross-fits within them, and the score falls to chance.'''),
        SUMMARY(
            'Leakage comes in four kinds: target leakage, train-test contamination, preprocessing leakage and temporal leakage.',
            'Correct cross-validation cannot catch a leak that is in the data; a time-of-availability audit can.',
            'Permutation importance, ablation and adversarial validation find leaks empirically, even without documentation.',
            'Target encoding must be cross-fitted and fitted inside the pipeline, or rare categories leak their own labels.',
            'Every fix has the same aim: make the evaluation reproduce exactly what is known at the moment of prediction.',
        ),
    ])

L2 = lesson(
    'mp-l2', 'Accuracy and the Rare Event', 'mp-m1',
    objectives=[
        'Explain with Bayes\' rule why precision collapses when the positive class is rare, even for a good model',
        'Evaluate rare-event models with precision-recall curves, average precision and precision at a review capacity',
        'Judge the effect of class weights and resampling on ranking, decisions and calibration',
        'Report results for an imbalanced problem in a way that cannot mislead',
    ],
    prerequisites=[
        'Training Your First Model, lesson 7: confusion matrix, precision, recall and ROC AUC',
        'Statistics for ML: conditional probability',
    ],
    references=[
        ('sklearn-metrics', '3.4.4.9 Precision-recall curve and average precision'),
        ('sklearn-calibration', '1.16 Probability calibration'),
        ('sklearn-threshold', '3.3 Tuning the decision threshold'),
        ('google-mlcc', 'Imbalanced datasets'),
    ],
    blocks=[
        P('''Fraud, equipment failure, rare disease, loan default in a good year: the events most worth predicting
           are usually rare. Rarity breaks the intuitions built on balanced problems. Accuracy becomes meaningless,
           ROC AUC becomes flattering, and a model with excellent sensitivity and specificity can still be wrong
           most of the times it raises an alarm. This lesson explains why, and gives you the measurements that stay
           honest.'''),
        H('The base-rate effect'),
        P('''Suppose a screening model catches 90% of real cases (true positive rate 0.90) and wrongly flags 5% of
           normal ones (false positive rate 0.05). Those sound like excellent numbers. What fraction of its alarms
           are real? It depends entirely on how common the condition is, by Bayes' rule.'''),
        F(r'\text{precision} = P(\text{positive} \mid \text{flagged}) = \frac{\mathrm{TPR}\cdot\pi}{\mathrm{TPR}\cdot\pi + \mathrm{FPR}\cdot(1-\pi)}',
          (r'\pi', 'the prevalence: the share of cases that are truly positive'),
          (r'\mathrm{TPR}', 'true positive rate, or recall: the share of positives that are flagged'),
          (r'\mathrm{FPR}', 'false positive rate: the share of negatives that are flagged')),
        CODE('python', '''
            tpr, fpr = 0.90, 0.05
            for prevalence in [0.5, 0.1, 0.01, 0.001]:
                precision = tpr * prevalence / (tpr * prevalence + fpr * (1 - prevalence))
                print(f"prevalence {prevalence:>6.1%}: precision {precision:.3f}")
            ''', result='''
            prevalence  50.0%: precision 0.947
            prevalence  10.0%: precision 0.667
            prevalence   1.0%: precision 0.154
            prevalence   0.1%: precision 0.018
            ''', run=True),
        P('''The model is identical in every row. At 1% prevalence, 85% of its alarms are false; at 0.1%, 98%. The
           reason is arithmetic, not model quality: 5% of a huge negative population is many more cases than 90% of
           a tiny positive one. Two consequences follow. A model's precision measured on a balanced or enriched
           test set says nothing about its precision in production. And any metric that ignores prevalence, such as
           the true and false positive rates and the ROC curve built from them, can look excellent while the alarms
           are mostly wrong.'''),
        H('A rare-event dataset'),
        P('''The synthetic payments below have about 2.3% fraud. make_classification places the classes in several
           clusters, so a flexible model is needed; gradient boosting is the workhorse for this kind of table.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.datasets import make_classification
            from sklearn.ensemble import HistGradientBoostingClassifier
            from sklearn.metrics import (average_precision_score, brier_score_loss, precision_score,
                                         recall_score, roc_auc_score)
            from sklearn.model_selection import train_test_split

            X, y = make_classification(n_samples=20000, n_features=12, n_informative=6, weights=[0.98],
                                       flip_y=0.005, class_sep=1.0, random_state=7)
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)
            print(f"fraud rate {y_test.mean():.4f}, test frauds {int(y_test.sum())} of {len(y_test)}")

            plain = HistGradientBoostingClassifier(random_state=0).fit(X_train, y_train)
            weighted = HistGradientBoostingClassifier(class_weight="balanced", random_state=0).fit(X_train, y_train)
            for name, m in [("plain", plain), ("balanced", weighted)]:
                p = m.predict_proba(X_test)[:, 1]
                pred = m.predict(X_test)
                print(f"{name:<9} ROC AUC {roc_auc_score(y_test, p):.3f}  AP {average_precision_score(y_test, p):.3f}  "
                      f"precision {precision_score(y_test, pred):.3f}  recall {recall_score(y_test, pred):.3f}  "
                      f"mean prob {p.mean():.3f}  Brier {brier_score_loss(y_test, p):.4f}")
            ''', result='''
            fraud rate 0.0227, test frauds 136 of 6000
            plain     ROC AUC 0.898  AP 0.563  precision 0.887  recall 0.346  mean prob 0.019  Brier 0.0137
            balanced  ROC AUC 0.902  AP 0.429  precision 0.226  recall 0.654  mean prob 0.185  Brier 0.0574
            ''', run=True, chain=True),
        H('Why ROC AUC flatters and average precision does not'),
        P('''ROC AUC of 0.898 sounds like a strong fraud model. Average precision (AP) of 0.563 says something
           different: averaged over all recall levels, a bit more than half of the flagged payments are fraud. Both
           are computed from the same scores. ROC AUC compares positives with negatives in pairs; with 5,864
           negatives, the model can rank thousands of legitimate payments above some frauds while the pairwise
           comparison still mostly favours the frauds. AP is built from precision, which is exactly the quantity
           the base-rate effect attacks, so it reflects what the investigators who read the alerts will see.'''),
        F(r'\mathrm{AP} = \sum_{k} (R_k - R_{k-1})\, P_k',
          ('R_k, P_k', 'recall and precision at the k-th threshold, sweeping from the highest score downwards'),
          (r'\mathrm{AP}', 'the area under the precision-recall curve, as a step function: a weighted mean of precision')),
        P('''A useful anchor: a model with no skill has an AP equal to the prevalence, here about 0.023, while a
           useless model always has ROC AUC 0.5. So an AP of 0.563 is about 25 times the no-skill level. Report AP,
           and the prevalence it should be compared with, for any problem where positives are rare.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt
            from sklearn.metrics import precision_recall_curve

            p = plain.predict_proba(X_test)[:, 1]
            prec, rec, thr = precision_recall_curve(y_test, p)
            for target in [0.5, 0.7, 0.9]:
                i = np.where(rec[:-1] >= target)[0][-1]
                print(f"recall {rec[i]:.2f}: precision {prec[i]:.3f}, threshold {thr[i]:.3f}")
            k = int(0.01 * len(p))
            top = np.argsort(-p)[:k]
            print(f"top {k} scores: {int(y_test[top].sum())} frauds, precision {y_test[top].mean():.3f}")

            fig, ax = plt.subplots()
            ax.plot(rec, prec)
            ax.axhline(y_test.mean(), color="#9CA3AF", linestyle="--", linewidth=1.5)
            ax.text(0.02, y_test.mean() + 0.03, "no-skill level (prevalence)", ha="left", color="#4B5563")
            ax.set_xlabel("recall: share of frauds caught")
            ax.set_ylabel("precision: share of alerts that are fraud")
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1.02)
            ''', result='''
            recall 0.50: precision 0.739, threshold 0.202
            recall 0.71: precision 0.308, threshold 0.039
            recall 0.90: precision 0.053, threshold 0.007
            top 60 scores: 51 frauds, precision 0.850
            ''', run=True, chain=True, figure='mp-pr-curve'),
        FIG('mp-pr-curve', 'A precision-recall curve that starts near precision 1 at low recall, stays above 0.7 until about half the frauds are caught, then falls steeply towards 0.05 at high recall. A dashed line marks the prevalence of about 0.02.',
            '''Precision against recall for the gradient boosting model on the test payments. Catching the first half of
               the frauds is cheap; catching the last tenth means reviewing about nineteen legitimate payments for
               every fraud.'''),
        P('''The curve turns a single number into a menu of operating points. Catching half the frauds costs about one
           false alert for every three true ones; catching 90% means 95% of alerts are false. Which point is right
           depends on the cost of an investigation and the cost of a missed fraud, which lesson 4 turns into a
           threshold.'''),
        H('Class weights and resampling: what they really change'),
        P('''A common reflex for imbalance is to reweight the classes (class_weight="balanced") or resample the
           training data until the classes are equal. Look at what the balanced model above actually did. Its ROC AUC
           barely moved (0.898 to 0.902): its ranking of payments is essentially the same. Its decisions at the
           default 0.5 threshold changed a lot, with recall up from 0.346 to 0.654 and precision down from 0.887 to
           0.226, because the weights pushed all probabilities upwards. And its probabilities became wrong: the mean
           predicted probability is 0.185 against a true fraud rate of 0.023, and the Brier score, the mean squared
           error of the probabilities, is four times worse.'''),
        TABLE(['Technique', 'Ranking (ROC AUC, AP)', 'Decisions at 0.5', 'Probabilities'], [
            ['class_weight="balanced"', 'Little change, sometimes worse AP', 'More positives flagged', 'Inflated; no longer calibrated'],
            ['Random oversampling or undersampling', 'Little change; undersampling discards data', 'More positives flagged', 'Inflated'],
            ['Synthetic oversampling (SMOTE)', 'Rarely better than weights on tabular data', 'More positives flagged', 'Inflated, and synthetic rows can blur class boundaries'],
            ['Keep the data, move the threshold', 'Unchanged', 'Chosen deliberately', 'Calibrated, usable for costs'],
        ]),
        P('''In most cases, the simplest effective approach is to train on the natural distribution, evaluate the
           ranking with AP, and choose the threshold from the costs. Reweighting can help some models learn rare
           patterns at all, particularly with very few positives, so it is worth trying as one candidate. If you
           use it, judge it on AP and on the cost at a chosen threshold, never on accuracy or on precision and
           recall at an arbitrary 0.5, and recalibrate the probabilities before anyone treats them as
           probabilities.'''),
        WARN('''Resample only the training folds, inside the cross-validation loop. Oversampling before splitting
                puts copies of the same rare case on both sides of the split, which is train-test contamination,
                and the evaluation will reward it.'''),
        H('Are the probabilities trustworthy?'),
        P('''Costs, capacity planning and risk scores all need probabilities that mean what they say: among payments
           scored 0.07, about 7% should be fraud. That property is calibration. Check it by grouping test cases by
           their predicted probability and comparing the mean prediction in each group with the observed frequency.'''),
        CODE('python', '''
            from sklearn.calibration import calibration_curve

            frac_positive, mean_predicted = calibration_curve(y_test, p, n_bins=5, strategy="quantile")
            print("mean predicted:", np.round(mean_predicted, 3))
            print("observed rate: ", np.round(frac_positive, 3))
            ''', result='''
            mean predicted: [0.002 0.003 0.005 0.009 0.073]
            observed rate:  [0.002 0.003 0.004 0.012 0.092]
            ''', run=True, chain=True),
        P('''For the plain model the two rows agree closely: in the highest-scoring fifth of payments it predicted 7.3%
           fraud on average and 9.2% turned out to be fraud. Gradient boosting trained on the natural class balance
           is often reasonably calibrated; a reweighted model is not, as its mean probability of 0.185 showed. When
           calibration is poor, CalibratedClassifierCV fits a correction (sigmoid or isotonic) on held-out folds.
           Quantile bins matter here: with equal-width bins almost every payment would fall in the first bin.'''),
        H('Few positives, wide uncertainty'),
        P('''Rare events make every metric noisy, because the precision of a rate depends on how many cases it is
           computed from. The test set above has 136 frauds; a recall measured on them has a standard error of about
           the square root of r(1 - r)/136, roughly 0.04 for a recall near 0.5, so a 95% interval spans about plus or
           minus 8 points. With 30 frauds the interval is nearly plus or minus 18 points, and differences between
           models of a few points are invisible. Count your positives before you compare models, prefer
           cross-validation or repeated splits that use every positive, and report intervals, for example from a
           bootstrap of the test set, when positives number in the dozens.'''),
        H('Resampling, if you must, inside the folds'),
        P('''scikit-learn's own Pipeline does not accept steps that change the number of rows, so resampling cannot
           simply be added as a step. The separate imbalanced-learn library provides a compatible Pipeline whose
           samplers act only during fit, which keeps resampling inside each training fold and leaves validation
           folds untouched. If you experiment with resampling, use that structure, compare it with the unweighted
           model and with class weights on average precision and on cost at a chosen threshold, and keep whichever
           wins by more than the fold-to-fold spread. Expect, on most tabular problems, that the simple model
           with a well-chosen threshold is hard to beat.'''),
        P('''Two smaller habits help too. Always stratify splits on the rare label, so every fold has its share of
           positives; with 136 frauds an unstratified 5-fold split can leave one fold with far fewer than 27. And
           decide explicitly which class is "positive" in every metric call: pos_label defaults to 1, which is right
           only if 1 encodes the rare event you care about.'''),
        H('Precision at a capacity'),
        P('''Often the real constraint is not a threshold but a team: investigators can review 60 payments a day.
           Then the question is how many frauds are among the 60 highest-scoring payments, which is precision at k.
           For the plain model and 1% of test payments reviewed, the example above printed 0.850: 51 of the 60
           reviewed payments are fraud, about 38% of all the frauds in the test set. Precision at the real capacity is the metric the
           investigation team will recognise, so put it in the report beside AP. When the capacity changes, for
           example when the team doubles, recompute it at the new k rather than assuming precision stays the same:
           the next 60 payments down the ranking are, by construction, less likely to be fraud than the first 60.'''),
        H('Reporting an imbalanced result honestly'),
        LIST(
            'State the prevalence in the evaluation data and whether it matches production.',
            'Report average precision with the no-skill level, and ROC AUC only alongside it.',
            'Give precision and recall at the operating point that will be used, or precision at the real review capacity.',
            'Give counts, not only rates: "51 of 60 alerts were fraud, catching 51 of the 136 frauds".',
            'Say whether the probabilities are calibrated, and how that was checked.',
        ),
        H('Common mistakes'),
        LIST(
            'Quoting accuracy or ROC AUC alone for a rare event.',
            'Measuring precision on a balanced test set and expecting it in production.',
            'Rebalancing classes and then using the inflated probabilities as if they were real risks.',
            'Resampling before the split, so duplicates of rare cases sit on both sides.',
            'Comparing models at the default 0.5 threshold, which favours whichever model happens to put more scores above it.',
        ),
        EX('ex1', 'Precision at different prevalences',
           'Apply Bayes\' rule to see how the base rate controls precision.',
           '''Write a function precision_at(prevalence, tpr=0.95, fpr=0.02) that returns
              tpr * prevalence / (tpr * prevalence + fpr * (1 - prevalence)). Print the precision for prevalences
              0.2, 0.02 and 0.002 in the format "prevalence 0.200: precision 0.922".''',
           solution='''
            def precision_at(prevalence, tpr=0.95, fpr=0.02):
                return tpr * prevalence / (tpr * prevalence + fpr * (1 - prevalence))

            for prev in [0.2, 0.02, 0.002]:
                print(f"prevalence {prev:.3f}: precision {precision_at(prev):.3f}")
            ''',
           expected='''
            prevalence 0.200: precision 0.922
            prevalence 0.020: precision 0.492
            prevalence 0.002: precision 0.087
            ''',
           hint='The numerator is the share of all cases that are true positives; the denominator is the share of all cases that are flagged.',
           hints=['Default arguments let you call precision_at(prev) with only the prevalence.'],
           checks=['def precision_at(', 'tpr * prevalence', 'fpr * (1 - prevalence)'],
           starter='''
            def precision_at(prevalence, tpr=0.95, fpr=0.02):
                ...
            ''',
           explanation='''A model with 95% recall and a 2% false positive rate is right about 92% of its alarms
              when one case in five is positive, about half the time at one in fifty, and less than one time in
              ten at one in five hundred. Nothing about the model changed; only the population did.'''),
        EX('ex2', 'ROC AUC, average precision and a review budget',
           'Measure a rare-event model three ways.',
           '''Generate X, y = make_classification(n_samples=10000, n_features=10, n_informative=5, weights=[0.99],
              flip_y=0.002, random_state=3) and split with test_size=0.4, stratify=y, random_state=0. Fit
              HistGradientBoostingClassifier(random_state=0) and take p, the test probabilities of class 1. Print the
              number of positives in the test set, then ROC AUC and AP to three decimals, then the number of
              positives and the precision and recall among the top 1% of test scores (k = int(0.01 * len(p))),
              in the formats shown in the expected output.''',
           solution='''
            import numpy as np
            from sklearn.datasets import make_classification
            from sklearn.ensemble import HistGradientBoostingClassifier
            from sklearn.metrics import average_precision_score, roc_auc_score
            from sklearn.model_selection import train_test_split

            X, y = make_classification(n_samples=10000, n_features=10, n_informative=5, weights=[0.99],
                                       flip_y=0.002, random_state=3)
            X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.4, stratify=y, random_state=0)
            p = HistGradientBoostingClassifier(random_state=0).fit(X_tr, y_tr).predict_proba(X_te)[:, 1]
            k = int(0.01 * len(p))
            top = np.argsort(-p)[:k]
            print(f"positives in test: {int(y_te.sum())} of {len(y_te)}")
            print(f"ROC AUC {roc_auc_score(y_te, p):.3f}  AP {average_precision_score(y_te, p):.3f}")
            print(f"top {k}: {int(y_te[top].sum())} positives, precision {y_te[top].mean():.3f}, "
                  f"recall {y_te[top].sum() / y_te.sum():.3f}")
            ''',
           expected='''
            positives in test: 45 of 4000
            ROC AUC 0.891  AP 0.230
            top 40: 13 positives, precision 0.325, recall 0.289
            ''',
           hint='np.argsort(-p) orders the rows from the highest score to the lowest; take the first k.',
           hints=['Precision among the top k is the mean of their labels; recall is their positives divided by all positives.'],
           checks=['average_precision_score(', 'np.argsort(-p)[:k]', 'int(0.01 * len(p))'],
           starter='''
            import numpy as np
            from sklearn.datasets import make_classification
            from sklearn.ensemble import HistGradientBoostingClassifier
            from sklearn.metrics import average_precision_score, roc_auc_score
            from sklearn.model_selection import train_test_split
            ''',
           explanation='''ROC AUC of 0.891 suggests a strong model; with 1.1% prevalence, AP of 0.230 and a
              top-1% precision of 0.325 show what reviewers would experience: about one real case in three alerts,
              catching under a third of the cases. Same model, three honest descriptions, and only the last two
              are useful for planning the review team.'''),
        SUMMARY(
            'By Bayes\' rule, precision depends on prevalence: a model with excellent TPR and FPR can be wrong on most alarms when positives are rare.',
            'ROC AUC ignores prevalence and flatters rare-event models; average precision, compared with the prevalence, reflects what alert reviewers see.',
            'Class weights and resampling mostly move the effective threshold and distort probabilities; they rarely improve ranking.',
            'Prefer training on the natural distribution, judging ranking by AP and precision at capacity, and choosing the threshold from costs.',
        ),
    ])

LESSONS = [L1, L2]

QUIZ = quiz('mp-m1-quiz', 'Module 1 quiz: Why the score lied', 'mp-m1', difficulty='Advanced', minutes=14, questions=[
    Q('scenario', '''A hospital model predicts sepsis at admission. Its strongest feature is "antibiotics_given", and
       cross-validated AUC is 0.96. What is the most likely problem?''',
      ['The model is overfitting because AUC is too high', 'Target leakage: antibiotics are given after sepsis is suspected, so the feature is not available at admission',
       'The folds were not stratified', 'AUC is the wrong metric for sepsis'],
      1, '''The feature is a consequence of the diagnosis the model is meant to anticipate. A time-of-availability
       audit removes it; the honest score will be lower.''',
      ('sklearn-pitfalls', '11.2 Data leakage')),
    Q('mcq', 'Why can a correctly cross-validated pipeline still report a leaked score?',
      ['Pipelines do not work with cross-validation', 'The leak is in the data itself, such as a feature recorded after the outcome, which no splitting procedure removes',
       'Cross-validation always overestimates', 'Stratification introduces leakage'],
      1, '''Pipelines prevent preprocessing leakage. Target leakage and contamination live in the rows and columns,
       so they need an audit of how the data was produced.''',
      ('google-rules-ml', 'Rule #29: the best way to make sure you train like you serve')),
    Q('code-output', '''Permutation importance on held-out data gives these mean drops in AUC. What should you do first?''',
      ['Ship the model; claim_status is a strong signal', 'Audit when claim_status is recorded relative to the prediction moment',
       'Drop customer_age because its importance is negative', 'Increase n_repeats until all importances are equal'],
      1, '''One feature carrying almost all the importance is the classic signature of a leak. It may be genuine,
       but it must be audited before anyone trusts the score.''',
      ('sklearn-permutation', '5.2 Permutation feature importance'),
      code='''
        claim_status      0.412
        policy_tenure     0.021
        vehicle_age       0.012
        customer_age     -0.002
        '''),
    Q('find-the-bug', 'What leaks in this workflow?',
      ['Nothing; the encoder is fitted before the model', 'Each row\'s encoded value includes its own label, because the means are computed on all rows before cross-validation',
       'LogisticRegression cannot use encoded categories', 'groupby must be called on y instead'],
      1, '''Target means computed on every row let each row see its own label, which is decisive when categories are
       rare. A cross-fitted TargetEncoder inside the pipeline avoids it.''',
      ('sklearn-preprocessing', 'Target encoder: cross fitting'),
      code='''
        df["merchant_te"] = df.groupby("merchant")["fraud"].transform("mean")
        print(cross_val_score(LogisticRegression(), df[["merchant_te"]], df["fraud"], cv=5).mean())
        '''),
    Q('mcq', 'In adversarial validation, a classifier separates training rows from test rows with AUC 0.50. What does that suggest?',
      ['The model will be accurate', 'The training and test features come from similar distributions', 'There is target leakage', 'The test set is too small'],
      1, '''If no classifier can tell the sets apart, their feature distributions are alike. It says nothing about the
       quality of the actual model, only about the comparability of the two sets.''',
      ('sklearn-cv', 'Comparing training and test distributions')),
    Q('math', 'A test has true positive rate 0.80 and false positive rate 0.10. Prevalence is 5%. What fraction of flagged cases are positive?',
      ['about 0.30', 'about 0.80', 'about 0.05', 'about 0.70'], 0,
      '''Precision = 0.8 × 0.05 / (0.8 × 0.05 + 0.1 × 0.95) = 0.04 / 0.135 ≈ 0.30. Most alarms are false because
       negatives outnumber positives 19 to 1.''',
      ('google-mlcc', 'Classification: precision and the base rate')),
    Q('scenario', '''Two fraud models: A has ROC AUC 0.93 and AP 0.21; B has ROC AUC 0.91 and AP 0.38. Prevalence
       is 0.5%. Investigators review alerts by hand. Which is more useful to them?''',
      ['A, because its ROC AUC is higher', 'B, because its precision across recall levels is much higher, so far more of its alerts are real',
       'They are equivalent', 'Neither, because both ROC AUCs are below 0.95'],
      1, '''With rare positives, average precision reflects the share of real cases among alerts, which is what
       reviewers experience. A higher ROC AUC can coexist with a worse top of the ranking.''',
      ('sklearn-metrics', '3.4.4.9 Precision-recall curve and average precision')),
    Q('multiple-answer', '''A team trains with class_weight="balanced". Which statements are typically true compared
       with the unweighted model? (1) More cases are flagged at the 0.5 threshold. (2) Predicted probabilities are
       inflated relative to the real frequency. (3) ROC AUC rises dramatically. (4) The ranking of cases changes little.''',
      ['1 and 3 only', '1, 2 and 4', '2 and 3 only', 'All four'], 1,
      '''Reweighting mostly shifts scores upwards, so more cases pass 0.5 and probabilities stop matching
       frequencies. The ranking, and therefore ROC AUC, usually changes only slightly.''',
      ('sklearn-calibration', '1.16 Probability calibration')),
    Q('find-the-bug', 'Why is this evaluation optimistic?',
      ['SMOTE cannot be used with trees', 'Oversampling before the split creates near-copies of the same rare cases in both training and validation folds',
       'cv=5 is too few folds', 'The scoring should be accuracy'],
      1, '''Resampling must happen inside each training fold. Done before splitting, synthetic neighbours of a
       validation case are in the training data, which is train-test contamination.''',
      ('sklearn-pitfalls', 'Data leakage: resampling and preprocessing inside the pipeline'),
      code='''
        X_res, y_res = SMOTE(random_state=0).fit_resample(X, y)
        print(cross_val_score(model, X_res, y_res, cv=5, scoring="average_precision").mean())
        '''),
    Q('true-false', 'True or false: a model with no skill has an average precision equal to the prevalence of the positive class.',
      ['True', 'False'], 0,
      '''A random ranking flags positives at the background rate at every recall level, so its precision, and its
       average precision, equal the prevalence. This is the baseline to compare AP with.''',
      ('sklearn-metrics', 'Average precision')),
])
