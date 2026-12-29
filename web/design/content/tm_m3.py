"""Training Your First Model, module 3: Evaluating and improving.

Rewrites the stubs tm-l7, tm-l8 and tm-l9 with the same ids and adds tm-l10. The course's
final quiz keeps the id tm-q2; the module quiz is new (tm-m3-quiz).
"""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('m3', 'Evaluating and Improving')

L7 = lesson(
    'tm-l7', 'Measuring Model Performance', 'm3',
    objectives=[
        'Compute and interpret MAE, RMSE and R squared for regression, and say when each is the right summary',
        'Build a confusion matrix and derive accuracy, precision, recall and F1 from it',
        'Explain why accuracy misleads on imbalanced classes and choose a metric that matches the cost of each mistake',
        'Read a classification report and a ROC AUC score',
    ],
    prerequisites=[
        'Modules 1 and 2 of this course',
        'Statistics for ML: mean, variance and squared deviations',
    ],
    references=[
        ('sklearn-metrics', '3.4.4 Classification metrics; 3.4.6 Regression metrics'),
        ('isl', 'Chapter 4.4.2, the confusion matrix, sensitivity and specificity'),
        ('google-mlcc', 'Classification: accuracy, precision, recall; ROC and AUC'),
        ('sklearn-threshold', '3.3 Tuning the decision threshold'),
    ],
    blocks=[
        P('''A model is only as good as the number you judge it by, and that number is a choice. Pick a metric that
           ignores the mistake your users care about and you will optimise the wrong thing with great precision.
           This lesson covers the standard metrics for regression and classification, what each one rewards, and
           how to choose among them before you start comparing models.'''),
        H('Regression: how far off, on average?'),
        P('''For a numeric target, every prediction has an error, the difference between the true and the predicted
           value. Regression metrics summarise all the errors in one number. The two most common are the mean
           absolute error and the root mean squared error.'''),
        F(r'\mathrm{MAE} = \frac{1}{n}\sum_{i=1}^{n}\lvert y_i - \hat{y}_i\rvert \qquad \mathrm{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i - \hat{y}_i)^2}',
          ('y_i', 'the true value of row i'), (r'\hat{y}_i', 'the predicted value of row i'), ('n', 'the number of rows')),
        P('''Both are in the target's own units, which makes them easy to explain: "on average the delivery-time
           prediction is off by 6 minutes". They differ in how they treat large errors. Squaring makes a big error
           count disproportionately, so RMSE punishes a model that is occasionally far off much more than one that
           is always a little off.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.metrics import mean_absolute_error, root_mean_squared_error

            y_true = np.array([200, 150, 180, 220, 160])
            small_everywhere = np.array([210, 140, 190, 210, 170])
            one_large_miss = np.array([200, 150, 180, 220, 210])
            for name, pred in [("small errors everywhere", small_everywhere), ("one large miss", one_large_miss)]:
                print(f"{name:<24} MAE {mean_absolute_error(y_true, pred):5.1f}  "
                      f"RMSE {root_mean_squared_error(y_true, pred):5.1f}")
            ''', result='''
            small errors everywhere  MAE  10.0  RMSE  10.0
            one large miss           MAE  10.0  RMSE  22.4
            ''', run=True, chain=True),
        P('''Both prediction sets have the same total absolute error, 50, so the same MAE. RMSE more than doubles for
           the set with one miss of 50, because that miss contributes 2,500 to the sum of squares while ten-unit
           misses contribute 100 each. Choose RMSE when a large error is disproportionately costly (an
           under-forecast that empties a pharmacy's stock), and MAE when every unit of error costs the same and
           you do not want a few odd rows to dominate.'''),
        H('R squared: compared with what?'),
        P('''MAE and RMSE have units, so whether 58 is good depends on the target. R squared removes the units by
           comparing the model's squared error with that of the simplest baseline, predicting the mean.'''),
        F(r'R^2 = 1 - \frac{\sum_i (y_i - \hat{y}_i)^2}{\sum_i (y_i - \bar{y})^2}',
          (r'\bar{y}', 'the mean of the true values'),
          ('numerator', 'the model\'s sum of squared errors'),
          ('denominator', 'the sum of squared errors of always predicting the mean')),
        P('''R squared of 1 means perfect predictions; 0 means no better than predicting the mean; negative means
           worse than the mean, which happens on new data when a model has learned noise. On the diabetes data:'''),
        CODE('python', '''
            from sklearn.datasets import load_diabetes
            from sklearn.linear_model import LinearRegression
            from sklearn.metrics import r2_score
            from sklearn.model_selection import train_test_split

            X, y = load_diabetes(return_X_y=True, as_frame=True)
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)
            pred = LinearRegression().fit(X_train, y_train).predict(X_test)
            base = np.full(len(y_test), y_train.mean())
            for name, p in [("baseline (train mean)", base), ("linear regression", pred)]:
                print(f"{name:<22} MAE {mean_absolute_error(y_test, p):5.1f}  "
                      f"RMSE {root_mean_squared_error(y_test, p):5.1f}  R2 {r2_score(y_test, p):6.3f}")
            ''', result='''
            baseline (train mean)  MAE  59.2  RMSE  71.7  R2 -0.001
            linear regression      MAE  46.2  RMSE  58.5  R2  0.332
            ''', run=True, chain=True),
        P('''The baseline scores an R squared of essentially zero, as it must: the training mean is almost exactly the
           test mean. The model explains about a third of the variance in disease progression. That is modest, and
           typical for medical outcomes driven by many unmeasured factors; R squared values near 1 are common in
           physics and rare in human data. Notice also that the test RMSE of 58.5 is worse than the 53.7 that
           cross-validation estimated in lesson 4: one test split of 89 patients is a noisy measurement.'''),
        H('Classification: the confusion matrix'),
        P('''For classification, start with a count of each kind of outcome. Choose which class is "positive", the
           thing you are trying to detect, and every prediction falls in one of four cells.'''),
        TABLE(['', 'Predicted positive', 'Predicted negative'], [
            ['Actually positive', 'True positive (TP): caught', 'False negative (FN): missed'],
            ['Actually negative', 'False positive (FP): false alarm', 'True negative (TN): correctly cleared'],
        ]),
        P('''In the breast cancer data the label 0 is malignant, and malignant is what screening must detect, so it is
           the positive class here. scikit-learn's metrics take pos_label to say so.'''),
        CODE('python', '''
            from sklearn.datasets import load_breast_cancer
            from sklearn.linear_model import LogisticRegression
            from sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            Xb, yb = load_breast_cancer(return_X_y=True, as_frame=True)
            Xb_train, Xb_test, yb_train, yb_test = train_test_split(
                Xb, yb, test_size=0.25, stratify=yb, random_state=42)
            clf = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xb_train, yb_train)
            pred = clf.predict(Xb_test)

            cm = confusion_matrix(yb_test, pred, labels=[0, 1])
            print(cm)
            print(f"precision {precision_score(yb_test, pred, pos_label=0):.3f}  "
                  f"recall {recall_score(yb_test, pred, pos_label=0):.3f}  "
                  f"F1 {f1_score(yb_test, pred, pos_label=0):.3f}")
            ''', result='''
            [[52  1]
             [ 1 89]]
            precision 0.981  recall 0.981  F1 0.981
            ''', run=True, chain=True),
        P('''With labels=[0, 1], the first row is the truly malignant cases and the first column the cases predicted
           malignant. Of 53 malignant tumours, 52 were caught and 1 was missed; of 90 benign ones, 89 were cleared
           and 1 caused a false alarm.'''),
        H('Precision, recall and F1'),
        F(r'\text{precision} = \frac{TP}{TP + FP} \qquad \text{recall} = \frac{TP}{TP + FN} \qquad F_1 = \frac{2 \cdot \text{precision} \cdot \text{recall}}{\text{precision} + \text{recall}}',
          ('precision', 'of the cases flagged positive, the share that really are'),
          ('recall', 'of the real positives, the share the model caught (also called sensitivity)'),
          (r'F_1', 'the harmonic mean of the two, high only when both are high')),
        P('''Precision answers "when the model raises an alarm, how often is it right?" Recall answers "of everything
           we needed to catch, how much did we catch?" They pull against each other: flagging more cases raises
           recall and usually lowers precision. Which matters more is a business decision. A spam filter needs
           high precision, because hiding a real email is worse than letting a spam through. Cancer screening and
           fraud detection need high recall, because a miss is the expensive mistake. F1 is useful when you need
           one number and both matter, but it hides which of the two is weak, so report precision and recall
           alongside it.'''),
        H('Why accuracy misleads on imbalanced data'),
        P('''Accuracy, the share of all predictions that are correct, works when classes are roughly balanced and
           mistakes cost the same. When one class is rare it becomes meaningless. Consider payments where about 2%
           are fraudulent, and a "model" that declares every payment legitimate:'''),
        CODE('python', '''
            from sklearn.metrics import accuracy_score

            rng = np.random.default_rng(0)
            y_fraud = (rng.random(5000) < 0.02).astype(int)
            always_legit = np.zeros_like(y_fraud)
            print(f"fraud rate {y_fraud.mean():.3f}")
            print(f"accuracy {accuracy_score(y_fraud, always_legit):.3f}, "
                  f"recall {recall_score(y_fraud, always_legit):.3f}")
            ''', result='''
            fraud rate 0.021
            accuracy 0.979, recall 0.000
            ''', run=True, chain=True),
        P('''97.9% accurate, and it has never caught a fraud. Recall exposes it immediately. On imbalanced problems
           report recall, precision and their trade-off, or balanced accuracy (the average of the recall of each
           class), and always compare against the majority-class baseline, which here already scores 0.979.'''),
        H('The classification report and ROC AUC'),
        P('''classification_report prints precision, recall and F1 for every class at once, with the support, the
           number of true cases of each class.'''),
        CODE('python', '''
            from sklearn.metrics import classification_report, roc_auc_score

            print(classification_report(yb_test, pred, target_names=["malignant", "benign"], digits=3))
            proba_malignant = clf.predict_proba(Xb_test)[:, 0]
            print(f"ROC AUC (malignant as positive): {roc_auc_score(yb_test == 0, proba_malignant):.4f}")
            ''', result='''
                          precision    recall  f1-score   support

               malignant      0.981     0.981     0.981        53
                  benign      0.989     0.989     0.989        90

                accuracy                          0.986       143
               macro avg      0.985     0.985     0.985       143
            weighted avg      0.986     0.986     0.986       143

            ROC AUC (malignant as positive): 0.9977
            ''', run=True, chain=True),
        P('''The macro average weights each class equally; the weighted average weights them by support. When a rare
           class matters, read its own row and the macro average, not the weighted one, which the common class
           dominates.'''),
        P('''Every metric so far judged hard predictions made at the 0.5 threshold. ROC AUC judges the probabilities
           themselves: it is the probability that a randomly chosen malignant case receives a higher malignancy
           score than a randomly chosen benign case. 0.5 is a coin flip and 1.0 is perfect ranking, whatever
           threshold you later choose. Here 0.9977 means the model almost always ranks a malignant tumour above a
           benign one. The Classification course draws ROC and precision-recall curves and shows why
           precision-recall is more informative when positives are rare.'''),
        TABLE(['Situation', 'Metric to lead with'], [
            ['Regression, every unit of error costs the same', 'MAE'],
            ['Regression, large errors are disproportionately bad', 'RMSE'],
            ['Regression, comparing across targets with different units', 'R squared, alongside MAE or RMSE'],
            ['Balanced classes, equal costs', 'Accuracy'],
            ['Missing a positive is the costly mistake', 'Recall, with precision reported'],
            ['A false alarm is the costly mistake', 'Precision, with recall reported'],
            ['Ranking quality, threshold chosen later', 'ROC AUC, or average precision when positives are rare'],
        ]),
        H('From metrics to money'),
        P('''Precision and recall describe mistakes; a business decision needs their cost. When you can put a price
           on each kind of mistake, the expected cost of a model at a given threshold is a weighted count of its
           errors, and the model or threshold with the lowest cost wins, whatever its accuracy.'''),
        F(r'\text{cost} = c_{FN}\cdot FN + c_{FP}\cdot FP',
          (r'c_{FN}', 'the cost of one missed positive'),
          (r'c_{FP}', 'the cost of one false alarm'),
          ('FN, FP', 'the counts from the confusion matrix')),
        P('''Suppose a missed malignant tumour is judged 25 times as costly as an unnecessary biopsy. For the matrix
           above, one miss and one false alarm cost 25 + 1 = 26 units. A second model with no misses and six false
           alarms would cost 6 units: worse accuracy, better decisions. Costs are rarely known exactly, and in
           medicine they involve ethical judgements that are not the modeller's to make alone, but even a rough
           ratio agreed with the people who own the decision is far better than an implicit 1 to 1, which is
           what accuracy silently assumes. Lesson 6 showed how to move the threshold once the ratio is known.'''),
        H('More than two classes'),
        P('''With three or more classes, precision and recall are computed for each class in turn, treating it as
           positive and all others as negative, then averaged. The macro average gives every class equal weight,
           so a rare class that the model handles badly drags it down. The weighted average weights classes by
           their support, so it mostly reflects the common classes. Micro averaging pools all the counts first;
           for single-label problems micro-averaged precision, recall and F1 all equal accuracy. Pass
           average="macro" or average="weighted" to precision_score, recall_score and f1_score, and say which
           you used.'''),
        WARN('''Choose the metric before you compare models, and write it down. Switching metrics after seeing the
                results, to the one where your preferred model looks best, is another way of fitting to the
                evaluation data.'''),
        H('Common mistakes'),
        LIST(
            'Reporting accuracy on a problem where one class is rare.',
            'Forgetting pos_label, so precision and recall describe the class you did not mean.',
            'Reading the weighted average of a classification report when the rare class is the one that matters.',
            'Comparing RMSE across datasets with different units or scales.',
            'Treating ROC AUC as the accuracy you will get, when it measures ranking, not decisions at a threshold.',
        ),
        EX('ex1', 'Metrics from a confusion matrix',
           'Compute the classification metrics by hand.',
           '''A fraud model's confusion matrix on validation data has tp = 42, fp = 8, fn = 6 and tn = 144. Compute
              accuracy, precision, recall and F1 from these four numbers, and print them on one line in the format
              "accuracy 0.930, precision 0.840, recall 0.875, F1 0.857".''',
           solution='''
            tp, fp, fn, tn = 42, 8, 6, 144
            accuracy = (tp + tn) / (tp + fp + fn + tn)
            precision = tp / (tp + fp)
            recall = tp / (tp + fn)
            f1 = 2 * precision * recall / (precision + recall)
            print(f"accuracy {accuracy:.3f}, precision {precision:.3f}, recall {recall:.3f}, F1 {f1:.3f}")
            ''',
           expected='''
            accuracy 0.930, precision 0.840, recall 0.875, F1 0.857
            ''',
           hint='Precision divides by everything predicted positive (tp + fp); recall divides by everything actually positive (tp + fn).',
           hints=['F1 is 2 * precision * recall / (precision + recall).'],
           checks=['tp / (tp + fp)', 'tp / (tp + fn)', '2 * precision * recall / (precision + recall)'],
           starter='''
            tp, fp, fn, tn = 42, 8, 6, 144
            ''',
           explanation='''Of the 50 payments flagged, 42 were fraud (precision 0.840); of the 48 frauds, 42 were
              caught (recall 0.875). Accuracy is higher than both because the 144 easy legitimate payments count
              too, which is why accuracy flatters models on imbalanced data.'''),
        EX('ex2', 'Regression metrics with NumPy',
           'Implement MAE, RMSE and R squared from their formulas and check them against scikit-learn.',
           '''For y_true = np.array([3.0, 5.0, 2.5, 7.0, 4.0]) and y_pred = np.array([2.5, 5.0, 3.0, 8.5, 4.0]),
              compute MAE, RMSE and R squared with NumPy only, and print them in the format
              "MAE 0.500  RMSE 0.742  R2 0.785" (two spaces between items). Then print whether your R squared and
              RMSE match r2_score and root_mean_squared_error, using np.isclose, on one line.''',
           solution='''
            import numpy as np
            from sklearn.metrics import r2_score, root_mean_squared_error

            y_true = np.array([3.0, 5.0, 2.5, 7.0, 4.0])
            y_pred = np.array([2.5, 5.0, 3.0, 8.5, 4.0])
            mae = np.mean(np.abs(y_true - y_pred))
            rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))
            r2 = 1 - np.sum((y_true - y_pred) ** 2) / np.sum((y_true - y_true.mean()) ** 2)
            print(f"MAE {mae:.3f}  RMSE {rmse:.3f}  R2 {r2:.3f}")
            print(np.isclose(r2, r2_score(y_true, y_pred)), np.isclose(rmse, root_mean_squared_error(y_true, y_pred)))
            ''',
           expected='''
            MAE 0.500  RMSE 0.742  R2 0.785
            True True
            ''',
           hint='Square the errors before averaging for RMSE, and take the square root last.',
           hints=['The R squared denominator compares the true values with their own mean, not with the predictions.'],
           checks=['np.abs(y_true - y_pred)', 'np.sqrt(np.mean((y_true - y_pred) ** 2))', 'y_true.mean()', 'np.isclose('],
           starter='''
            import numpy as np
            from sklearn.metrics import r2_score, root_mean_squared_error

            y_true = np.array([3.0, 5.0, 2.5, 7.0, 4.0])
            y_pred = np.array([2.5, 5.0, 3.0, 8.5, 4.0])
            ''',
           explanation='''Three errors of 0.5, 0.5 and 1.5 give an MAE of 0.5. The 1.5 dominates the squared errors,
              lifting RMSE to 0.742. The model's squared error is about a fifth of the mean-predicting baseline's,
              so R squared is 0.785.'''),
        SUMMARY(
            'MAE treats every unit of error equally; RMSE punishes large errors more; both are in the target\'s units.',
            'R squared compares the model with predicting the mean: 1 is perfect, 0 is no better than the mean, negative is worse.',
            'The confusion matrix counts true and false positives and negatives; precision and recall are ratios of its cells, and F1 combines them.',
            'Accuracy misleads when classes are imbalanced; lead with the metric that reflects the costly mistake, and choose it before comparing models.',
            'ROC AUC measures how well probabilities rank positives above negatives, independent of the threshold.',
        ),
    ])

L8 = lesson(
    'tm-l8', 'Cross-Validation and Common Pitfalls', 'm3',
    objectives=[
        'Explain how k-fold cross-validation works and why it is more reliable than a single validation split',
        'Choose the right splitter: stratified, grouped or time-ordered',
        'Use cross_validate to collect several metrics and the training scores in one run',
        'Recognise evaluation pitfalls that make cross-validated scores optimistic',
    ],
    prerequisites=[
        'Lessons 2 and 5 of this course: holdout splits, pipelines and leakage',
        'Lesson 7: choosing a metric',
    ],
    references=[
        ('sklearn-cv', '3.1 Cross-validation: evaluating estimator performance'),
        ('sklearn-tscv', 'TimeSeriesSplit'),
        ('isl', 'Chapter 5.1.3, k-fold cross-validation'),
        ('sklearn-pitfalls', 'Common pitfalls and recommended practices'),
    ],
    blocks=[
        P('''Lesson 2 showed that a single validation split is noisy: the same tree scored anywhere from 0.860 to 0.972
           depending on which rows landed in the test set. Cross-validation fixes this by using every row for
           validation exactly once. It is the standard way to compare models and tune settings, and you have been
           using it since lesson 4. This lesson opens it up, shows the variants for data with structure, and lists
           the ways it can still mislead.'''),
        H('k-fold cross-validation'),
        P('''Split the training rows into k equal parts, called folds. Train on k minus 1 folds and score on the
           remaining one; repeat k times so each fold is the validation set once; report the mean and spread of
           the k scores. With k = 5, every model is trained on 80% of the data and every row is scored exactly
           once by a model that did not train on it.'''),
        F(r'\mathrm{CV}_{(k)} = \frac{1}{k}\sum_{j=1}^{k} \mathrm{score}_j',
          ('k', 'the number of folds, usually 5 or 10'),
          (r'\mathrm{score}_j', 'the metric computed on fold j by a model trained on the other folds')),
        TABLE(['Choice', 'Effect'], [
            ['Larger k (10 instead of 5)', 'Each model trains on more data, so the estimate is a little less pessimistic; k fits instead of 5, so more compute'],
            ['Smaller k (3)', 'Faster, but each model sees only two thirds of the data'],
            ['Repeated k-fold', 'Runs k-fold several times with different shuffles and averages, smoothing the luck of one particular partition'],
            ['Leave-one-out (k = n)', 'Rarely worth it: n fits, and a high-variance estimate'],
        ]),
        H('Getting more than one number'),
        P('''cross_validate returns every fold's score for several metrics at once, and the training scores if you
           ask. Comparing training and validation scores is the quickest overfitting check there is.'''),
        CODE('python', '''
            import pandas as pd
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import StratifiedKFold, cross_validate
            from sklearn.tree import DecisionTreeClassifier

            X, y = load_breast_cancer(return_X_y=True, as_frame=True)
            cv = StratifiedKFold(5, shuffle=True, random_state=0)
            tree = DecisionTreeClassifier(max_depth=4, random_state=0)
            res = cross_validate(tree, X, y, cv=cv, scoring=["accuracy", "recall"], return_train_score=True)
            print(pd.DataFrame(res).drop(columns=["fit_time", "score_time"]).round(3).to_string())
            print(f"test accuracy {res['test_accuracy'].mean():.3f} +/- {res['test_accuracy'].std():.3f}")
            ''', result='''
               test_accuracy  train_accuracy  test_recall  train_recall
            0          0.886           0.985        0.915         0.997
            1          0.956           0.982        0.944         0.986
            2          0.947           0.978        0.986         0.989
            3          0.912           0.987        0.958         1.000
            4          0.929           0.985        0.958         0.993
            test accuracy 0.926 +/- 0.025
            ''', run=True, chain=True),
        P('''Two things stand out. Training accuracy is about 0.98 in every fold while validation accuracy averages
           0.926: the depth-4 tree fits its training rows better than it generalises, a gap lesson 9 examines.
           And the validation scores range from 0.886 to 0.956 across folds. The mean, 0.926 plus or minus 0.025,
           is the honest summary; any single fold would have told a different story.'''),
        CODE('python', '''
            from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score

            rep = cross_val_score(tree, X, y, cv=RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=0))
            print(len(rep), f"scores, mean {rep.mean():.3f} +/- {rep.std():.3f}")
            ''', result='''
            50 scores, mean 0.932 +/- 0.025
            ''', run=True, chain=True),
        P('''Ten repeats of 5-fold give 50 scores and a mean of 0.932. The repeated estimate is more stable than one
           5-fold run because it averages over many partitions; it costs ten times the compute, which is worth
           paying when two candidates are close.'''),
        H('Comparing two models on the same folds'),
        P('''When two candidates are scored on the same folds, compare them fold by fold, not only by their means.
           A model that wins in every fold is more convincing than one whose mean is higher because of a single
           lucky fold.'''),
        CODE('python', '''
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            logit = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
            a = cross_val_score(logit, X, y, cv=cv)
            b = cross_val_score(tree, X, y, cv=cv)
            print("logistic:", a.round(3), f"mean {a.mean():.3f}")
            print("tree:    ", b.round(3), f"mean {b.mean():.3f}")
            print("difference per fold:", (a - b).round(3), f"logistic ahead in {(a > b).sum()} of 5 folds")
            ''', result='''
            logistic: [0.956 0.974 0.982 1.    0.982] mean 0.979
            tree:     [0.886 0.956 0.947 0.912 0.929] mean 0.926
            difference per fold: [0.07  0.018 0.035 0.088 0.053] logistic ahead in 5 of 5 folds
            ''', run=True, chain=True),
        P('''The tree's scores overlap with the lower end of logistic regression's, yet logistic regression is ahead
           in all five folds, by between 1.8 and 8.8 points. Because both models faced exactly the same validation
           rows in each fold, the per-fold differences remove the variation that comes from fold difficulty, and
           a consistent sign is real evidence. This only works when both candidates use the same splitter object,
           which is one more reason to create it once and pass it everywhere.'''),
        WARN('''The standard deviation of fold scores understates the real uncertainty. The folds share most of
                their training rows, so the five scores are not independent measurements, and there is no unbiased
                way to compute the variance of a k-fold estimate from one run. Treat the spread as a lower bound on
                how much the result could move, and prefer differences that are consistent across folds and
                repeats.'''),
        H('Stratify, and shuffle before splitting'),
        P('''KFold cuts the rows in the order they arrive. Data exported from a database often arrives sorted, by
           date, by customer or by label. Here the breast cancer rows are sorted by label first:'''),
        CODE('python', '''
            import numpy as np
            from sklearn.model_selection import KFold
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            order = np.argsort(y.to_numpy(), kind="stable")
            Xs, ys = X.iloc[order].reset_index(drop=True), y.iloc[order].reset_index(drop=True)
            for train_idx, test_idx in KFold(5).split(Xs):
                print(f"{len(test_idx)} rows, {ys.iloc[test_idx].mean():.2f} benign", end=" | ")
            print()
            model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
            print("KFold, no shuffle:", cross_val_score(model, Xs, ys, cv=KFold(5)).round(3))
            print("StratifiedKFold:  ", cross_val_score(model, Xs, ys, cv=cv).round(3))
            ''', result='''
            114 rows, 0.00 benign | 114 rows, 0.14 benign | 114 rows, 1.00 benign | 114 rows, 1.00 benign | 113 rows, 1.00 benign |
            KFold, no shuffle: [0.895 0.965 0.991 0.982 0.973]
            StratifiedKFold:   [0.956 0.974 0.982 1.    0.982]
            ''', run=True, chain=True),
        P('''Without shuffling, the first fold is entirely malignant and the last three entirely benign. Each model
           trains on a distorted class balance and is tested on a single class, so the folds no longer resemble
           the population. A strong model survives this here, but the estimate is lower and far more erratic than
           it should be. StratifiedKFold with shuffle=True gives every fold the overall 63% benign share.'''),
        TIP('''Passing cv=5 to cross_val_score with a classifier already uses StratifiedKFold, without shuffling.
               Pass an explicit splitter, StratifiedKFold(5, shuffle=True, random_state=0), when the row order
               might carry a pattern, and so that your folds are reproducible and identical across candidates.'''),
        H('Grouped rows: GroupKFold'),
        P('''When several rows belong to one patient, customer or device, the model can learn to recognise the entity
           instead of the pattern. The synthetic data below has six measurements per patient, and each patient's
           measurements share a signature. The labels are assigned per patient at random, so there is nothing
           general to learn: an honest score is about 0.5.'''),
        CODE('python', '''
            from sklearn.model_selection import GroupKFold
            from sklearn.neighbors import KNeighborsClassifier

            rng = np.random.default_rng(4)
            n_patients, per_patient = 40, 6
            patient = np.repeat(np.arange(n_patients), per_patient)
            signature = rng.normal(0, 3, size=(n_patients, 5))
            Xg = signature[patient] + rng.normal(0, 0.5, size=(n_patients * per_patient, 5))
            yg = rng.integers(0, 2, n_patients)[patient]

            knn = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=3))
            shuffled = cross_val_score(knn, Xg, yg, cv=KFold(5, shuffle=True, random_state=0)).mean()
            grouped = cross_val_score(knn, Xg, yg, cv=GroupKFold(5), groups=patient).mean()
            print(f"KFold (shuffled):  {shuffled:.3f}")
            print(f"GroupKFold:        {grouped:.3f}")
            ''', result='''
            KFold (shuffled):  0.971
            GroupKFold:        0.417
            ''', run=True, chain=True),
        P('''Plain k-fold reports 97% accuracy, because almost every validation row has siblings from the same patient
           in the training folds, and k-NN simply finds them. GroupKFold keeps each patient's rows together, so the
           model must generalise to new patients, and the score falls to chance: 0.417 on 40 patients is within
           noise of 0.5. If the model will be used on new patients, only the grouped estimate means anything.'''),
        H('Time order: TimeSeriesSplit'),
        P('''When the model will predict the future, validation must come after training. TimeSeriesSplit grows the
           training window forward in time and always validates on the period that follows it.'''),
        CODE('python', '''
            from sklearn.model_selection import TimeSeriesSplit

            for i, (tr, te) in enumerate(TimeSeriesSplit(n_splits=3).split(np.arange(12))):
                print(f"split {i}: train rows {tr.min()}-{tr.max()}  validate rows {te.min()}-{te.max()}")
            ''', result='''
            split 0: train rows 0-2  validate rows 3-5
            split 1: train rows 0-5  validate rows 6-8
            split 2: train rows 0-8  validate rows 9-11
            ''', run=True, chain=True),
        P('''The rows must be sorted by time first. Each split trains on everything up to a point and validates on the
           next block, which mimics how the model is used: trained on history, judged on what happened next. The
           Advanced Machine Learning course builds full forecasting evaluations on this idea, including a gap
           between training and validation when features need time to become available.'''),
        H('Selection or estimation?'),
        P('''Cross-validation serves two different purposes, and it helps to know which one you are using it for.
           For selection, you compare candidates and keep the best; what matters is that the comparison is fair,
           and a small optimistic bias shared by all candidates does no harm. For estimation, you want a number to
           report; then any use of the same folds for choosing makes the number optimistic, and lesson 10 shows how
           to keep the two jobs apart with nested cross-validation or a final test set.'''),
        P('''On very large datasets, or with models that take hours to train, a single large validation set is
           often enough. The noise in a holdout estimate shrinks with the square root of its size, so a validation
           set of 100,000 rows measures accuracy to within a few tenths of a point, and five-fold cross-validation
           would multiply the cost by five for little gain. Deep learning practice usually works this way.
           Cross-validation earns its cost on small and medium data, which is most tabular data.'''),
        H('Which splitter to use'),
        TABLE(['Your data', 'Splitter', 'Note'], [
            ['Independent rows, classification', 'StratifiedKFold(shuffle=True, random_state=...)', 'Keeps class shares in every fold'],
            ['Independent rows, regression', 'KFold(shuffle=True, random_state=...)', 'Shuffle in case the file is sorted'],
            ['Several rows per entity', 'GroupKFold, or StratifiedGroupKFold for rare classes', 'Pass groups= to cross_val_score or fit'],
            ['Time-ordered, predicting the future', 'TimeSeriesSplit', 'Sort by time; consider the gap parameter'],
            ['Small data, close candidates', 'RepeatedStratifiedKFold', 'More stable mean at a multiple of the cost'],
        ]),
        P('''Report a cross-validated result so that someone else could reproduce it: "5-fold stratified
           cross-validation, shuffled with seed 0, accuracy 0.926 (standard deviation 0.025 across folds),
           preprocessing fitted inside each fold". The splitter, the seed, the metric, the spread and the
           statement about preprocessing are all part of the number.'''),
        H('Pitfalls that survive cross-validation'),
        P('''Cross-validation removes the luck of one split. It does not remove mistakes in how the folds were built
           or what the model was allowed to see.'''),
        TABLE(['Pitfall', 'What goes wrong', 'Remedy'], [
            ['Preprocessing outside the pipeline', 'Scaler, imputer or selector saw the validation folds', 'Pass the whole pipeline to cross-validation'],
            ['Wrong splitter for the structure', 'Grouped or time-ordered rows split at random', 'GroupKFold, StratifiedGroupKFold or TimeSeriesSplit'],
            ['Duplicates', 'Copies of a row fall on both sides of a fold', 'Deduplicate before cross-validation'],
            ['Many tuned settings, one CV', 'The best of many scores is optimistic', 'Nested cross-validation or a final untouched test set (lesson 10)'],
            ['Different folds for different candidates', 'Differences come from the partition, not the models', 'One explicit splitter with a fixed random_state, reused'],
            ['Distribution shift', 'Future data differs from all the historical folds', 'Validate on the most recent period; monitor after deployment'],
        ]),
        WARN('''A cross-validated score estimates performance on data like your training data. If production data will
                come from a new hospital, a new country or next year, no rearrangement of the folds can tell you how
                the model will cope. Hold out data that differs in that way, if you have it, and plan to monitor.'''),
        H('Common mistakes'),
        LIST(
            'Using KFold without shuffling on data whose row order carries a pattern.',
            'Cross-validating grouped data at random and reporting the inflated score.',
            'Shuffling time series, so the model trains on the future.',
            'Reporting the mean without the spread, so readers cannot tell whether a difference is real.',
            'Expecting the cross-validated pipeline to be fitted afterwards; it is not, so fit it on all the training data.',
        ),
        EX('ex1', 'Training and validation scores together',
           'Use cross_validate to spot overfitting.',
           '''Load load_wine(return_X_y=True). Run cross_validate on DecisionTreeClassifier(random_state=0) with
              cv=StratifiedKFold(5, shuffle=True, random_state=0) and return_train_score=True. Print one line:
              "train 1.000  test 0.927 +/- 0.051", using the means of train_score and test_score and the standard
              deviation of test_score.''',
           solution='''
            from sklearn.datasets import load_wine
            from sklearn.model_selection import StratifiedKFold, cross_validate
            from sklearn.tree import DecisionTreeClassifier

            X, y = load_wine(return_X_y=True)
            res = cross_validate(DecisionTreeClassifier(random_state=0), X, y,
                                 cv=StratifiedKFold(5, shuffle=True, random_state=0), return_train_score=True)
            print(f"train {res['train_score'].mean():.3f}  test {res['test_score'].mean():.3f} "
                  f"+/- {res['test_score'].std():.3f}")
            ''',
           expected='''
            train 1.000  test 0.927 +/- 0.051
            ''',
           hint='With a single metric, cross_validate names the arrays train_score and test_score.',
           hints=['return_train_score=True is needed, otherwise train_score is not computed.'],
           checks=['cross_validate(', 'return_train_score=True', "res['train_score'].mean()", "res['test_score'].std()"],
           starter='''
            from sklearn.datasets import load_wine
            from sklearn.model_selection import StratifiedKFold, cross_validate
            from sklearn.tree import DecisionTreeClassifier
            ''',
           explanation='''An unlimited tree memorises every training fold (1.000) but scores 0.927 on validation,
              with a spread of 0.051 between folds. The gap says the tree is overfitting; the spread says a single
              split could have reported anything from about 0.88 to 0.98.'''),
        EX('ex2', 'Time-ordered splits',
           'Generate forward-chaining splits and read them.',
           '''Using TimeSeriesSplit(n_splits=4, test_size=2) on np.arange(10), print each split as
              "split 0: train [0, 1] test [2, 3]", converting the index arrays to lists with .tolist().''',
           solution='''
            import numpy as np
            from sklearn.model_selection import TimeSeriesSplit

            for i, (tr, te) in enumerate(TimeSeriesSplit(n_splits=4, test_size=2).split(np.arange(10))):
                print(f"split {i}: train {tr.tolist()} test {te.tolist()}")
            ''',
           expected='''
            split 0: train [0, 1] test [2, 3]
            split 1: train [0, 1, 2, 3] test [4, 5]
            split 2: train [0, 1, 2, 3, 4, 5] test [6, 7]
            split 3: train [0, 1, 2, 3, 4, 5, 6, 7] test [8, 9]
            ''',
           hint='enumerate gives the split number alongside each (train, test) pair.',
           hints=['.tolist() turns a NumPy array into a plain Python list, which prints without the np.int64 wrapper.'],
           checks=['TimeSeriesSplit(n_splits=4, test_size=2)', '.tolist()', 'enumerate('],
           starter='''
            import numpy as np
            from sklearn.model_selection import TimeSeriesSplit
            ''',
           explanation='''Each validation block of two rows comes immediately after its training rows, and the
              training window grows by two rows each time. No split ever trains on a row later than one it
              validates on, which is the property a random split would break.'''),
        SUMMARY(
            'k-fold cross-validation scores every row once with a model that did not train on it; report the mean and the spread.',
            'cross_validate collects several metrics and training scores; a large train-validation gap signals overfitting.',
            'Shuffle and stratify for independent rows; use GroupKFold for grouped rows and TimeSeriesSplit for time-ordered data.',
            'Cross-validation cannot fix leakage, duplicates, the wrong splitter, the optimism of heavy tuning or a shift in future data.',
        ),
    ])

L9 = lesson(
    'tm-l9', 'Underfitting, Overfitting and Learning Curves', 'm3',
    objectives=[
        'Diagnose underfitting and overfitting from training and validation scores',
        'Explain the bias-variance decomposition of prediction error in words and symbols',
        'Use validation curves to see how one setting moves a model between underfitting and overfitting',
        'Use learning curves to decide whether more data, a more flexible model or a simpler one will help',
    ],
    prerequisites=[
        'Lesson 8 of this course: cross-validation',
        'Lesson 6: polynomial features',
    ],
    references=[
        ('sklearn-learning-curve', '3.5 Validation curves: plotting scores to evaluate models'),
        ('isl', 'Chapter 2.2.2, The bias-variance trade-off'),
        ('esl', 'Section 7.3, The bias-variance decomposition'),
        ('google-mlcc', 'Overfitting and generalization'),
    ],
    blocks=[
        P('''A model can fail in two opposite ways. It can be too simple to capture the pattern, and do badly
           everywhere. Or it can be so flexible that it captures the noise along with the pattern, and do well on
           its training rows and badly on new ones. Almost every decision about model complexity, from tree depth
           to regularisation strength to the number of features, is a decision about where to sit between these
           failures. This lesson shows how to see where you are.'''),
        H('Two failures, seen together'),
        P('''Fifteen noisy points are drawn from a sine curve. Polynomials of degree 1, 4 and 14 are fitted to them,
           and each is scored on 500 fresh points from the same curve.'''),
        CODE('python', '''
            import numpy as np
            import matplotlib.pyplot as plt
            from sklearn.linear_model import LinearRegression
            from sklearn.metrics import root_mean_squared_error
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import PolynomialFeatures

            rng = np.random.default_rng(0)
            x = np.sort(rng.uniform(0, 1, 15))
            y = np.sin(2 * np.pi * x) + rng.normal(0, 0.25, 15)
            x_val = rng.uniform(0, 1, 500)
            y_val = np.sin(2 * np.pi * x_val) + rng.normal(0, 0.25, 500)

            grid = np.linspace(0, 1, 300)
            fig, axes = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
            for ax, degree in zip(axes, [1, 4, 14]):
                m = make_pipeline(PolynomialFeatures(degree), LinearRegression()).fit(x[:, None], y)
                train_rmse = root_mean_squared_error(y, m.predict(x[:, None]))
                val_rmse = root_mean_squared_error(y_val, m.predict(x_val[:, None]))
                print(f"degree {degree:>2}: train RMSE {train_rmse:.3f}  validation RMSE {val_rmse:.3f}")
                ax.plot(grid, np.sin(2 * np.pi * grid), color="#9CA3AF", linestyle="--", linewidth=1.5)
                ax.scatter(x, y, s=18, color="#374151", zorder=3)
                ax.plot(grid, m.predict(grid[:, None]))
                ax.set_ylim(-2, 2)
                ax.set_title(f"degree {degree}: validation RMSE {val_rmse:.2f}")
                ax.set_xlabel("x")
            axes[0].set_ylabel("y")
            fig.tight_layout()
            ''', result='''
            degree  1: train RMSE 0.439  validation RMSE 0.608
            degree  4: train RMSE 0.129  validation RMSE 0.293
            degree 14: train RMSE 0.106  validation RMSE 0.865
            ''', run=True, chain=True, figure='tm-poly-degrees'),
        FIG('tm-poly-degrees', 'Three panels. A straight line misses the curve of the points; a degree-4 curve follows them closely; a degree-14 curve passes near every point but swings far outside the data range between them.',
            '''The same 15 points fitted three ways. The dashed grey line is the true sine curve the points were drawn
               from. Degree 1 underfits, degree 4 is close to the truth, and degree 14 bends to chase individual
               points and swings wildly between them.'''),
        P('''The straight line underfits: it is wrong on the training points (RMSE 0.439) and similarly wrong on new
           ones. Degree 14 overfits: it has the lowest training error of the three (0.106) and by far the worst
           validation error (0.865), because between the training points it swings to values the curve never
           takes. Degree 4 is close to the truth, and its validation error of 0.293 is near the noise level of
           0.25 built into the data, the floor no model can go below.'''),
        P('''The degree-14 fit is also numerically fragile: its huge swings depend on tiny details of the
           computation, so the exact validation error changes if, for example, the features are scaled first.
           That fragility is itself a symptom of variance.'''),
        TABLE(['Symptom', 'Diagnosis', 'Remedies'], [
            ['Training and validation scores both poor, close together', 'Underfitting (high bias)', 'A more flexible model, better features, less regularisation'],
            ['Training score excellent, validation much worse', 'Overfitting (high variance)', 'More data, a simpler model, more regularisation, fewer features'],
            ['Both good and close', 'A good fit', 'Check the test set once, then ship'],
        ]),
        H('Bias and variance'),
        P('''Imagine repeating the whole experiment many times: draw a fresh training set, fit the model, predict at
           one point x. The predictions scatter. Their average can sit away from the truth, which is bias, the
           error of the model's assumptions. Their spread around that average is variance, the error from
           sensitivity to which rows happened to be in the training set. On top of both sits noise that no model
           can remove. For squared error the three add up exactly.'''),
        F(r'\mathbb{E}\big[(y - \hat{f}(x))^2\big] = \underbrace{\big(\mathbb{E}[\hat{f}(x)] - f(x)\big)^2}_{\text{bias}^2} + \underbrace{\mathbb{E}\big[(\hat{f}(x) - \mathbb{E}[\hat{f}(x)])^2\big]}_{\text{variance}} + \sigma^2',
          ('f(x)', 'the true relationship at x'),
          (r'\hat{f}(x)', 'the prediction of a model fitted to one random training set'),
          (r'\mathbb{E}', 'the average over many possible training sets'),
          (r'\sigma^2', 'the variance of the noise in y: the irreducible error')),
        P('''The straight line has high bias: however many training sets you draw, it can never bend, so its average
           prediction is wrong. Degree 14 has low bias but enormous variance: draw a new set of 15 points and its
           curve changes completely. Increasing flexibility trades bias for variance, and the best model minimises
           their sum. The Statistical Inference course derives this decomposition from estimators; here the point
           is the practical reading: underfitting is a bias problem, overfitting a variance problem, and they need
           opposite cures.'''),
        H('Regularisation: keeping the flexibility, taming the variance'),
        P('''Choosing degree 4 instead of 14 is one way to reduce variance. Another is to keep the flexible model
           and penalise it for using its flexibility. Ridge regression adds a penalty on the size of the
           coefficients to the squared error it minimises, so wild curves, which need huge coefficients, become
           expensive.'''),
        F(r'\min_{w}\; \sum_{i=1}^{n}\big(y_i - \hat{y}_i\big)^2 + \alpha \sum_{j=1}^{p} w_j^2',
          ('w_j', 'the coefficient of feature j'),
          (r'\alpha', 'the penalty strength: 0 is ordinary least squares, larger values pull coefficients towards zero'),
          ('p', 'the number of features (14 polynomial terms here)')),
        CODE('python', '''
            from sklearn.linear_model import Ridge
            from sklearn.preprocessing import StandardScaler

            for alpha in [0, 1e-4, 1e-2, 1, 100]:
                reg = LinearRegression() if alpha == 0 else Ridge(alpha=alpha)
                m = make_pipeline(PolynomialFeatures(14), StandardScaler(), reg).fit(x[:, None], y)
                tr = root_mean_squared_error(y, m.predict(x[:, None]))
                va = root_mean_squared_error(y_val, m.predict(x_val[:, None]))
                print(f"alpha {alpha:<7g} train {tr:.3f}  validation {va:.3f}")
            ''', result='''
            alpha 0       train 0.106  validation 0.983
            alpha 0.0001  train 0.114  validation 0.486
            alpha 0.01    train 0.176  validation 0.261
            alpha 1       train 0.333  validation 0.487
            alpha 100     train 0.517  validation 0.700
            ''', run=True, chain=True),
        P('''With no penalty the degree-14 model overfits badly. A small penalty, alpha = 0.01, gives a validation
           error of 0.261, better than the unpenalised degree-4 fit, while still using all fourteen terms. Too much
           penalty, alpha = 100, flattens the curve into underfitting. The penalty strength is a dial from variance
           to bias, and every model family has one.'''),
        TABLE(['Model family', 'Settings that reduce variance'], [
            ['Linear and logistic regression', 'Larger alpha (Ridge, Lasso), smaller C (LogisticRegression, SVC)'],
            ['k-nearest neighbours', 'Larger k'],
            ['Decision trees', 'Smaller max_depth, larger min_samples_leaf'],
            ['Random forests', 'More trees (never hurts variance), larger min_samples_leaf, fewer max_features'],
            ['Gradient boosting', 'Smaller learning_rate with early stopping, shallower trees'],
            ['Neural networks', 'Weight decay, dropout, early stopping, more data'],
        ]),
        H('Validation curves: one setting at a time'),
        P('''A validation curve plots training and validation scores against one hyperparameter. For a decision tree,
           max_depth controls flexibility directly.'''),
        CODE('python', '''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import StratifiedKFold, validation_curve
            from sklearn.tree import DecisionTreeClassifier

            X, y = load_breast_cancer(return_X_y=True)
            cv = StratifiedKFold(5, shuffle=True, random_state=0)
            depths = np.arange(1, 13)
            train_s, val_s = validation_curve(DecisionTreeClassifier(random_state=0), X, y,
                                              param_name="max_depth", param_range=depths, cv=cv)
            for d in [1, 3, 5, 7, 12]:
                i = d - 1
                print(f"depth {d:>2}: train {train_s[i].mean():.3f}  validation {val_s[i].mean():.3f}")

            fig, ax = plt.subplots()
            ax.plot(depths, train_s.mean(axis=1), marker="o")
            ax.plot(depths, val_s.mean(axis=1), marker="o")
            ax.text(12.3, train_s.mean(axis=1)[-1], "training", va="center")
            ax.text(12.3, val_s.mean(axis=1)[-1], "validation", va="center")
            ax.set_xlabel("max_depth")
            ax.set_ylabel("accuracy")
            ax.set_xlim(0.5, 14)
            ''', result='''
            depth  1: train 0.927  validation 0.896
            depth  3: train 0.975  validation 0.930
            depth  5: train 0.993  validation 0.938
            depth  7: train 1.000  validation 0.923
            depth 12: train 1.000  validation 0.926
            ''', run=True, chain=True, figure='tm-validation-curve'),
        FIG('tm-validation-curve', 'Two lines against max_depth from 1 to 12. Training accuracy climbs from 0.93 to 1.0 by depth 7 and stays there. Validation accuracy rises from 0.90 to a peak of about 0.94 at depth 5, then settles near 0.93.',
            '''Validation curve for a decision tree on the breast cancer data, mean of 5 folds. The gap between the
               lines widens as depth grows: past depth 5 the extra flexibility goes into memorising the training
               folds rather than into better predictions.'''),
        P('''At depth 1 both scores are lowest and close together: underfitting. From depth 7 the tree is perfect on
           its training folds and validation drifts down from its peak: overfitting. The validation peak at depth 5
           (0.938) is the best setting by this measure, though depths 3 to 5 are within a fold's spread of each
           other, so the one-standard-error rule from lesson 4 would favour depth 3.'''),
        P('''Validation curves are noisy, because each point is a mean of a few folds. Look for the shape, a rise,
           a peak and a decline or plateau, rather than the single highest point, and remember that a validation
           curve computed on the same folds you use to choose is subject to the same optimism as any other
           selection.'''),
        H('Early stopping'),
        P('''Models trained in rounds, such as gradient boosting adding one tree at a time or a neural network
           running epochs of gradient descent, grow more flexible as training continues. Early stopping holds back
           part of the training data, watches the score on it after each round, and stops when it has not
           improved for a set number of rounds. It chooses the amount of training automatically.'''),
        CODE('python', '''
            from sklearn.ensemble import HistGradientBoostingClassifier
            from sklearn.model_selection import cross_validate

            for es in [False, True]:
                hgb = HistGradientBoostingClassifier(max_iter=500, early_stopping=es, validation_fraction=0.2,
                                                     n_iter_no_change=10, random_state=0)
                res = cross_validate(hgb, X, y, cv=cv, return_estimator=True)
                trees = [m.n_iter_ for m in res["estimator"]]
                print(f"early_stopping={es!s:<5} trees per fold {trees}  validation {res['test_score'].mean():.3f}")
            ''', result='''
            early_stopping=False trees per fold [500, 500, 500, 500, 500]  validation 0.975
            early_stopping=True  trees per fold [90, 73, 67, 105, 133]  validation 0.963
            ''', run=True, chain=True),
        P('''Early stopping cut the work from 500 trees to between 67 and 133 per fold. Here it also cost a little
           accuracy, 0.963 against 0.975: on 455 training rows, setting aside 20% for monitoring is a real loss of
           data, and boosting this easy dataset with 500 trees does not overfit much. On larger or noisier data the
           balance usually tips the other way, and early stopping both saves time and prevents the late rounds
           from fitting noise. As always, the comparison under cross-validation, not the expectation, decides.
           Neural networks rely on early stopping heavily; the Deep Learning course uses it in every training loop.'''),
        H('Learning curves: would more data help?'),
        P('''A learning curve plots training and validation scores against the number of training rows. Its shape
           answers a question that matters for budgets: should you spend effort collecting more data, or changing
           the model?'''),
        CODE('python', '''
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import learning_curve
            from sklearn.preprocessing import StandardScaler

            for name, est in [("logistic", make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))),
                              ("deep tree", DecisionTreeClassifier(random_state=0))]:
                sizes, tr, va = learning_curve(est, X, y, train_sizes=[0.1, 0.25, 0.5, 0.75, 1.0], cv=cv)
                print(name)
                for s, t, v in zip(sizes, tr.mean(axis=1), va.mean(axis=1)):
                    print(f"  {s:>3} rows: train {t:.3f}  validation {v:.3f}  gap {t - v:.3f}")
            ''', result='''
            logistic
               45 rows: train 0.987  validation 0.873  gap 0.113
              113 rows: train 0.986  validation 0.944  gap 0.042
              227 rows: train 0.989  validation 0.965  gap 0.024
              341 rows: train 0.983  validation 0.972  gap 0.011
              455 rows: train 0.988  validation 0.979  gap 0.009
            deep tree
               45 rows: train 1.000  validation 0.810  gap 0.190
              113 rows: train 1.000  validation 0.884  gap 0.116
              227 rows: train 1.000  validation 0.912  gap 0.088
              341 rows: train 1.000  validation 0.907  gap 0.093
              455 rows: train 1.000  validation 0.926  gap 0.074
            ''', run=True, chain=True),
        P('''For logistic regression the gap closes to under one point by 455 rows and validation has nearly reached
           training: the curves have converged, so more data of the same kind would add little. Better features or
           a different model would be needed to go higher. The unlimited tree keeps a perfect training score and a
           gap of seven points even with all the data, and its validation score is still creeping up. It is
           variance-limited: more data would help it, but constraining it (a depth limit, or an ensemble of trees)
           would help faster.'''),
        TABLE(['Learning curve shape', 'Meaning', 'Spend effort on'], [
            ['Both curves low and converged', 'High bias: the model cannot represent the pattern', 'Features, a more flexible model'],
            ['Large gap, validation still rising', 'High variance: the model needs more evidence', 'More data, regularisation, a simpler model'],
            ['Small gap, both high', 'Near the best this model and these features can do', 'Stop tuning; check the test set'],
        ]),
        P('''Learning curves are worth computing before you commission new data collection, which is often the most
           expensive decision in a project. If the curve has flattened, a year of extra labelling will buy almost
           nothing; if it is still rising steeply, data may be the cheapest improvement available. Compute the curve
           with the model you actually intend to use, because a simple model may plateau early while a flexible one
           keeps improving, and the answer to "do we need more data?" can be different for each.'''),
        H('Common mistakes'),
        LIST(
            'Judging a model by its training score, which only ever improves with flexibility.',
            'Adding data to a model that is underfitting; it needs features or flexibility, not rows.',
            'Adding flexibility to a model that is overfitting, which widens the gap.',
            'Reading a validation curve\'s single highest point as definitive when neighbouring settings are within the spread.',
            'Expecting validation error to reach zero; the noise in the data sets a floor.',
        ),
        EX('ex1', 'A validation curve for regularisation',
           'Find where logistic regression moves from underfitting to overfitting.',
           '''On load_breast_cancer(return_X_y=True), run validation_curve with
              make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000)), param_name="logisticregression__C",
              param_range Cs = [0.001, 0.01, 0.1, 1, 10, 100] and cv=StratifiedKFold(5, shuffle=True, random_state=0).
              Print one line per C in the format "C=0.001  train 0.899  validation 0.891" (C left-aligned in six
              characters), then "best C:" and the C with the highest mean validation score.''',
           solution='''
            import numpy as np
            from sklearn.datasets import load_breast_cancer
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import StratifiedKFold, validation_curve
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_breast_cancer(return_X_y=True)
            Cs = [0.001, 0.01, 0.1, 1, 10, 100]
            tr, va = validation_curve(make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000)), X, y,
                                      param_name="logisticregression__C", param_range=Cs,
                                      cv=StratifiedKFold(5, shuffle=True, random_state=0))
            for c, t, v in zip(Cs, tr.mean(axis=1), va.mean(axis=1)):
                print(f"C={c:<6} train {t:.3f}  validation {v:.3f}")
            print("best C:", Cs[int(np.argmax(va.mean(axis=1)))])
            ''',
           expected='''
            C=0.001  train 0.899  validation 0.891
            C=0.01   train 0.954  validation 0.949
            C=0.1    train 0.982  validation 0.975
            C=1      train 0.988  validation 0.979
            C=10     train 0.990  validation 0.970
            C=100    train 0.993  validation 0.965
            best C: 1
            ''',
           hint='validation_curve returns two arrays of shape (number of settings, number of folds); average over axis 1.',
           hints=['Small C means strong regularisation (a simpler model); large C means weak regularisation.',
                  'np.argmax returns the index of the largest mean validation score.'],
           checks=['validation_curve(', 'logisticregression__C', 'np.argmax(', '{c:<6}'],
           starter='''
            import numpy as np
            from sklearn.datasets import load_breast_cancer
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import StratifiedKFold, validation_curve
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            ''',
           explanation='''At C=0.001 the coefficients are pinned near zero and both scores are low: underfitting.
              As C grows, training accuracy keeps rising, but validation peaks at C=1 and then falls as the model
              starts fitting noise. The curve is the tree's depth curve in another form: flexibility helps until it
              starts to hurt.'''),
        EX('ex2', 'A learning curve for 1-nearest-neighbour',
           'Read a variance-limited learning curve.',
           '''On the breast cancer data, run learning_curve with make_pipeline(StandardScaler(),
              KNeighborsClassifier(n_neighbors=1)), train_sizes=[0.2, 0.6, 1.0] and
              cv=StratifiedKFold(5, shuffle=True, random_state=0). Print one line per size in the format
              "91 rows: train 1.000  validation 0.926".''',
           solution='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import StratifiedKFold, learning_curve
            from sklearn.neighbors import KNeighborsClassifier
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_breast_cancer(return_X_y=True)
            sizes, tr, va = learning_curve(make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=1)),
                                           X, y, train_sizes=[0.2, 0.6, 1.0],
                                           cv=StratifiedKFold(5, shuffle=True, random_state=0))
            for s, t, v in zip(sizes, tr.mean(axis=1), va.mean(axis=1)):
                print(f"{s} rows: train {t:.3f}  validation {v:.3f}")
            ''',
           expected='''
            91 rows: train 1.000  validation 0.926
            273 rows: train 1.000  validation 0.951
            455 rows: train 1.000  validation 0.958
            ''',
           hint='train_sizes given as fractions are fractions of the training part of each fold (455 rows here).',
           hints=['learning_curve returns sizes, training scores and validation scores, in that order.'],
           checks=['learning_curve(', 'KNeighborsClassifier(n_neighbors=1)', 'train_sizes=[0.2, 0.6, 1.0]'],
           starter='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import StratifiedKFold, learning_curve
            from sklearn.neighbors import KNeighborsClassifier
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            ''',
           explanation='''A 1-nearest-neighbour model always finds a training row identical to itself, so its
              training score is 1.000 at every size: pure memorisation. Validation keeps rising with data, the
              signature of high variance. More data helps, but so would a larger k, which averages over neighbours
              and reduces the variance directly.'''),
        SUMMARY(
            'Underfitting shows as poor scores on both training and validation data; overfitting as a large gap between them.',
            'Expected squared error is bias squared plus variance plus irreducible noise; flexibility lowers bias and raises variance.',
            'A validation curve shows how one hyperparameter moves a model between the two failures.',
            'A learning curve tells you whether more data will help (a gap that is still closing) or whether the model or features must change (converged, low curves).',
        ),
    ])

L10 = lesson(
    'tm-l10', 'Iterating on Your Model: Tuning and Error Analysis', 'm3',
    objectives=[
        'Tune several hyperparameters at once with GridSearchCV and RandomizedSearchCV over a pipeline',
        'Explain why the best cross-validated score from a search is optimistic, and estimate performance honestly with nested cross-validation or an untouched test set',
        'Find where a model fails with error analysis on out-of-fold predictions',
        'Run a disciplined improvement loop and document the final model',
    ],
    prerequisites=[
        'Lessons 7 to 9 of this course',
        'Lesson 5: pipelines and the step__parameter syntax',
    ],
    references=[
        ('sklearn-grid', '3.2 Tuning the hyper-parameters of an estimator'),
        ('sklearn-cv', '3.1 Cross-validation: nested cross-validation example'),
        ('google-rules-ml', 'Rules on iterating, and on monitoring the final model'),
        ('esl', 'Section 7.10.2, The wrong and right way to do cross-validation'),
    ],
    blocks=[
        P('''Most models are improved by iteration: tune settings, look at what goes wrong, fix the cause, measure
           again. Done carelessly, every loop leaks a little information from the evaluation into the model, and
           the final number drifts upwards without the model getting better. This lesson gives you tools that
           search efficiently, a way to look at errors that points to real fixes, and the discipline that keeps
           the final number honest.'''),
        H('Grid search over a pipeline'),
        P('''GridSearchCV tries every combination of the values you list, cross-validates each, and refits the best
           combination on all the training data. Because it accepts a pipeline, the parameter names use the
           step__parameter syntax from lesson 5. Here an RBF support vector machine on the breast cancer data has
           two settings to tune: C, the penalty for misclassified training points, and gamma, how far the
           influence of a single point reaches.'''),
        CODE('python', '''
            import pandas as pd
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            from sklearn.svm import SVC

            X, y = load_breast_cancer(return_X_y=True, as_frame=True)
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.25, stratify=y, random_state=42)
            pipe = make_pipeline(StandardScaler(), SVC())
            cv = StratifiedKFold(5, shuffle=True, random_state=0)
            grid = GridSearchCV(pipe, {"svc__C": [0.1, 1, 10, 100], "svc__gamma": [0.001, 0.01, 0.1]}, cv=cv)
            grid.fit(X_train, y_train)

            print(grid.best_params_, f"{grid.best_score_:.3f}")
            cols = ["param_svc__C", "param_svc__gamma", "mean_test_score", "std_test_score", "rank_test_score"]
            print(pd.DataFrame(grid.cv_results_)[cols].sort_values("rank_test_score").head(5).round(3).to_string(index=False))
            ''', result='''
            {'svc__C': 10, 'svc__gamma': 0.01} 0.972
             param_svc__C  param_svc__gamma  mean_test_score  std_test_score  rank_test_score
                     10.0             0.010            0.972           0.016                1
                    100.0             0.001            0.970           0.012                2
                     10.0             0.001            0.969           0.006                3
                      1.0             0.010            0.965           0.016                4
                    100.0             0.100            0.958           0.026                5
            ''', run=True, chain=True),
        P('''Twelve combinations, five folds each: sixty fits. The winner, C = 10 with gamma = 0.01, scores 0.972, but
           the next two are within 0.003 and their spreads overlap; several settings are equally good. cv_results_
           holds every combination's scores, and reading it is more informative than reading best_params_ alone.
           When the best value lies at the edge of the grid, extend the grid in that direction: the true optimum
           may lie beyond it.'''),
        H('Random search for larger spaces'),
        P('''A grid grows multiplicatively: five settings with five values each is 3,125 combinations. Random search
           samples a fixed number of combinations from distributions you specify. Since usually only one or two
           settings matter much, random search explores each important setting at many more distinct values than a
           grid of the same cost. For scale parameters like C and gamma, sample on a logarithmic scale so that 0.01
           to 0.1 gets as much attention as 10 to 100.'''),
        CODE('python', '''
            from scipy.stats import loguniform
            from sklearn.model_selection import RandomizedSearchCV

            rs = RandomizedSearchCV(pipe, {"svc__C": loguniform(1e-2, 1e3), "svc__gamma": loguniform(1e-4, 1e-1)},
                                    n_iter=20, cv=cv, random_state=0)
            rs.fit(X_train, y_train)
            print({k: round(float(v), 4) for k, v in rs.best_params_.items()}, f"{rs.best_score_:.3f}")
            ''', result='''
            {'svc__C': 5.5471, 'svc__gamma': 0.014} 0.974
            ''', run=True, chain=True),
        P('''Twenty random draws found a setting near the grid's winner, with a score within noise of it. Random
           search does not guarantee the best point, but it finds a good region cheaply. Set random_state so the
           draws can be reproduced.'''),
        H('Searching over pipeline structure'),
        P('''A pipeline step is itself a parameter. With named steps, the grid can swap whole components: two
           scalers, two model families, each with its own settings. A list of dictionaries lets each model family
           have its own sub-grid.'''),
        CODE('python', '''
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import Pipeline
            from sklearn.preprocessing import RobustScaler

            structure = Pipeline([("scale", StandardScaler()), ("model", LogisticRegression(max_iter=1000))])
            space = [
                {"scale": [StandardScaler(), RobustScaler()],
                 "model": [LogisticRegression(max_iter=1000)], "model__C": [0.1, 1, 10]},
                {"scale": [StandardScaler(), RobustScaler()],
                 "model": [SVC()], "model__C": [1, 10], "model__gamma": [0.001, 0.01]},
            ]
            search = GridSearchCV(structure, space, cv=cv).fit(X_train, y_train)
            print(len(search.cv_results_["params"]), "pipelines compared")
            print(search.best_params_)
            print(f"{search.best_score_:.3f}")
            ''', result='''
            14 pipelines compared
            {'model': LogisticRegression(max_iter=1000), 'model__C': 0.1, 'scale': StandardScaler()}
            0.977
            ''', run=True, chain=True),
        P('''Fourteen complete pipelines were compared on the same folds, and a regularised logistic regression
           came out on top, slightly ahead of the tuned SVM. The search is convenient, but every extra branch adds
           more chances for a lucky winner, which makes the next section matter even more. Notice also what the
           search did not do: it did not change the features. If every pipeline in a search lands within a point of
           the others, the features, not the model, are what limit the score, and error analysis is the better use
           of your time. Keep structure searches small and purposeful, comparing a handful of families you have a
           reason to try, rather than every estimator the library offers.'''),
        H('The winner\'s score is optimistic'),
        P('''best_score_ is the maximum of many cross-validated scores. Each score includes some luck, and taking
           the maximum selects the luckiest. This is the peeking trap from lesson 2 in a new form: the folds were
           used to choose, so they cannot also give an unbiased estimate. The bias is invisible on easy data and
           glaring on hard data. On pure noise, where the honest answer is 0.5:'''),
        CODE('python', '''
            import numpy as np
            from sklearn.model_selection import cross_val_score
            from sklearn.tree import DecisionTreeClassifier

            rng = np.random.default_rng(2)
            X_noise = rng.normal(size=(120, 10))
            y_noise = rng.integers(0, 2, 120)
            params = {"max_depth": [1, 2, 3, 4, 6, 8], "min_samples_leaf": [1, 5, 10, 20], "max_features": [2, 5, 10]}
            search = GridSearchCV(DecisionTreeClassifier(random_state=0), params, cv=cv).fit(X_noise, y_noise)
            nested = cross_val_score(search, X_noise, y_noise, cv=StratifiedKFold(5, shuffle=True, random_state=1))
            print(len(search.cv_results_["params"]), "settings tried")
            print(f"best_score_ of the search: {search.best_score_:.3f}")
            print(f"nested cross-validation:   {nested.mean():.3f}")
            ''', result='''
            72 settings tried
            best_score_ of the search: 0.592
            nested cross-validation:   0.492
            ''', run=True, chain=True),
        P('''The search reports 0.592 from data with no signal. Nested cross-validation puts the entire search inside
           an outer loop: each outer fold runs a full grid search on its training part, and the chosen model is
           scored on the outer fold, which the search never saw. Its estimate, 0.492, is the truth. Nested
           cross-validation costs a search per outer fold; the cheaper alternative is the one you already know:
           a test set held back from the whole tuning process and used once.'''),
        CODE('python', '''
            print(f"test accuracy of the refitted best model: {grid.score(X_test, y_test):.3f}")
            ''', result='''
            test accuracy of the refitted best model: 0.979
            ''', run=True, chain=True),
        P('''GridSearchCV refits the best setting on all the training rows by default (refit=True), so grid behaves
           as the final model. One look at the test set gives 0.979, consistent with the cross-validated 0.972 on
           data this clean. That number is the one to report.'''),
        H('Error analysis'),
        P('''Tuning adjusts settings blindly. Error analysis looks at the actual mistakes and asks what they have in
           common, which often points to a fix no search would find: a missing feature, a labelling problem, a
           subgroup the model serves badly. Do it on out-of-fold predictions from the training data, never on the
           test set. cross_val_predict returns, for each training row, the prediction of the fold model that did
           not train on it.'''),
        CODE('python', '''
            from sklearn.model_selection import cross_val_predict

            best = grid.best_estimator_
            pred = cross_val_predict(best, X_train, y_train, cv=cv)
            score = cross_val_predict(best, X_train, y_train, cv=cv, method="decision_function")
            wrong = pred != y_train
            print(int(wrong.sum()), "of", len(X_train), "training rows misclassified out of fold")
            errors = X_train.assign(true=y_train, pred=pred, score=score.round(2))[wrong]
            print(errors[["mean radius", "mean concave points", "true", "pred", "score"]].head(6).round(3).to_string())

            size = pd.qcut(X_train["mean radius"], 4, labels=["smallest", "small", "large", "largest"])
            print(pd.Series(wrong, index=X_train.index).groupby(size, observed=True).agg(["sum", "mean"]).round(3))
            ''', result='''
            12 of 426 training rows misclassified out of fold
                 mean radius  mean concave points  true  pred  score
            40         13.44                0.020     0     1   0.70
            99         14.42                0.058     0     1   0.02
            255        13.96                0.052     0     1   0.32
            135        12.77                0.027     0     1   0.71
            215        13.86                0.056     0     1   0.01
            297        11.76                0.035     0     1   2.23
                         sum   mean
            mean radius
            smallest       2  0.019
            small          2  0.019
            large          7  0.066
            largest        1  0.009
            ''', run=True, chain=True),
        P('''Twelve errors in 426 rows, and they are not spread evenly: seven fall in the third quartile of tumour
           size, an error rate of 6.6% against about 2% elsewhere. These are mid-sized tumours, where benign and
           malignant measurements overlap. Several have decision scores near zero (0.02, 0.01), so the model was
           unsure; row 297, scored 2.23 yet malignant, was confidently wrong and is worth showing to a domain expert,
           since confident errors are where mislabelled data hides. Error analysis turns "accuracy is 97%" into
           specific questions: is there a measurement that separates mid-sized tumours better? Should borderline
           scores go to a human?'''),
        H('What to tune first'),
        P('''Tuning budgets are finite, and most models have one or two settings that matter far more than the
           rest. Start with those, on sensible ranges, before widening the search.'''),
        TABLE(['Model', 'Tune first', 'Typical starting range'], [
            ['Logistic regression, linear SVM', 'C', '0.001 to 1000, log scale'],
            ['Ridge, Lasso', 'alpha', '0.0001 to 100, log scale'],
            ['RBF SVM', 'C and gamma together', 'C 0.01 to 1000, gamma 0.0001 to 1, both log scale'],
            ['k-nearest neighbours', 'n_neighbors, weights', '1 to about 50'],
            ['Decision tree', 'max_depth, min_samples_leaf', 'depth 2 to 12; leaf 1 to 50'],
            ['Random forest', 'max_features, min_samples_leaf', 'max_features 0.2 to 1.0; n_estimators just large enough'],
            ['Gradient boosting', 'learning_rate, max_depth or max_leaf_nodes', 'learning rate 0.01 to 0.3 with early stopping'],
        ]),
        P('''A search can only find the best point inside the ranges you give it, and it multiplies your compute:
           a grid of 50 combinations with 5-fold cross-validation is 250 fits. Begin coarse, look at
           cv_results_, then narrow around the good region. If the scores of all combinations are within a fold's
           spread of each other, the setting does not matter much on this data; stop tuning it and spend the
           effort on features or error analysis instead.'''),
        P('''Searches are also the most expensive step you will run so far. Set n_jobs=-1 to use every processor
           core, start with a coarse grid on a sample of the data if training is slow, and record each search's
           ranges and results so that you never repeat one by accident.'''),
        H('A disciplined improvement loop'),
        LIST(
            'Fix the evaluation first: metric, splitter, baseline, and a test set locked away.',
            'Get a simple pipeline working end to end and record its cross-validated score.',
            'Change one thing at a time, a feature, a model or a search range, and record the result with its spread.',
            'Use learning curves and error analysis to decide what to change next, instead of guessing.',
            'Stop when changes stop beating the spread, or the model meets the requirement.',
            'Refit the final pipeline on all training data, score the test set once, and report that number.',
        ),
        P('''Write the final result down in a short model card: the data and its date range, the target, the
           pipeline and its settings, the cross-validated and test scores with their spreads, the error analysis
           findings, the known weaknesses, and when the model should be retrained. The MLOps course turns this into
           tracked experiments and registered models; the habit starts here.'''),
        TABLE(['Model card field', 'Example from this lesson'], [
            ['Data', 'Breast cancer biopsies, 569 rows, 30 measurements; 426 for training and 143 held out'],
            ['Target', 'Malignant (0) or benign (1)'],
            ['Pipeline', 'StandardScaler, then SVC with C = 10 and gamma = 0.01, chosen by 5-fold grid search'],
            ['Estimated performance', 'Cross-validated accuracy 0.972 (fold sd 0.016); test accuracy 0.979, measured once'],
            ['Known weaknesses', 'Errors concentrate in mid-sized tumours (6.6% error rate in the third size quartile)'],
            ['Intended use', 'Decision support for a pathologist, never a replacement; borderline scores flagged for review'],
            ['Retraining', 'When new labelled biopsies accumulate or monitored inputs drift from the training data'],
        ]),
        WARN('''If you look at the test score and then go back to tuning, the test set has become a validation set.
                Either accept the number, or collect fresh data for a new test set. There is no third option that
                keeps the estimate honest.'''),
        H('Common mistakes'),
        LIST(
            'Reporting best_score_ from a large search as the expected performance.',
            'Searching C or learning rates on a linear grid, wasting most of the budget on one end of the range.',
            'Ignoring a best value at the edge of the grid.',
            'Doing error analysis on the test set, then fixing what it found.',
            'Changing several things at once, so nobody knows which change helped.',
        ),
        EX('ex1', 'Grid search for k-nearest neighbours',
           'Tune two settings of a pipeline together.',
           '''On load_wine(return_X_y=True), run GridSearchCV on make_pipeline(StandardScaler(), KNeighborsClassifier())
              over n_neighbors in [1, 3, 5, 7, 9, 15] and weights in ["uniform", "distance"], with
              cv=StratifiedKFold(5, shuffle=True, random_state=0). Print best_params_, then "best CV accuracy:" and
              best_score_ to three decimals.''',
           solution='''
            from sklearn.datasets import load_wine
            from sklearn.model_selection import GridSearchCV, StratifiedKFold
            from sklearn.neighbors import KNeighborsClassifier
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_wine(return_X_y=True)
            grid = GridSearchCV(
                make_pipeline(StandardScaler(), KNeighborsClassifier()),
                {"kneighborsclassifier__n_neighbors": [1, 3, 5, 7, 9, 15],
                 "kneighborsclassifier__weights": ["uniform", "distance"]},
                cv=StratifiedKFold(5, shuffle=True, random_state=0))
            grid.fit(X, y)
            print(grid.best_params_)
            print(f"best CV accuracy: {grid.best_score_:.3f}")
            ''',
           expected='''
            {'kneighborsclassifier__n_neighbors': 15, 'kneighborsclassifier__weights': 'uniform'}
            best CV accuracy: 0.967
            ''',
           hint='The parameter names are the step name kneighborsclassifier, two underscores, and the parameter.',
           hints=['GridSearchCV tries all 12 combinations; best_params_ is a dict of the winning values.'],
           checks=['GridSearchCV(', 'kneighborsclassifier__n_neighbors', 'kneighborsclassifier__weights', 'grid.best_score_'],
           starter='''
            from sklearn.datasets import load_wine
            from sklearn.model_selection import GridSearchCV, StratifiedKFold
            from sklearn.neighbors import KNeighborsClassifier
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            ''',
           explanation='''The best k is 15, the largest value in the grid. That is a signal to extend the grid
              (to 21, 31 and so on) before trusting the result, since the optimum may lie beyond the range searched.
              And 0.967 is an optimistic estimate: the same folds chose the winner.'''),
        EX('ex2', 'Out-of-fold error analysis',
           'Find which classes a model confuses.',
           '''On the wine data, get out-of-fold predictions for DecisionTreeClassifier(max_depth=3, random_state=0)
              with cross_val_predict and cv=StratifiedKFold(5, shuffle=True, random_state=0). Print the confusion
              matrix of the true labels against these predictions, then "errors:" and the number of misclassified
              rows.''',
           solution='''
            from sklearn.datasets import load_wine
            from sklearn.metrics import confusion_matrix
            from sklearn.model_selection import StratifiedKFold, cross_val_predict
            from sklearn.tree import DecisionTreeClassifier

            X, y = load_wine(return_X_y=True)
            pred = cross_val_predict(DecisionTreeClassifier(max_depth=3, random_state=0), X, y,
                                     cv=StratifiedKFold(5, shuffle=True, random_state=0))
            print(confusion_matrix(y, pred))
            print("errors:", int((pred != y).sum()))
            ''',
           expected='''
            [[55  4  0]
             [ 2 66  3]
             [ 0  2 46]]
            errors: 11
            ''',
           hint='cross_val_predict returns one prediction per row, made by the fold model that did not train on that row.',
           hints=['Rows of the confusion matrix are true classes; columns are predicted classes.'],
           checks=['cross_val_predict(', 'confusion_matrix(y, pred)', '(pred != y).sum()'],
           starter='''
            from sklearn.datasets import load_wine
            from sklearn.metrics import confusion_matrix
            from sklearn.model_selection import StratifiedKFold, cross_val_predict
            from sklearn.tree import DecisionTreeClassifier
            ''',
           explanation='''All 11 errors involve cultivar 1: it is confused with cultivar 0 six times (4 + 2) and with
              cultivar 2 five times (3 + 2), while cultivars 0 and 2 are never confused with each other. Cultivar 1
              sits between the other two in the chemistry, which tells you where better features or a more
              flexible model would pay off.'''),
        SUMMARY(
            'GridSearchCV tries every combination; RandomizedSearchCV samples a fixed budget and suits large spaces; search scale parameters on a log scale.',
            'The best score of a search is optimistic; estimate performance with nested cross-validation or a test set used once after all tuning.',
            'Error analysis on out-of-fold predictions shows where and how a model fails, and points to fixes tuning cannot find.',
            'Iterate one change at a time against a fixed evaluation, stop when gains fall within the spread, and document the final model.',
        ),
    ])

LESSONS = [L7, L8, L9, L10]

QUIZ = quiz('tm-m3-quiz', 'Module 3 quiz: Evaluating and improving', 'm3', difficulty='Intermediate', minutes=15, questions=[
    Q('math', 'A model\'s confusion matrix has TP = 30, FP = 10, FN = 20 and TN = 140. What are its precision and recall?',
      ['precision 0.75, recall 0.60', 'precision 0.60, recall 0.75', 'precision 0.85, recall 0.60', 'precision 0.75, recall 0.88'], 0,
      '''Precision = TP / (TP + FP) = 30 / 40 = 0.75. Recall = TP / (TP + FN) = 30 / 50 = 0.60. Swapping the two
       formulas gives the second choice.''',
      ('sklearn-metrics', '3.4.4.8 Precision, recall and F-measures')),
    Q('scenario', '''A disease affects 1% of people screened. A model reports 99% accuracy on a balanced-looking
       test of 10,000 people. What should you check first?''',
      ['Whether the ROC AUC is above 0.5', 'The recall on the diseased class, and the accuracy of always predicting healthy',
       'Whether RMSE is low', 'Whether the model was trained with more than 10,000 rows'],
      1, '''Always predicting "healthy" already scores 99% when prevalence is 1%. Recall on the rare class shows
       whether the model catches any cases at all.''',
      ('google-mlcc', 'Classification: accuracy and its limits with class imbalance')),
    Q('code-output', 'What do the two printed values have in common, and how do they differ?',
      ['Both are 10.0', 'MAE is 10.0 for both; RMSE is higher for b', 'RMSE is 10.0 for both; MAE is higher for b', 'Both metrics are higher for b'], 1,
      '''Both prediction sets have a total absolute error of 40, so the same MAE of 10.0. Set b concentrates it in
       one error of 40, which squaring magnifies: RMSE is 20.0 for b and 10.0 for a.''',
      ('sklearn-metrics', '3.4.6 Regression metrics'),
      code='''
        y = np.array([100, 100, 100, 100])
        a = np.array([110, 90, 110, 90])
        b = np.array([100, 100, 100, 140])
        for p in (a, b):
            print(mean_absolute_error(y, p), root_mean_squared_error(y, p))
        '''),
    Q('mcq', 'A regression model scores R squared = -0.15 on new data. What does that mean?',
      ['It explains 15% of the variance', 'It is worse than always predicting the mean of the target', 'The metric was computed incorrectly; R squared cannot be negative', 'It is 15% better than the baseline'],
      1, '''R squared compares the model's squared error with that of predicting the mean. A negative value means
       the model's errors are larger than the mean-predictor's, which happens on new data when a model has
       learned noise.''',
      ('sklearn-metrics', 'R² score, the coefficient of determination')),
    Q('scenario', '''A dataset holds 2,000 X-ray images from 300 patients, several images each. You cross-validate
       with shuffled KFold and get 96% accuracy. What is the main risk?''',
      ['The folds are too small', 'Images of the same patient fall in training and validation folds, so the estimate is optimistic for new patients',
       'Shuffling destroys the image pixels', 'KFold cannot be used with images'],
      1, '''The model can recognise patient-specific features and score well without generalising. GroupKFold with
       patient ids as groups keeps each patient's images on one side of every split.''',
      ('sklearn-cv', '3.1.2.3 Cross-validation iterators for grouped data')),
    Q('multiple-answer', '''Which statements about TimeSeriesSplit are true? (1) Validation rows always come after the
       training rows. (2) Rows should be sorted by time before splitting. (3) Each row is used for validation exactly
       once, as in k-fold. (4) The training window grows from one split to the next.''',
      ['1 and 2 only', '1, 2 and 4', '2, 3 and 4', 'All four'], 1,
      '''Statements 1, 2 and 4 are true. Statement 3 is false: the earliest rows are only ever used for training,
       and the first training block is never validated.''',
      ('sklearn-tscv', 'TimeSeriesSplit')),
    Q('scenario', '''Training accuracy is 0.71 and cross-validated accuracy is 0.70. The business needs 0.85. Which
       action is most likely to help?''',
      ['Collect twice as much data of the same kind', 'Add regularisation', 'Use a more flexible model or engineer better features', 'Use fewer features'],
      2, '''Both scores are low and close together: the model is underfitting, a bias problem. More data or more
       regularisation will not lift a model that cannot represent the pattern; flexibility or better features can.''',
      ('isl', 'Chapter 2.2.2, The bias-variance trade-off')),
    Q('mcq', 'In the decomposition expected error = bias² + variance + σ², what is σ²?',
      ['The error caused by choosing too simple a model', 'The variance of the noise in the target, which no model can remove',
       'The variance of the model\'s coefficients', 'The squared learning rate'],
      1, '''σ² is the irreducible error: randomness in y that the features do not determine. It sets a floor below
       which validation error cannot fall, whatever the model.''',
      ('esl', 'Section 7.3, The bias-variance decomposition')),
    Q('true-false', 'True or false: GridSearchCV\'s best_score_ is an unbiased estimate of how the chosen model will perform on new data.',
      ['True', 'False'], 1,
      '''best_score_ is the maximum of many cross-validated scores on the same folds, so it is biased upwards. Use
       nested cross-validation or an untouched test set for an honest estimate.''',
      ('sklearn-grid', '3.2 Tuning the hyper-parameters of an estimator')),
    Q('find-the-bug', 'An analyst tunes, then improves the model by studying these errors. What is wrong?',
      ['confusion_matrix needs probabilities', 'The error analysis uses the test set, which then guides changes to the model',
       'best_estimator_ is not fitted', 'GridSearchCV cannot tune pipelines'],
      1, '''Studying test-set errors and fixing what they show turns the test set into a validation set, so the
       next test score is optimistic. Error analysis belongs on out-of-fold predictions from the training data.''',
      ('sklearn-grid', '3.2 Tuning: keep the evaluation data out of model selection'),
      code='''
        grid.fit(X_train, y_train)
        pred = grid.best_estimator_.predict(X_test)
        print(confusion_matrix(y_test, pred))   # then engineer features for the rows it gets wrong
        '''),
    Q('mcq', 'Why is C usually searched over values like 0.01, 0.1, 1, 10, 100 rather than 1, 2, 3, ..., 100?',
      ['scikit-learn only accepts powers of ten', 'Its effect depends on ratios, so a log scale explores the meaningful range evenly',
       'Smaller grids always find the optimum', 'Linear grids cause overfitting'],
      1, '''Changing C from 0.01 to 0.1 matters about as much as changing it from 10 to 100. A linear grid would
       spend almost all its points above 10 and barely test small values.''',
      ('sklearn-grid', '3.2.2 Randomized parameter optimization; loguniform')),
])

FINAL = quiz('tm-q2', 'Final quiz: Training Your First Model', 'm3', difficulty='Intermediate', minutes=25, questions=[
    Q('scenario', '''You must predict which of 10,000 customers will cancel next month. Only 300 past customers were
       labelled by hand as "cancelled because of price"; the other 9,700 past customers are unlabelled for that
       reason. Which kind of learning fits predicting the price-related reason?''',
      ['Unsupervised clustering only', 'Semi-supervised learning', 'Regression', 'Reinforcement learning'], 1,
      '''A few labelled rows and many unlabelled ones is the setting for semi-supervised learning, with evaluation
       still done on a properly labelled test set.''',
      ('sklearn-semi', '1.14 Semi-supervised learning')),
    Q('mcq', 'What is the purpose of a DummyClassifier in a model comparison?',
      ['It tunes hyperparameters', 'It sets the baseline score that a real model must beat', 'It removes duplicates', 'It balances the classes'],
      1, '''It ignores the features and predicts, for example, the majority class. Its score is the floor; a model
       barely above it carries little signal or has a broken pipeline.''',
      ('sklearn-metrics', 'Dummy estimators')),
    Q('scenario', 'Rows are hourly sensor readings from 50 machines over two years, and the model will flag failures next week. Which split is right?',
      ['A random 80/20 split', 'Split by time, training on earlier periods and testing on later ones, with machines considered as groups where they would be new',
       'Stratified split on the failure label only', 'Leave-one-out'],
      1, '''The model predicts the future, so test data must come after training data, and if it will run on new
       machines, machines must not be shared across the split.''',
      ('sklearn-cv', '3.1.2.5 Cross-validation of time series data')),
    Q('code-output', 'A StandardScaler is fitted on the training values [2, 4, 6]. What does transform([[8]]) return, approximately?',
      ['[[1.0]]', '[[2.45]]', '[[1.22]]', '[[8.0]]'], 1,
      '''The training mean is 4 and the population standard deviation is √(8/3) ≈ 1.633. (8 − 4) / 1.633 ≈ 2.45.
       The scaler uses the training statistics, even for a value outside the training range.''',
      ('sklearn-preprocessing', '8.3.1 Standardization'),
      code='''
        sc = StandardScaler().fit([[2], [4], [6]])
        print(sc.transform([[8]]).round(2))
        '''),
    Q('mcq', 'Which encoding should a linear model use for a "region" column with values North, South, East and West?',
      ['OrdinalEncoder with alphabetical order', 'One-hot encoding', 'Leave the strings as they are', 'Divide each by the number of regions'],
      1, '''Regions have no order, so integer codes would invent one. One-hot encoding gives each region its own
       column and coefficient.''',
      ('sklearn-preprocessing', '8.3.4 Encoding categorical features')),
    Q('find-the-bug', 'Why does this pipeline fail on the first prediction request containing city="Atar"?',
      ['OneHotEncoder cannot encode strings', 'handle_unknown defaults to "error", and Atar was not seen in training',
       'The ColumnTransformer needs a scaler', 'LogisticRegression cannot use encoded columns'],
      1, '''By default OneHotEncoder raises an error for categories not seen during fit. handle_unknown="ignore"
       encodes them as all zeros instead.''',
      ('sklearn-preprocessing', 'OneHotEncoder handle_unknown'),
      code='''
        pre = ColumnTransformer([("city", OneHotEncoder(), ["city"])])
        model = make_pipeline(pre, LogisticRegression()).fit(train[["city"]], train["y"])
        model.predict(pd.DataFrame({"city": ["Atar"]}))
        '''),
    Q('scenario', '''Cross-validated scores: logistic regression 0.881 (±0.020), gradient boosting 0.887 (±0.024),
       a deep neural network 0.889 (±0.031). Predictions must run on a small server with explanations. What do you choose?''',
      ['The neural network, because its mean is highest', 'Logistic regression: the differences are within noise and it meets the constraints',
       'Gradient boosting, as a compromise', 'Re-run cross-validation until the order is clear'],
      1, '''All three are within one spread of each other, so the data does not separate them. The simplest model
       that meets the explanation and hardware constraints is the sound choice.''',
      ('esl', 'Section 7.10, the one-standard-error rule')),
    Q('mcq', 'What does clone(estimator) return?',
      ['A copy including its fitted coefficients', 'An unfitted copy with the same hyperparameters', 'The estimator\'s training data', 'A pipeline wrapping the estimator'],
      1, '''clone copies the constructor parameters but none of the learned attributes, which is how
       cross-validation gets a fresh model for each fold.''',
      ('sklearn-compose', 'Estimator API: clone')),
    Q('scenario', '''An analyst selects the 50 genes most correlated with the outcome using all 200 patients, then
       reports a cross-validated accuracy of 0.94 for a model on those genes. What should a reviewer say?''',
      ['The result is fine because cross-validation was used', 'The selection used the validation folds\' labels; selection must happen inside each fold',
       'Accuracy should be replaced by RMSE', 'Fifty genes is too few'],
      1, '''Label-driven selection on all rows before cross-validation leaks the validation labels. With selection
       inside a pipeline, the score would show what the procedure achieves on new patients.''',
      ('esl', 'Section 7.10.2, The wrong and right way to do cross-validation')),
    Q('true-false', 'True or false: applying np.log to a feature changes which splits a decision tree can make on it.',
      ['True', 'False'], 1,
      '''A logarithm preserves order, so a split on log income at some threshold equals a split on income at the
       corresponding threshold. Monotone transforms help linear and distance-based models, not trees.''',
      ('sklearn-tree', '1.10 Decision trees')),
    Q('math', 'A churn model\'s recall is 0.80 and its precision is 0.50. What is its F1 score?',
      ['0.65', '0.615', '0.40', '0.80'], 1,
      '''F1 = 2PR / (P + R) = 2 × 0.5 × 0.8 / 1.3 = 0.8 / 1.3 ≈ 0.615. The harmonic mean sits below the arithmetic
       mean of 0.65 because it is pulled towards the weaker of the two.''',
      ('sklearn-metrics', '3.4.4.8 Precision, recall and F-measures')),
    Q('scenario', 'A credit model outputs default probabilities. Approving a future defaulter costs ten times more than rejecting a good applicant. What should you do with the 0.5 threshold?',
      ['Keep it, because probabilities are symmetric', 'Lower the probability at which an applicant is rejected, chosen on validation data',
       'Raise it to approve more applicants', 'Choose the threshold that maximises accuracy on the test set'],
      1, '''When missing a defaulter is the expensive mistake, reject at a lower default probability. The threshold
       belongs to validation data, and the test set is used once afterwards.''',
      ('sklearn-threshold', '3.3 Tuning the decision threshold for class prediction')),
    Q('mcq', 'Why should you shuffle before KFold when rows come from a database export?',
      ['Shuffling increases accuracy', 'The export may be sorted by label, date or customer, which makes folds unrepresentative',
       'KFold requires shuffled input to run', 'Shuffling removes duplicates'],
      1, '''Without shuffling, folds are contiguous blocks of the file; if the file is sorted, folds can contain a
       single class or period. For time-ordered data, use TimeSeriesSplit instead of shuffling.''',
      ('sklearn-cv', '3.1.2 Cross-validation iterators: a note on shuffling')),
    Q('scenario', '''A learning curve shows training accuracy 1.00 at every size and validation accuracy rising from
       0.78 to 0.86 as rows increase, still climbing at the largest size. What is the diagnosis?''',
      ['High bias; add features', 'High variance; more data or a simpler, more regularised model should help', 'A good fit; stop', 'Leakage; the test set is contaminated'],
      1, '''A persistent gap with validation still rising is the signature of variance. More data closes the gap
       slowly; constraining the model closes it faster.''',
      ('sklearn-learning-curve', '3.5.2 Learning curve')),
    Q('mcq', 'What does nested cross-validation estimate?',
      ['The best hyperparameters', 'The performance of the whole tuning procedure on unseen data', 'The training error', 'The variance of the noise'],
      1, '''Each outer fold runs a complete search on its training part and scores the chosen model on data the
       search never saw, so the outer scores measure the procedure honestly.''',
      ('sklearn-cv', 'Nested versus non-nested cross-validation')),
    Q('scenario', 'After error analysis on out-of-fold predictions, most mistakes are confident errors on rows from one data source. What is the most useful next step?',
      ['Increase the number of trees', 'Inspect those rows and their labels with someone who knows the source, looking for labelling or data problems',
       'Delete that data source', 'Report the test score again'],
      1, '''Confident errors concentrated in one source often mean mislabelled data or a feature recorded
       differently there. Understanding the cause comes before any modelling change.''',
      ('google-rules-ml', 'Human analysis of the system')),
    Q('mcq', 'Which object should a prediction service load?',
      ['Only the final estimator', 'The whole fitted pipeline, saved after the final refit on all training data',
       'The training DataFrame', 'The GridSearchCV results table'],
      1, '''The fitted preprocessing steps are part of the model. Loading the whole pipeline guarantees the service
       transforms inputs exactly as during evaluation.''',
      ('sklearn-persistence', 'Model persistence')),
])
