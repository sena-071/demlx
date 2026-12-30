"""Classification in Depth, module 3: metrics, curves, calibration and imbalanced classes."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('cl-m3', 'Judging Classifiers')

L7 = lesson(
    'cl-l7', 'Metrics Beyond Accuracy', 'cl-m3',
    objectives=[
        'Compute precision, recall, specificity, F-beta, balanced accuracy and the Matthews correlation from a confusion matrix',
        'Recognise which metrics expose a model that never predicts the rare class',
        'Average metrics over several classes with macro, micro and weighted schemes, and choose between them',
        'Attach bootstrap uncertainty to a metric and choose the metric that matches a decision',
    ],
    prerequisites=[
        'Training Your First Model: measuring model performance',
        'Modules 1 and 2 of this course',
        'Statistical Inference: the bootstrap',
    ],
    references=[
        ('sklearn-metrics', '3.4.4 Classification metrics'),
        ('isl', 'Section 4.4.2, Confusion matrices and error types'),
        ('google-mlcc', 'Classification: accuracy, precision, recall and related metrics'),
        ('scipy-bootstrap', 'scipy.stats.bootstrap'),
    ],
    blocks=[
        P('''Training Your First Model introduced the confusion matrix, precision, recall and F1. This lesson goes
           further, because choosing the wrong metric is one of the most common ways a sound model ends up being judged
           unsound, or an unsound one sound. It adds the metrics you will meet in papers and in production, F-beta,
           specificity, balanced accuracy and the Matthews correlation coefficient, shows which of them catch a model
           that has learned nothing, extends everything to several classes, and puts error bars on the results. The
           running examples are a fraud-review queue at a mobile-money operator and a land-cover map, both synthetic and
           both typical of problems where classes are unequal in size and unequal in importance.'''),
        H('One confusion matrix, many metrics'),
        P('''A mobile-money operator reviews flagged transfers by hand. In a month of 10,000 transfers, 200 are fraudulent.
           The model flags 300 transfers, of which 150 are fraud. Those four numbers, 150 true positives, 150 false
           positives, 50 false negatives and 9,650 true negatives, are the whole of the evidence; every metric is a
           different summary of them.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.metrics import (accuracy_score, balanced_accuracy_score, cohen_kappa_score, confusion_matrix,
                                         f1_score, fbeta_score, matthews_corrcoef, precision_score, recall_score)

            y_true = np.r_[np.ones(200), np.zeros(9800)].astype(int)
            y_pred = np.r_[np.ones(150), np.zeros(50), np.ones(150), np.zeros(9650)].astype(int)
            print(confusion_matrix(y_true, y_pred))
            metrics = [("accuracy", accuracy_score), ("precision", precision_score), ("recall", recall_score),
                       ("F1", f1_score), ("balanced accuracy", balanced_accuracy_score),
                       ("MCC", matthews_corrcoef), ("Cohen's kappa", cohen_kappa_score)]
            for name, metric in metrics:
                print(f"{name:<18} {metric(y_true, y_pred):.3f}")
            print(f"F2 {fbeta_score(y_true, y_pred, beta=2):.3f}, F0.5 {fbeta_score(y_true, y_pred, beta=0.5):.3f}")
            ''', result='''
            [[9650  150]
             [  50  150]]
            accuracy           0.980
            precision          0.500
            recall             0.750
            F1                 0.600
            balanced accuracy  0.867
            MCC                0.603
            Cohen's kappa      0.590
            F2 0.682, F0.5 0.536
            ''', run=True, chain=True),
        P('''scikit-learn prints the matrix with actual classes as rows and predicted classes as columns, negatives first:
           9,650 true negatives and 150 false positives in the first row, 50 false negatives and 150 true positives in
           the second. Accuracy is 0.98, which sounds excellent and means little, since flagging nothing would also be
           98% accurate. Precision, 0.50, says that half the reviewers' time goes on legitimate transfers. Recall, 0.75,
           says that a quarter of the fraud gets through.'''),
        TABLE(['Metric', 'Formula', 'Question it answers', 'Here'], [
            ['Precision (positive predictive value)', 'TP / (TP + FP)', 'Of the cases flagged, how many are positive?', '0.500'],
            ['Recall (sensitivity, true positive rate)', 'TP / (TP + FN)', 'Of the positives, how many are flagged?', '0.750'],
            ['Specificity (true negative rate)', 'TN / (TN + FP)', 'Of the negatives, how many are left alone?', '0.985'],
            ['Negative predictive value', 'TN / (TN + FN)', 'Of the cases not flagged, how many are negative?', '0.995'],
            ['False positive rate', 'FP / (FP + TN) = 1 - specificity', 'How often is a negative wrongly flagged?', '0.015'],
        ]),
        H('F1 and F-beta'),
        P('''F1 is the harmonic mean of precision and recall. The harmonic mean is dominated by the smaller of the two, so
           a model cannot score well by maximising one and neglecting the other. F1 weights them equally, which is a
           choice, not a law. F-beta generalises it: beta greater than 1 weights recall more, beta less than 1 weights
           precision more. F2, 0.682 here, suits screening, where missing a positive is worse than a false alarm; F0.5,
           0.536, suits situations where each flag is expensive to act on.'''),
        F(r'F_\beta = (1 + \beta^2)\,\frac{\text{precision} \cdot \text{recall}}{\beta^2 \cdot \text{precision} + \text{recall}}',
          (r'\beta', 'how many times more important recall is than precision; beta = 1 gives F1')),
        H('Metrics that use all four cells'),
        P('''Precision, recall and F-beta ignore the true negatives entirely, which is sometimes what you want, since in
           fraud review nobody cares how many legitimate transfers were correctly left alone, but it means they cannot
           compare models across datasets with different base rates. Three metrics use all four cells. Balanced
           accuracy averages recall and specificity, so each class counts equally: 0.867 here. Cohen's kappa compares
           accuracy with the accuracy expected by chance given the class frequencies. The Matthews correlation
           coefficient, MCC, is the correlation between the predicted and actual labels, between -1 and +1, and it is
           high only when the model does well on both classes.'''),
        F(r'\mathrm{MCC} = \frac{TP \cdot TN - FP \cdot FN}{\sqrt{(TP + FP)(TP + FN)(TN + FP)(TN + FN)}}',
          ('TP, TN, FP, FN', 'the four cells of the confusion matrix')),
        H('The lazy model test'),
        CODE('python', '''
            lazy = np.zeros_like(y_true)                    # never flag anything
            for name, metric in metrics:
                print(f"{name:<18} {metric(y_true, lazy):.3f}")
            ''', result='''
            accuracy           0.980
            precision          0.000
            recall             0.000
            F1                 0.000
            balanced accuracy  0.500
            MCC                0.000
            Cohen's kappa      0.000
            ''', run=True, chain=True),
        P('''A model that never flags anything has the same accuracy, 0.980, as the real model. Every other metric exposes
           it: recall, F1, MCC and kappa fall to zero, and balanced accuracy falls to 0.5, the value of a coin toss.
           scikit-learn warns that precision is undefined when nothing is predicted positive and reports 0 by default.
           A useful habit is to compute your chosen metric for a trivial model, always predicting the majority class
           or predicting at random with the class frequencies, before celebrating any score.'''),
        H('More than two classes'),
        P('''With several classes, the confusion matrix grows to one row and one column per class, and each class gets its
           own precision and recall, computed one-against-the-rest. The example is a land-cover map of the Senegal River
           valley: each satellite pixel, described by eight spectral band values, is classified as desert, pasture,
           cropland or wetland. The data are synthetic, generated for teaching, and the classes are unequal: wetland is
           only 7% of the pixels, yet for water management it may be the class that matters most.'''),
        CODE('python', '''
            import pandas as pd
            from sklearn.datasets import make_classification
            from sklearn.linear_model import LogisticRegression
            from sklearn.metrics import precision_recall_fscore_support
            from sklearn.model_selection import train_test_split
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y_code = make_classification(n_samples=3000, n_features=8, n_informative=5, n_redundant=1, n_classes=4,
                                            n_clusters_per_class=1, weights=[0.55, 0.25, 0.13, 0.07], class_sep=1.0,
                                            random_state=42)
            classes = np.array(["desert", "pasture", "cropland", "wetland"])
            labels = classes[y_code]
            X_tr, X_te, y_tr, y_te = train_test_split(X, labels, test_size=0.3, random_state=0, stratify=labels)
            model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(X_tr, y_tr)
            pred = model.predict(X_te)
            print(confusion_matrix(y_te, pred, labels=classes))
            p, r, f, s = precision_recall_fscore_support(y_te, pred, labels=classes)
            print(pd.DataFrame({"precision": p, "recall": r, "F1": f, "support": s}, index=classes).round(3).to_string())
            ''', result='''
            [[451  22  12   8]
             [ 62 157   5   2]
             [ 23   4  89   1]
             [ 41   5   0  18]]
                      precision  recall     F1  support
            desert        0.782   0.915  0.843      493
            pasture       0.835   0.695  0.758      226
            cropland      0.840   0.761  0.798      117
            wetland       0.621   0.281  0.387       64
            ''', run=True, chain=True),
        CODE('python', '''
            import matplotlib.pyplot as plt

            share = confusion_matrix(y_te, pred, labels=classes, normalize="true")
            fig, ax = plt.subplots(figsize=(5.6, 4.8))
            ax.imshow(share, cmap="Blues", vmin=0, vmax=1)
            for i in range(4):
                for j in range(4):
                    ax.text(j, i, f"{share[i, j]:.2f}", ha="center", va="center",
                            color="white" if share[i, j] > 0.5 else "#1F2937")
            ax.set_xticks(range(4), classes)
            ax.set_yticks(range(4), classes)
            ax.set_xlabel("predicted class")
            ax.set_ylabel("actual class")
            ax.grid(False)
            ''', result='', run=True, chain=True, figure='cl-confusion'),
        FIG('cl-confusion', 'A four by four grid of shaded squares, actual class on the rows and predicted class on the columns, each showing the share of an actual class predicted as each class. The diagonal is dark for desert at 0.91, cropland at 0.76 and pasture at 0.69, but pale for wetland at 0.28. In the wetland row the darkest off-diagonal square is under desert, at 0.64.',
            '''The confusion matrix normalised by row, so that each row shows where the pixels of one actual class ended
               up. The diagonal holds each class's recall. Most wetland pixels, 64%, are mistaken for desert.'''),
        P('''Normalising each row turns the diagonal into per-class recall and makes the pattern of errors visible: the
           model finds 91% of desert pixels but only 28% of wetland, and most missed wetland is called desert. That one
           cell, not the overall accuracy, is what a water-management agency needs to see. It also suggests where to
           improve: features that separate wetland from desert, such as a water index, or more wetland training
           examples.'''),
        H('Averaging across classes'),
        CODE('python', '''
            for average in ["macro", "micro", "weighted"]:
                print(f"{average:<8} F1 {f1_score(y_te, pred, average=average):.3f}")
            print(f"accuracy    {accuracy_score(y_te, pred):.3f}")
            ''', result='''
            macro    F1 0.697
            micro    F1 0.794
            weighted F1 0.784
            accuracy    0.794
            ''', run=True, chain=True),
        TABLE(['Average', 'How it is computed', 'Effect', 'Use when'], [
            ['macro', 'mean of the per-class scores', 'every class counts equally, so small classes weigh heavily', 'all classes matter, including rare ones'],
            ['micro', 'pool all cases, then compute', 'equals accuracy for single-label problems; large classes dominate', 'overall correctness is what matters'],
            ['weighted', 'per-class scores weighted by support', 'close to micro; hides poor small classes', 'reporting to match class frequencies'],
        ]),
        P('''Macro F1, 0.697, is pulled down by wetland's 0.387; micro F1 equals the accuracy, 0.794; weighted F1, 0.784, sits
           close to it because the large desert class dominates. A weighted average can hide a failing small class
           completely, which is why macro averages, together with per-class results, are the safer default when every
           class matters.'''),
        H('Metrics have error bars'),
        P('''A test set is a sample, so every metric computed on it is uncertain, and per-class metrics for small classes
           are very uncertain. The bootstrap from Statistical Inference gives intervals: resample the test cases with
           replacement, recompute the metric, and take the middle 95%.'''),
        CODE('python', '''
            rng = np.random.default_rng(400)
            actual, predicted = np.asarray(y_te), np.asarray(pred)
            macro_f1, wetland_recall = [], []
            for _ in range(2000):
                rows = rng.integers(0, len(actual), len(actual))
                macro_f1.append(f1_score(actual[rows], predicted[rows], average="macro"))
            for _ in range(2000):
                rows = rng.integers(0, len(actual), len(actual))
                wetland_recall.append(recall_score(actual[rows] == "wetland", predicted[rows] == "wetland"))
            print(f"macro F1 95% interval {np.percentile(macro_f1, [2.5, 97.5]).round(3)}")
            print(f"wetland recall {recall_score(actual == 'wetland', predicted == 'wetland'):.3f}, "
                  f"95% interval {np.percentile(wetland_recall, [2.5, 97.5]).round(3)} from {np.sum(actual == 'wetland')} pixels")
            ''', result='''
            macro F1 95% interval [0.655 0.736]
            wetland recall 0.281, 95% interval [0.176 0.393] from 64 pixels
            ''', run=True, chain=True),
        P('''The macro F1 could plausibly be anywhere from about 0.66 to 0.74, and wetland recall from 0.18 to 0.39, because
           it rests on only 64 pixels. Two models whose macro F1 differs by 0.02 on this test set cannot be told apart.
           Report intervals for headline metrics, and be especially cautious with per-class numbers for small classes.'''),
        H('Putting a price on errors'),
        P('''Every metric above weighs a false positive against a false negative in some fixed way, and none of those
           weights comes from the business. When the costs can be estimated, use them directly. Suppose reviewing a
           flagged transfer costs the operator about 2 units of staff time, and a missed fraud costs about 50 units in
           refunds and lost trust. The expected cost of a set of decisions is the number of each kind of error times its
           price.'''),
        F(r'\text{cost} = c_{\text{FP}} \cdot FP + c_{\text{FN}} \cdot FN',
          (r'c_{\text{FP}}, c_{\text{FN}}', 'the cost of one false positive and of one false negative'),
          ('FP, FN', 'the counts from the confusion matrix')),
        P('''For the fraud model, 150 false positives and 50 false negatives cost 150 × 2 + 50 × 50 = 2,800 units. Flagging
           nothing costs 200 × 50 = 10,000 units, and flagging everything costs 9,800 × 2 = 19,600. The model saves about
           7,200 units a month against doing nothing, a statement a manager can act on in a way that "F1 = 0.6" is
           not. Costs are rarely known exactly, so it is good practice to repeat the calculation for a plausible range,
           say a missed fraud costing 20 to 100 units, and check that the decision does not flip. True positives may also
           carry a benefit, money recovered, which can be added as a negative cost.'''),
        H('Capacity-based metrics'),
        P('''In many operations the number of cases that can be acted on is fixed: a review team can check 300 transfers
           a month, a clinic can follow up 50 patients a week, a maintenance crew can visit 20 pumps a day. The useful
           questions then are how many of the top k cases are positive, precision at k, and what share of all positives
           the top k contain, recall at k. Both depend only on the model's ranking of the highest-scoring cases, not on
           any threshold, so they compare models fairly under the same capacity. They also make clear when capacity, not
           the model, is the limit: if 200 frauds occur and only 300 transfers can be reviewed, even a perfect model
           cannot find more than 200, and a model whose top 300 contains 150 frauds is already catching three quarters
           of them.'''),
        H('Choosing the metric'),
        TABLE(['Situation', 'Metric to lead with'], [
            ['Balanced classes, equal costs', 'accuracy, with a confusion matrix'],
            ['Rare positives, a fixed review capacity', 'precision among the top k flagged, recall at that capacity'],
            ['Missing a positive is very costly (screening)', 'recall, or F2, at an acceptable false positive rate'],
            ['Each flag is costly to act on', 'precision, or F0.5'],
            ['Imbalanced classes, one summary number', 'MCC or balanced accuracy'],
            ['Several classes that all matter', 'macro F1 plus per-class recall'],
            ['Probabilities feed later decisions', 'log loss or Brier score, lesson 8'],
        ]),
        P('''Whatever you choose, decide before looking at test results, write down why, and report the confusion matrix
           alongside the summary so that readers can compute the metric they care about.'''),
        H('Common mistakes'),
        LIST(
            'Reporting accuracy alone on imbalanced data.',
            'Using weighted averages that hide a failing small class.',
            'Comparing models on metrics that differ by less than their uncertainty.',
            'Choosing the metric after seeing which one makes the model look best.',
            'Forgetting that precision depends on the base rate, so it changes when the model is used on a different population.',
        ),
        EX('ex1', 'Metrics from four counts',
           'Compute the main metrics by hand.',
           '''A screening model on 1,000 people produces TP = 40, FP = 10, FN = 20 and TN = 930. Compute precision, recall,
              F1, specificity, balanced accuracy and MCC from the formulas and print them with three decimals in the
              format shown.''',
           solution='''
            import numpy as np

            tp, fp, fn, tn = 40, 10, 20, 930
            precision = tp / (tp + fp)
            recall = tp / (tp + fn)
            f1 = 2 * precision * recall / (precision + recall)
            specificity = tn / (tn + fp)
            mcc = (tp * tn - fp * fn) / np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
            print(f"precision {precision:.3f}, recall {recall:.3f}, F1 {f1:.3f}, specificity {specificity:.3f}, "
                  f"balanced accuracy {(recall + specificity) / 2:.3f}, MCC {mcc:.3f}")
            ''',
           expected='''
            precision 0.800, recall 0.667, F1 0.727, specificity 0.989, balanced accuracy 0.828, MCC 0.715
            ''',
           hint='Balanced accuracy is the mean of recall and specificity.',
           hints=['MCC multiplies all four margins under the square root.'],
           checks=['tp / (tp + fp)', 'tp / (tp + fn)', 'np.sqrt'],
           starter='''
            import numpy as np

            tp, fp, fn, tn = 40, 10, 20, 930
            ''',
           explanation='''Precision is high but a third of positives are missed. Specificity is 0.989 simply because
              negatives are plentiful, which is why balanced accuracy and MCC give a more even picture.'''),
        EX('ex2', 'Macro, micro and weighted',
           'See how the three averages differ on a small example.',
           '''For y_true = [0, 0, 0, 0, 0, 0, 1, 1, 2, 2] and y_pred = [0, 0, 0, 0, 0, 1, 1, 0, 2, 0], print the macro, micro and
              weighted F1 rounded to three decimals as a list, then the per-class F1 scores rounded to three decimals.''',
           solution='''
            from sklearn.metrics import f1_score

            y_true = [0, 0, 0, 0, 0, 0, 1, 1, 2, 2]
            y_pred = [0, 0, 0, 0, 0, 1, 1, 0, 2, 0]
            print([round(f1_score(y_true, y_pred, average=a), 3) for a in ["macro", "micro", "weighted"]],
                  f1_score(y_true, y_pred, average=None).round(3))
            ''',
           expected='''
            [0.645, 0.7, 0.695] [0.769 0.5   0.667]
            ''',
           hint='average=None returns one score per class.',
           hints=['Micro F1 equals accuracy for single-label problems: 7 correct out of 10.'],
           checks=['average=a', 'average=None'],
           starter='''
            from sklearn.metrics import f1_score

            y_true = [0, 0, 0, 0, 0, 0, 1, 1, 2, 2]
            y_pred = [0, 0, 0, 0, 0, 1, 1, 0, 2, 0]
            ''',
           explanation='''Macro F1 is the plain mean of 0.769, 0.5 and 0.667. Weighted F1 gives class 0 six tenths of the
              weight, so it is close to micro F1, the accuracy.'''),
        SUMMARY(
            'Every classification metric summarises the same four cells; choose the summary that matches the decision.',
            'F-beta tilts towards recall or precision; MCC and balanced accuracy use all four cells.',
            'Test every metric against a model that never predicts the rare class.',
            'Macro averages treat classes equally; micro equals accuracy; weighted can hide a failing small class.',
            'Bootstrap intervals show how uncertain metrics are, especially for small classes.',
        ),
    ])

L8 = lesson(
    'cl-l8', 'ROC, Precision-Recall and Calibration', 'cl-m3',
    objectives=[
        'Build an ROC curve by hand from scores and thresholds, and interpret AUC as a ranking probability',
        'Explain why precision-recall curves change with prevalence while ROC curves do not',
        'Measure calibration with reliability diagrams, the Brier score and log loss',
        'Calibrate an overconfident model with CalibratedClassifierCV and choose between sigmoid and isotonic methods',
    ],
    prerequisites=[
        'Lesson 7 of this course',
        'Module 1 of this course: Naive Bayes and SVM scores',
    ],
    references=[
        ('sklearn-metrics', '3.4.4.15 Receiver operating characteristic; 3.4.4.9 Precision, recall and F-measures'),
        ('sklearn-calibration', '1.16 Probability calibration'),
        ('google-mlcc', 'Classification: ROC and AUC'),
        ('esl', 'Section 9.2.5, ROC curves'),
    ],
    blocks=[
        P('''A classifier that outputs scores or probabilities has not yet made any decisions: a threshold turns scores into
           flags, and each threshold gives a different confusion matrix. Curves summarise all thresholds at once. The
           ROC curve and the precision-recall curve answer different questions and react differently to rare classes,
           and choosing the wrong one can make a weak model look strong. A third property, calibration, asks whether a
           predicted 30% really means that about 30% of such cases are positive. A model can rank perfectly and still be
           badly calibrated, and when probabilities feed later decisions, such as expected costs or resource planning,
           calibration matters as much as ranking. This lesson builds each idea from the ground up.'''),
        H('An ROC curve by hand'),
        P('''Take eight cases with scores and true labels. Lower the threshold step by step from above the highest score.
           At each threshold, count the true positive rate, the share of positives flagged, and the false positive rate,
           the share of negatives flagged. The ROC curve plots one against the other.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.metrics import average_precision_score, roc_auc_score, roc_curve

            y = np.array([1, 1, 0, 1, 0, 0, 1, 0])
            score = np.array([0.9, 0.8, 0.7, 0.6, 0.55, 0.4, 0.3, 0.1])
            for t in [0.85, 0.65, 0.5, 0.2]:
                flagged = score >= t
                tpr = (flagged & (y == 1)).sum() / (y == 1).sum()
                fpr = (flagged & (y == 0)).sum() / (y == 0).sum()
                print(f"threshold {t:.2f}: true positive rate {tpr:.2f}, false positive rate {fpr:.2f}")
            fpr, tpr, thresholds = roc_curve(y, score)
            print("roc_curve FPR:", np.round(fpr, 2))
            print("roc_curve TPR:", np.round(tpr, 2))
            print("AUC", roc_auc_score(y, score))
            ''', result='''
            threshold 0.85: true positive rate 0.25, false positive rate 0.00
            threshold 0.65: true positive rate 0.50, false positive rate 0.25
            threshold 0.50: true positive rate 0.75, false positive rate 0.50
            threshold 0.20: true positive rate 1.00, false positive rate 0.75
            roc_curve FPR: [0.   0.   0.   0.25 0.25 0.75 0.75 1.  ]
            roc_curve TPR: [0.   0.25 0.5  0.5  0.75 0.75 1.   1.  ]
            AUC 0.75
            ''', run=True, chain=True),
        P('''Each step down in the threshold moves the curve up, when the newly flagged case is positive, or right, when it
           is negative. A perfect model goes straight up to a true positive rate of 1 before moving right; a random
           model follows the diagonal. The area under the curve, AUC, is 0.75 here.'''),
        H('AUC is a ranking probability'),
        P('''AUC has a direct meaning: it is the probability that a randomly chosen positive case receives a higher score than
           a randomly chosen negative case, with ties counting a half. It is a property of the ranking alone and does not
           depend on any threshold or on whether the scores are probabilities at all.'''),
        CODE('python', '''
            positives, negatives = score[y == 1], score[y == 0]
            wins = positives[:, None] > negatives[None, :]
            print(f"positive outranks negative in {wins.sum()} of {wins.size} pairs: {wins.mean():.2f}")
            ''', result='''
            positive outranks negative in 12 of 16 pairs: 0.75
            ''', run=True, chain=True),
        P('''Twelve of the sixteen positive-negative pairs are ordered correctly, exactly the AUC. This is the
           Mann-Whitney statistic from Statistical Inference in another form. It also explains the limits of AUC: it
           rewards correct ordering everywhere, including among cases far below any threshold you would ever use, and
           it says nothing about whether the probabilities are right.'''),
        H('Precision-recall curves and prevalence'),
        P('''The precision-recall curve plots precision against recall across thresholds, and its area is summarised by
           average precision. Unlike the ROC curve, it depends on how common positives are. The simulation below keeps
           the model's quality fixed, positives score about 1.5 standard deviations higher than negatives, and changes only
           the prevalence.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            rng = np.random.default_rng(410)
            n = 200_000
            grid = np.linspace(-4, 6, 300)
            share_above = lambda values, t: 1 - np.searchsorted(np.sort(values), t, side="left") / len(values)
            fig, (ax_roc, ax_pr) = plt.subplots(1, 2, figsize=(9, 4))
            for prevalence, color, style in [(0.5, "#0072B2", "-"), (0.1, "#009E73", "--"), (0.01, "#D55E00", ":")]:
                n_pos = int(n * prevalence)
                pos_scores = rng.normal(1.5, 1, n_pos)
                neg_scores = rng.normal(0, 1, n - n_pos)
                labels = np.r_[np.ones(n_pos), np.zeros(n - n_pos)]
                scores = np.r_[pos_scores, neg_scores]
                print(f"prevalence {prevalence:>4}: ROC AUC {roc_auc_score(labels, scores):.3f}, "
                      f"average precision {average_precision_score(labels, scores):.3f}")
                tpr_g, fpr_g = share_above(pos_scores, grid), share_above(neg_scores, grid)
                tp, fp = tpr_g * n_pos, fpr_g * (n - n_pos)
                keep = tp + fp > 0
                ax_roc.plot(fpr_g, tpr_g, color=color, linestyle=style, linewidth=2, label=f"{prevalence:.0%} positive")
                ax_pr.plot(tpr_g[keep], tp[keep] / (tp[keep] + fp[keep]), color=color, linestyle=style, linewidth=2)
            ax_roc.plot([0, 1], [0, 1], color="#9CA3AF", linewidth=1)
            ax_roc.set_xlabel("false positive rate")
            ax_roc.set_ylabel("true positive rate")
            ax_roc.set_title("ROC")
            ax_roc.legend(loc="lower right")
            ax_pr.set_xlabel("recall")
            ax_pr.set_ylabel("precision")
            ax_pr.set_title("Precision-recall")
            ax_pr.set_ylim(0, 1.02)
            fig.tight_layout()
            ''', result='''
            prevalence  0.5: ROC AUC 0.856, average precision 0.854
            prevalence  0.1: ROC AUC 0.856, average precision 0.477
            prevalence 0.01: ROC AUC 0.854, average precision 0.119
            ''', run=True, chain=True, figure='cl-roc-pr'),
        FIG('cl-roc-pr', 'Two panels. On the left, ROC curves for three prevalences, 50%, 10% and 1% positive, lie exactly on top of one another, bowing well above the grey diagonal. On the right, the precision-recall curves separate: the 50% curve stays high, near 0.8 to 0.9 for most recall values, the 10% curve is much lower, and the 1% curve stays below about 0.3 except at the very lowest recall.',
            '''The same scoring model applied to populations with 50%, 10% and 1% positives. The ROC curves (left) are
               identical, because they condition on the true class. The precision-recall curves (right) fall sharply as
               positives become rarer, because each false positive now competes with fewer true positives.'''),
        P('''The ROC curves are identical: the true and false positive rates are each computed within one class, so the
           class balance cancels out. Precision mixes the classes, so when positives are rare, even a small false positive
           rate produces many false positives relative to the few true ones. Average precision falls from 0.85 to 0.12
           while ROC AUC stays at 0.86. For a rare-event problem, the precision-recall view is the honest one: it shows
           what a reviewer would actually experience. ROC AUC is still useful for comparing rankings across populations
           with different prevalence, precisely because it ignores the balance. The Models That Survive Contact course
           returns to this with a real rare-event example.'''),
        H('Calibration'),
        P('''A classifier is calibrated if, among all cases it gives a probability of about p, close to a fraction p are
           positive. A reliability diagram checks this: sort the predictions into bins, and plot each bin's mean predicted
           probability against the observed share of positives. A calibrated model lies on the diagonal. Two scores
           summarise calibration and sharpness together: log loss, from Mathematics for ML, and the Brier score, the mean
           squared difference between the predicted probability and the 0 or 1 outcome.'''),
        F(r'\text{Brier} = \frac{1}{n}\sum_{i=1}^{n} (p_i - y_i)^2',
          ('p_i', 'the predicted probability of the positive class'),
          ('y_i', 'the outcome, 0 or 1; a lower Brier score is better, and always predicting 0.5 scores 0.25')),
        P('''Module 1 found Gaussian Naive Bayes overconfident when features are redundant. The data below have 20 features,
           12 of them redundant combinations of the 4 informative ones, so the naive independence assumption counts the
           same evidence many times.'''),
        CODE('python', '''
            from sklearn.calibration import CalibratedClassifierCV, calibration_curve
            from sklearn.datasets import make_classification
            from sklearn.linear_model import LogisticRegression
            from sklearn.metrics import brier_score_loss, log_loss
            from sklearn.model_selection import train_test_split
            from sklearn.naive_bayes import GaussianNB

            X, y_c = make_classification(n_samples=20000, n_features=20, n_informative=4, n_redundant=12,
                                         class_sep=0.8, random_state=1)
            X_tr, X_te, y_tr, y_te = train_test_split(X, y_c, test_size=0.5, random_state=0, stratify=y_c)
            models = {
                "logistic": LogisticRegression(max_iter=2000),
                "naive Bayes": GaussianNB(),
                "NB + sigmoid": CalibratedClassifierCV(GaussianNB(), method="sigmoid", cv=5),
                "NB + isotonic": CalibratedClassifierCV(GaussianNB(), method="isotonic", cv=5),
            }
            proba = {}
            for name, model in models.items():
                proba[name] = model.fit(X_tr, y_tr).predict_proba(X_te)[:, 1]
                p = proba[name]
                print(f"{name:<14} Brier {brier_score_loss(y_te, p):.4f}  log loss {log_loss(y_te, p):.4f}  "
                      f"AUC {roc_auc_score(y_te, p):.3f}  below 0.01 or above 0.99: {np.mean((p < 0.01) | (p > 0.99)):.3f}")
            ''', result='''
            logistic       Brier 0.1240  log loss 0.4429  AUC 0.878  below 0.01 or above 0.99: 0.065
            naive Bayes    Brier 0.1120  log loss 0.5234  AUC 0.926  below 0.01 or above 0.99: 0.526
            NB + sigmoid   Brier 0.1102  log loss 0.3638  AUC 0.926  below 0.01 or above 0.99: 0.000
            NB + isotonic  Brier 0.0988  log loss 0.3335  AUC 0.926  below 0.01 or above 0.99: 0.130
            ''', run=True, chain=True),
        CODE('python', '''
            fig, ax = plt.subplots(figsize=(5.6, 5))
            ax.plot([0, 1], [0, 1], color="#9CA3AF", linewidth=1, label="perfectly calibrated")
            for name, color, marker in [("naive Bayes", "#D55E00", "o"), ("NB + isotonic", "#0072B2", "s"),
                                        ("logistic", "#009E73", "^")]:
                observed, predicted = calibration_curve(y_te, proba[name], n_bins=10, strategy="quantile")
                ax.plot(predicted, observed, color=color, marker=marker, markersize=6, linewidth=2, label=name)
            ax.set_xlabel("mean predicted probability")
            ax.set_ylabel("observed share of positives")
            ax.legend(loc="upper left")
            ''', result='', run=True, chain=True, figure='cl-calibration'),
        FIG('cl-calibration', 'A reliability diagram with the grey diagonal for perfect calibration. The orange naive Bayes line departs from the diagonal: several of its bins sit at predicted probabilities between 0.94 and 1.0 while only about 78 to 98 percent of those cases are positive, and a bin predicted at about 0.36 is positive 59 percent of the time. The blue line for naive Bayes after isotonic calibration follows the diagonal closely. The green logistic line crosses the diagonal in an S-shape, below it at low predicted probabilities, above it between about 0.5 and 0.9, and falling to about 0.67 in the top bin.',
            '''Reliability diagram on test data, with ten bins of equal size. Raw naive Bayes pushes its probabilities to
               the extremes, so cases it calls nearly certain are positive less often than claimed. After isotonic
               calibration the same model lies close to the diagonal. Logistic regression is visibly miscalibrated too,
               because a single straight boundary does not suit these data.'''),
        P('''Naive Bayes ranks better than logistic regression on these data, AUC 0.926 against 0.878, because its curved
           boundary suits them, but over half its probabilities are below 1% or above 99%, and many of those confident
           predictions are wrong, which log loss punishes heavily. Calibration repairs the probabilities without changing
           the ranking: the AUC stays at exactly 0.926, while log loss falls from 0.523 to 0.334 and the Brier score from
           0.112 to 0.099. The calibrated naive Bayes is now the best model on every measure.'''),
        H('Why model families miscalibrate'),
        P('''Different model families miss calibration in characteristic ways, and knowing the pattern tells you what to
           expect before you plot anything. Logistic regression minimises log loss directly, so when its form is roughly
           right it tends to be well calibrated; its errors come from a wrong functional form, such as a missing curve or
           interaction. The green line above is an example: make_classification builds each class from several clusters,
           which no single straight boundary separates well, and the misfit shows up as an S-shaped reliability curve. Naive Bayes counts correlated evidence repeatedly and pushes
           probabilities towards 0 and 1. Support vector machines produce a distance from the boundary, not a
           probability; scikit-learn's SVC(probability=True) fits a sigmoid on internal cross-validation folds, which
           is slow and can even disagree with the decision function about which class to predict. Random forests average many
           trees, and averages rarely reach the extremes, so their probabilities are often pulled away from 0 and 1,
           an S-shaped curve below the diagonal at the top and above it at the bottom. Gradient boosting trained for
           many rounds with a high learning rate can become overconfident. None of these is a fixed law, which is why
           the reliability diagram is drawn on held-out data every time, but the patterns tell you which calibration
           method is likely to help: a sigmoid fixes the symmetric S-shapes, isotonic fixes everything else when there
           are enough data.'''),
        H('Sigmoid or isotonic?'),
        P('''CalibratedClassifierCV fits a mapping from the model's scores to calibrated probabilities. With cv=5 it trains
           the model on four fifths of the training data and fits the mapping on the remaining fifth, five times, so the
           mapping is never learned from data the model has already memorised. The sigmoid method, also called Platt
           scaling, fits a logistic curve with two parameters: it needs little data but can only correct distortions of
           that S-shaped kind. The isotonic method fits any non-decreasing step function: it can correct any monotone
           distortion but needs more data, as a rule of thumb at least a thousand calibration cases, and can overfit
           small samples. Here, with 10,000 training cases, isotonic wins clearly; sigmoid removes the extreme
           probabilities but cannot straighten the curve. Never calibrate on the test set, and never fit the calibration
           mapping on the same data the model was trained on.'''),
        H('Comparing two models fairly'),
        P('''Two models evaluated on the same test set make correlated errors, so their AUCs or Brier scores should be
           compared with a paired method. The simplest is the paired bootstrap: resample test cases with replacement,
           compute both models' scores on each resample, and look at the distribution of the difference. If the 95%
           interval for the difference in AUC includes zero, the test set cannot tell the models apart, whatever the
           headline numbers say. Here the naive Bayes and logistic models differ by almost 0.05 in AUC on 10,000 test cases,
           a gap far larger than its uncertainty; a difference of 0.005 on a few hundred cases would mean nothing.
           When the choice matters, decide which metric will settle it before running the comparison.'''),
        H('Calibration drifts'),
        P('''A model calibrated today will not stay calibrated if the world changes. If fraud becomes twice as common, the
           ranking may still be good, so ROC AUC barely moves, but every probability is now too low. Changes in
           prevalence are the most common cause; changes in how features are recorded are another. Monitoring the mean
           predicted probability against the observed rate, month by month, catches the first kind cheaply, and the
           calibration mapping can be refitted on recent labelled data without retraining the model. Models That Survive
           Contact and the MLOps course develop monitoring in full; the point here is that calibration is a property of
           a model and a population together, not of the model alone.'''),
        H('Thresholds come last'),
        P('''With well-ranked, calibrated probabilities, choosing a threshold becomes a decision about costs and capacity
           rather than a technical question: flag a case when the expected cost of not acting exceeds the cost of acting.
           Models That Survive Contact develops this in full, including scikit-learn's TunedThresholdClassifierCV. The
           order matters: first get a good ranking, then calibrate, then choose the threshold for the decision.'''),
        H('Common mistakes'),
        LIST(
            'Reporting ROC AUC alone for a rare-event problem, where precision is what users experience.',
            'Comparing average precision across datasets with different prevalence.',
            'Treating high AUC as evidence of good probabilities.',
            'Calibrating on the training data or on the test set.',
            'Using isotonic calibration with only a few hundred cases.',
        ),
        EX('ex1', 'AUC by counting pairs',
           'Confirm that AUC is the share of correctly ordered positive-negative pairs.',
           '''For y = [1, 0, 1, 0, 1, 0] and scores [0.9, 0.8, 0.7, 0.3, 0.6, 0.2], compare every positive score with every
              negative score, print the share of pairs where the positive is higher, rounded to three decimals, and
              roc_auc_score rounded to three decimals.''',
           solution='''
            import numpy as np
            from sklearn.metrics import roc_auc_score

            y = np.array([1, 0, 1, 0, 1, 0])
            score = np.array([0.9, 0.8, 0.7, 0.3, 0.6, 0.2])
            positives, negatives = score[y == 1], score[y == 0]
            print(np.mean(positives[:, None] > negatives[None, :]).round(3), round(roc_auc_score(y, score), 3))
            ''',
           expected='''
            0.778 0.778
            ''',
           hint='Broadcasting a column against a row compares every pair at once.',
           hints=['There are 3 × 3 = 9 pairs.'],
           checks=['positives[:, None] > negatives[None, :]', 'roc_auc_score'],
           starter='''
            import numpy as np
            from sklearn.metrics import roc_auc_score

            y = np.array([1, 0, 1, 0, 1, 0])
            score = np.array([0.9, 0.8, 0.7, 0.3, 0.6, 0.2])
            ''',
           explanation='''Seven of the nine pairs are ordered correctly; the negative scored 0.8 outranks the positives at
              0.7 and 0.6. The share, 7/9, is the AUC.'''),
        EX('ex2', 'The Brier score',
           'Compute the Brier score by hand.',
           '''For predicted probabilities [0.9, 0.2, 0.6, 0.1] and outcomes [1, 0, 0, 0], compute the mean squared difference
              by hand and with brier_score_loss, and print both rounded to four decimals.''',
           solution='''
            import numpy as np
            from sklearn.metrics import brier_score_loss

            p = np.array([0.9, 0.2, 0.6, 0.1])
            y = np.array([1, 0, 0, 0])
            print(round(np.mean((p - y) ** 2), 4), round(brier_score_loss(y, p), 4))
            ''',
           expected='''
            0.105 0.105
            ''',
           hint='Square the difference between each probability and its 0 or 1 outcome.',
           hints=['brier_score_loss takes the true labels first.'],
           checks=['np.mean((p - y) ** 2)', 'brier_score_loss(y, p)'],
           starter='''
            import numpy as np
            from sklearn.metrics import brier_score_loss

            p = np.array([0.9, 0.2, 0.6, 0.1])
            y = np.array([1, 0, 0, 0])
            ''',
           explanation='''The third case, a negative given 0.6, contributes 0.36 of the 0.42 total: confident mistakes
              dominate the Brier score, though less severely than they dominate log loss.'''),
        SUMMARY(
            'An ROC curve plots true against false positive rates across thresholds; AUC is the probability that a positive outranks a negative.',
            'ROC curves ignore prevalence; precision-recall curves and average precision fall as positives become rarer.',
            'Calibration asks whether predicted probabilities match observed frequencies; check it with a reliability diagram.',
            'Brier score and log loss reward calibrated, sharp probabilities; calibration leaves the ranking and AUC unchanged.',
            'CalibratedClassifierCV fits sigmoid or isotonic mappings on held-out folds; isotonic needs more data.',
        ),
    ])

L9 = lesson(
    'cl-l9', 'Imbalanced Classes in Depth', 'cl-m3',
    objectives=[
        'Explain what class imbalance does to a classifier and why the real difficulty is few positive examples',
        'Show that class weights mainly shift the intercept, distort probabilities, and can be undone by a prior correction',
        'Show that moving the threshold achieves the same flags as reweighting for a well-specified model',
        'Resample only inside the training data, and recognise the leak caused by resampling before splitting',
    ],
    prerequisites=[
        'Lessons 7 and 8 of this course',
        'Lesson 1 of this course: logistic regression',
    ],
    references=[
        ('sklearn-linear', '1.1.11 Logistic regression: class_weight'),
        ('sklearn-metrics', '3.4.4 Classification metrics: average precision'),
        ('sklearn-cv', '3.1.2.2 Stratified k-fold'),
        ('isl', 'Section 4.4, Generative models and the role of prior probabilities'),
    ],
    blocks=[
        P('''Fraud, disease, equipment failure, loan default: the cases that matter most are often the rarest. Rare
           positives cause three separate problems that are often confused. First, a model's probabilities are
           correct but rarely exceed 0.5, so the default threshold almost never flags anything. Second, accuracy and ROC
           AUC flatter the model, as lessons 7 and 8 showed. Third, there are few positive examples to learn from and to
           evaluate on, so estimates are noisy. Popular remedies, class weights and resampling, address the first problem
           and are often mistaken for fixes to the third. This lesson takes them apart on simulated mobile-money
           transfers, shows what they really change, and shows the most damaging mistake in this area: resampling before
           splitting.'''),
        H('A rare-event dataset'),
        P('''The data are 20,000 synthetic transfers with six standardised features, generated from a known logistic model
           so that we can check every claim against the truth. About 2.6% are fraudulent.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.linear_model import LogisticRegression
            from sklearn.metrics import average_precision_score, log_loss, precision_score, recall_score, roc_auc_score
            from sklearn.model_selection import train_test_split

            rng = np.random.default_rng(430)
            n = 20_000
            X = rng.normal(size=(n, 6))
            z = -5.0 + X @ np.array([1.2, -0.9, 0.7, 0.0, 0.5, 0.0])
            y = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
            X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)
            print(f"fraud rate {y.mean():.4f}; positives in training {y_tr.sum()}, in test {y_te.sum()}")

            plain = LogisticRegression(max_iter=2000).fit(X_tr, y_tr)
            weighted = LogisticRegression(max_iter=2000, class_weight="balanced").fit(X_tr, y_tr)
            for name, model in [("plain", plain), ("balanced", weighted)]:
                p = model.predict_proba(X_te)[:, 1]
                print(f"{name:<9} coefficients {np.round(model.coef_[0], 2)}, intercept {model.intercept_[0]:.2f}")
                print(f"          mean probability {p.mean():.4f}, AUC {roc_auc_score(y_te, p):.3f}, "
                      f"average precision {average_precision_score(y_te, p):.3f}, log loss {log_loss(y_te, p):.4f}")
                print(f"          at threshold 0.5: recall {recall_score(y_te, p >= 0.5):.3f}, "
                      f"precision {precision_score(y_te, p >= 0.5):.3f}")
            ''', result='''
            fraud rate 0.0256; positives in training 358, in test 154
            plain     coefficients [ 1.18 -0.82  0.76 -0.05  0.44  0.11], intercept -4.86
                      mean probability 0.0268, AUC 0.878, average precision 0.232, log loss 0.0893
                      at threshold 0.5: recall 0.071, precision 0.579
            balanced  coefficients [ 1.17 -0.88  0.73 -0.1   0.44  0.07], intercept -1.25
                      mean probability 0.3047, AUC 0.877, average precision 0.234, log loss 0.4582
                      at threshold 0.5: recall 0.786, precision 0.085
            ''', run=True, chain=True),
        P('''Read the comparison carefully. The plain model's probabilities average 0.0268, matching the true fraud rate of
           0.0256: it is calibrated. At the 0.5 threshold it catches only 7% of fraud, not because it ranks badly, but
           because few transfers have a fraud probability above 50%. The balanced model catches 79% at 0.5. Yet its
           coefficients are almost the same, its AUC and average precision are the same, and only the intercept has
           moved, from -4.86 to -1.25. Its probabilities now average 0.30, more than ten times the real fraud rate, and its
           log loss is five times worse. Class weights did not teach the model anything new about fraud; they moved its
           probabilities, and with them the effective threshold.'''),
        H('What class weights do'),
        P('''With class_weight="balanced", each positive case counts n / (2 n1) times and each negative n / (2 n0) times in
           the log loss, so the two classes carry equal total weight. For logistic regression the best fit under the new
           weights has almost the same slopes and an intercept raised by about the log of the weight ratio, n0 / n1, here
           log(13,642 / 358), about 3.6: -4.86 + 3.6 is close to -1.25. In other words, the weighted model behaves as if
           fraud were about 38 times more common than it is.'''),
        F(r'\frac{p_{\text{true}}}{1 - p_{\text{true}}} = \frac{p_{\text{w}}}{1 - p_{\text{w}}} \cdot \frac{w_0}{w_1} = \frac{p_{\text{w}}}{1 - p_{\text{w}}} \cdot \frac{n_1}{n_0}',
          (r'p_{\text{w}}', 'the probability from the weighted model'),
          (r'w_0, w_1', 'the class weights; for balanced weights their ratio is n1 / n0'),
          (r'n_1, n_0', 'the numbers of positive and negative training cases')),
        CODE('python', '''
            p_w = weighted.predict_proba(X_te)[:, 1]
            p_plain = plain.predict_proba(X_te)[:, 1]
            n1, n0 = y_tr.sum(), len(y_tr) - y_tr.sum()
            odds = p_w / (1 - p_w) * (n1 / n0)
            p_corrected = odds / (1 + odds)
            print(f"after correction: mean probability {p_corrected.mean():.4f}, log loss {log_loss(y_te, p_corrected):.4f}, "
                  f"largest difference from the plain model {np.max(np.abs(p_corrected - p_plain)):.3f}")
            ''', result='''
            after correction: mean probability 0.0267, log loss 0.0894, largest difference from the plain model 0.067
            ''', run=True, chain=True),
        P('''Multiplying the odds by n1 / n0 undoes the weighting: the corrected probabilities average 0.0267 and their log
           loss, 0.0894, matches the plain model's. The same correction applies after undersampling negatives or
           oversampling positives, with the sampling ratio in place of the weight ratio. If you use weights or resampling
           and also need probabilities, apply it, or recalibrate as in lesson 8.'''),
        H('Moving the threshold does the same job'),
        CODE('python', '''
            k = np.sum(p_w >= 0.5)                          # how many transfers the balanced model flags
            threshold = np.sort(p_plain)[::-1][k - 1]       # the plain-model threshold that flags the same number
            print(f"flagged {k}; plain model at threshold {threshold:.4f}: recall {recall_score(y_te, p_plain >= threshold):.3f}, "
                  f"precision {precision_score(y_te, p_plain >= threshold):.3f}")
            ''', result='''
            flagged 1429; plain model at threshold 0.0258: recall 0.792, precision 0.085
            ''', run=True, chain=True),
        P('''The plain model with a threshold of 0.0258 flags the same 1,429 transfers and achieves the same recall and
           precision as the weighted model at 0.5. For a well-specified model, reweighting and moving the threshold are two
           routes to the same flags; the second keeps calibrated probabilities. That is why the advice of lesson 8 is to
           build a good ranking, keep honest probabilities, and choose the threshold from the decision. Weights can still
           help when the model is misspecified or heavily regularised, since they change which errors the fitting process
           cares about most, and they are worth comparing on a proper validation set, but they are not magic.'''),
        H('Resampling, and the leak it invites'),
        P('''Resampling changes the training data instead of the loss. Random undersampling discards negatives; random
           oversampling duplicates positives; SMOTE creates synthetic positives by interpolating between a positive and
           one of its nearest positive neighbours, a point 40% of the way from (1, 2) to (2, 3.5) being (1.4, 2.6). The
           open-source imbalanced-learn library implements these with pipelines that resample only during fitting. The
           critical rule is that resampling must happen after the split, inside the training data only. The next
           experiment uses a second synthetic dataset with a more clustered structure, where a random forest is the
           natural model, and breaks the rule deliberately.'''),
        CODE('python', '''
            from sklearn.datasets import make_classification
            from sklearn.ensemble import RandomForestClassifier

            Xc, yc = make_classification(n_samples=20000, n_features=10, n_informative=5, n_redundant=2, weights=[0.98],
                                         flip_y=0, class_sep=0.9, random_state=11)
            rng = np.random.default_rng(420)
            positives = np.flatnonzero(yc == 1)
            copies = rng.choice(positives, size=len(yc) - 2 * len(positives), replace=True)
            X_over, y_over = np.vstack([Xc, Xc[copies]]), np.r_[yc, yc[copies]]
            Xo_tr, Xo_te, yo_tr, yo_te = train_test_split(X_over, y_over, test_size=0.3, random_state=0, stratify=y_over)
            leaky = RandomForestClassifier(200, random_state=0, n_jobs=-1).fit(Xo_tr, yo_tr)
            print(f"oversample, then split: recall {recall_score(yo_te, leaky.predict(Xo_te)):.3f}, "
                  f"precision {precision_score(yo_te, leaky.predict(Xo_te)):.3f}")

            Xc_tr, Xc_te, yc_tr, yc_te = train_test_split(Xc, yc, test_size=0.3, random_state=0, stratify=yc)
            pos_tr = np.flatnonzero(yc_tr == 1)
            copies_tr = rng.choice(pos_tr, size=len(yc_tr) - 2 * len(pos_tr), replace=True)
            honest = RandomForestClassifier(200, random_state=0, n_jobs=-1).fit(
                np.vstack([Xc_tr, Xc_tr[copies_tr]]), np.r_[yc_tr, yc_tr[copies_tr]])
            unchanged = RandomForestClassifier(200, random_state=0, n_jobs=-1).fit(Xc_tr, yc_tr)
            for name, model in [("split, then oversample", honest), ("no resampling", unchanged)]:
                pred = model.predict(Xc_te)
                print(f"{name}: recall {recall_score(yc_te, pred):.3f}, precision {precision_score(yc_te, pred):.3f}, "
                      f"average precision {average_precision_score(yc_te, model.predict_proba(Xc_te)[:, 1]):.3f}")
            ''', result='''
            oversample, then split: recall 1.000, precision 0.999
            split, then oversample: recall 0.525, precision 0.940, average precision 0.843
            no resampling: recall 0.525, precision 0.984, average precision 0.803
            ''', run=True, chain=True),
        P('''Oversampling before the split produces a near-perfect score, recall 1.000 and precision 0.999, which is pure
           fiction: copies of the same fraudulent transfer land in both the training and the test set, and the forest
           simply recognises them. Done properly, oversampling inside the training data gives recall 0.525 at the 0.5
           threshold, the same as no resampling at all, with slightly lower precision. The ranking improves modestly:
           average precision rises from 0.803 to 0.843. That gain is worth confirming with repeated cross-validation before
           relying on it, and it is a nudge, not a transformation. The same leak occurs inside
           cross-validation if resampling is applied before the folds are made, which is why it must sit inside the
           pipeline that each fold fits. Nothing computed on the leaky test set can be trusted, however it is
           summarised.'''),
        H('Undersampling, ensembles and SMOTE'),
        P('''Random undersampling has one real advantage: with tens of millions of negatives, keeping a random tenth of them
           makes training ten times faster while losing little, because the information about the rare class is
           untouched. The prior correction then restores the probabilities, with the sampling ratio as the factor. Its
           cost is discarded information about negatives, which matters more when negatives are scarce or varied.
           Ensembles soften that cost: each member is trained on all the positives and a different random subset of
           negatives, and their predictions are averaged. The imbalanced-learn library offers this as, for example,
           BalancedRandomForestClassifier, which undersamples inside each bootstrap sample.'''),
        P('''SMOTE deserves a sober description. It fills the space between nearby positives with synthetic points, which
           can help a model whose boundary is too tight around a handful of examples. It also has clear limits. The
           synthetic points are plausible only if the space between two positives is itself positive, which fails for
           categorical codes and for clusters separated by negatives. It distorts probabilities exactly as oversampling
           does. And for flexible models with a tuned threshold, the ranking often improves little, as the duplication
           experiment above suggests. Treat it as one candidate among several, evaluated honestly inside the folds,
           not as a default step.'''),
        H('Weights in tree ensembles'),
        P('''The same ideas carry over to the models of module 2. RandomForestClassifier accepts class_weight="balanced",
           and class_weight="balanced_subsample", which recomputes the weights within each bootstrap sample.
           HistGradientBoostingClassifier also accepts class_weight. XGBoost's scale_pos_weight multiplies the weight of
           every positive, and its documentation suggests the ratio of negatives to positives as a starting point. In each
           case the effect is the same as for logistic regression: the trees pay more attention to positives, the
           ranking changes a little if at all, and the probabilities move upwards. Tree ensembles are less
           well-specified than the simulated logistic model, so weights do sometimes improve their ranking; only a
           validation comparison can say.'''),
        H('When the sample is not the population'),
        P('''Sometimes the imbalance in the training data is not the imbalance of the real world. A hospital study may
           collect every patient with a rare disease and an equal number without it; a fraud team may label every
           confirmed fraud but only a sample of normal transfers. This case-control design is efficient, but a model
           trained on it predicts as if the disease or fraud were common. The odds correction applies again, with the
           sampling fractions in place of the weights: multiply the predicted odds by the ratio of the real-world
           prevalence odds to the training-sample odds. Ignoring this step is a common reason why a model with excellent
           AUC produces risk estimates that alarm everyone when deployed.'''),
        H('Few positives, wide uncertainty'),
        CODE('python', '''
            from sklearn.model_selection import StratifiedKFold, cross_val_score

            folds = cross_val_score(LogisticRegression(max_iter=2000), X_tr, y_tr,
                                    cv=StratifiedKFold(5, shuffle=True, random_state=0), scoring="average_precision")
            print(f"average precision per fold {np.round(folds, 3)}, mean {folds.mean():.3f}, sd {folds.std():.3f}")
            ''', result='''
            average precision per fold [0.189 0.279 0.236 0.307 0.259], mean 0.254, sd 0.040
            ''', run=True, chain=True),
        P('''With 358 positives in training, each validation fold holds about 72, and average precision ranges from 0.19 to
           0.31 across folds. Always stratify, so that every fold gets its share of positives; use repeated
           cross-validation when positives are scarce; and treat small differences between models with suspicion. The
           lasting remedy for few positives is more positives: more labelled data, longer collection periods, or labels
           from related problems. No reweighting creates information.'''),
        P('''When labelling is expensive, spend it where it teaches the model most. Reviewing the cases the current model
           ranks highest finds positives quickly; reviewing a random sample keeps an unbiased estimate of the true rate
           and of recall; reviewing cases near the threshold, where the model is least sure, sharpens the boundary. A
           sensible labelling budget uses all three, and records which route each label came from, so that evaluation
           can correct for the cases that were chosen deliberately.'''),
        H('A practical recipe'),
        LIST(
            'Split first, stratified by class; keep the test set untouched.',
            'Evaluate with average precision, recall at a fixed capacity or cost-based measures, never accuracy alone.',
            'Start with the plain model and a threshold chosen for the decision on validation data.',
            'Try class weights or resampling as candidates, always inside the training folds, and keep them only if validation results improve.',
            'If you reweight or resample and need probabilities, apply the prior correction or recalibrate.',
            'Report intervals: few positives mean wide uncertainty.',
        ),
        H('Common mistakes'),
        LIST(
            'Resampling or generating synthetic positives before splitting the data.',
            'Treating class weights as a cure for poor ranking rather than a shift in probabilities.',
            'Reporting probabilities from a reweighted model as real risks.',
            'Splitting without stratification when positives are rare.',
            'Concluding one method is better from differences smaller than the fold-to-fold spread.',
        ),
        EX('ex1', 'The prior correction',
           'Turn a weighted model\'s probability back into a real risk.',
           '''A model trained with balanced class weights on 100 positives and 900 negatives predicts 0.6 for a case. Multiply its
              odds by n1 / n0 and convert back to a probability. Print the result rounded to four decimals.''',
           solution='''
            p_weighted = 0.6
            n1, n0 = 100, 900
            odds = p_weighted / (1 - p_weighted) * n1 / n0
            print(round(odds / (1 + odds), 4))
            ''',
           expected='''
            0.1429
            ''',
           hint='Odds are p / (1 - p); a probability is odds / (1 + odds).',
           hints=['The weighting made positives count nine times more, so the odds must be divided by 9.'],
           checks=['p_weighted / (1 - p_weighted)', 'n1 / n0', 'odds / (1 + odds)'],
           starter='''
            p_weighted = 0.6
            n1, n0 = 100, 900
            ''',
           explanation='''A weighted probability of 0.6 corresponds to a real risk of about 14%, still well above the 10% base
              rate, but far from the 60% the raw output suggests.'''),
        EX('ex2', 'Oversample the training data only',
           'Balance the classes after the split, never before.',
           '''The starter splits a rare-event dataset. Duplicate randomly chosen positive training rows (with
              np.random.default_rng(1).choice, replace=True) until the training classes are equal in size, without
              touching the test set. Print the class counts of the original training labels, the oversampled training
              labels and the test labels with np.bincount.''',
           solution='''
            import numpy as np
            from sklearn.model_selection import train_test_split

            rng = np.random.default_rng(430)
            n = 20_000
            X = rng.normal(size=(n, 6))
            z = -5.0 + X @ np.array([1.2, -0.9, 0.7, 0.0, 0.5, 0.0])
            y = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
            X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)
            pos_tr = np.flatnonzero(y_tr == 1)
            extra = np.random.default_rng(1).choice(pos_tr, size=(y_tr == 0).sum() - len(pos_tr), replace=True)
            X_bal, y_bal = np.vstack([X_tr, X_tr[extra]]), np.r_[y_tr, y_tr[extra]]
            print(np.bincount(y_tr), np.bincount(y_bal), np.bincount(y_te))
            ''',
           expected='''
            [13642   358] [13642 13642] [5846  154]
            ''',
           hint='The number of copies needed is the number of negatives minus the number of positives.',
           hints=['Index the training arrays with the chosen positions; leave X_te and y_te alone.'],
           checks=['np.random.default_rng(1).choice', 'np.bincount(y_te)'],
           starter='''
            import numpy as np
            from sklearn.model_selection import train_test_split

            rng = np.random.default_rng(430)
            n = 20_000
            X = rng.normal(size=(n, 6))
            z = -5.0 + X @ np.array([1.2, -0.9, 0.7, 0.0, 0.5, 0.0])
            y = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
            X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)
            ''',
           explanation='''The training set is balanced at 13,642 each, while the test set keeps the real 2.6% fraud rate, so
              test metrics still describe the population the model will face.'''),
        SUMMARY(
            'Rare positives mean probabilities rarely exceed 0.5, flattering metrics, and few examples to learn from.',
            'Class weights mostly shift the intercept and inflate probabilities; the odds correction n1 / n0 undoes it.',
            'For a well-specified model, moving the threshold produces the same flags while keeping honest probabilities.',
            'Resample only inside the training data; resampling before the split produces fictional scores.',
            'Few positives make every estimate noisy: stratify, repeat cross-validation and report intervals.',
        ),
    ])

LESSONS = [L7, L8, L9]

QUIZ = quiz('cl-m3-quiz', 'Module 3 quiz: Judging classifiers', 'cl-m3', difficulty='Intermediate', minutes=12, questions=[
    Q('math', 'A model has TP = 30, FP = 10, FN = 30 and TN = 930. What are its precision and recall?',
      ['Precision 0.75, recall 0.50', 'Precision 0.50, recall 0.75', 'Precision 0.75, recall 0.75', 'Precision 0.96, recall 0.50'], 0,
      '''Precision = 30/40 = 0.75; recall = 30/60 = 0.50.''',
      ('sklearn-metrics', 'Precision, recall and F-measures')),
    Q('mcq', 'A model never predicts the positive class on data with 2% positives. Which metric still looks good?',
      ['MCC', 'Balanced accuracy', 'Accuracy', 'F1'], 2,
      '''Accuracy is 0.98; MCC, F1 and recall are 0 and balanced accuracy is 0.5.''',
      ('sklearn-metrics', 'Balanced accuracy')),
    Q('scenario', 'Four land-cover classes all matter, and one small class performs badly. Which average F1 best reveals the problem?',
      ['Micro', 'Weighted', 'Macro', 'Accuracy'], 2,
      '''Macro averaging gives every class equal weight, so a failing small class pulls the score down.''',
      ('sklearn-metrics', 'Multiclass and multilabel classification')),
    Q('true-false', 'True or false: ROC AUC is the probability that a randomly chosen positive is scored higher than a randomly chosen negative.',
      ['True', 'False'], 0,
      '''That is the ranking interpretation of AUC, equivalent to the Mann-Whitney statistic.''',
      ('esl', 'Section 9.2.5')),
    Q('scenario', 'The same model is deployed where positives are 1% instead of 10%. What happens to ROC AUC and average precision?',
      ['Both fall', 'ROC AUC stays about the same; average precision falls', 'ROC AUC falls; average precision stays the same', 'Both stay the same'], 1,
      '''ROC rates condition on the true class; precision mixes the classes and drops as positives become rarer.''',
      ('sklearn-metrics', 'Average precision')),
    Q('mcq', 'What does calibration with CalibratedClassifierCV change?',
      ['The ranking of cases', 'The mapping from scores to probabilities, leaving the ranking unchanged', 'The features', 'The class balance'], 1,
      '''A monotone mapping changes probabilities but not order, so AUC is unchanged.''',
      ('sklearn-calibration', 'Probability calibration')),
    Q('code-output', 'What does this print?',
      ['0.25', '0.5', '0.125', '0.0'], 0,
      '''(0.5 - 1)^2 and (0.5 - 0)^2 are both 0.25, so the mean is 0.25.''',
      ('sklearn-calibration', 'Brier score'),
      code='''
        import numpy as np
        p = np.array([0.5, 0.5])
        y = np.array([1, 0])
        print(np.mean((p - y) ** 2))
        '''),
    Q('scenario', '''A logistic model trained with class_weight="balanced" on 2% positives predicts probabilities averaging 0.30.
       What is the best explanation?''',
      ['The model is wrong', 'Weighting shifted the intercept, inflating probabilities; correct the odds by n1/n0 or recalibrate',
       'The test set is leaked', 'Fraud has increased'], 1,
      '''Balanced weights make the model behave as if positives were far more common.''',
      ('sklearn-linear', 'class_weight')),
    Q('find-the-bug', 'This evaluation reports recall 1.0 and precision 0.999. What is wrong?',
      ['Random forests always score this well', 'Positives were duplicated before splitting, so copies of the same case are in both train and test',
       'stratify should be removed', 'The test size is too small'], 1,
      '''Resampling before the split leaks duplicated cases into the test set.''',
      ('sklearn-cv', 'Data leakage'),
      code='''
        X_over, y_over = oversample(X, y)
        X_tr, X_te, y_tr, y_te = train_test_split(X_over, y_over, stratify=y_over)
        model.fit(X_tr, y_tr)
        '''),
    Q('multiple-answer', '''Which statements are true? (1) MCC uses all four cells of the confusion matrix. (2) Isotonic
       calibration needs more data than sigmoid calibration. (3) Class weights create new information about the rare class.
       (4) Few positives make metric estimates noisy.''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''Weights change how errors are counted; they add no information.''',
      ('sklearn-calibration', 'Probability calibration')),
])

FINAL = quiz('cl-final', 'Final quiz: Classification in Depth', 'cl-m3', difficulty='Intermediate', minutes=25, questions=[
    Q('mcq', 'In logistic regression, what does exp(coefficient) represent?',
      ['The change in probability per unit', 'The odds ratio per unit change, other variables fixed', 'The p-value', 'The predicted class'], 1,
      '''Exponentiating a log-odds coefficient gives an odds ratio.''',
      ('isl', 'Section 4.3')),
    Q('scenario', 'Unregularised logistic regression fails to converge and its coefficients grow huge. What should you suspect first?',
      ['Too few iterations only', 'Perfect separation, often caused by a leaked feature', 'Unscaled target', 'Too many rows'], 1,
      '''When a feature separates the classes perfectly, the likelihood keeps improving as coefficients grow.''',
      ('sklearn-linear', 'Logistic regression')),
    Q('mcq', 'Which classifier makes predictions by majority vote of the most similar training cases?',
      ['Naive Bayes', 'k-nearest neighbours', 'SVM', 'Logistic regression'], 1,
      '''kNN stores the training data and votes among the k nearest.''',
      ('sklearn-neighbors', 'Nearest neighbors classification')),
    Q('true-false', 'True or false: Naive Bayes probabilities are usually well calibrated when features are strongly correlated.',
      ['True', 'False'], 1,
      '''Correlated features are counted as independent evidence, making the probabilities overconfident.''',
      ('sklearn-nb', 'Naive Bayes')),
    Q('mcq', 'What are the support vectors of an SVM?',
      ['All training points', 'The points on or inside the margin, which alone determine the boundary', 'The misclassified test points', 'The kernel parameters'], 1,
      '''Points beyond the margin have zero weight in the solution.''',
      ('sklearn-svm', 'Support vector machines')),
    Q('scenario', 'An RBF SVM with C = 100 and gamma = 10 has the highest training accuracy and the lowest cross-validated accuracy in a grid. Why?',
      ['Underfitting', 'Overfitting: narrow kernels and a high price on errors fit the noise', 'A scaling bug', 'Too few support vectors'], 1,
      '''Large gamma and large C together let the boundary wrap around noisy points.''',
      ('sklearn-svm', 'RBF kernel parameters')),
    Q('mcq', 'Why do random forests restrict each split to a random subset of features?',
      ['To speed up prediction', 'To decorrelate the trees so that averaging removes more variance', 'To remove irrelevant features', 'To prevent extrapolation'], 1,
      '''The variance of an average of correlated trees is limited by their correlation.''',
      ('esl', 'Chapter 15')),
    Q('scenario', 'Which importance measure should you trust when a dataset contains a customer ID column?',
      ['Impurity-based importance on training data', 'Permutation importance on held-out data', 'XGBoost weight importance', 'The order of columns'], 1,
      '''Impurity importance favours high-cardinality columns such as identifiers.''',
      ('sklearn-permutation', 'Permutation feature importance')),
    Q('mcq', 'In gradient boosting, what happens if the learning rate is lowered?',
      ['Fewer trees are needed', 'More trees are needed, and the model is less sensitive to the stopping point', 'Trees get deeper', 'Overfitting becomes impossible'], 1,
      '''Smaller steps need more of them but overshoot less.''',
      ('sklearn-ensemble', 'Gradient-boosted trees')),
    Q('math', 'An XGBoost leaf has G = -3 and H = 2. What is the optimal leaf value with lambda = 1?',
      ['1.0', '1.5', '-1.0', '3.0'], 0,
      '''w* = -G / (H + lambda) = 3 / 3 = 1.0.''',
      ('xgboost-paper', 'Section 2.2')),
    Q('scenario', 'Where should the eval_set for XGBoost early stopping come from?',
      ['The test set', 'A validation split carved from the training data', 'The full dataset', 'A random sample of test and training data'], 1,
      '''The test set must stay untouched until the final evaluation.''',
      ('xgboost-docs', 'Early stopping')),
    Q('math', 'A fraud model flags 300 transfers, 150 of them fraud, out of 200 frauds in total. What is its F1?',
      ['0.60', '0.50', '0.75', '0.67'], 0,
      '''Precision 0.5 and recall 0.75 give F1 = 2 × 0.375 / 1.25 = 0.6.''',
      ('sklearn-metrics', 'F-measures')),
    Q('scenario', 'Positives are 1% of cases and reviewers can check 100 cases a day. Which evaluation is most useful?',
      ['Accuracy', 'ROC AUC alone', 'Precision among the top 100 and recall at that capacity', 'Micro F1'], 2,
      '''Capacity-based precision and recall reflect what the reviewers will actually experience.''',
      ('sklearn-metrics', 'Precision and recall')),
    Q('mcq', 'What does a reliability diagram show?',
      ['Feature importance', 'Mean predicted probability against the observed share of positives in bins', 'The ROC curve', 'Training loss over time'], 1,
      '''A calibrated model lies on the diagonal.''',
      ('sklearn-calibration', 'Calibration curves')),
    Q('scenario', 'You oversample the positive class and want honest probabilities from the resulting model. What should you do?',
      ['Nothing', 'Apply the odds correction for the sampling ratio, or recalibrate on untouched data', 'Oversample the test set too', 'Raise the threshold to 0.9'], 1,
      '''Resampling inflates probabilities just as class weights do.''',
      ('sklearn-calibration', 'Probability calibration')),
    Q('multiple-answer', '''Which statements are true? (1) Scaling matters for kNN and SVMs but not for tree ensembles.
       (2) Adding trees to a random forest causes overfitting. (3) Calibration does not change ROC AUC. (4) Moving the
       threshold can achieve the same flags as class weights for a well-specified model.''',
      ['1, 3 and 4', '1 and 2', '2 and 3', 'All four'], 0,
      '''Extra trees refine an average and do not cause overfitting.''',
      ('esl', 'Chapter 15')),
])
