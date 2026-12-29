"""Models That Survive Contact, module 3: After it ships.

Rewrites mp-l5 and mp-l6 with the same ids and module id (mp-m3), keeps the
module quiz id mp-q1, and adds the course final (mp-final).
"""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('mp-m3', 'After It Ships')

L5 = lesson(
    'mp-l5', 'Drift, and What It Actually Means', 'mp-m3',
    objectives=[
        'Distinguish covariate shift, prior shift and concept drift by which part of the joint distribution changes',
        'Measure input drift with the Kolmogorov-Smirnov statistic and the population stability index, and interpret both',
        'Explain why a drift alarm is not a performance drop, and which drift only labels can reveal',
        'Design a monitoring and retraining policy for a model whose labels arrive late',
    ],
    prerequisites=[
        'Lessons 1 to 4 of this course',
        'Statistics for ML: distributions, hypothesis tests and p-values',
    ],
    references=[
        ('scipy-ks2samp', 'ks_2samp: two-sample Kolmogorov-Smirnov test'),
        ('google-rules-ml', 'Rule #8: know the freshness requirements of your system; Rule #37: measure training-serving skew'),
        ('ml-test-score', 'Monitoring tests for ML systems'),
        ('sklearn-calibration', '1.16 Probability calibration'),
        ('fpp3', 'Chapter 5.8, Evaluating point forecast accuracy'),
    ],
    blocks=[
        P('''Every model is trained on a snapshot of the past and used in a future that keeps moving. Prices rise,
           customers change habits, a competitor opens, a regulation changes who applies for loans. "Drift" is the
           word for all of this, and it is used so loosely that teams often monitor the wrong thing. This lesson
           separates three kinds of change, shows which ones you can detect without labels and which you cannot,
           and gives you two measurements, the Kolmogorov-Smirnov statistic and the population stability index,
           together with their limits.'''),
        H('Three kinds of change'),
        P('''A supervised model learns from pairs of inputs X and outcomes y, which come from a joint distribution.
           That distribution can be written as two parts, and drift is a change in one or both.'''),
        F(r'P(X, y) = P(y \mid X)\, P(X) = P(X \mid y)\, P(y)',
          ('P(X)', 'the distribution of the inputs: who applies, what they earn, what they buy'),
          (r'P(y \mid X)', 'the relationship the model learns: the outcome given the inputs'),
          ('P(y)', 'the base rate of the outcome, such as the overall default rate')),
        TABLE(['Kind', 'What changes', 'Example', 'Visible without labels?'], [
            ['Covariate shift', 'P(X), with P(y | X) unchanged', 'Incomes rise with inflation; the same debt ratio still means the same risk', 'Yes, in the inputs'],
            ['Prior shift (label shift)', 'P(y), with P(X | y) unchanged', 'A recession raises the default rate across the board', 'Only indirectly, through outcomes or a gap between predicted and actual rates'],
            ['Concept drift', 'P(y | X)', 'A new lending rule changes which borrowers repay', 'No; the inputs look the same'],
        ]),
        P('''The distinction matters because each kind calls for a different response. Covariate shift may need
           nothing at all if the model handles the new inputs well, or it may push the model into regions it never
           saw. Prior shift leaves the ranking intact but makes probabilities wrong, so thresholds and expected costs
           go wrong. Concept drift means the model has learned something that is no longer true, and only new labels
           can fix it.'''),
        H('Four batches, one model'),
        P('''The simulation below trains a logistic regression on 5,000 synthetic loans, then scores four new
           batches of 3,000: one unchanged, and one for each kind of drift. For each batch it reports the
           Kolmogorov-Smirnov statistic on log income, the true default rate, the mean predicted probability and
           ROC AUC.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from scipy.stats import ks_2samp
            from sklearn.linear_model import LogisticRegression
            from sklearn.metrics import roc_auc_score

            rng = np.random.default_rng(21)

            def make(n, income_mu=10.6, rate_shift=0.0, concept=False):
                income = rng.lognormal(income_mu, 0.5, n)
                debt_ratio = rng.uniform(0.05, 0.9, n)
                income_effect = 0.9 if concept else -0.6        # concept drift: the effect of income reverses
                z = -4 + 6.5 * debt_ratio + income_effect * (np.log(income) - 10.6) + rate_shift
                y = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
                return pd.DataFrame({"log_income": np.log(income), "debt_ratio": debt_ratio}), y

            X_ref, y_ref = make(5000)
            model = LogisticRegression().fit(X_ref, y_ref)
            batches = {
                "no change": make(3000),
                "covariate": make(3000, income_mu=11.0),
                "prior": make(3000, rate_shift=0.8),
                "concept": make(3000, concept=True),
            }
            print(f"{'batch':<11}{'KS':>6}{'p-value':>10}{'default':>9}{'predicted':>11}{'AUC':>7}")
            for name, (X, y) in batches.items():
                p = model.predict_proba(X)[:, 1]
                ks = ks_2samp(X_ref["log_income"], X["log_income"])
                print(f"{name:<11}{ks.statistic:>6.3f}{ks.pvalue:>10.1e}{y.mean():>9.3f}{p.mean():>11.3f}"
                      f"{roc_auc_score(y, p):>7.3f}")
            ''', result='''
            batch          KS   p-value  default  predicted    AUC
            no change   0.016   6.9e-01    0.359      0.354  0.846
            covariate   0.322  1.8e-172    0.338      0.321  0.854
            prior       0.024   2.4e-01    0.468      0.344  0.842
            concept     0.019   5.0e-01    0.365      0.364  0.808
            ''', run=True, chain=True),
        P('''Read the table row by row, because each row teaches something different.'''),
        LIST(
            'Covariate shift sets off the loudest alarm, a KS statistic of 0.322, yet the model is fine: AUC 0.854, and the predicted default rate tracks the real one. The relationship it learned still holds, and logistic regression extrapolates it sensibly.',
            'Prior shift raises the default rate from about 36% to 47%, but the inputs look unchanged (KS 0.024) and the model still predicts 34%. Ranking survives, with AUC 0.842, but every probability is now too low, and a threshold chosen from costs will approve too many loans.',
            'Concept drift changes nothing you can see without labels: inputs, default rate and mean prediction all match the reference. Only the AUC, which needs outcomes, falls from 0.846 to 0.808.',
        ),
        P('''The uncomfortable conclusion is that input monitoring catches the drift that matters least here and
           misses the two that matter most. It is still worth doing, because input changes are often the first sign
           of a broken pipeline (lesson 6) and of a model wandering into regions it has never seen. But it cannot
           replace measuring performance once labels arrive.'''),
        H('The Kolmogorov-Smirnov statistic'),
        F(r'D = \sup_{x} \left| F_{\mathrm{ref}}(x) - F_{\mathrm{cur}}(x) \right|',
          (r'F_{\mathrm{ref}}, F_{\mathrm{cur}}', 'the empirical cumulative distribution functions of the feature in the reference and current data'),
          (r'\sup_x', 'the largest value over all x: the biggest vertical gap between the two curves'),
          ('D', 'the KS statistic, between 0 (identical distributions) and 1 (no overlap)')),
        P('''The statistic is an effect size: D = 0.322 means that at some income level, the share of applicants below
           it differs by 32 percentage points between the two batches. scipy also returns a p-value for the null
           hypothesis that both samples come from the same distribution. With production volumes, that p-value is
           close to useless, as the next example shows.'''),
        H('Which features to watch'),
        P('''A model with fifty features gives fifty drift numbers a day, and some will cross any threshold by chance.
           Prioritise. Watch the features the model relies on most, measured by permutation importance on the
           validation data, and watch the model's own output: the PSI of the predicted scores summarises all inputs,
           weighted by how much the model actually uses them. A large shift in an unimportant feature is a data
           quality question; a shift in the score distribution is a business question, because it changes how many
           cases cross the threshold.'''),
        H('The population stability index'),
        P('''The population stability index (PSI) is popular in credit risk. It bins the reference data into deciles,
           measures the share of the current data in each bin, and sums a symmetric divergence between the two sets
           of shares.'''),
        F(r'\mathrm{PSI} = \sum_{i=1}^{B} (a_i - e_i)\, \ln\frac{a_i}{e_i}',
          ('e_i', 'the share of reference rows in bin i (0.1 for each decile)'),
          ('a_i', 'the share of current rows in the same bin'),
          ('B', 'the number of bins, often 10')),
        CODE('python', '''
            def psi(expected, actual, bins=10):
                edges = np.quantile(expected, np.linspace(0, 1, bins + 1))
                edges[0], edges[-1] = -np.inf, np.inf
                e = np.histogram(expected, edges)[0] / len(expected)
                a = np.histogram(actual, edges)[0] / len(actual)
                e, a = np.clip(e, 1e-6, None), np.clip(a, 1e-6, None)
                return float(np.sum((a - e) * np.log(a / e)))

            for name, (X, y) in batches.items():
                print(f"{name:<11}PSI {psi(X_ref['log_income'], X['log_income']):.3f}")
            ''', result='''
            no change  PSI 0.004
            covariate  PSI 0.624
            prior      PSI 0.007
            concept    PSI 0.004
            ''', run=True, chain=True),
        P('''A widely used convention in credit scoring reads a PSI below 0.1 as stable, 0.1 to 0.25 as a moderate
           shift worth investigating, and above 0.25 as a major shift. These are rules of thumb, not statistical
           thresholds, and they depend on the number of bins. The clipping in the function avoids division by zero
           when a bin is empty. Edges at minus and plus infinity make sure every current value falls in some bin,
           even values outside the reference range.'''),
        H('Significant is not the same as important'),
        CODE('python', '''
            a = rng.normal(0, 1, 200_000)
            b = rng.normal(0.02, 1, 200_000)
            r = ks_2samp(a, b)
            print(f"KS {r.statistic:.4f}, p-value {r.pvalue:.1e}, PSI {psi(a, b):.4f}")
            ''', result='''
            KS 0.0089, p-value 2.3e-07, PSI 0.0004
            ''', run=True, chain=True),
        P('''A shift of two hundredths of a standard deviation is irrelevant for almost any model, yet with 200,000 rows
           a side the p-value is 2.3 × 10^-7, a "highly significant" difference. A monitor that alerts on p < 0.05
           fires every day on a busy system and is soon ignored. Alert on effect sizes, the KS statistic or the PSI,
           with thresholds chosen from history: compute them for past periods when the model was known to be
           healthy, and set the alarm above that normal range.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            fig, ax = plt.subplots()
            bins = np.linspace(8.5, 13, 46)
            ax.hist(X_ref["log_income"], bins=bins, density=True, histtype="step", linewidth=2, label="training data")
            ax.hist(batches["covariate"][0]["log_income"], bins=bins, density=True, histtype="step", linewidth=2,
                    label="covariate-shift batch")
            ax.set_xlabel("log income")
            ax.set_ylabel("density")
            ax.legend(frameon=False, loc="upper left")
            ''', result='', run=True, chain=True, figure='mp-drift-hist'),
        FIG('mp-drift-hist', 'Two step histograms of log income. The training data is centred near 10.6; the covariate-shift batch has the same bell shape moved to the right, centred near 11.0, with much of it overlapping.',
            '''Log income in the training data and in the covariate-shift batch. The whole distribution has moved, which
               gives a KS statistic of 0.32 and a PSI of 0.62, yet the model's ranking is as good as before.'''),
        H('Which reference?'),
        P('''Drift is always measured against something. The training data is the natural reference, since it is
           what the model learned from. For seasonal businesses it raises false alarms every season: December
           spending always differs from the yearly average. Two other references help. Last month's data catches
           sudden changes. The same period last year separates seasonal patterns from real change. Many teams
           compute all three and alert only when the current data differs from the training data and from the same
           period last year. Whatever you choose, record the reference with the monitor, because a PSI value means
           nothing without it.'''),
        H('What to monitor when labels arrive late'),
        P('''A loan's outcome takes months to arrive, a churn label 60 days, a fraud chargeback several weeks. Until
           then, monitor what you can, in this order of usefulness:'''),
        TABLE(['Signal', 'Available', 'What it catches'], [
            ['Data quality: schema, missing values, ranges, unseen categories', 'Immediately', 'Broken pipelines, the most common cause of sudden failure'],
            ['Prediction distribution: mean score, share above the threshold, alert volume', 'Immediately', 'Any change that moves scores, including broken inputs and covariate shift'],
            ['Input drift per feature: KS or PSI against the training data', 'Immediately', 'Covariate shift, and which feature moved'],
            ['Early proxies, such as a missed first payment', 'Weeks', 'Prior shift and concept drift, approximately'],
            ['Performance on labelled outcomes: AUC, calibration, cost', 'When labels arrive', 'Everything, but late'],
        ]),
        P('''Calibration deserves a regular check of its own: compare the mean predicted probability with the observed
           rate for each month of matured outcomes. In the prior-shift batch above, that comparison (34% predicted
           against 47% observed) is the only signal, and it says precisely what to do: recalibrate, and revisit the
           threshold.'''),
        H('Retraining policies'),
        LIST(
            'Scheduled: retrain every month or quarter on a recent window. Simple and predictable; wasteful when nothing changed, and slow when something changed suddenly.',
            'Triggered: retrain when a monitored signal crosses its threshold. Responsive, but only to changes the monitors can see; concept drift needs labels before any trigger fires.',
            'Either way, never replace a model blindly: backtest the candidate against the current model on the most recent labelled period, and switch only if it wins by more than the noise.',
        ),
        H('When the model changes its own data'),
        P('''A deployed model influences the data it will later be evaluated and retrained on. A credit model that
           declines risky applicants never sees whether they would have repaid, so the next training set contains
           only approved loans, and the model can grow overconfident about the very region it avoids. A fraud model
           that blocks payments never receives chargebacks for them. Performance measured on what remains looks
           better than it is. The standard remedy is a small, controlled exploration sample: let a random fraction of
           borderline cases through, or review them by hand, and record their outcomes. It costs something, and it
           is the only unbiased view of how the model performs where its decisions matter most.'''),
        WARN('''A retrained model has new probabilities. Re-derive its threshold (lesson 4), check its calibration, and
                store both with the model version.'''),
        H('Common mistakes'),
        LIST(
            'Treating every input drift alarm as a performance problem, or every quiet input monitor as proof of health.',
            'Alerting on KS p-values with large samples, so alarms fire every day and are ignored.',
            'Monitoring inputs only, with no plan to measure performance and calibration once labels arrive.',
            'Retraining automatically on a schedule without comparing the new model with the old one.',
            'Forgetting that a model\'s own decisions change future data: declined applicants never produce a repayment label.',
        ),
        EX('ex1', 'Population stability index',
           'Implement PSI and see how it grows with a shift.',
           '''Using the psi function from the lesson, with ref = rng.normal(50, 10, 5000) from
              rng = np.random.default_rng(0), print the PSI of ref against new samples drawn, in this order, from
              rng.normal(50, 10, 5000), rng.normal(55, 10, 5000) and rng.normal(60, 10, 5000), labelled as in the
              expected output.''',
           solution='''
            import numpy as np

            def psi(expected, actual, bins=10):
                edges = np.quantile(expected, np.linspace(0, 1, bins + 1))
                edges[0], edges[-1] = -np.inf, np.inf
                e = np.histogram(expected, edges)[0] / len(expected)
                a = np.histogram(actual, edges)[0] / len(actual)
                e, a = np.clip(e, 1e-6, None), np.clip(a, 1e-6, None)
                return float(np.sum((a - e) * np.log(a / e)))

            rng = np.random.default_rng(0)
            ref = rng.normal(50, 10, 5000)
            print(f"same distribution: {psi(ref, rng.normal(50, 10, 5000)):.3f}")
            print(f"mean +5:           {psi(ref, rng.normal(55, 10, 5000)):.3f}")
            print(f"mean +10:          {psi(ref, rng.normal(60, 10, 5000)):.3f}")
            ''',
           expected='''
            same distribution: 0.005
            mean +5:           0.254
            mean +10:          0.943
            ''',
           hint='The bin edges come from the deciles of the reference sample: np.quantile(expected, np.linspace(0, 1, 11)).',
           hints=['Replace the first and last edges with -inf and inf, so values outside the reference range still land in a bin.',
                  'Draw the three new samples in the order given, or the random numbers will differ.'],
           checks=['np.quantile(expected', 'np.log(a / e)', 'np.random.default_rng(0)'],
           starter='''
            import numpy as np

            def psi(expected, actual, bins=10):
                ...

            rng = np.random.default_rng(0)
            ref = rng.normal(50, 10, 5000)
            ''',
           explanation='''A shift of half a standard deviation already crosses the conventional 0.25 line; a full
              standard deviation gives 0.94. The same-distribution value of 0.005 is the noise floor for 5,000 rows,
              which is why alarm thresholds should be set from history rather than taken from a rule of thumb.'''),
        EX('ex2', 'A two-sample KS test',
           'Test for a shift and report it in words.',
           '''With rng = np.random.default_rng(1), draw a = rng.normal(0, 1, 300) and then b = rng.normal(0.3, 1, 300).
              Run ks_2samp(a, b), print "KS statistic 0.220, p-value 0.0000" in that format, then
              "shift detected at 0.01" if the p-value is below 0.01, otherwise "no shift detected at 0.01".''',
           solution='''
            import numpy as np
            from scipy.stats import ks_2samp

            rng = np.random.default_rng(1)
            a = rng.normal(0, 1, 300)
            b = rng.normal(0.3, 1, 300)
            r = ks_2samp(a, b)
            print(f"KS statistic {r.statistic:.3f}, p-value {r.pvalue:.4f}")
            print("shift detected at 0.01" if r.pvalue < 0.01 else "no shift detected at 0.01")
            ''',
           expected='''
            KS statistic 0.220, p-value 0.0000
            shift detected at 0.01
            ''',
           hint='ks_2samp returns an object with statistic and pvalue attributes.',
           hints=['A conditional expression, x if condition else y, chooses between the two messages in one line.'],
           checks=['ks_2samp(a, b)', 'r.pvalue < 0.01'],
           starter='''
            import numpy as np
            from scipy.stats import ks_2samp

            rng = np.random.default_rng(1)
            ''',
           explanation='''With 300 rows a side, a shift of 0.3 standard deviations gives D = 0.22, a real and
              detectable change. The p-value prints as 0.0000 because it is below 0.00005. Compare with the lesson:
              with 200,000 rows a side, a shift fifteen times smaller was also "significant", which is why the
              statistic, not the p-value, should drive alerts.'''),
        SUMMARY(
            'Drift is a change in P(X), in P(y) or in P(y | X): covariate shift, prior shift and concept drift.',
            'Input monitoring catches covariate shift and broken inputs; prior shift and concept drift need outcomes or calibration checks.',
            'KS and PSI are effect sizes; with large samples, p-values flag trivial shifts, so alert on the statistic with thresholds set from history.',
            'Monitor data quality, predictions and inputs immediately, and performance and calibration as labels arrive.',
            'Retrain on a schedule or a trigger, but replace a model only after it beats the current one on recent data.',
        ),
    ])

L6 = lesson(
    'mp-l6', 'Is the Model Wrong, or the Pipeline?', 'mp-m3',
    objectives=[
        'Triage a production incident by checking data, code and serving before blaming the model',
        'Validate each incoming batch against a profile of the training data: schema, ranges, missing values and categories',
        'Detect training-serving skew by replaying logged requests through the training pipeline',
        'Put guards in place that make silent failures loud: golden inputs, validation gates and versioned artefacts',
    ],
    prerequisites=[
        'Lesson 5 of this course: drift and monitoring',
        'MLOps: From Notebook to Production, module on serving, is helpful but not required',
    ],
    references=[
        ('google-rules-ml', 'Rule #29, Rule #31 and Rule #37: training-serving skew'),
        ('ml-test-score', 'Data tests, infrastructure tests and monitoring tests'),
        ('sklearn-pitfalls', 'Inconsistent preprocessing'),
        ('pandas-categorical', 'Categorical data'),
        ('sklearn-persistence', 'Model persistence and version compatibility'),
    ],
    blocks=[
        P('''When a model's numbers fall in production, the first suspicion is usually the model: it has drifted, it
           needs retraining. In practice, the cause is far more often the plumbing around it. A column changes units
           upstream, a join starts returning nulls, a category is renamed, a different library version computes a
           feature slightly differently. The model then receives inputs unlike anything it was trained on and does
           exactly what it was built to do with them, which is the wrong thing, without raising a single error. This
           lesson is about telling the two situations apart quickly, and about guards that turn silent failures into
           loud ones.'''),
        H('A triage order'),
        P('''Check the cheap, likely causes before the expensive, rare ones. Retraining a model to fix a broken join
           only teaches it the broken data.'''),
        TABLE(['Step', 'Question', 'How to check'], [
            ['1. Volume', 'Are requests and rows arriving at the usual rate?', 'Counts per hour against last week'],
            ['2. Schema', 'Same columns, types and order as in training?', 'A schema check at the boundary of the service'],
            ['3. Values', 'Ranges, missing rates and categories as in training?', 'Batch validation against a training profile'],
            ['4. Versions', 'Same model file, preprocessing code and library versions as evaluated?', 'Versions logged with every prediction; compare with the release record'],
            ['5. Skew', 'Does the serving path compute the same features as training?', 'Replay logged requests through the training pipeline'],
            ['6. The world', 'Has the population or the relationship changed?', 'Drift statistics, calibration and performance on matured labels (lesson 5)'],
        ]),
        H('Profile the training data, validate every batch'),
        P('''The cheapest guard is a profile of the training data, saved with the model, and a function that compares
           each new batch with it. The synthetic loan applications below come from four Mauritanian cities, with
           monthly income and debt in ouguiya (MRU). The model is gradient boosting, which accepts missing values
           and categorical columns natively. That robustness is convenient, and it is also why it will not complain
           when the inputs break.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from sklearn.ensemble import HistGradientBoostingClassifier

            rng = np.random.default_rng(8)
            REGIONS = ["Nouakchott", "Nouadhibou", "Rosso", "Kiffa"]

            def batch(n):
                income = rng.lognormal(10.6, 0.5, n).round(-2)
                debt = (income * rng.uniform(0.05, 0.9, n)).round(-2)
                region = rng.choice(REGIONS, n, p=[0.5, 0.2, 0.15, 0.15])
                age = rng.integers(21, 65, n).astype(float)
                z = -4 + 6.5 * debt / income + 0.3 * (region == "Kiffa")
                y = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
                return pd.DataFrame({"income": income, "debt": debt, "age": age, "region": region}), y

            def prepare(df):
                return df.assign(region=pd.Categorical(df["region"], categories=REGIONS))

            X_train, y_train = batch(6000)
            model = HistGradientBoostingClassifier(categorical_features="from_dtype", random_state=0)
            model.fit(prepare(X_train), y_train)
            print(X_train.head(3).to_string())
            ''', result='''
                income     debt   age region
            0  16800.0   9400.0  42.0  Rosso
            1  20600.0  12400.0  35.0  Rosso
            2  20300.0  13400.0  52.0  Kiffa
            ''', run=True, chain=True),
        P('''The profile records what normal looks like: column names and order, the 1st and 99th percentiles of each
           numeric column, the missing rate of each column, and the set of categories. Validation reports every
           departure larger than a tolerance. The tolerance matters: about 2% of healthy rows fall outside the 1st
           to 99th percentile range by definition, so the check allows that plus a margin.'''),
        CODE('python', '''
            def profile(df):
                num = df.select_dtypes("number")
                return {"columns": list(df.columns),
                        "q01": num.quantile(0.01).to_dict(), "q99": num.quantile(0.99).to_dict(),
                        "null_rate": df.isna().mean().to_dict(),
                        "categories": {c: set(df[c].dropna()) for c in df.select_dtypes("object")}}

            def validate(df, ref, tol=0.05):
                problems = []
                if list(df.columns) != ref["columns"]:
                    problems.append(f"columns {list(df.columns)} differ from training")
                    return problems
                for c, lo in ref["q01"].items():
                    hi = ref["q99"][c]
                    outside = ((df[c] < lo) | (df[c] > hi)).mean()
                    if outside > 0.02 + tol:
                        problems.append(f"{c}: {outside:.0%} of values outside the training 1st-99th percentile "
                                        f"range [{lo:,.0f}, {hi:,.0f}]")
                for c, rate in ref["null_rate"].items():
                    if df[c].isna().mean() > rate + tol:
                        problems.append(f"{c}: null rate {df[c].isna().mean():.0%} (training {rate:.0%})")
                for c, cats in ref["categories"].items():
                    unseen = set(df[c].dropna()) - cats
                    if unseen:
                        problems.append(f"{c}: unseen categories {sorted(unseen)}")
                return problems

            ref = profile(X_train)
            today, y_today = batch(1000)
            print("clean batch problems:", validate(today, ref))
            ''', result='''
            clean batch problems: []
            ''', run=True, chain=True),
        H('A batch that breaks silently'),
        P('''Now three ordinary upstream changes happen on the same day. The source system starts sending income in
           thousands of ouguiya. A form change makes age optional, and 30% of applicants skip it. And a new data
           entry screen abbreviates Nouadhibou to NDB.'''),
        CODE('python', '''
            broken = today.copy()
            broken["income"] = broken["income"] / 1000                       # upstream now sends thousands
            broken.loc[broken.sample(frac=0.3, random_state=0).index, "age"] = np.nan
            broken["region"] = broken["region"].replace({"Nouadhibou": "NDB"})
            for problem in validate(broken, ref):
                print(" -", problem)

            p_clean = model.predict_proba(prepare(today))[:, 1]
            p_broken = model.predict_proba(prepare(broken))[:, 1]
            print(f"mean predicted default: clean {p_clean.mean():.3f}, broken {p_broken.mean():.3f}; "
                  f"actual {y_today.mean():.3f}")
            ''', result='''
             - income: 100% of values outside the training 1st-99th percentile range [12,600, 129,701]
             - age: null rate 30% (training 0%)
             - region: unseen categories ['NDB']
            mean predicted default: clean 0.354, broken 0.833; actual 0.363
            ''', run=True, chain=True),
        P('''The model raised no error. It accepted the missing ages, turned NDB into a missing category through
           prepare, and read every income as tiny, so every debt ratio looked enormous. Its mean predicted default
           jumped from 0.354 to 0.833 while the real rate stayed at 0.363. With a threshold in front of it, the
           service would have declined most applicants that day. The validation function names all three causes in
           three lines, before a single prediction is used. Wire it in as a gate: if a batch fails, stop, alert, and
           fall back to a safe default such as manual review, rather than scoring garbage.'''),
        TIP('''Validation that only logs is easy to ignore. Decide in advance which problems block scoring (unit
               changes, unseen categories in key fields) and which only warn (a missing rate slightly above normal),
               and write that decision into the code.'''),
        H('Training-serving skew and the replay test'),
        P('''The same feature is often computed twice: once in the training pipeline, in Python over a historical
           table, and again in the serving path, in SQL, Java or a different Python module, from live data. Any
           difference between the two, a unit, a time zone, a default for missing values, a rounding rule, a window
           that ends at a different moment, is training-serving skew. Google's Rules of Machine Learning call it out
           as one of the most common sources of production problems.'''),
        P('''The replay test detects it. Log every request's raw inputs, the features the service computed, the
           model version and the prediction. Then, for a sample of logged requests, recompute the features from the
           source data with the training pipeline and score them with the same model version. Predictions that
           differ point at the feature path, not at the model.'''),
        CODE('python', '''
            replay = pd.DataFrame({"logged": p_broken[:6], "replayed": p_clean[:6]}).round(3)
            replay["differs"] = (replay["logged"] - replay["replayed"]).abs() > 0.01
            print(replay.to_string())
            print(f"{(np.abs(p_broken - p_clean) > 0.01).mean():.0%} of 1,000 logged predictions differ from the replay")
            ''', result='''
               logged  replayed  differs
            0   0.396     0.047     True
            1   0.916     0.163     True
            2   0.954     0.147     True
            3   0.941     0.565     True
            4   0.934     0.508     True
            5   0.958     0.291     True
            100% of 1,000 logged predictions differ from the replay
            ''', run=True, chain=True),
        P('''Every logged prediction differs from its replay, which says the problem affects every request: a unit or
           a shared transformation, not a rare edge case. When only a fraction differ, group the mismatches by
           feature values, by time of day and by client version; the pattern usually names the bug. When the replay
           matches the logs exactly and performance has still fallen, the pipeline is innocent, and the cause is in
           the world: go back to lesson 5.'''),
        H('Where skew comes from'),
        LIST(
            'Time: hour-of-day computed in UTC during training and in local time at serving, or a "last 30 days" window that ends at midnight in one path and at the current second in the other.',
            'Missing values: training data had NaN, while the serving code fills gaps with 0 or -1, values the model reads as real.',
            'Text: categories cleaned, trimmed or lowercased in one path only, as in the golden-set example below.',
            'Units and scales: thousands against units, percentages against fractions, cents against currency.',
            'Code and libraries: a feature re-implemented in SQL or Java, or a library upgrade that changes a default.',
        ),
        P('''The strongest prevention is to compute features once. Ship the fitted scikit-learn Pipeline, with its
           preprocessing, as a single artefact rather than re-implementing the preprocessing in the service. When
           features must come from a separate system, define each one in a single place that both training and
           serving read, which is what feature stores do, and add a parity test that computes a sample of features
           both ways and compares them before every release.'''),
        H('Golden inputs and versioned artefacts'),
        P('''Two more guards cost little. A golden set is a small, fixed file of inputs with their expected
           predictions, recorded when the model was approved. Run it after every deployment and every dependency
           upgrade: any change in output means something changed that nobody intended. And version everything that
           produces a prediction together: the model file, the preprocessing code, the training profile, the
           threshold and the library versions. A prediction log entry should carry the version of each, so that any
           decision can be reproduced months later.'''),
        P('''Here is a golden check catching a change that looks harmless. A developer adds a "clean-up" step to the
           serving code that lowercases text columns. Nothing crashes.'''),
        CODE('python', '''
            golden = X_train.head(5)
            expected = model.predict_proba(prepare(golden))[:, 1].round(4)

            def prepare_v2(df):            # a "clean-up" in the serving code lowercases text columns
                return df.assign(region=df["region"].str.lower().astype("category"))

            got = model.predict_proba(prepare_v2(golden))[:, 1].round(4)
            check = pd.DataFrame({"region": golden["region"], "expected": expected, "got": got})
            print(check.to_string())
            print("golden set:", "PASS" if np.allclose(expected, got, atol=1e-4) else "FAIL")
            ''', result='''
                   region  expected     got
            0       Rosso    0.4944  0.4992
            1       Rosso    0.4738  0.4404
            2       Kiffa    0.7363  0.6539
            3  Nouakchott    0.4271  0.4271
            4       Rosso    0.5650  0.6723
            golden set: FAIL
            ''', run=True, chain=True),
        P('''The model has never seen "rosso" or "kiffa", so it treats them as missing and predicts differently,
           silently. Notice row 3: the Nouakchott prediction did not change, because the trees happen to send missing
           regions the same way as Nouakchott. A golden set made only of Nouakchott applicants would have passed.
           Build golden sets to cover every category, the extremes of each numeric feature and rows with missing
           values, and keep them small enough to run on every deployment.'''),
        H('A safe fallback'),
        P('''Decide before an incident what the service does when its inputs fail validation or the model cannot be
           trusted. Options include routing the cases to manual review, falling back to a simple rule that the
           business has approved, or serving the previous model version while the problem is fixed. What the service
           must never do is keep scoring broken inputs because nobody decided otherwise. Record every fallback
           decision with the reason, so that the cases can be revisited.'''),
        TABLE(['Symptom', 'Likely cause', 'First check'], [
            ['Sudden jump in mean score on one day', 'Upstream change: units, defaults, a renamed category', 'Batch validation and the replay test'],
            ['Gradual change over weeks, inputs drifting', 'Covariate shift', 'PSI per feature; performance on matured labels'],
            ['Predicted rate stable, observed rate rising', 'Prior shift', 'Calibration by month'],
            ['Everything stable except labelled performance', 'Concept drift', 'Error analysis on recent labelled cases'],
            ['Outputs change after a deploy with no model change', 'Code or dependency change', 'Golden set; diff of library versions'],
            ['Errors concentrated in one client or region', 'A data path specific to that source', 'Group mismatches and errors by source'],
        ]),
        H('The incident, step by step'),
        P('''Apply the triage order to the broken batch from this lesson. Volume: a normal 1,000 applications.
           Schema: the same four columns, in the same order, so a schema check passes. Values: validation flags
           income, age and region at once. Versions: the model file and code are unchanged, so the model is not the
           suspect. Skew: every replayed prediction differs from the logged one, which says the problem touches every
           request. Two calls to the teams that own the source system confirm the unit change, the optional age field
           and the new data entry screen. The fix is upstream: convert income back to ouguiya at the boundary, map
           NDB to Nouadhibou, and decide with the business whether a missing age is acceptable. No retraining was
           needed, and none would have helped.'''),
        H('After the incident'),
        P('''Once the cause is fixed, two tasks remain. First, deal with the decisions already made: list the requests
           scored while the pipeline was broken, and send them for review or re-scoring. Second, write a short,
           blameless post-mortem: what happened, how it was detected, how long it lasted, and which guard would have
           caught it sooner. Then add that guard. Over time, the list of guards becomes the most valuable record a
           team has of how its system can fail. Share it with the teams upstream, too: most of the guards protect
           against changes they make, often without knowing that a model depends on their data.'''),
        H('Common mistakes'),
        LIST(
            'Retraining a model in response to a pipeline bug, so it learns the broken data.',
            'Relying on the model to fail loudly: robust models accept bad inputs and return confident nonsense.',
            'Validation that logs warnings nobody reads, instead of a gate that stops scoring.',
            'Computing features in two code paths without a replay or parity test between them.',
            'Logging predictions without inputs or versions, so incidents cannot be reproduced.',
        ),
        EX('ex1', 'Validate a batch by hand',
           'Write the checks a scoring service should run before predicting.',
           '''From the training DataFrame train, take the minimum and maximum of amount and the set of known channels.
              For each row of new, report, in this order, "row i: amount missing" when amount is missing, otherwise
              "row i: amount X outside [lo, hi]" when it is outside the training range, and then
              "row i: unknown channel 'name'" when the channel is new. Print the problems joined by newlines.''',
           solution='''
            import pandas as pd

            train = pd.DataFrame({"amount": [12.5, 40.0, 8.0, 95.0, 23.0, 61.0],
                                  "channel": ["web", "app", "web", "shop", "app", "web"]})
            lo, hi = train["amount"].min(), train["amount"].max()
            known = set(train["channel"])
            new = pd.DataFrame({"amount": [15.0, 4200.0, None, 30.0], "channel": ["web", "kiosk", "app", "app"]})

            issues = []
            for i, row in new.iterrows():
                if pd.isna(row["amount"]):
                    issues.append(f"row {i}: amount missing")
                elif not lo <= row["amount"] <= hi:
                    issues.append(f"row {i}: amount {row['amount']} outside [{lo}, {hi}]")
                if row["channel"] not in known:
                    issues.append(f"row {i}: unknown channel {row['channel']!r}")
            print("\\n".join(issues))
            ''',
           expected='''
            row 1: amount 4200.0 outside [8.0, 95.0]
            row 1: unknown channel 'kiosk'
            row 2: amount missing
            ''',
           hint='Check for a missing amount first; comparisons with NaN are always False and would hide it.',
           hints=['lo <= x <= hi is a chained comparison; negate it with not.', '{value!r} formats a string with quotes.'],
           checks=['pd.isna(row["amount"])', 'not lo <= row["amount"] <= hi', 'not in known'],
           starter='''
            import pandas as pd

            train = pd.DataFrame({"amount": [12.5, 40.0, 8.0, 95.0, 23.0, 61.0],
                                  "channel": ["web", "app", "web", "shop", "app", "web"]})
            new = pd.DataFrame({"amount": [15.0, 4200.0, None, 30.0], "channel": ["web", "kiosk", "app", "app"]})
            ''',
           explanation='''Row 1 has two problems at once, an amount far beyond anything seen in training and a new
              channel; reporting both helps the upstream team. With only six training rows the range check is crude;
              in practice use percentiles of a large training set, as the lesson does, and a tolerance.'''),
        EX('ex2', 'Compare logged and replayed predictions',
           'Find the requests where serving and training disagree.',
           '''log holds request_id, the logged prediction and the prediction replayed through the training
              pipeline. Add a column diff with the absolute difference, keep rows where diff is above 0.01, and print
              "2 of 6 predictions differ:" followed by the list of their request ids, in that format.''',
           solution='''
            import pandas as pd

            log = pd.DataFrame({"request_id": [101, 102, 103, 104, 105, 106],
                                "logged": [0.12, 0.80, 0.33, 0.05, 0.91, 0.47],
                                "replayed": [0.12, 0.31, 0.33, 0.05, 0.42, 0.47]})
            log["diff"] = (log["logged"] - log["replayed"]).abs()
            bad = log[log["diff"] > 0.01]
            print(f"{len(bad)} of {len(log)} predictions differ:", bad["request_id"].tolist())
            ''',
           expected='''
            2 of 6 predictions differ: [102, 105]
            ''',
           hint='Subtract the two columns and call .abs() on the result.',
           hints=['A boolean condition inside log[...] keeps the matching rows; .tolist() turns a column into a list.'],
           checks=['.abs()', 'log["diff"] > 0.01', '.tolist()'],
           starter='''
            import pandas as pd

            log = pd.DataFrame({"request_id": [101, 102, 103, 104, 105, 106],
                                "logged": [0.12, 0.80, 0.33, 0.05, 0.91, 0.47],
                                "replayed": [0.12, 0.31, 0.33, 0.05, 0.42, 0.47]})
            ''',
           explanation='''Only two requests disagree, so the bug is not global. The next step is to compare their raw
              inputs with those of the matching requests: a shared client version, a missing field or a particular
              time window usually explains the difference.'''),
        SUMMARY(
            'Most sudden production failures are pipeline failures: units, nulls, renamed categories, skewed features or version changes.',
            'Triage in order: volume, schema, values, versions, skew, and only then the world.',
            'Validate every batch against a saved training profile and block scoring on serious problems.',
            'The replay test separates training-serving skew from real drift.',
            'Golden inputs, versioned artefacts and blameless post-mortems turn silent failures into loud, fixable ones.',
        ),
    ])

LESSONS = [L5, L6]

QUIZ = quiz('mp-q1', 'Module 3 quiz: After it ships', 'mp-m3', difficulty='Advanced', minutes=14, questions=[
    Q('mcq', 'A recession raises the default rate across all applicants, while the distribution of applicant features stays the same. What kind of drift is this?',
      ['Covariate shift', 'Prior shift (label shift)', 'Concept drift', 'Training-serving skew'], 1,
      '''The base rate P(y) changes while P(X | y) stays the same. Input monitors see nothing; the gap between
       predicted and observed default rates reveals it.''',
      ('ml-test-score', 'Monitoring tests')),
    Q('scenario', '''Input monitoring shows a large shift in customer income (PSI 0.6), but AUC and calibration on matured
       labels are unchanged. What is the best reading?''',
      ['The model is broken and must be retrained at once', 'Covariate shift that the model handles well; keep monitoring, and check performance in the newly populated income range',
       'Concept drift', 'A bug in the PSI calculation'],
      1, '''A drift alarm is not a performance drop. If the learned relationship holds in the new region, the model
       may need no change, but the new range deserves a closer look.''',
      ('google-rules-ml', 'Rule #8 and the monitoring rules')),
    Q('true-false', 'True or false: concept drift, a change in P(y | X), can be detected from the input features alone.',
      ['True', 'False'], 1,
      '''If only the relationship changes, the inputs look exactly as before. Detecting it needs outcomes, or proxies
       for them.''',
      ('ml-test-score', 'Monitoring for prediction quality')),
    Q('math', 'Reference bins hold 50% and 50% of rows; the current batch holds 80% and 20%. What is the PSI?',
      ['about 0.42', 'about 0.30', 'about 0.05', 'about 1.20'], 0,
      '''(0.8 - 0.5) ln(0.8/0.5) + (0.2 - 0.5) ln(0.2/0.5) = 0.3 × 0.470 + (-0.3) × (-0.916) = 0.141 + 0.275 ≈ 0.42.
       Both terms are positive, because a_i - e_i and ln(a_i / e_i) always have the same sign.''',
      ('scipy-ks2samp', 'Comparing two distributions')),
    Q('scenario', '''A drift monitor runs ks_2samp on each feature with 500,000 rows a day and alerts when p < 0.05. It
       fires every day for almost every feature. What should change?''',
      ['Lower the significance level to 0.01', 'Alert on the KS statistic or PSI, with thresholds set from periods when the model was healthy',
       'Stop monitoring inputs', 'Use smaller daily samples so that p-values grow'],
      1, '''With huge samples, trivial shifts are significant. Effect sizes with empirically chosen thresholds measure
       whether the shift is large enough to matter.''',
      ('scipy-ks2samp', 'ks_2samp')),
    Q('find-the-bug', '''A service returns predictions with a mean default probability of 0.83, against 0.35 last week,
       and no errors are logged. The model did not change. Which check is most likely to find the cause first?''',
      ['Retrain the model on last week\'s data', 'Validate the incoming batch against the training profile: ranges, missing rates and categories',
       'Increase the number of trees', 'Lower the threshold'],
      1, '''A sudden jump with an unchanged model points at the inputs. Validation names unit changes, nulls and
       unseen categories directly.''',
      ('ml-test-score', 'Data tests'),
      code='''
        mean score last week: 0.35
        mean score today:     0.83
        model version:        unchanged
        errors logged:        0
        '''),
    Q('mcq', 'What does a replay test compare?',
      ['Two different models on the same data', 'Logged production predictions with predictions recomputed from source data through the training pipeline and the same model version',
       'Training and test accuracy', 'The KS statistic of two features'],
      1, '''Differences between logged and replayed predictions locate training-serving skew in the feature path.''',
      ('google-rules-ml', 'Rule #37: measure training/serving skew')),
    Q('multiple-answer', '''Which belong in a prediction log entry so that a decision can be reproduced later? (1) The raw
       inputs. (2) The model version. (3) The preprocessing code version and threshold. (4) The colour of the dashboard.''',
      ['1, 2 and 3', '1 and 2 only', '2 and 3 only', 'All four'], 0,
      '''Inputs, model, preprocessing and threshold together determine the decision. The dashboard does not.''',
      ('ml-test-score', 'Infrastructure tests: reproducibility')),
    Q('scenario', '''After a dependency upgrade with no model change, the golden set of 200 fixed inputs produces different
       predictions for 14 of them. What does this mean?''',
      ['Nothing; small differences are normal after upgrades', 'The upgrade changed how features or predictions are computed; investigate before releasing',
       'The golden set is out of date and should be regenerated', 'Concept drift has occurred'],
      1, '''A golden set exists to catch unintended changes. Regenerating it would hide the very change it was built to
       detect.''',
      ('sklearn-persistence', 'Version compatibility')),
    Q('code-output', 'What does this print?',
      ['[]', "['region: unseen categories [\\'NDB\\']']", "region: unseen categories ['NDB']", 'An error'],
      2, '''set(["Nouakchott", "NDB"]) minus the known set leaves {"NDB"}; sorted turns it into a list, and the f-string
       prints it with its quotes.''',
      ('pandas-categorical', 'Categorical data'),
      code='''
        known = {"Nouakchott", "Nouadhibou", "Rosso", "Kiffa"}
        incoming = ["Nouakchott", "NDB", "Rosso"]
        unseen = set(incoming) - known
        print(f"region: unseen categories {sorted(unseen)}")
        '''),
])

FINAL = quiz('mp-final', 'Final quiz: Models That Survive Contact', 'mp-m3', difficulty='Advanced', minutes=25, questions=[
    Q('scenario', '''A churn model's best feature is "cancellation_reason", and cross-validated AUC is 0.97. What should
       you do before anything else?''',
      ['Report the score', 'Check when cancellation_reason is recorded; it is almost certainly filled in after the customer decides to leave',
       'Tune the model further', 'Switch to accuracy'],
      1, '''A reason for cancelling exists only after cancelling. It is target leakage.''',
      ('sklearn-pitfalls', '11.2 Data leakage')),
    Q('mcq', 'Which technique detects that test data differs systematically from training data, without labels?',
      ['Permutation importance', 'Adversarial validation', 'Stratified k-fold', 'Grid search'], 1,
      '''Train a classifier to distinguish training rows from test rows. An AUC well above 0.5 means the sets differ,
       and its important features say how.''',
      ('sklearn-cv', 'Comparing training and test distributions')),
    Q('find-the-bug', 'Why is this evaluation optimistic?',
      ['StandardScaler cannot be used with SVC', 'The scaler is fitted on all rows, including the validation folds, before cross-validation',
       'cv=5 is too few', 'SVC needs probability=True'],
      1, '''Preprocessing fitted outside the cross-validation loop sees the validation rows. Put it in a pipeline.''',
      ('sklearn-pitfalls', 'Data leakage during pre-processing'),
      code='''
        X_scaled = StandardScaler().fit_transform(X)
        print(cross_val_score(SVC(), X_scaled, y, cv=5).mean())
        '''),
    Q('math', 'Prevalence is 2%, recall 0.90 and false positive rate 0.04. Roughly what share of alerts are real?',
      ['about 31%', 'about 90%', 'about 2%', 'about 69%'], 0,
      '''0.9 × 0.02 / (0.9 × 0.02 + 0.04 × 0.98) = 0.018 / 0.0572 ≈ 0.31.''',
      ('google-mlcc', 'Classification: precision and the base rate')),
    Q('mcq', 'What is the average precision of a model with no skill?',
      ['0.5', 'The prevalence of the positive class', '0', '1'], 1,
      '''A random ranking has precision equal to the base rate at every recall level.''',
      ('sklearn-metrics', 'Average precision')),
    Q('scenario', '''A model trained with class_weight="balanced" predicts a mean probability of 0.19 where the true
       rate is 0.02. Its ROC AUC is unchanged from the unweighted model. What happened?''',
      ['The model is better at ranking', 'Reweighting inflated the probabilities without changing the ranking much; they need recalibration before use as risks',
       'The test set is wrong', 'The model is overfitting'],
      1, '''Class weights shift scores upwards. Ranking metrics barely move; calibration breaks.''',
      ('sklearn-calibration', '1.16 Probability calibration')),
    Q('mcq', 'What does shift(1).rolling(7).mean() compute for day t?',
      ['The mean of days t-3 to t+3', 'The mean of days t-7 to t-1', 'The mean of days t-6 to t', 'The mean of the next 7 days'], 1,
      '''shift(1) moves the series one step, so the 7-day window ends on the previous day and excludes day t.''',
      ('pandas-timeseries', 'Rolling windows')),
    Q('scenario', '''A label is "default within 90 days". Training uses TimeSeriesSplit with no gap. Why is that a
       problem?''',
      ['TimeSeriesSplit does not work with defaults', 'Training rows within 90 days of the test start have labels that depend on outcomes inside the test period',
       'The gap only matters for regression', 'There is no problem'],
      1, '''A label defined over a future window overlaps the test period near the boundary. Set gap to at least the
       horizon.''',
      ('sklearn-tscv', 'TimeSeriesSplit gap')),
    Q('mcq', 'Which pandas function joins each application to the most recent credit score recorded at or before the application date?',
      ['merge with how="left"', 'merge_asof with direction="backward"', 'concat', 'join on the index'], 1,
      '''merge_asof matches on the nearest key, and backward means at or before, which reproduces what was known at
       the time.''',
      ('pandas-merging', 'merge_asof')),
    Q('mcq', 'What baseline should a daily retail sales forecast beat before it is trusted?',
      ['A model with more features', 'The seasonal naive forecast, such as sales on the same weekday last week', 'Zero', 'The mean of the test set'], 1,
      '''A simple seasonal baseline tells you whether the model adds anything. Using the test mean would itself leak
       test information.''',
      ('fpp3', '5.2 Some simple forecasting methods')),
    Q('math', 'A missed default costs 400 and a declined good applicant costs 100. With calibrated probabilities, what threshold minimises expected cost?',
      ['0.20', '0.25', '0.80', '0.50'], 0,
      '''t* = C_FP / (C_FP + C_FN) = 100 / (100 + 400) = 0.20.''',
      ('esl', 'Section 2.4, Statistical decision theory')),
    Q('true-false', 'True or false: the threshold should be chosen on the test set, since that is the most realistic data.',
      ['True', 'False'], 1,
      '''Choosing on the test set makes the reported test result optimistic. Choose on out-of-fold or validation
       predictions and check once on the test set.''',
      ('sklearn-threshold', '3.3 Tuning the decision threshold')),
    Q('code-output', 'What does this print?',
      ['review', 'decline', 'approve', 'An error'], 1,
      '''np.select checks conditions in order. 0.42 meets the first condition, p >= 0.30, so it is declined.''',
      ('sklearn-threshold', 'Decision thresholds'),
      code='''
        import numpy as np
        p = np.array([0.42])
        print(np.select([p >= 0.30, p >= 0.08], ["decline", "review"], default="approve")[0])
        '''),
    Q('scenario', '''Inputs, default rate and mean prediction all look exactly as before, but AUC on matured loans has
       fallen from 0.85 to 0.80. What kind of change is most likely?''',
      ['Covariate shift', 'Prior shift', 'Concept drift', 'A unit change upstream'], 2,
      '''Only the relationship between inputs and outcome changed, which shows up only in labelled performance.''',
      ('ml-test-score', 'Monitoring for prediction quality')),
    Q('mcq', 'Why is a KS p-value a poor alert criterion on a high-volume system?',
      ['It is always 1', 'With very large samples, even trivially small shifts are statistically significant', 'It only works for categorical data', 'It requires labels'],
      1, '''Significance grows with sample size. Alert on the size of the shift instead.''',
      ('scipy-ks2samp', 'ks_2samp')),
    Q('multiple-answer', '''A model's mean score doubles overnight with no deployment. Which checks come before retraining?
       (1) Request volume and schema. (2) Batch validation against the training profile. (3) A replay test. (4) A new
       hyperparameter search.''',
      ['1, 2 and 3', '1 and 4', '3 and 4', 'All four'], 0,
      '''A sudden change with no deployment points at the data path. Tuning the model first would hide or learn the
       bug.''',
      ('google-rules-ml', 'Training-serving skew')),
    Q('scenario', '''A retrained model beats the current one on the training period but loses on the most recent labelled
       month. What is the safest decision?''',
      ['Deploy it; it learned more data', 'Keep the current model and investigate why the candidate loses on recent data',
       'Average the two models without testing', 'Deploy it and lower the threshold'],
      1, '''Replacement should depend on performance on recent data, which is closest to the future the model will
       face.''',
      ('ml-test-score', 'Model tests')),
])
