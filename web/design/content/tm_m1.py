"""Training Your First Model, module 1: Preparing your data.

Rewrites the hand-written stubs tm-l1, tm-l2 and tm-l3 with the same ids.
"""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, Q, lesson, quiz

M = ('m1', 'Preparing Your Data')

L1 = lesson(
    'tm-l1', 'The ML Workflow and the Kinds of Learning', 'm1',
    objectives=[
        'Name the stages of a machine learning project, from the question to a monitored model',
        'Say whether a problem is supervised (regression or classification), unsupervised or semi-supervised from the data you actually have',
        'Build a baseline before any model and explain why a model that cannot beat it is worthless',
        'Use the words feature, label, training set and prediction precisely',
    ],
    prerequisites=[
        'Core ML Algorithms: what regression, classification and a decision tree are',
        'Data Cleaning with Pandas: loading and inspecting a DataFrame',
        'Python Foundations: functions, lists and dictionaries',
    ],
    references=[
        ('isl', 'Chapter 2, What Is Statistical Learning? (supervised versus unsupervised learning)'),
        ('sklearn-semi', '1.14 Semi-supervised learning: self-training'),
        ('sklearn-metrics', 'Dummy estimators'),
        ('google-rules-ml', 'Before Machine Learning, Rules #1 to #3'),
        ('sklearn-toy', 'Breast cancer and wine recognition datasets'),
    ],
    blocks=[
        P('''Machine learning is a way of writing a program from examples instead of rules. You do not tell the
           computer how to recognise a malignant tumour or a late delivery; you show it many past cases with the
           answers attached, and an algorithm finds a rule that reproduces those answers. Whether that rule is any
           good on the next case is a separate question, and most of this course is about answering it honestly.'''),
        P('''Beginners tend to think the algorithm is the hard part. It rarely is. Projects fail because the question
           was framed badly, because the data available at training time is not available when the model is used,
           or because the evaluation flattered the model. The algorithm is one step in a workflow, and this lesson
           lays the whole workflow out before the rest of the course fills in each step.'''),
        H('The vocabulary'),
        P('''Every supervised dataset is a table. Each row is one example: one patient, one order, one house. Each
           column you give the model is a feature, and the column you want it to predict is the label or target.
           By convention the features are called X (a table, so a capital letter) and the label y (one column).
           Training means running an algorithm on X and y to produce a fitted model; predicting means giving the
           fitted model new rows of X and getting values of y back.'''),
        TABLE(['Term', 'Meaning', 'In the breast cancer data below'], [
            ['Example (row)', 'One case the model learns from or predicts for', 'One tumour biopsy'],
            ['Feature', 'An input column the model may use', 'mean radius, mean texture and 28 more measurements'],
            ['Label (target)', 'The answer the model must learn to give', '0 = malignant, 1 = benign'],
            ['Training set', 'Rows whose labels the algorithm sees', '426 biopsies'],
            ['Test set', 'Rows held back to judge the finished model', '143 biopsies'],
            ['Prediction', 'The model\'s output for a row', 'A class, or a probability of each class'],
        ]),
        H('The workflow, stage by stage'),
        P('''The same stages appear in every project, whether the model is a straight line or a transformer.
           They are listed in order, but the arrows go backwards often: an evaluation that disappoints sends you
           back to the features, and a surprising feature sends you back to the question.'''),
        TABLE(['Stage', 'What you decide or produce', 'Where this course covers it'], [
            ['1. Frame the problem', 'The decision the model supports, what it predicts, when the prediction is needed, how success is measured', 'This lesson'],
            ['2. Get and understand the data', 'Where each column comes from, whether it exists at prediction time, how clean it is', 'Data Cleaning with Pandas; this lesson'],
            ['3. Split', 'Training, validation and test sets that will give an honest score', 'Lesson 2'],
            ['4. Baseline', 'The score of the simplest possible rule', 'This lesson'],
            ['5. Prepare features', 'Scaling, encoding, engineered features, inside a pipeline', 'Lessons 3, 5 and 6'],
            ['6. Train candidates', 'A few model families compared fairly', 'Lesson 4'],
            ['7. Evaluate and iterate', 'Cross-validated scores, learning curves, tuning', 'Lessons 8 to 10'],
            ['8. Test once', 'One honest number on data nobody used for a decision', 'Lesson 2'],
            ['9. Deploy and monitor', 'Predictions in use, and checks that they stay good', 'Models That Survive Contact; MLOps'],
        ]),
        H('Three kinds of learning'),
        P('''Supervised learning is the case above: every training row has a label. If the label is a number
           (a price, a delivery time) the task is regression; if it is a category (spam or not, which of three
           grape cultivars) it is classification. Most machine learning in industry is supervised, because the
           labels usually exist already in some system of record: whether a loan was repaid, whether a customer
           left.'''),
        P('''Unsupervised learning has no label at all. The algorithm looks for structure in X alone: groups of
           similar rows (clustering), a smaller set of columns that keeps most of the information (dimensionality
           reduction), or rows that look unlike the others (anomaly detection). There is no right answer to
           compare against, which makes unsupervised results harder to evaluate and easier to over-interpret.'''),
        P('''Semi-supervised learning sits between them: a few rows have labels and many do not, usually because
           labelling is expensive. A doctor can label a hundred scans a day, not a hundred thousand. The algorithm
           uses the unlabelled rows to learn the shape of the data and the labelled ones to learn what the shape
           means.'''),
        P('''Reinforcement learning, where an agent learns by acting and receiving rewards, is a fourth family. It
           powers game-playing systems and parts of how large language models are tuned, but it is a different
           discipline and outside this course.'''),
        TABLE(['Kind', 'What you have', 'Typical tasks', 'Example'], [
            ['Supervised', 'Features and a label for every training row', 'Regression, classification', 'Predict whether a loan is repaid'],
            ['Unsupervised', 'Features only', 'Clustering, dimensionality reduction, anomaly detection', 'Group customers by buying behaviour'],
            ['Semi-supervised', 'Features for all rows, labels for a few', 'Classification with scarce labels', 'Classify scans when only 5% are reviewed'],
        ]),
        H('Supervised learning, end to end'),
        P('''The breast cancer dataset that ships with scikit-learn has 569 biopsies and 30 measurements of cell
           nuclei. The label says whether the tumour was malignant or benign. The code below is a complete
           supervised workflow in miniature: split, baseline, model, score.'''),
        CODE('python', '''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split
            from sklearn.dummy import DummyClassifier
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_breast_cancer(return_X_y=True, as_frame=True)
            print(X.shape, y.value_counts().to_dict())

            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.25, stratify=y, random_state=42)

            base = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
            model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
            model.fit(X_train, y_train)

            print(f"baseline accuracy: {base.score(X_test, y_test):.3f}")
            print(f"model accuracy:    {model.score(X_test, y_test):.3f}")
            ''', result='''
            (569, 30) {1: 357, 0: 212}
            baseline accuracy: 0.629
            model accuracy:    0.986
            ''', run=True, chain=True),
        P('''Read it line by line. load_breast_cancer returns the features as a DataFrame and the labels as a
           Series. train_test_split keeps a quarter of the rows aside as a test set; stratify=y makes both parts
           keep the same share of benign cases, and random_state fixes the shuffle so you get the same split every
           time. The DummyClassifier ignores the features entirely and always predicts the most frequent class in
           the training labels. The real model is a pipeline: scale the features, then fit a logistic regression.
           Both are scored on the test set, which neither has seen.'''),
        P('''The baseline scores 0.629 because 62.9% of the test biopsies are benign, so always saying benign is
           right that often. That is the floor. A model that scores 0.70 on this data is not "70% accurate" in any
           useful sense; it is barely better than a rule with no knowledge at all. Against that floor, 0.986 is a
           real result. Whether accuracy is even the right measure here, when missing a malignant tumour is far
           worse than a false alarm, is a question this course returns to.'''),
        TIP('''Print the baseline every time, next to the model's score. It costs one line, and it is the fastest
               way to catch a problem: if the model barely beats the baseline, either the features carry little
               signal or something in the pipeline is broken.'''),
        H('Unsupervised learning: structure without labels'),
        P('''The wine dataset records 13 chemical measurements of 178 wines from three cultivars. Here k-means
           clustering, an unsupervised algorithm you will study properly later, is asked to find three groups in
           the measurements alone. It is never shown the cultivar. Because this dataset happens to have labels, we
           can check afterwards how the clusters line up with them.'''),
        CODE('python', '''
            import pandas as pd
            from sklearn.datasets import load_wine
            from sklearn.cluster import KMeans
            from sklearn.preprocessing import StandardScaler

            Xw, yw = load_wine(return_X_y=True)
            Z = StandardScaler().fit_transform(Xw)
            km = KMeans(n_clusters=3, n_init=10, random_state=0).fit(Z)
            print(pd.crosstab(km.labels_, yw, rownames=["cluster"], colnames=["cultivar"]))
            ''', result='''
            cultivar   0   1   2
            cluster
            0          0  65   0
            1          0   3  48
            2         59   3   0
            ''', run=True),
        P('''Each row of the table is a cluster and each column a true cultivar. Cluster 0 is entirely cultivar 1,
           cluster 1 is almost entirely cultivar 2, and cluster 2 is almost entirely cultivar 0: only six wines of
           178 fall in a cluster dominated by another cultivar. The chemistry really does separate the grapes, and
           the algorithm found that without being told.'''),
        WARN('''Cluster numbers are arbitrary names. Cluster 0 is not "cultivar 0", and rerunning with a different
                random_state can renumber them. In real unsupervised work there are no labels to cross-check
                against, so a tidy result like this one is the exception; the clusters are a hypothesis to
                investigate, not a finding.'''),
        H('Semi-supervised learning: a few labels, many rows'),
        P('''Suppose only about one biopsy in twenty had been reviewed by a pathologist. scikit-learn marks an
           unlabelled row with the label -1. The example hides 95% of the training labels, then compares a model
           trained on the labelled rows only with self-training, which fits a model, adds its most confident
           predictions on unlabelled rows as new labels, and refits, repeating until nothing confident is left.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.semi_supervised import SelfTrainingClassifier

            rng = np.random.default_rng(0)
            y_partial = y_train.to_numpy().copy()
            hidden = rng.random(len(y_partial)) > 0.05
            y_partial[hidden] = -1
            print("labelled rows:", int((y_partial != -1).sum()), "of", len(y_partial))

            few = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
            few.fit(X_train[~hidden], y_train[~hidden])
            print(f"labelled only: {few.score(X_test, y_test):.3f}")

            self_t = SelfTrainingClassifier(
                make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)), threshold=0.95)
            self_t.fit(X_train, y_partial)
            print(f"self-training: {self_t.score(X_test, y_test):.3f}")
            print("pseudo-labelled:", int((self_t.labeled_iter_ > 0).sum()))
            ''', result='''
            labelled rows: 19 of 426
            labelled only: 0.839
            self-training: 0.895
            pseudo-labelled: 313
            ''', run=True, chain=True),
        P('''With 19 labelled rows the model reaches 0.839. Self-training gave 313 more rows a label it was at
           least 95% sure of, and the final model reaches 0.895 on the same test set. Notice what did not change:
           the test set still has its true labels. Semi-supervised methods change how you train, never how you
           judge.'''),
        WARN('''Self-training can amplify its own mistakes: a confidently wrong pseudo-label becomes training data
                and makes the next round more confidently wrong. It helps when the classes form well-separated
                groups, as here, and can hurt when they overlap. Always compare against the labelled-only model on
                a properly labelled test set, as the example does.'''),
        H('Framing the problem before choosing anything'),
        P('''Before any code, write down answers to five questions. What decision will the prediction change, and
           who makes it? What exactly is predicted, and is it a number or a category? When is the prediction
           needed, and which columns exist at that moment? What does each kind of mistake cost? Which single
           metric, computed on which data, decides whether the project worked?'''),
        P('''The answers often change the task. "Predict delivery time" might really be "flag deliveries that will
           be more than 30 minutes late", a classification with a threshold that the dispatch team chose. A column
           like "driver rating for this trip" looks predictive but is filled in after the delivery, so it cannot be
           a feature. Catching that at the framing stage saves weeks.'''),
        H('Common mistakes'),
        LIST(
            'Choosing the algorithm first and the question second.',
            'Skipping the baseline, so nobody notices the model barely beats always predicting the majority class.',
            'Using a feature that is only known after the event being predicted.',
            'Reading clusters as facts rather than as hypotheses to check.',
            'Treating pseudo-labels in semi-supervised learning as if they were real labels when evaluating.',
        ),
        EX('ex1', 'Beat the baseline on the wine data',
           'Apply the supervised workflow to a three-class problem.',
           '''Load the wine data with load_wine(return_X_y=True). Split it with test_size=0.25, stratify=y and
              random_state=0. Fit a DummyClassifier(strategy="most_frequent") and a pipeline of StandardScaler and
              LogisticRegression(max_iter=1000) on the training rows. Print both test accuracies to three decimals
              as "baseline: ..." and "model:    ..." (four spaces after model:).''',
           solution='''
            from sklearn.datasets import load_wine
            from sklearn.model_selection import train_test_split
            from sklearn.dummy import DummyClassifier
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_wine(return_X_y=True)
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.25, stratify=y, random_state=0)
            base = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
            model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)
            print(f"baseline: {base.score(X_test, y_test):.3f}")
            print(f"model:    {model.score(X_test, y_test):.3f}")
            ''',
           expected='''
            baseline: 0.400
            model:    1.000
            ''',
           hint='The structure is identical to the breast cancer example: only the loader and the random_state change.',
           hints=['With three classes, the baseline is the share of the most common cultivar in the test set.',
                  'Score both estimators with .score(X_test, y_test) and format with :.3f.'],
           checks=['DummyClassifier(strategy="most_frequent")', 'stratify=y', 'random_state=0', 'StandardScaler()',
                   '.score(X_test, y_test)'],
           starter='''
            from sklearn.datasets import load_wine
            from sklearn.model_selection import train_test_split
            # split, fit a baseline and a model, print both test accuracies
            ''',
           explanation='''The most common cultivar is 40% of the test set, so a classifier with no knowledge
              scores 0.400. Scaled logistic regression classifies every test wine correctly, which tells you the
              wine data is an easy problem; a perfect score on a hard problem would be a reason to look for
              leakage, not to celebrate.'''),
        EX('ex2', 'Build the majority baseline by hand',
           'See exactly what DummyClassifier does, with no library help.',
           '''Using the breast cancer split from the lesson (test_size=0.25, stratify=y, random_state=42, with
              return_X_y=True so y is a NumPy array), find the most frequent class in y_train with np.bincount and
              argmax. Print "majority class: " followed by it, then the accuracy of always predicting it on y_test,
              as "baseline accuracy: " to three decimals.''',
           solution='''
            import numpy as np
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split

            X, y = load_breast_cancer(return_X_y=True)
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.25, stratify=y, random_state=42)
            majority = np.bincount(y_train).argmax()
            print("majority class:", majority)
            print(f"baseline accuracy: {(y_test == majority).mean():.3f}")
            ''',
           expected='''
            majority class: 1
            baseline accuracy: 0.629
            ''',
           hint='np.bincount(y_train) counts how many times each class label appears; argmax() returns the label with the largest count.',
           hints=['Comparing y_test == majority gives an array of True and False; its mean is the share of True.'],
           checks=['np.bincount(y_train)', '.argmax()', '(y_test == majority).mean()'],
           starter='''
            import numpy as np
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split
            ''',
           explanation='''The majority class is learned from the training labels only, which is exactly what
              DummyClassifier(strategy="most_frequent") does, so the hand-built baseline matches its 0.629.
              Taking the majority from y_test instead would be a small leak: the baseline would be using the
              answers it is about to be scored on.'''),
        SUMMARY(
            'A machine learning project is a workflow: frame, understand the data, split, baseline, prepare features, train, evaluate and iterate, test once, deploy and monitor.',
            'Supervised learning has a label for every training row (regression for numbers, classification for categories); unsupervised has none; semi-supervised has a few.',
            'A baseline that ignores the features sets the floor; a model is only as good as its margin over it.',
            'Clusters are hypotheses, and pseudo-labels are guesses: neither replaces real labels when you evaluate.',
            'Frame the problem first: the decision, the target, when it is needed, which columns exist then, and the cost of each mistake.',
        ),
    ])

L2 = lesson(
    'tm-l2', 'Splitting Data: Train, Validation and Test', 'm1',
    objectives=[
        'Explain why a model must be judged on rows it has never seen',
        'Make a stratified train, validation and test split with a fixed seed',
        'Use the validation set for decisions and the test set exactly once',
        'Recognise when a random split is wrong: grouped rows, time order and duplicates',
    ],
    prerequisites=[
        'Lesson 1 of this course: the workflow and the baseline',
        'Core ML Algorithms: decision trees and overfitting in trees',
    ],
    references=[
        ('sklearn-cv', '3.1 Cross-validation: evaluating estimator performance (the holdout and its limits)'),
        ('sklearn-pitfalls', 'Data leakage'),
        ('isl', 'Chapter 5.1, Cross-Validation: the validation set approach'),
        ('google-rules-ml', 'Rule #33 and the training-serving discussion'),
    ],
    blocks=[
        P('''A model's job is to be right about rows it has not seen yet: next month's orders, tomorrow's patients.
           So the only score that means anything is a score on rows the model did not learn from. Splitting the
           data is how you manufacture those unseen rows from the data you already have, and getting the split
           wrong is the most common way a project ends up with an impressive number and a useless model.'''),
        H('Why the training score is not evidence'),
        P('''A decision tree grown with no limit on its depth can memorise its training data: it keeps splitting
           until every leaf holds rows of a single class. Its training accuracy is then perfect by construction,
           and tells you nothing about how it will do on new rows.'''),
        CODE('python', '''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split
            from sklearn.tree import DecisionTreeClassifier

            X, y = load_breast_cancer(return_X_y=True, as_frame=True)
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.25, stratify=y, random_state=42)
            tree = DecisionTreeClassifier(random_state=0).fit(X_train, y_train)
            print(f"on rows it trained on: {tree.score(X_train, y_train):.3f}")
            print(f"on rows it never saw:  {tree.score(X_test, y_test):.3f}")
            ''', result='''
            on rows it trained on: 1.000
            on rows it never saw:  0.937
            ''', run=True, chain=True),
        P('''The gap between 1.000 and 0.937 is the part of the training score that was memory rather than
           knowledge. The 0.937 is the estimate that matters: it is the tree's accuracy on biopsies it had no
           chance to memorise, which is the situation it will face in use.'''),
        H('Three sets, three jobs'),
        P('''One held-out set is enough to score a single finished model. But you rarely have one finished model:
           you compare depths, feature sets and algorithms, and every comparison is a decision. If you make those
           decisions by looking at the test set, the test set stops being unseen; it has shaped the model. The
           standard answer is to hold out two sets.'''),
        TABLE(['Set', 'Used for', 'Touched'], [
            ['Training', 'Fitting the model\'s parameters', 'Every time you fit'],
            ['Validation', 'Choosing between models, features and settings', 'Every time you compare'],
            ['Test', 'One final, honest estimate of the chosen model', 'Once, at the end'],
        ]),
        P('''A common split is 60% training, 20% validation, 20% test. The code takes the test set first, then
           splits what remains: 25% of the remaining 80% is the 20% validation set. Stratifying both times keeps
           the share of benign biopsies the same in all three parts.'''),
        CODE('python', '''
            X_temp, X_test, y_temp, y_test = train_test_split(
                X, y, test_size=0.20, stratify=y, random_state=42)
            X_train, X_val, y_train, y_val = train_test_split(
                X_temp, y_temp, test_size=0.25, stratify=y_temp, random_state=42)

            for name, part in [("train", y_train), ("validation", y_val), ("test", y_test)]:
                print(f"{name:<10} {len(part):>3} rows, {part.mean():.3f} benign")
            ''', result='''
            train      341 rows, 0.628 benign
            validation 114 rows, 0.623 benign
            test       114 rows, 0.632 benign
            ''', run=True, chain=True),
        H('Decisions on validation, one score on test'),
        P('''Here the decision is how deep the tree may grow. Each candidate is fitted on the training set and
           scored on the validation set. The rule chosen in advance: take the best validation score, and among
           ties take the simplest (shallowest) tree. Then refit the chosen setting on training plus validation,
           because more data helps, and score it on the test set once.'''),
        CODE('python', '''
            scores = {}
            for depth in [2, 3, 4, 6, 8, None]:
                m = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(X_train, y_train)
                scores[depth] = m.score(X_val, y_val)
                print(f"max_depth={str(depth):<4} validation {scores[depth]:.3f}")

            best = max(scores.values())
            chosen = min(d for d, s in scores.items() if d is not None and s == best)
            final = DecisionTreeClassifier(max_depth=chosen, random_state=0).fit(X_temp, y_temp)
            print(f"chosen max_depth={chosen}, scored once on test: {final.score(X_test, y_test):.3f}")
            ''', result='''
            max_depth=2    validation 0.947
            max_depth=3    validation 0.947
            max_depth=4    validation 0.947
            max_depth=6    validation 0.956
            max_depth=8    validation 0.956
            max_depth=None validation 0.956
            chosen max_depth=6, scored once on test: 0.912
            ''', run=True, chain=True),
        P('''The validation set preferred depth 6, by one biopsy: 0.956 against 0.947 is 109 correct against 108.
           The test score of 0.912 is lower than validation promised. This is not a bug; it is the lesson. With
           114 validation rows, a difference of one row is noise, and the setting that wins on noise will tend to
           look better on validation than it really is. The test score is the honest number, and it is the one
           you report, even though it is disappointing.'''),
        TIP('''When a single validation set gives differences of one or two rows, it cannot tell the candidates
               apart. Lesson 8 replaces it with cross-validation, which scores every candidate on every row and
               shows how much the score moves between folds.'''),
        H('The peeking trap'),
        P('''What happens if you skip the validation set and simply keep trying things until the test score looks
           good? The example below makes the problem visible with data that contains no signal at all: random
           features and random labels, so no model can truly do better than 0.50. It trains 200 slightly different
           trees and keeps whichever scores best on the "test" set.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.tree import DecisionTreeClassifier

            rng = np.random.default_rng(1)
            Xn = rng.normal(size=(200, 20))
            yn = rng.integers(0, 2, 200)
            Xtr, Xte, ytr, yte = Xn[:100], Xn[100:], yn[:100], yn[100:]

            best_score, best_seed = 0, None
            for seed in range(200):
                m = DecisionTreeClassifier(max_depth=3, max_features=5, random_state=seed).fit(Xtr, ytr)
                s = m.score(Xte, yte)
                if s > best_score:
                    best_score, best_seed = s, seed
            print(f'best "test" accuracy after 200 tries: {best_score:.2f}')

            fresh, yfresh = rng.normal(size=(5000, 20)), rng.integers(0, 2, 5000)
            m = DecisionTreeClassifier(max_depth=3, max_features=5, random_state=best_seed).fit(Xtr, ytr)
            print(f"same model on fresh data:            {m.score(fresh, yfresh):.2f}")
            ''', result='''
            best "test" accuracy after 200 tries: 0.63
            same model on fresh data:            0.50
            ''', run=True),
        P('''Selecting the best of 200 tries on the test set produced 0.63 from pure noise. On 5,000 fresh rows the
           same model scores 0.50, exactly what noise allows. Every time you look at a score and change something
           in response, information about that set leaks into the model. Do it enough times and the score measures
           your persistence, not the model.'''),
        WARN('''The test set is spent the moment it influences a decision. If you look at the test score, dislike
                it and go back to change features, the next test score is no longer an unbiased estimate. Either
                accept the number, or set aside a new test set you have not looked at.'''),
        TIP('''Decide the selection rule before you look at the validation scores: "best score, simplest model on
               ties" here. Choosing the rule after seeing the numbers is another way of fitting to the validation
               set, and it is easy to do without noticing when one favourite candidate is slightly behind.'''),
        H('Stratify when classes are unbalanced'),
        P('''With 20 positive rows in 200, a plain random 10% test set holds two positives on average, but it can
           easily hold one or six, and the test score swings with it. Stratification fixes the class shares in
           every part.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.model_selection import train_test_split

            rare = np.array([1] * 20 + [0] * 180)
            for strat in [None, rare]:
                counts = []
                for seed in range(5):
                    _, _, _, y_te = train_test_split(np.zeros(200), rare, test_size=0.1,
                                                     random_state=seed, stratify=strat)
                    counts.append(int(y_te.sum()))
                print("stratified" if strat is not None else "plain     ", counts)
            ''', result='''
            plain      [4, 3, 6, 1, 2]
            stratified [2, 2, 2, 2, 2]
            ''', run=True),
        H('When a random split is the wrong split'),
        P('''A random split assumes the rows are independent: knowing one tells you nothing extra about another.
           Three common situations break that assumption, and each needs a different split.'''),
        LIST(
            'Grouped rows: several rows per patient, customer or machine. If the same patient appears in training and test, the model can recognise the patient rather than the disease. Split by group so every group lands on one side, with GroupShuffleSplit or GroupKFold.',
            'Time order: the model will predict the future from the past. A random split lets it train on next month to predict last month. Split by date so the test rows come after the training rows (covered in depth in Models That Survive Contact).',
            'Duplicates and near-duplicates: the same record exported twice, or the same image slightly cropped. Remove duplicates before splitting, or they sit on both sides and inflate the score.',
        ),
        H('How big should the test set be?'),
        P('''Big enough that the score is stable. Accuracy on a test set is a proportion: of n independent rows,
           some fraction p were classified correctly. A proportion measured on a sample has a standard error, and
           roughly 95% of the time the true accuracy lies within 1.96 standard errors of the one you measured.'''),
        F(r'\mathrm{SE}(\hat{p}) = \sqrt{\frac{\hat{p}\,(1-\hat{p})}{n}}',
          (r'\hat{p}', 'the accuracy measured on the test set'),
          ('n', 'the number of test rows'),
          (r'\mathrm{SE}', 'the standard error: how much the measured accuracy would vary between test sets of this size')),
        CODE('python', '''
            import math

            print("test rows  accuracy 0.50  accuracy 0.90")
            for n in [100, 500, 1000, 5000]:
                a = 1.96 * math.sqrt(0.5 * 0.5 / n)
                b = 1.96 * math.sqrt(0.9 * 0.1 / n)
                print(f"{n:>9}  +/- {a:.3f}      +/- {b:.3f}")
            ''', result='''
            test rows  accuracy 0.50  accuracy 0.90
                  100  +/- 0.098      +/- 0.059
                  500  +/- 0.044      +/- 0.026
                 1000  +/- 0.031      +/- 0.019
                 5000  +/- 0.014      +/- 0.008
            ''', run=True),
        P('''With 100 test rows, a model measured at 0.90 could truly be anywhere from about 0.84 to 0.96. Two
           models that differ by three points on such a test set have not been shown to differ at all. The margin
           shrinks with the square root of n, so quadrupling the test set only halves it. When data is scarce,
           keep a test set anyway and use cross-validation (lesson 8) instead of a separate validation set, so
           every row contributes to the decisions.'''),
        H('The split itself is a source of variation'),
        P('''The random_state in train_test_split is not a detail. Different seeds put different rows in the test
           set, and with a few hundred rows the score moves noticeably. Here the same depth-4 tree is evaluated on
           ten different random splits of the breast cancer data:'''),
        CODE('python', '''
            import numpy as np
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split
            from sklearn.tree import DecisionTreeClassifier

            X, y = load_breast_cancer(return_X_y=True)
            scores = []
            for seed in range(10):
                Xa, Xb, ya, yb = train_test_split(X, y, test_size=0.25, stratify=y, random_state=seed)
                scores.append(DecisionTreeClassifier(max_depth=4, random_state=0).fit(Xa, ya).score(Xb, yb))
            print("test accuracy over 10 splits:", np.round(scores, 3))
            print(f"min {min(scores):.3f}  max {max(scores):.3f}")
            ''', result='''
            test accuracy over 10 splits: [0.909 0.937 0.958 0.923 0.958 0.916 0.972 0.965 0.86  0.923]
            min 0.860  max 0.972
            ''', run=True),
        P('''Nothing about the model changed, yet the score ranges from 0.860 to 0.972. If you had reported a
           single split, you could have reported either. Fix the seed so your own results are reproducible, record
           which rows went into each set (save the row ids, not just the seed, because a new row in the source
           data reshuffles everything), and treat any single-split difference smaller than this spread as
           unproven.'''),
        H('Write the split down'),
        P('''A split is part of the experiment, so record it the way you record the model. Six facts are enough
           for anyone, including you in three months, to reproduce the numbers or to notice that two results were
           measured on different rows.'''),
        TABLE(['Record', 'Example', 'Why it matters'], [
            ['Proportions', '60 / 20 / 20', 'Scores on 20% and 30% test sets are not directly comparable'],
            ['Seed', 'random_state=42', 'Reproduces the shuffle on the same input'],
            ['Row ids per set', 'test_ids.csv', 'Survives new rows being added to the source data'],
            ['Stratified on', 'the label', 'Explains the class balance in each part'],
            ['Grouped by, or cut by date', 'patient_id, or before 2026-06-01', 'Shows the split respects the data\'s structure'],
            ['Data snapshot', 'export of 2026-12-01', 'The same seed on different data is a different split'],
        ]),
        H('Common mistakes'),
        LIST(
            'Reporting the training score, or a validation score that was used to choose the model, as the final result.',
            'Tuning until the test score looks good, which turns the test set into a second validation set.',
            'Splitting before removing duplicates, so copies of the same record sit on both sides.',
            'Splitting rows at random when several rows belong to one person, machine or shop.',
            'Comparing two models on different random splits and attributing the difference to the models.',
        ),
        EX('ex1', 'Three-way split of the wine data',
           'Practise the two-step split and check that stratification held.',
           '''Load load_wine(return_X_y=True). Take a 20% test set with stratify=y and random_state=0, then split
              the rest with test_size=0.25, stratify on the remaining labels and random_state=0. Print the three
              sizes on one line (train, validation, test), then the class counts of each part with np.bincount,
              on one line.''',
           solution='''
            import numpy as np
            from sklearn.datasets import load_wine
            from sklearn.model_selection import train_test_split

            X, y = load_wine(return_X_y=True)
            X_temp, X_test, y_temp, y_test = train_test_split(
                X, y, test_size=0.2, stratify=y, random_state=0)
            X_train, X_val, y_train, y_val = train_test_split(
                X_temp, y_temp, test_size=0.25, stratify=y_temp, random_state=0)
            print(len(X_train), len(X_val), len(X_test))
            print(np.bincount(y_train), np.bincount(y_val), np.bincount(y_test))
            ''',
           expected='''
            106 36 36
            [35 43 28] [12 14 10] [12 14 10]
            ''',
           hint='The second split works on X_temp and y_temp, and stratifies on y_temp, not y.',
           hints=['25% of the remaining 80% is 20% of the original data, so validation and test end up the same size.'],
           checks=['test_size=0.2', 'stratify=y_temp', 'test_size=0.25', 'np.bincount(y_val)'],
           starter='''
            import numpy as np
            from sklearn.datasets import load_wine
            from sklearn.model_selection import train_test_split
            ''',
           explanation='''Splitting the test set off first guarantees it is never touched by the second split.
              Stratifying the second split on y_temp keeps the cultivar proportions (about 33%, 40% and 27%) in
              every part, which is why the validation and test counts are identical.'''),
        EX('ex2', 'Keep each patient on one side',
           'Use a group-aware split and measure what a random split would have done.',
           '''Five rows were recorded for each of 40 patients: patients = np.repeat(np.arange(40), 5), and
              X = np.random.default_rng(3).normal(size=(200, 4)). Split with GroupShuffleSplit(n_splits=1,
              test_size=0.25, random_state=0), using next(gss.split(X, groups=patients)). Print "test rows:" with the
              number of test rows and "patients in both sets:" with the number of patients that appear on both
              sides.''',
           solution='''
            import numpy as np
            from sklearn.model_selection import GroupShuffleSplit

            patients = np.repeat(np.arange(40), 5)
            X = np.random.default_rng(3).normal(size=(200, 4))
            gss = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=0)
            train_idx, test_idx = next(gss.split(X, groups=patients))
            shared = set(patients[train_idx]) & set(patients[test_idx])
            print("test rows:", len(test_idx))
            print("patients in both sets:", len(shared))
            ''',
           expected='''
            test rows: 50
            patients in both sets: 0
            ''',
           hint='split() yields pairs of index arrays; next() takes the first (and only) pair.',
           hints=['Index the patients array with each index array and intersect the two sets of patient ids.'],
           checks=['GroupShuffleSplit(', 'groups=patients', 'set(patients[train_idx]) & set(patients[test_idx])'],
           starter='''
            import numpy as np
            from sklearn.model_selection import GroupShuffleSplit
            ''',
           explanation='''GroupShuffleSplit assigns whole groups to one side, so 25% of the patients (10 of 40,
              hence 50 rows) go to test and none is shared. A plain train_test_split on the same rows would put
              32 of the 40 patients on both sides, letting a model score well by recognising patients.'''),
        SUMMARY(
            'Only a score on unseen rows estimates how a model will perform in use; the training score includes memorisation.',
            'Training fits, validation decides, test reports once. Any decision made by looking at a set spends that set.',
            'Selecting among many tries on the test set can manufacture a good score from pure noise.',
            'Stratify so every part keeps the class balance, especially with rare classes.',
            'Split by group when rows share an entity, by time when the model predicts the future, and remove duplicates first.',
        ),
    ])

L3 = lesson(
    'tm-l3', 'Feature Scaling and Encoding', 'm1',
    objectives=[
        'Explain which models need scaled features and why trees do not',
        'Standardise, min-max scale and robust-scale a feature, and say what each does to an outlier',
        'One-hot encode nominal categories and ordinal-encode ordered ones, handling categories never seen in training',
        'Combine per-column preprocessing with a ColumnTransformer fitted on training data only',
    ],
    prerequisites=[
        'Lessons 1 and 2 of this course',
        'Statistics for ML: mean, standard deviation and quartiles',
    ],
    references=[
        ('sklearn-preprocessing', '8.3.1 Standardization; 8.3.4 Encoding categorical features'),
        ('sklearn-compose', '8.1.4 ColumnTransformer for heterogeneous data'),
        ('sklearn-neighbors', '1.6 Nearest Neighbors: distance-based methods'),
        ('sklearn-pitfalls', 'Inconsistent preprocessing'),
    ],
    blocks=[
        P('''Models do arithmetic on numbers. Two properties of real tables get in the way: columns measured on
           wildly different scales (an income in the tens of thousands next to an age in the tens) and columns
           that are not numbers at all (a city, an education level). Scaling and encoding turn a raw table into a
           matrix of numbers a model can use fairly. Done carelessly, they also become a classic source of
           leakage.'''),
        H('Why scale matters, and to whom'),
        P('''Some models compare rows by distance. k-nearest neighbours classifies a row by the labels of the
           closest training rows, and "closest" is computed across all features at once. If one feature ranges
           from 143 to 2,501 and another from 0.05 to 0.16, the first one decides the distance on its own; the
           second might as well not exist. Support vector machines and k-means have the same problem.'''),
        P('''Models trained by gradient descent, and linear models with a penalty on large coefficients (Ridge,
           Lasso, regularised logistic regression), are also sensitive: the penalty treats a coefficient of 1 on
           income and 1 on age as equally large, which only makes sense if the features share a scale. Decision
           trees and the forests and boosted ensembles built from them do not care, because each split compares
           one feature with a threshold and is unaffected by stretching that feature.'''),
        CODE('python', '''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split
            from sklearn.neighbors import KNeighborsClassifier
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_breast_cancer(return_X_y=True, as_frame=True)
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.25, stratify=y, random_state=42)

            raw = KNeighborsClassifier().fit(X_train, y_train).score(X_test, y_test)
            scaled = make_pipeline(StandardScaler(), KNeighborsClassifier())
            scaled = scaled.fit(X_train, y_train).score(X_test, y_test)
            print(f"k-NN on raw features:    {raw:.3f}")
            print(f"k-NN on scaled features: {scaled:.3f}")
            print(X[["mean area", "mean smoothness"]].describe().loc[["min", "max"]].round(3))
            ''', result='''
            k-NN on raw features:    0.930
            k-NN on scaled features: 0.979
                 mean area  mean smoothness
            min      143.5            0.053
            max     2501.0            0.163
            ''', run=True),
        P('''Same algorithm, same rows, and scaling alone removes two thirds of the errors: from 0.930 to 0.979.
           Without scaling, the distance between two biopsies was almost entirely their difference in mean area,
           and the 29 other measurements barely contributed.'''),
        H('Three ways to scale'),
        P('''Standardisation subtracts the mean and divides by the standard deviation, so every feature ends up
           centred on zero with a spread of one. It is the default choice.'''),
        F(r'z = \frac{x - \mu}{\sigma}',
          ('x', 'the original value'), (r'\mu', 'the mean of the feature, computed on the training rows'),
          (r'\sigma', 'the standard deviation of the feature, computed on the training rows'),
          ('z', 'the standardised value: how many standard deviations x lies from the mean')),
        P('''Min-max scaling maps the smallest training value to 0 and the largest to 1. Robust scaling subtracts
           the median and divides by the interquartile range, the spread of the middle half of the data.'''),
        F(r"x' = \frac{x - \min(x)}{\max(x) - \min(x)} \qquad x'' = \frac{x - \operatorname{median}(x)}{Q_3 - Q_1}",
          (r"x'", 'the min-max scaled value, between 0 and 1 on the training data'),
          (r"x''", 'the robust-scaled value'),
          ('Q_1, Q_3', 'the first and third quartiles, so Q_3 minus Q_1 is the interquartile range')),
        P('''The difference shows up when a feature has an outlier. Five applicants, one of whom reports an income
           of 950,000:'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler

            df = pd.DataFrame({"income": [42_000, 55_000, 61_000, 48_000, 950_000]})
            for scaler in [StandardScaler(), MinMaxScaler(), RobustScaler()]:
                out = scaler.fit_transform(df[["income"]]).ravel()
                print(f"{type(scaler).__name__:<15}", np.round(out, 2))
            ''', result='''
            StandardScaler  [-0.53 -0.49 -0.47 -0.51  2.  ]
            MinMaxScaler    [0.   0.01 0.02 0.01 1.  ]
            RobustScaler    [-1.    0.    0.46 -0.54 68.85]
            ''', run=True),
        P('''The outlier inflates the standard deviation, so StandardScaler squeezes the four ordinary incomes into
           a narrow band around -0.5. MinMaxScaler is worse: the four ordinary incomes become 0 to 0.02, nearly
           indistinguishable. RobustScaler uses the median and interquartile range, which the outlier barely moves,
           so the ordinary incomes keep a useful spread from -1 to 0.46 and the outlier is shown for what it is,
           69 interquartile ranges away.'''),
        TABLE(['Scaler', 'Result', 'Choose it when'], [
            ['StandardScaler', 'Mean 0, standard deviation 1', 'The default for linear models, SVMs, k-NN and neural networks'],
            ['MinMaxScaler', 'Range 0 to 1 on the training data', 'A bounded range is required, and there are no extreme outliers'],
            ['RobustScaler', 'Median 0, interquartile range 1', 'The feature has outliers you are keeping'],
            ['No scaling', 'Unchanged', 'Tree-based models: decision trees, random forests, gradient boosting'],
        ]),
        WARN('''Scaling does not remove an outlier, it only changes how the model sees it. If the 950,000 is a
                typing error, fix or drop it during cleaning; if it is real, a robust scaler or a log transform
                (lesson 6) keeps it from dominating.'''),
        H('Encoding categories'),
        P('''A city name is not a number, and turning Nouakchott into 1, Rosso into 2 and Kiffa into 3 would tell a
           linear model that Kiffa is "three times" Nouakchott and that Rosso lies between them. For nominal
           categories, with no order, one-hot encoding creates one 0/1 column per category instead. For ordinal
           categories, with a real order such as primary, secondary, university, mapping to 0, 1, 2 in that order
           is honest and keeps one column.'''),
        CODE('python', '''
            import pandas as pd
            from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder

            apps = pd.DataFrame({
                "city": ["Nouakchott", "Rosso", "Kiffa", "Nouakchott"],
                "education": ["secondary", "university", "primary", "university"],
            })
            oh = OneHotEncoder(handle_unknown="ignore", sparse_output=False).fit(apps[["city"]])
            print(oh.get_feature_names_out())
            print(oh.transform(pd.DataFrame({"city": ["Rosso", "Atar"]})))

            od = OrdinalEncoder(categories=[["primary", "secondary", "university"]])
            print(od.fit(apps[["education"]]).transform(apps[["education"]]).ravel())
            ''', result='''
            ['city_Kiffa' 'city_Nouakchott' 'city_Rosso']
            [[0. 0. 1.]
             [0. 0. 0.]]
            [1. 2. 0. 2.]
            ''', run=True),
        P('''The encoder learned three cities from the training rows and made one column for each. Rosso becomes a
           1 in the Rosso column. Atar never appeared in training: with handle_unknown="ignore" it becomes all
           zeros instead of raising an error at prediction time, which is what you want when a new branch opens
           after the model was trained. The OrdinalEncoder was given the order explicitly; left to itself it sorts
           categories alphabetically, which would put primary, secondary and university in the right order here
           only by luck.'''),
        TABLE(['Encoding', 'What it produces', 'Use it for'], [
            ['One-hot', 'One 0/1 column per category', 'Nominal categories with a handful to a few dozen values'],
            ['Ordinal', 'One integer column in a stated order', 'Ordered categories: sizes, grades, education levels'],
            ['Frequency', 'Each category replaced by how often it occurs', 'Many categories where rarity itself is informative'],
            ['Target encoding', 'Each category replaced by the average label for it, computed out of fold', 'High-cardinality columns, with cross-fitting to avoid leakage (scikit-learn TargetEncoder)'],
            ['Native support', 'The model splits on categories directly', 'HistGradientBoosting with categorical_features, which needs no one-hot step'],
        ]),
        P('''Target encoding deserves its warning: replacing a category with the average label of its rows uses the
           label to build a feature, so computed naively on the training rows it lets each row see its own answer.
           scikit-learn's TargetEncoder avoids that by cross-fitting, computing each row's value from the other
           folds only.'''),
        WARN('''One-hot encoding a column with thousands of values (a product id, a postcode) creates thousands of
                mostly-zero columns and lets the model memorise rare categories. Group rare values into "other",
                use a coarser level (region instead of postcode), or use a target encoder with proper
                cross-fitting.'''),
        H('Different columns, different treatment: ColumnTransformer'),
        P('''Real tables mix types. A ColumnTransformer applies a different transformer to each group of columns
           and stacks the results side by side. Put it in a pipeline with the model, and fitting the pipeline fits
           every transformer on the training rows only. The example uses a synthetic table of 600 loan applications
           generated with a fixed seed.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from sklearn.compose import ColumnTransformer
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import train_test_split
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

            rng = np.random.default_rng(7)
            n = 600
            city = rng.choice(["Nouakchott", "Nouadhibou", "Rosso", "Kiffa"], n, p=[.5, .2, .15, .15])
            edu = rng.choice(["primary", "secondary", "university"], n, p=[.3, .45, .25])
            income = rng.lognormal(10.8, 0.45, n).round(-2)
            age = rng.integers(21, 65, n)
            score = (0.00004 * income + 0.6 * (edu == "university") + 0.3 * (edu == "secondary")
                     - 0.4 * (city == "Kiffa") + rng.normal(0, 0.6, n))
            loans = pd.DataFrame({"income": income, "age": age, "city": city, "education": edu,
                                  "repaid": (score > np.median(score)).astype(int)})
            print(loans.head(3).to_string())

            pre = ColumnTransformer([
                ("num", StandardScaler(), ["income", "age"]),
                ("city", OneHotEncoder(handle_unknown="ignore"), ["city"]),
                ("edu", OrdinalEncoder(categories=[["primary", "secondary", "university"]]), ["education"]),
            ])
            clf = make_pipeline(pre, LogisticRegression(max_iter=1000))
            X, y = loans.drop(columns="repaid"), loans["repaid"]
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, stratify=y, random_state=0)
            clf.fit(X_train, y_train)
            print(f"accuracy: {clf.score(X_test, y_test):.3f}")
            print(clf[:-1].get_feature_names_out())
            ''', result='''
                 income  age        city   education  repaid
            0  101500.0   57  Nouadhibou  university       1
            1   18300.0   36       Kiffa  university       0
            2   42100.0   42       Rosso   secondary       0
            accuracy: 0.833
            ['num__income' 'num__age' 'city__city_Kiffa' 'city__city_Nouadhibou'
             'city__city_Nouakchott' 'city__city_Rosso' 'edu__education']
            ''', run=True),
        P('''The four raw columns became seven model inputs: two scaled numbers, four city indicators and one
           ordered education level. get_feature_names_out shows exactly which is which, which you need later to
           read the model's coefficients. Because the transformers live inside the pipeline, clf.fit computed the
           scaler's mean and standard deviation, and the encoders' category lists, from the 450 training rows only,
           and clf.score reused them unchanged on the 150 test rows.'''),
        WARN('''Never fit a scaler or encoder on the whole dataset before splitting. The mean and standard deviation
                would then include the test rows, so the test rows influence the training data: a small leak, but
                one that grows with outliers and target-derived features, and it is invisible in the code unless
                you look for it. A pipeline makes the mistake impossible.'''),
        TIP('''Before encoding, look at value_counts() for every categorical column. Spelling variants ("Nktt",
               "Nouakchott ", "nouakchott") become separate one-hot columns and split one real category into
               several weak ones; clean them first, during data cleaning, not inside the model.'''),
        H('Missing values and prediction time'),
        P('''Real columns have gaps, and scalers and encoders refuse missing values. Each column group therefore
           gets its own small pipeline: fill the gaps first, then scale or encode. The imputer learns its fill
           value (a median, the most frequent category) from the training rows, exactly like the scaler learns its
           mean, so the same discipline applies.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from sklearn.compose import ColumnTransformer
            from sklearn.impute import SimpleImputer
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import OneHotEncoder, StandardScaler

            train = pd.DataFrame({
                "income": [42000, 55000, np.nan, 48000, 61000, 39000],
                "city": ["Rosso", "Kiffa", "Rosso", np.nan, "Nouakchott", "Kiffa"],
                "repaid": [0, 1, 0, 1, 1, 0],
            })
            pre = ColumnTransformer([
                ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), ["income"]),
                ("cat", make_pipeline(SimpleImputer(strategy="most_frequent"),
                                      OneHotEncoder(handle_unknown="ignore")), ["city"]),
            ])
            model = make_pipeline(pre, LogisticRegression()).fit(train[["income", "city"]], train["repaid"])

            new = pd.DataFrame({"city": ["Atar", None], "income": [50000, np.nan]})
            print(model.predict_proba(new).round(3))
            print(model[:-1].transform(new).round(3))
            ''', result='''
            [[0.464 0.536]
             [0.435 0.565]]
            [[ 0.157  0.     0.     0.   ]
             [-0.112  1.     0.     0.   ]]
            ''', run=True),
        P('''Two things happened at prediction time that would have crashed a hand-written script. The new rows
           arrive with their columns in a different order (city first); the ColumnTransformer selects columns by
           name, so order does not matter. The second applicant's missing income is filled with the training
           median, 48,000, and then scaled with the training mean and spread, giving -0.112. Their missing city is
           filled with the most frequent training city. Rosso and Kiffa are tied with two rows each, and
           SimpleImputer breaks ties by taking the smallest value in sorted order, so the row is treated as Kiffa:
           a quiet default worth knowing when categories are evenly spread.'''),
        TIP('''Save and ship the whole fitted pipeline, never the model alone. The scaler's mean, the imputer's
               median and the encoder's category list are part of the model: a production service that
               re-fits them on incoming data, or forgets one of them, is a different model from the one you
               evaluated.'''),
        H('Common mistakes'),
        LIST(
            'Fitting a scaler, imputer or encoder before the split, so test rows shape the training features.',
            'Integer-coding a nominal category (city = 1, 2, 3), which invents an order a linear model will use.',
            'Leaving handle_unknown at its default, so the first unseen category in production raises an error.',
            'Scaling the features for a tree-based model and believing it helped, or forgetting it for k-NN and believing the model is weak.',
            'Shipping the model without the fitted preprocessing it was trained with.',
        ),
        EX('ex1', 'Standardise by hand',
           'Compute z-scores yourself and confirm StandardScaler does the same thing.',
           '''For x = np.array([12.0, 15.0, 9.0, 30.0, 14.0]), compute z = (x - x.mean()) / x.std() and print it
              rounded to 3 decimals with np.round. Then print whether it matches
              StandardScaler().fit_transform(x.reshape(-1, 1)).ravel(), using np.allclose.''',
           solution='''
            import numpy as np
            from sklearn.preprocessing import StandardScaler

            x = np.array([12.0, 15.0, 9.0, 30.0, 14.0])
            z = (x - x.mean()) / x.std()
            print(np.round(z, 3))
            print(np.allclose(z, StandardScaler().fit_transform(x.reshape(-1, 1)).ravel()))
            ''',
           expected='''
            [-0.548 -0.137 -0.96   1.919 -0.274]
            True
            ''',
           hint='NumPy\'s x.std() uses the population formula (dividing by n), which is also what StandardScaler uses.',
           hints=['Scalers expect a 2-D array of shape (rows, features); reshape(-1, 1) turns the 1-D array into one column.'],
           checks=['(x - x.mean()) / x.std()', 'np.allclose(', 'reshape(-1, 1)'],
           starter='''
            import numpy as np
            from sklearn.preprocessing import StandardScaler

            x = np.array([12.0, 15.0, 9.0, 30.0, 14.0])
            ''',
           explanation='''StandardScaler stores the training mean (16.0) and population standard deviation, then
              applies exactly the formula above. The 30.0 lies almost two standard deviations above the mean, and
              the other values are all within one below it, which is the asymmetry an outlier produces.'''),
        EX('ex2', 'Encode a category the model has never seen',
           'Check what one-hot encoding does at prediction time with a new value.',
           '''Fit OneHotEncoder(handle_unknown="ignore", sparse_output=False) on a DataFrame with one column,
              channel, holding "web", "shop", "phone", "web". Print get_feature_names_out(), then the transform of a
              DataFrame whose channel column holds "phone" and "app".''',
           solution='''
            import pandas as pd
            from sklearn.preprocessing import OneHotEncoder

            enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
            enc.fit(pd.DataFrame({"channel": ["web", "shop", "phone", "web"]}))
            print(enc.get_feature_names_out())
            print(enc.transform(pd.DataFrame({"channel": ["phone", "app"]})))
            ''',
           expected='''
            ['channel_phone' 'channel_shop' 'channel_web']
            [[1. 0. 0.]
             [0. 0. 0.]]
            ''',
           hint='Fit on the training values, transform the new ones: the column list comes only from fit.',
           hints=['Categories are sorted alphabetically, so phone comes first.'],
           checks=['OneHotEncoder(handle_unknown="ignore"', 'enc.fit(', 'enc.transform('],
           starter='''
            import pandas as pd
            from sklearn.preprocessing import OneHotEncoder
            ''',
           explanation='''The encoder only knows the three channels it was fitted on. "phone" sets its own column;
              "app" matches none and becomes a row of zeros, which a linear model reads as "none of the known
              channels". With the default handle_unknown="error" the same call would raise an exception in
              production the first time a customer used the new app.'''),
        SUMMARY(
            'Distance-based models (k-NN, SVM, k-means), gradient-trained and penalised linear models need scaled features; tree-based models do not.',
            'StandardScaler centres and divides by the standard deviation; MinMaxScaler maps to 0-1; RobustScaler uses the median and interquartile range and resists outliers.',
            'One-hot encode categories without an order, ordinal-encode categories with one, and set handle_unknown="ignore" for values first seen in production.',
            'ColumnTransformer applies the right treatment to each column group, and inside a pipeline every transformer is fitted on training rows only.',
        ),
    ])

LESSONS = [L1, L2, L3]

QUIZ = quiz('tm-m1-quiz', 'Module 1 quiz: Preparing your data', 'm1', difficulty='Intermediate', minutes=12, questions=[
    Q('scenario', '''A bank has ten years of loan records with whether each loan was repaid, and wants to predict
       repayment for new applications. Which kind of learning is this?''',
      ['Unsupervised learning, because the future is unknown', 'Supervised classification',
       'Supervised regression', 'Semi-supervised learning, because new applications have no label'],
      1, '''Every historical row has a label (repaid or not), and the label is a category, so this is supervised
       classification. New applications lacking a label is true of every supervised problem: that is what
       predictions are for.''',
      ('isl', 'Chapter 2.1.4, Supervised versus unsupervised learning')),
    Q('code-output', 'A test set has 150 rows: 90 of class 1 and 60 of class 0. The training set has the same proportions. What does this print?',
      ['0.400', '0.500', '0.600', '1.000'], 2,
      '''The DummyClassifier always predicts the most frequent training class, class 1, which is right on 90 of
       150 test rows: 0.600. Any real model must be judged against this floor.''',
      ('sklearn-metrics', 'Dummy estimators'),
      code='''
        base = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
        print(f"{base.score(X_test, y_test):.3f}")
        '''),
    Q('mcq', 'Why is the training accuracy of an unpruned decision tree poor evidence of its quality?',
      ['Trees cannot compute accuracy on training data', 'The tree can memorise the training rows, so its training accuracy is close to perfect regardless of how well it generalises',
       'Training accuracy is always lower than test accuracy', 'Accuracy is only defined for logistic regression'],
      1, '''A tree with no depth limit keeps splitting until its leaves are pure, so it fits the training rows
       almost perfectly by construction. Only rows it never saw measure what it learned.''',
      ('sklearn-tree', 'Tips on practical use: overfitting')),
    Q('scenario', '''You compared twelve feature sets by their test-set score and kept the best one, which scored 0.91.
       What is the most accurate statement about 0.91?''',
      ['It is an unbiased estimate of performance on new data', 'It is probably optimistic, because the test set was used to choose',
       'It is probably pessimistic, because more features were tried', 'It is exact, because the test set was never used for training'],
      1, '''Choosing the best of many candidates by their test score uses the test set for a decision, so the winning
       score includes luck that favoured it. Decisions belong on a validation set or in cross-validation; the
       test set gives one final number.''',
      ('sklearn-cv', '3.1 Cross-validation: the problem with tuning on the test set')),
    Q('multiple-answer', '''Which of these situations call for something other than a plain random train/test split?
       (1) several rows per customer; (2) predicting next month's demand from past months; (3) the same order exported twice in the raw data; (4) 569 independent patients with one row each.''',
      ['1 and 2 only', '1, 2 and 3', '2 and 4', 'All four'], 1,
      '''Grouped rows need a group split, time order needs a time-based split, and duplicates must be removed
       before splitting. Independent rows, one per patient, are exactly the case a random split assumes.''',
      ('sklearn-cv', '3.1.2.3 Cross-validation iterators for grouped data')),
    Q('mcq', 'Which model\'s predictions would change least if you skipped feature scaling?',
      ['k-nearest neighbours', 'A support vector machine with an RBF kernel', 'A random forest', 'Ridge regression'],
      2, '''A forest is built from trees, and each split compares one feature with a threshold, so stretching a
       feature does not change which rows go left or right. The other three depend on distances or on a penalty
       that compares coefficient sizes across features.''',
      ('sklearn-preprocessing', '8.3.1 Standardization, or mean removal and variance scaling')),
    Q('code-output', 'What does the second line print?',
      ['[[0. 1.]]', '[[0. 0.]]', 'A ValueError about an unknown category', '[[1. 1.]]'], 1,
      '''With handle_unknown="ignore", a category not seen during fit becomes all zeros. The encoder knows only
       "bus" and "car", so "bike" matches neither column.''',
      ('sklearn-preprocessing', '8.3.4 Encoding categorical features'),
      code='''
        enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        enc.fit(pd.DataFrame({"mode": ["car", "bus", "car"]}))
        print(enc.transform(pd.DataFrame({"mode": ["bike"]})))
        '''),
    Q('find-the-bug', 'This code produces a test score that is slightly too optimistic. Why?',
      ['StandardScaler should be fitted after the model', 'The scaler was fitted on all rows, so the test rows influenced the training data',
       'train_test_split must be called with shuffle=False', 'LogisticRegression cannot be used with scaled data'],
      1, '''fit_transform on X computes the mean and standard deviation from every row, test rows included, and
       those statistics shape the training features. Split first, or better, put the scaler in a pipeline so it
       is fitted on the training rows only.''',
      ('sklearn-pitfalls', 'Data leakage during pre-processing'),
      code='''
        X_scaled = StandardScaler().fit_transform(X)
        X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, random_state=0)
        model = LogisticRegression().fit(X_train, y_train)
        print(model.score(X_test, y_test))
        '''),
    Q('true-false', 'True or false: a column of education levels (primary, secondary, university) is better encoded with an OrdinalEncoder given that order than with one-hot encoding, when the model is linear and the levels have a natural order.',
      ['True', 'False'], 0,
      '''The levels have a genuine order, so mapping them to 0, 1, 2 in that order is honest and lets a linear
       model learn one trend with one coefficient. One-hot would also work, but discards the order. The order must
       be given explicitly, because the default is alphabetical.''',
      ('sklearn-preprocessing', 'OrdinalEncoder')),
    Q('mcq', 'An income column has a few genuine values ten times larger than the rest, and you are fitting k-NN. Which scaler keeps the ordinary incomes usefully spread out?',
      ['MinMaxScaler', 'StandardScaler', 'RobustScaler', 'No scaler'],
      2, '''RobustScaler subtracts the median and divides by the interquartile range, statistics that a few extreme
       values barely move. MinMaxScaler squeezes the ordinary values towards 0, and StandardScaler is pulled by the
       outliers through the standard deviation.''',
      ('sklearn-preprocessing', 'Scaling data with outliers')),
])
