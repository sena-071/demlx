"""Training Your First Model, module 2: Training and predicting.

Rewrites the stubs tm-l4, tm-l5 and tm-l6 with the same ids; the module quiz keeps the id tm-q1.
"""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, Q, lesson, quiz

M = ('m2', 'Training and Predicting')

L4 = lesson(
    'tm-l4', 'Choosing a Model', 'm2',
    objectives=[
        'Describe the main families of models and what kind of pattern each can represent',
        'Compare several candidate models fairly, on the same folds, against a baseline',
        'Weigh accuracy against interpretability, data size, training cost and prediction speed',
        'Apply the one-standard-error rule to prefer a simpler model when scores are close',
    ],
    prerequisites=[
        'Module 1 of this course: splitting, baselines and pipelines',
        'Core ML Algorithms: linear regression, k-nearest neighbours and decision trees',
    ],
    references=[
        ('sklearn-estimator-map', '14. Choosing the right estimator'),
        ('isl', 'Chapter 2.1.3, The trade-off between prediction accuracy and model interpretability'),
        ('sklearn-cv', '3.1.1 Computing cross-validated metrics'),
        ('esl', 'Section 7.10, Cross-validation, and the one-standard-error rule'),
        ('sklearn-toy', 'Diabetes dataset'),
    ],
    blocks=[
        P('''There is no best algorithm. A model family is a set of shapes it is able to draw through the data, and
           which shape fits depends on the data: a straight line is perfect for a straight relationship and hopeless
           for a curved one, and a deep tree can draw almost anything, including the noise. Choosing a model
           therefore means trying a few sensible candidates and measuring them honestly, not picking a favourite.
           This lesson gives you the candidates and the measurement.'''),
        H('The families you will meet'),
        TABLE(['Family', 'What it can represent', 'Strengths', 'Weaknesses'], [
            ['Linear (linear and logistic regression, Ridge, Lasso)', 'A weighted sum of the features', 'Fast, stable with little data, coefficients are readable', 'Misses curves and interactions unless you engineer them as features'],
            ['Nearest neighbours', 'Whatever the closest training rows say', 'No training step, makes no assumption about shape', 'Needs scaling, slow to predict on large data, weak with many features'],
            ['Decision tree', 'Axis-aligned rules: if income > 40,000 and age < 30 then ...', 'Readable rules, no scaling, handles mixed feature types', 'A single tree is unstable and overfits easily'],
            ['Ensembles of trees (random forest, gradient boosting)', 'Many trees averaged or added together', 'Usually the strongest on tables of mixed features', 'Less interpretable, more settings, larger to store'],
            ['Support vector machines', 'A widest-margin boundary, curved with a kernel', 'Strong on small and medium data with clear margins', 'Needs scaling, slow on large data, probabilities are an add-on'],
            ['Neural networks', 'Layers of learned features', 'Images, text, audio, very large data', 'Need much data and tuning; often beaten by boosting on small tables'],
        ]),
        H('Why no family wins everywhere'),
        P('''Every learning algorithm makes assumptions about the shape of the answer, because data alone cannot
           say what happens between and beyond the rows you have. A linear model assumes the effect of each feature
           is constant and additive. k-NN assumes that rows close together have similar labels. A tree assumes the
           answer changes in steps along individual features. When the assumption matches the world, the model
           learns quickly from little data; when it does not, no amount of tuning fully repairs it. This is the
           practical meaning of the "no free lunch" results: averaged over every conceivable problem, no algorithm
           beats any other, so the only way to know which assumption suits your problem is to test them.'''),
        P('''Data size shifts the balance. Flexible models, such as deep trees, forests and neural networks, make
           weak assumptions and need many rows to pin the answer down. Rigid models make strong assumptions and
           need few. With a few hundred rows a linear model often matches a forest; with a few hundred thousand
           the forest usually pulls ahead, because it finally has enough evidence to learn the curves and
           interactions the linear model cannot express. Lesson 9 makes this visible with learning curves.'''),
        P('''The Regression, Classification and Advanced Machine Learning courses study each family properly. Here
           the goal is the process: given a new problem, line up a few of them and let the data decide.'''),
        H('A fair comparison'),
        P('''A comparison is fair when every candidate is scored on the same rows, with the same metric, by a
           procedure none of them could influence. The tool for this is cross-validation, which lesson 8 explains
           in depth. For now, one sentence is enough: cross_val_score splits the training data into five parts,
           trains on four and scores on the fifth, rotates through all five, and returns the five scores. Their
           mean is the estimate; their spread shows how much it can be trusted.'''),
        P('''The diabetes dataset records ten measurements (age, sex, body mass index, blood pressure and six blood
           serum values) for 442 patients, and a number describing how far each patient's disease progressed after
           one year. The task is regression, scored by root mean squared error (RMSE), the typical size of an
           error in the target's own units. Lower is better.'''),
        F(r'\mathrm{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^{n}\left(y_i - \hat{y}_i\right)^2}',
          ('n', 'the number of rows scored'),
          ('y_i', 'the true value for row i'),
          (r'\hat{y}_i', 'the model\'s prediction for row i')),
        CODE('python', '''
            from sklearn.datasets import load_diabetes
            from sklearn.model_selection import cross_val_score, train_test_split
            from sklearn.dummy import DummyRegressor
            from sklearn.linear_model import LinearRegression, Ridge
            from sklearn.neighbors import KNeighborsRegressor
            from sklearn.tree import DecisionTreeRegressor
            from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_diabetes(return_X_y=True, as_frame=True)
            print(X.shape, f"target mean {y.mean():.1f}, sd {y.std():.1f}")
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)

            candidates = {
                "mean (baseline)": DummyRegressor(),
                "linear regression": LinearRegression(),
                "ridge": make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
                "k-NN (k=10)": make_pipeline(StandardScaler(), KNeighborsRegressor(n_neighbors=10)),
                "tree (depth 3)": DecisionTreeRegressor(max_depth=3, random_state=0),
                "random forest": RandomForestRegressor(n_estimators=200, min_samples_leaf=5, random_state=0),
                "gradient boosting": HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, random_state=0),
            }
            for name, model in candidates.items():
                rmse = -cross_val_score(model, X_train, y_train, cv=5,
                                        scoring="neg_root_mean_squared_error")
                print(f"{name:<18} RMSE {rmse.mean():5.1f} (+/- {rmse.std():.1f})")
            ''', result='''
            (442, 10) target mean 152.1, sd 77.1
            mean (baseline)    RMSE  78.3 (+/- 3.4)
            linear regression  RMSE  53.7 (+/- 1.9)
            ridge              RMSE  53.6 (+/- 1.8)
            k-NN (k=10)        RMSE  56.4 (+/- 1.5)
            tree (depth 3)     RMSE  59.2 (+/- 2.6)
            random forest      RMSE  55.7 (+/- 2.1)
            gradient boosting  RMSE  54.9 (+/- 2.4)
            ''', run=True),
        P('''Read the table from the top. The baseline, which predicts the training mean for everyone, is off by
           about 78 on average; that is just the spread of the target. Every real model beats it clearly, so the
           features carry signal. The two linear models come out on top at about 54, and the forest and boosting,
           which are usually strongest on tables, do not beat them here. With 353 training rows and a
           relationship that is close to linear, the simplest family wins.'''),
        P('''Look also at the numbers in brackets, the standard deviation across folds. Ridge at 53.6 and linear
           regression at 53.7 differ by 0.1 with a fold-to-fold spread near 2: they are tied. Gradient boosting at
           54.9 is within one spread of them too. The honest summary is "linear models are as good as anything
           tried, and simpler", not "Ridge wins".'''),
        TIP('''scikit-learn scorers follow the rule "higher is better", so error metrics come back negated, with
               names starting neg_. Multiply by -1 to read them, as the code does, and never take the maximum of a
               raw RMSE list believing it is the best score.'''),
        H('Prefer the simpler model when scores are close'),
        P('''When two candidates are within noise of each other, choose the simpler one: it is faster, easier to
           explain, and less likely to have fitted quirks of this particular sample. The one-standard-error rule
           makes this a procedure rather than a feeling. Find the best mean score; compute its standard error
           (the fold standard deviation divided by the square root of the number of folds); then choose the
           simplest candidate whose mean is within one standard error of the best.'''),
        F(r'\mathrm{SE} = \frac{s}{\sqrt{k}} \qquad \text{choose the simplest model with } \bar{m} \ge \bar{m}_{\text{best}} - \mathrm{SE}_{\text{best}}',
          ('s', 'the standard deviation of the fold scores of the best model'),
          ('k', 'the number of folds'),
          (r'\bar{m}', 'a candidate\'s mean score (for accuracy, where higher is better)')),
        P('''The rule needs candidates ordered by simplicity, which is a judgement you make before looking at the
           scores: a shallower tree is simpler than a deeper one, a linear model simpler than a forest, fewer
           features simpler than more. Exercise 2 applies the rule by hand.'''),
        H('Beyond the score'),
        P('''Accuracy is one requirement among several. Before you commit, check each candidate against the
           constraints of where it will run.'''),
        TABLE(['Question', 'Why it can override the score'], [
            ['Must a person understand individual decisions?', 'Lending and medical decisions often need reasons a linear model or a short tree can give directly'],
            ['How many rows will there be, and how fast must training be?', 'k-NN prediction slows as the data grows; SVMs scale poorly beyond tens of thousands of rows'],
            ['How fast must one prediction be, and on what hardware?', 'A 500-tree forest on a small server may be too slow for a request that must answer in milliseconds'],
            ['Will the data drift?', 'Simpler models degrade more gracefully and are cheaper to retrain'],
            ['Who will maintain it?', 'A model the team understands is a model the team can fix'],
        ]),
        P('''A useful habit is to keep the baseline and one simple, interpretable model in every comparison, even
           when you expect a complex model to win. If the complex model wins by a wide margin, you have learned the
           data has structure the simple one misses. If it wins by a hair, you have a strong argument for shipping
           the simple one.'''),
        WARN('''Comparing models with different random splits, different preprocessing done outside the pipeline,
                or different metrics is not a comparison. Pass the same X_train, y_train, cv and scoring to every
                candidate, and put any preprocessing a model needs inside its own pipeline.'''),
        H('A starting shortlist'),
        P('''For a new tabular problem, a reasonable first round is: the baseline; a regularised linear model with
           scaling; a gradient-boosted tree model with default settings. Those three cost minutes and usually
           bracket what is achievable. Add k-NN or an SVM when the data is small and numeric, and a single shallow
           tree when you need to show stakeholders a rule they can read. Neural networks belong in the first round
           for images, audio and text, which the Deep Learning course covers, and rarely for small tables.'''),
        H('Common mistakes'),
        LIST(
            'Starting with the most complex model because it is fashionable, before a baseline and a linear model.',
            'Declaring a winner from a difference smaller than the fold-to-fold spread.',
            'Comparing candidates on different splits or different metrics.',
            'Forgetting to scale for k-NN, SVM or regularised linear models and concluding the model is weak.',
            'Choosing on accuracy alone when the deployment needs explanations or fast predictions.',
        ),
        EX('ex1', 'Compare four classifiers on the wine data',
           'Run a fair cross-validated comparison with a baseline.',
           '''Load load_wine(return_X_y=True). Score four candidates with cross_val_score(model, X, y, cv=5): a
              DummyClassifier(), a pipeline of StandardScaler and LogisticRegression(max_iter=1000), a pipeline of
              StandardScaler and KNeighborsClassifier(), and DecisionTreeClassifier(max_depth=3, random_state=0).
              Store the mean scores in a dict under the names baseline, logistic, knn and tree, print each as
              name padded to 9 characters and the score to three decimals, then print "best:" and the name with the
              highest mean.''',
           solution='''
            from sklearn.datasets import load_wine
            from sklearn.model_selection import cross_val_score
            from sklearn.dummy import DummyClassifier
            from sklearn.linear_model import LogisticRegression
            from sklearn.neighbors import KNeighborsClassifier
            from sklearn.tree import DecisionTreeClassifier
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_wine(return_X_y=True)
            models = {
                "baseline": DummyClassifier(),
                "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
                "knn": make_pipeline(StandardScaler(), KNeighborsClassifier()),
                "tree": DecisionTreeClassifier(max_depth=3, random_state=0),
            }
            scores = {name: cross_val_score(m, X, y, cv=5).mean() for name, m in models.items()}
            for name, s in scores.items():
                print(f"{name:<9} {s:.3f}")
            print("best:", max(scores, key=scores.get))
            ''',
           expected='''
            baseline  0.399
            logistic  0.983
            knn       0.949
            tree      0.893
            best: logistic
            ''',
           hint='A dict comprehension can hold the four mean scores: {name: cross_val_score(m, X, y, cv=5).mean() for name, m in models.items()}.',
           hints=['max(scores, key=scores.get) returns the key whose value is largest.'],
           checks=['cross_val_score(', 'cv=5', 'DummyClassifier()', 'KNeighborsClassifier()', 'max(scores, key=scores.get)'],
           starter='''
            from sklearn.datasets import load_wine
            from sklearn.model_selection import cross_val_score
            # build the four candidates, score them, print, then print the best
            ''',
           explanation='''All four are scored on the same five folds of the same data, so the comparison is fair.
              The scaled linear model wins comfortably; the depth-3 tree is weakest because axis-aligned splits
              approximate the boundaries between cultivars more coarsely. With cv=5 on a classifier,
              cross_val_score stratifies the folds automatically.'''),
        EX('ex2', 'Apply the one-standard-error rule',
           'Turn "prefer the simpler model when it is close" into code.',
           '''results maps four trees, ordered from simplest to most complex, to (mean accuracy, standard deviation
              over 5 folds): "depth 2": (0.912, 0.021), "depth 4": (0.925, 0.018), "depth 8": (0.931, 0.024),
              "unlimited": (0.929, 0.030). Find the best mean, compute threshold = best mean minus its standard
              deviation divided by math.sqrt(5), and choose the first (simplest) candidate whose mean is at least
              the threshold. Print "best: depth 8 (0.931)" in that format, then "threshold:" to three decimals,
              then "chosen:" and the name.''',
           solution='''
            import math

            results = {
                "depth 2": (0.912, 0.021),
                "depth 4": (0.925, 0.018),
                "depth 8": (0.931, 0.024),
                "unlimited": (0.929, 0.030),
            }
            best = max(results, key=lambda k: results[k][0])
            mean, std = results[best]
            threshold = mean - std / math.sqrt(5)
            chosen = next(k for k, (m, s) in results.items() if m >= threshold)
            print(f"best: {best} ({mean:.3f})")
            print(f"threshold: {threshold:.3f}")
            print(f"chosen: {chosen}")
            ''',
           expected='''
            best: depth 8 (0.931)
            threshold: 0.920
            chosen: depth 4
            ''',
           hint='Dictionaries keep insertion order, so iterating over results visits the candidates from simplest to most complex.',
           hints=['next() over a generator expression returns the first item that satisfies the condition.',
                  'The standard error is 0.024 / sqrt(5), about 0.011, so the threshold is about 0.920.'],
           checks=['math.sqrt(5)', 'max(results', 'next(', '>= threshold'],
           starter='''
            import math

            results = {
                "depth 2": (0.912, 0.021),
                "depth 4": (0.925, 0.018),
                "depth 8": (0.931, 0.024),
                "unlimited": (0.929, 0.030),
            }
            ''',
           explanation='''Depth 8 has the best mean, but depth 4 is only 0.006 behind, less than one standard error.
              The rule picks depth 4: a much smaller tree whose score the folds cannot distinguish from the best.
              Depth 2, at 0.912, is below the threshold, so simplicity alone does not win; the rule only breaks
              ties that the data cannot resolve.'''),
        SUMMARY(
            'No model family is best everywhere; each can represent different shapes, so compare a few candidates.',
            'A fair comparison uses the same folds, the same metric and preprocessing inside each candidate\'s pipeline, and always includes a baseline.',
            'Report the spread across folds; differences smaller than it are not evidence.',
            'The one-standard-error rule chooses the simplest model whose score is within one standard error of the best.',
            'Interpretability, data size, training and prediction cost, and maintainability can outweigh a small gain in score.',
        ),
    ])

L5 = lesson(
    'tm-l5', 'Fitting a Model: Estimators, Pipelines and Leakage', 'm2',
    objectives=[
        'Use the scikit-learn estimator interface: fit, predict, transform, score, get_params and set_params',
        'Inspect what a fitted model learned through its trailing-underscore attributes',
        'Build, inspect and reconfigure a Pipeline, and clone it for a fresh fit',
        'Recognise data leakage, including selection and preprocessing done before cross-validation, and prevent it with pipelines',
    ],
    prerequisites=[
        'Lessons 1 to 4 of this course',
        'Python Foundations: classes and methods (what calling a method on an object means)',
    ],
    references=[
        ('sklearn-pitfalls', '11.2 Data leakage, and how pipelines prevent it'),
        ('sklearn-compose', '8.1 Pipelines and composite estimators'),
        ('sklearn-feature-selection', '1.13.6 Feature selection as part of a pipeline'),
        ('esl', 'Section 7.10.2, The wrong and right way to do cross-validation'),
    ],
    blocks=[
        P('''Every model in scikit-learn, and every preprocessing step, follows one small interface. Once you know
           it you can read almost any scikit-learn code, swap one model for another in a single line, and chain
           steps into a pipeline that cannot leak. This lesson takes the interface apart, then shows the most
           damaging mistake it protects you from.'''),
        H('The estimator interface'),
        TABLE(['Method or attribute', 'Who has it', 'What it does'], [
            ['Constructor arguments, e.g. LogisticRegression(C=0.1)', 'Every estimator', 'Hyperparameters: choices you make before seeing data. Nothing is learned yet'],
            ['fit(X, y)', 'Every estimator', 'Learns from data and returns the estimator itself'],
            ['predict(X)', 'Models', 'Returns predictions for new rows'],
            ['predict_proba(X)', 'Most classifiers', 'Returns one probability per class for each row'],
            ['transform(X)', 'Transformers (scalers, encoders, imputers)', 'Applies what was learned in fit to new rows'],
            ['fit_transform(X)', 'Transformers', 'fit followed by transform on the same rows; only ever on training data'],
            ['score(X, y)', 'Models', 'Default metric: accuracy for classifiers, R squared for regressors'],
            ['Attributes ending in _, e.g. coef_, mean_', 'Fitted estimators', 'What was learned. They do not exist before fit'],
            ['get_params(), set_params()', 'Every estimator', 'Read and change hyperparameters'],
        ]),
        P('''The split between constructor arguments and learned attributes is the key idea. Hyperparameters are
           yours; you set them. Parameters, the trailing-underscore attributes, are the model's; fit sets them
           from data. A StandardScaler's hyperparameters say whether to centre and scale. Its learned mean_ and
           scale_ are computed from whatever rows you pass to fit, which is why those rows must be training rows.'''),
        H('Looking inside a fitted pipeline'),
        P('''make_pipeline names each step after its class in lower case. named_steps gives you each fitted step
           by name, so you can read what it learned.'''),
        CODE('python', '''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split
            from sklearn.impute import SimpleImputer
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_breast_cancer(return_X_y=True, as_frame=True)
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.25, stratify=y, random_state=42)

            pipe = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                                 LogisticRegression(max_iter=1000))
            print(list(pipe.named_steps))
            fitted = pipe.fit(X_train, y_train)
            print(fitted is pipe)

            lr = pipe.named_steps["logisticregression"]
            print(lr.coef_.shape, lr.n_features_in_, round(float(lr.intercept_[0]), 3))
            print(pipe.named_steps["standardscaler"].mean_[:3].round(2))
            ''', result='''
            ['simpleimputer', 'standardscaler', 'logisticregression']
            True
            (1, 30) 30 0.281
            [14.08 19.3  91.59]
            ''', run=True, chain=True),
        P('''fit returned the pipeline itself, which is why calls can be chained as in make_pipeline(...).fit(...).
           The logistic regression learned one coefficient per feature (30) and an intercept. The scaler learned
           30 means; the first three are the training averages of mean radius, mean texture and mean perimeter.
           When you later call pipe.predict(X_test), the test rows are imputed with the training medians, scaled
           with these training means, and only then passed to the coefficients.'''),
        H('Changing settings and starting fresh'),
        P('''Inside a pipeline, a step's hyperparameter is addressed as step name, two underscores, parameter
           name. This double-underscore path is also how the tuning tools in lesson 10 search over settings.'''),
        CODE('python', '''
            from sklearn.base import clone

            pipe.set_params(logisticregression__C=0.1)
            print(f"test accuracy with C=0.1: {pipe.fit(X_train, y_train).score(X_test, y_test):.3f}")

            fresh = clone(pipe)
            print(fresh.get_params()["logisticregression__C"])
            print(hasattr(fresh.named_steps["logisticregression"], "coef_"))
            ''', result='''
            test accuracy with C=0.1: 0.979
            0.1
            False
            ''', run=True, chain=True),
        P('''C is the inverse of regularisation strength in logistic regression: a smaller C pulls the coefficients
           harder towards zero. clone copies the settings, including C=0.1, but none of the learned attributes, so
           the clone is an unfitted estimator ready for a different training set. Cross-validation does exactly
           this internally: it clones your pipeline for every fold, so no fold's fit can affect another's.'''),
        H('What cross-validation does with your pipeline'),
        P('''cross_val_score(pipe, X, y, cv=5) is nothing more than the interface used in a loop. Knowing the loop
           tells you exactly which rows each step sees.'''),
        LIST(
            'Split the rows into five folds (stratified, for a classifier).',
            'For each fold in turn: clone the pipeline, giving an unfitted copy with the same settings.',
            'Call fit on the other four folds. Every step runs fit or fit_transform on those rows only: the imputer learns its medians, the scaler its means, the model its coefficients.',
            'Call score on the held-out fold. Every transformer runs transform with what it learned, and the model predicts.',
            'Return the five scores. Your original pipeline object is never fitted by this call.',
        ),
        P('''The last point surprises people: after cross_val_score, pipe is still unfitted, and calling
           pipe.predict raises NotFittedError. Cross-validation estimates how well the recipe works; to get a model
           you can use, fit the recipe once more on all the training rows. The five fitted copies made during
           cross-validation are discarded; they each saw only four fifths of the data.'''),
        TIP('''Calling fit again on the same object discards what it learned before. Estimators do not accumulate
               data across calls to fit; if you want to keep a model trained on one set and train another, clone
               it first.'''),
        H('Writing your own transformer'),
        P('''Because the interface is so small, you can write a step of your own and it will work everywhere a
           built-in one does: in pipelines, in cross-validation, in tuning. Inherit from BaseEstimator, which
           supplies get_params and set_params from the constructor's arguments, and TransformerMixin, which
           supplies fit_transform. Then follow three rules: the constructor only stores its arguments; fit learns
           and stores attributes ending in an underscore and returns self; transform uses only what fit stored.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.base import BaseEstimator, TransformerMixin, clone


            class QuantileClipper(BaseEstimator, TransformerMixin):
                """Clip each column to quantiles learned from the training rows."""

                def __init__(self, lower=0.01, upper=0.99):
                    self.lower = lower
                    self.upper = upper

                def fit(self, X, y=None):
                    X = np.asarray(X, dtype=float)
                    self.low_ = np.quantile(X, self.lower, axis=0)
                    self.high_ = np.quantile(X, self.upper, axis=0)
                    return self

                def transform(self, X):
                    return np.clip(np.asarray(X, dtype=float), self.low_, self.high_)


            rng = np.random.default_rng(0)
            train = rng.normal(50_000, 8_000, size=(200, 1)).round(-2)
            train[0] = 950_000
            clip = QuantileClipper().fit(train)
            print("learned bounds:", clip.low_.round(0), clip.high_.round(0))
            print(clip.transform([[30_000], [50_000], [2_000_000]]).ravel())
            print(clip.get_params())
            fresh = clone(clip)
            print(fresh.get_params(), hasattr(fresh, "high_"))
            ''', result='''
            learned bounds: [31397.] [65703.]
            [31397. 50000. 65703.]
            {'lower': 0.01, 'upper': 0.99}
            {'lower': 0.01, 'upper': 0.99} False
            ''', run=True),
        P('''The clipper learned its bounds from 200 training incomes, one of them an outlier of 950,000; because
           the bounds are the 1st and 99th percentiles, the single outlier barely moves them. New values are
           pulled inside the bounds: 30,000 rises to 31,397 and 2,000,000 falls to 65,703. get_params and clone
           work without any extra code, because BaseEstimator reads the constructor's arguments. That is why the
           constructor must store its arguments unchanged: if __init__ computed something from them, clone would
           not reproduce it, and tuning tools that call set_params would silently use stale values.'''),
        TIP('''For a stateless transformation, one that learns nothing, such as np.log1p or extracting the hour
               from a timestamp, FunctionTransformer wraps a plain function and saves you the class. Write a class
               when the step must learn something from the training rows.'''),
        H('Data leakage'),
        P('''Leakage is any route by which information that would not be available when the model is used finds
           its way into training. The model learns from it, the evaluation rewards it, and the score you report is
           higher than anything the model will achieve in use. Leakage is dangerous precisely because nothing
           fails: the code runs and the number looks great.'''),
        P('''The most instructive case is choosing features before cross-validation. Here the data is pure noise:
           2,000 random features and random labels for 60 rows, so no honest procedure can beat 0.50. A common
           workflow picks the 20 features most associated with the label, then cross-validates a model on them.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.feature_selection import SelectKBest, f_classif
            from sklearn.model_selection import cross_val_score

            rng = np.random.default_rng(0)
            X_noise = rng.normal(size=(60, 2000))
            y_noise = rng.integers(0, 2, 60)

            X_selected = SelectKBest(f_classif, k=20).fit_transform(X_noise, y_noise)
            leaky = cross_val_score(LogisticRegression(max_iter=1000), X_selected, y_noise, cv=5).mean()

            honest_pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression(max_iter=1000))
            honest = cross_val_score(honest_pipe, X_noise, y_noise, cv=5).mean()

            print(f"selection before CV:  {leaky:.2f}")
            print(f"selection inside CV:  {honest:.2f}")
            ''', result='''
            selection before CV:  0.95
            selection inside CV:  0.50
            ''', run=True, chain=True),
        P('''The first workflow reports 95% accuracy on noise. Among 2,000 random columns, some will by chance line
           up with the 60 random labels, and SelectKBest found exactly those, using every row's label, including
           the rows that later serve as validation folds. The model then "predicts" labels that were used to choose
           its inputs. In the second workflow selection happens inside the pipeline, so each fold selects features
           from its own training part only, and the score drops to the truth: 0.50.'''),
        P('''This is not a contrived trap. The same structure appears whenever a step that looks at the labels runs
           on all the data before splitting: selecting genes in a medical study, choosing keywords for a text
           model, picking the "most predictive" columns from a wide warehouse table. The Elements of Statistical
           Learning calls it the wrong way to do cross-validation, and it has appeared in published research.'''),
        H('A catalogue of leaks'),
        TABLE(['Leak', 'Example', 'Prevention'], [
            ['Preprocessing on all rows', 'Scaler or imputer fitted before the split', 'Put every fitted step in the pipeline'],
            ['Label-driven selection on all rows', 'SelectKBest before cross-validation', 'Selection inside the pipeline'],
            ['Target leakage', 'A "treatment given" column when predicting the diagnosis that caused it', 'For each feature, ask when it becomes known; drop those known only after the label'],
            ['Train-test contamination', 'Duplicates, or the same customer on both sides', 'Deduplicate, then split by group'],
            ['Temporal leakage', 'Training on next month to predict last month; using a 30-day average that includes the future', 'Split by time; compute rolling features from the past only'],
            ['Tuning on the test set', 'Trying settings until the test score is good', 'Tune on validation or cross-validation; test once'],
        ]),
        WARN('''A score that seems too good is a reason to search for leakage before celebrating. Ask which single
                feature drives the model; if it is something like an account closure date when predicting churn,
                the model has learned to read the answer.'''),
        H('Common mistakes'),
        LIST(
            'Calling fit_transform on test data, which refits the transformer on the test rows.',
            'Reading coef_ or mean_ before fit and getting an AttributeError, or from the wrong fitted object.',
            'Running feature selection, scaling or imputation on the full dataset before cross-validation.',
            'Reusing a fitted estimator for a second experiment without clone, so the first fit is overwritten.',
            'Accepting a near-perfect score without asking which feature produces it.',
        ),
        EX('ex1', 'Configure and fit a pipeline',
           'Build a three-step pipeline, change a hyperparameter through it, and score it.',
           '''Using the breast cancer split from the lesson (test_size=0.25, stratify=y, random_state=42, as_frame=True),
              build make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=1000)).
              Set C to 0.1 with set_params using the step__parameter syntax, fit on the training rows, print the list
              of step names, then "test accuracy:" and the test score to three decimals.''',
           solution='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split
            from sklearn.impute import SimpleImputer
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_breast_cancer(return_X_y=True, as_frame=True)
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.25, stratify=y, random_state=42)
            pipe = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                                 LogisticRegression(max_iter=1000))
            pipe.set_params(logisticregression__C=0.1)
            pipe.fit(X_train, y_train)
            print(list(pipe.named_steps))
            print(f"test accuracy: {pipe.score(X_test, y_test):.3f}")
            ''',
           expected='''
            ['simpleimputer', 'standardscaler', 'logisticregression']
            test accuracy: 0.979
            ''',
           hint='make_pipeline names each step with its class name in lower case.',
           hints=['The parameter path is logisticregression__C, with two underscores.'],
           checks=['make_pipeline(', 'set_params(logisticregression__C=0.1)', 'pipe.fit(X_train, y_train)',
                   'pipe.score(X_test, y_test)'],
           starter='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split
            from sklearn.impute import SimpleImputer
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            ''',
           explanation='''The breast cancer data has no missing values, so the imputer changes nothing here, but
              keeping it in the pipeline means the model will not crash the first time a measurement is missing
              in production. set_params reaches into the named step, and score runs every step's transform on the
              test rows before the classifier predicts.'''),
        EX('ex2', 'Find and fix the leak',
           'Measure a leaky workflow, then repair it with a pipeline.',
           '''Create noise data: rng = np.random.default_rng(1), X = rng.normal(size=(80, 1000)),
              y = rng.integers(0, 2, 80). First reproduce the leaky workflow: select k=10 features with
              SelectKBest(f_classif, k=10).fit_transform(X, y), then cross-validate LogisticRegression(max_iter=1000)
              with cv=5 on the selected columns and print "leaky:" and the mean to two decimals. Then put the
              selector and the model in one pipeline, cross-validate it on all of X, and print "honest:" and its
              mean the same way.''',
           solution='''
            import numpy as np
            from sklearn.feature_selection import SelectKBest, f_classif
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import cross_val_score
            from sklearn.pipeline import make_pipeline

            rng = np.random.default_rng(1)
            X = rng.normal(size=(80, 1000))
            y = rng.integers(0, 2, 80)

            leaky_X = SelectKBest(f_classif, k=10).fit_transform(X, y)
            print(f"leaky:  {cross_val_score(LogisticRegression(max_iter=1000), leaky_X, y, cv=5).mean():.2f}")
            honest = make_pipeline(SelectKBest(f_classif, k=10), LogisticRegression(max_iter=1000))
            print(f"honest: {cross_val_score(honest, X, y, cv=5).mean():.2f}")
            ''',
           expected='''
            leaky:  0.84
            honest: 0.47
            ''',
           hint='The fix is structural: the selector must be fitted inside each fold, which is what a pipeline passed to cross_val_score does.',
           hints=['Pass the full X, not the selected columns, to cross_val_score in the honest version.'],
           checks=['SelectKBest(f_classif, k=10)', 'make_pipeline(SelectKBest', 'cross_val_score(honest, X, y, cv=5)'],
           starter='''
            import numpy as np
            from sklearn.feature_selection import SelectKBest, f_classif
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import cross_val_score
            from sklearn.pipeline import make_pipeline

            rng = np.random.default_rng(1)
            X = rng.normal(size=(80, 1000))
            y = rng.integers(0, 2, 80)
            ''',
           explanation='''The labels are random, so the true accuracy of any model is 0.50. The leaky version
              reports 0.84 because the ten columns were chosen using the labels of the validation folds too. The
              honest pipeline scores 0.47, which is chance: with 80 rows, a few points either side of 0.50 is
              ordinary noise.'''),
        SUMMARY(
            'Hyperparameters are set in the constructor; learned parameters end in an underscore and exist only after fit.',
            'fit learns and returns the estimator; transform and predict apply what was learned; fit_transform belongs on training data only.',
            'named_steps, set_params with step__param, and clone let you inspect, reconfigure and refit a pipeline.',
            'Leakage lets the evaluation see information the model will not have in use; selecting features or fitting preprocessing on all rows before cross-validation is a classic case.',
            'A pipeline passed to cross-validation refits every step inside each fold, which closes the most common leaks.',
        ),
    ])

L6 = lesson(
    'tm-l6', 'Feature Engineering and Making Predictions', 'm2',
    objectives=[
        'Engineer features that expose structure to a model: log transforms, ratios, date parts and cyclical encodings',
        'Explain why a feature that helps one model family can be useless to another',
        'Produce class predictions and probabilities, and move the decision threshold to match the cost of each mistake',
        'Save a fitted pipeline, reload it, and predict safely on new data',
    ],
    prerequisites=[
        'Lessons 3 and 5 of this course: encoding, pipelines and leakage',
        'Math for ML or Statistics for ML: logarithms and skewed distributions',
    ],
    references=[
        ('sklearn-preprocessing', '8.3.7 Custom transformers (FunctionTransformer)'),
        ('sklearn-threshold', '3.3 Tuning the decision threshold for class prediction'),
        ('sklearn-persistence', 'Model persistence with joblib and skops'),
        ('pandas-timeseries', 'Time series / date functionality: the dt accessor'),
        ('google-mlcc', 'Feature engineering and data transformation'),
    ],
    blocks=[
        P('''Models only see the columns you give them. Feature engineering is reshaping those columns so the
           pattern you know is there becomes easy for the model to find: a relationship that is curved in income
           becomes straight in the logarithm of income; a risk that depends on debt relative to income becomes
           one column instead of a diagonal the model must approximate. On tables of business data, good features
           often matter more than the choice between two strong models.'''),
        H('Log transforms for skewed quantities'),
        P('''Incomes, prices, populations and transaction amounts are skewed: most values are modest and a few are
           enormous. Many relationships with such quantities work in ratios rather than differences. An extra
           10,000 matters far more to someone earning 20,000 than to someone earning 500,000. Taking the logarithm
           turns ratios into differences, which is the shape a linear model can draw.'''),
        F(r'\log(a \cdot b) = \log a + \log b',
          ('a, b', 'positive quantities; doubling a adds the same amount, log 2, to log a whatever a was')),
        P('''The synthetic data below has household spending that grows with the logarithm of income, as spending
           often does. A linear model is fitted once on raw income and once on log income, using
           FunctionTransformer to apply np.log inside the pipeline.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from sklearn.linear_model import LinearRegression
            from sklearn.model_selection import cross_val_score
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import FunctionTransformer

            rng = np.random.default_rng(11)
            n = 500
            income = rng.lognormal(10.5, 0.8, n)
            spend = 900 * np.log(income) - 8000 + rng.normal(0, 250, n)
            df = pd.DataFrame({"income": income.round(0), "spend": spend.round(0)})

            print(f"skew of income {df['income'].skew():.2f}, of log income {np.log(df['income']).skew():.2f}")
            X, y = df[["income"]], df["spend"]
            raw = cross_val_score(LinearRegression(), X, y, cv=5, scoring="r2").mean()
            logged = cross_val_score(make_pipeline(FunctionTransformer(np.log), LinearRegression()),
                                     X, y, cv=5, scoring="r2").mean()
            print(f"R2 with raw income: {raw:.3f}")
            print(f"R2 with log income: {logged:.3f}")
            ''', result='''
            skew of income 5.21, of log income -0.03
            R2 with raw income: 0.469
            R2 with log income: 0.878
            ''', run=True),
        P('''Skewness measures lopsidedness; 0 is symmetric. Raw income has a skew of 5.21, with a long tail of
           high earners, and the logarithm makes it symmetric. R squared, the share of the target's variance the
           model explains, jumps from 0.469 to 0.878 with no change of model, only of the feature. The transform
           sits in the pipeline, so it is applied identically at prediction time.'''),
        TIP('''np.log fails on zero and negative values. For counts and amounts that can be zero, use np.log1p,
               which computes log(1 + x), and its inverse np.expm1. Tree-based models gain nothing from monotone
               transforms such as log, because a split on log income at log 40,000 is the same split as one on
               income at 40,000.'''),
        H('Ratios and the model that needs them'),
        P('''A lender knows that debt relative to income predicts default better than either alone. Whether adding
           debt_to_income as a column helps depends on the model. A logistic regression draws a straight boundary
           in the space of its inputs, and "debt greater than 0.6 times income" is a straight line in the
           (income, debt) plane, so it can already represent the rule. A depth-3 tree can only cut parallel to the
           axes, and approximates a diagonal line with a staircase.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import cross_val_score
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            from sklearn.tree import DecisionTreeClassifier

            rng = np.random.default_rng(5)
            n = 800
            income = rng.lognormal(10.6, 0.5, n).round(-2)
            debt = (income * rng.uniform(0.05, 0.9, n)).round(-2)
            default = (debt / income + rng.normal(0, 0.12, n) > 0.6).astype(int)
            loans = pd.DataFrame({"income": income, "debt": debt, "default": default})
            loans["debt_to_income"] = loans["debt"] / loans["income"]
            print(f"default rate: {loans['default'].mean():.3f}")

            tree = DecisionTreeClassifier(max_depth=3, random_state=0)
            logit = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
            for cols in [["income", "debt"], ["income", "debt", "debt_to_income"]]:
                t = cross_val_score(tree, loans[cols], loans["default"], cv=5).mean()
                l = cross_val_score(logit, loans[cols], loans["default"], cv=5).mean()
                print(f"{' + '.join(cols):<32} tree {t:.3f}  logistic {l:.3f}")
            ''', result='''
            default rate: 0.347
            income + debt                    tree 0.821  logistic 0.894
            income + debt + debt_to_income   tree 0.885  logistic 0.894
            ''', run=True, chain=True),
        P('''The ratio lifts the tree from 0.821 to 0.885 and leaves logistic regression unchanged at 0.894. The
           lesson generalises: engineer the features your model family cannot build for itself. Linear models
           cannot multiply or divide features, or bend a curve, so they benefit from logs, ratios, squares and
           interactions. Trees cannot draw diagonals smoothly, so they benefit from ratios and differences, but
           not from monotone transforms.'''),
        WARN('''A ratio is only safe if its parts are known at prediction time and the denominator is never zero.
                Decide in advance what a zero income means (missing data, or a genuine zero) and handle it
                explicitly rather than letting a division produce infinity.'''),
        H('Interactions and polynomial features'),
        P('''Sometimes the effect of one feature depends on another: an extra room adds more value to a large flat
           than a small one. A linear model adds effects, so it cannot express this unless you give it the product
           as a column. PolynomialFeatures generates squares and pairwise products systematically.'''),
        CODE('python', '''
            import pandas as pd
            from sklearn.preprocessing import PolynomialFeatures

            X = pd.DataFrame({"area": [80, 120], "rooms": [3, 4]})
            poly = PolynomialFeatures(degree=2, include_bias=False).fit(X)
            print(pd.DataFrame(poly.transform(X), columns=poly.get_feature_names_out()).astype(int).to_string())
            inter = PolynomialFeatures(degree=2, interaction_only=True, include_bias=False).fit(X)
            print(inter.get_feature_names_out())
            ''', result='''
               area  rooms  area^2  area rooms  rooms^2
            0    80      3    6400         240        9
            1   120      4   14400         480       16
            ['area' 'rooms' 'area rooms']
            ''', run=True),
        P('''Two features become five at degree 2: the originals, their squares, and their product. The count
           grows fast: 30 features at degree 2 become 495, and at degree 3 more than 5,000, most of them noise
           for a model to overfit. Use interaction_only=True when you want products but not powers, scale the
           result before a regularised linear model, and prefer a handful of products you have a reason for over
           generating every one. The Regression course uses polynomial features with Ridge to control exactly this
           growth.'''),
        H('Dates and cyclical features'),
        P('''A timestamp is not a useful feature as it stands; the parts of it that carry meaning are. Hour of day,
           day of week and weekend versus weekday drive demand, fraud and traffic. Some parts are cyclical: hour 23
           and hour 0 are one hour apart, but as numbers they are 23 apart. Mapping the hour onto a circle with a
           sine and a cosine fixes that.'''),
        F(r'h_{\sin} = \sin\!\left(\frac{2\pi h}{24}\right) \qquad h_{\cos} = \cos\!\left(\frac{2\pi h}{24}\right)',
          ('h', 'the hour of day, 0 to 23'),
          (r'h_{\sin}, h_{\cos}', 'the coordinates of that hour on a unit circle; both are needed, since one alone gives two hours the same value')),
        CODE('python', '''
            import numpy as np
            import pandas as pd

            ts = pd.to_datetime(pd.Series(["2026-03-02 08:15", "2026-03-07 19:40",
                                           "2026-03-08 23:55", "2026-03-09 00:05"]))
            f = pd.DataFrame({"hour": ts.dt.hour, "dayofweek": ts.dt.dayofweek,
                              "weekend": (ts.dt.dayofweek >= 5).astype(int)})
            f["hour_sin"] = np.sin(2 * np.pi * f["hour"] / 24).round(3)
            f["hour_cos"] = np.cos(2 * np.pi * f["hour"] / 24).round(3)
            print(f.to_string())

            a = np.array([np.sin(2 * np.pi * 23 / 24), np.cos(2 * np.pi * 23 / 24)])
            b = np.array([np.sin(0), np.cos(0)])
            print("23:00 to 00:00 as raw hours:", 23, " on the circle:", round(float(np.linalg.norm(a - b)), 3))
            ''', result='''
               hour  dayofweek  weekend  hour_sin  hour_cos
            0     8          0        0     0.866    -0.500
            1    19          5        1    -0.966     0.259
            2    23          6        1    -0.259     0.966
            3     0          0        0     0.000     1.000
            23:00 to 00:00 as raw hours: 23  on the circle: 0.261
            ''', run=True),
        P('''pandas numbers days from Monday (0) to Sunday (6), so 7 and 8 March 2026, a Saturday and a Sunday, get
           weekend = 1. On the circle, 23:00 and midnight are 0.261 apart, close neighbours, while on the raw scale
           they were the two most distant hours. Distance-based and linear models need this; trees can usually cope
           with the raw hour by splitting twice.'''),
        TABLE(['Question to ask of every new feature', 'Why'], [
            ['Is it known at the moment the prediction is made?', 'Otherwise it is leakage and will be missing in production'],
            ['Is it computed from training rows only, inside the pipeline?', 'Statistics from all rows leak test information'],
            ['Can the model build it for itself?', 'If so, it adds columns without adding information'],
            ['What happens at its edge cases: zero, missing, unseen category?', 'Divisions by zero and log of zero crash or produce infinities'],
            ['Does it improve the cross-validated score by more than the spread?', 'Otherwise it is complexity without evidence'],
        ]),
        H('Making predictions'),
        P('''A fitted classifier offers two kinds of output. predict returns a class. predict_proba returns, for each
           row, a probability for each class, in the order given by classes_. predict is simply predict_proba
           followed by a rule: choose the class whose probability is at least 0.5 (for two classes).'''),
        CODE('python', '''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split

            Xb, yb = load_breast_cancer(return_X_y=True, as_frame=True)
            X_train, X_test, y_train, y_test = train_test_split(
                Xb, yb, test_size=0.25, stratify=yb, random_state=42)
            model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)

            new = X_test.head(4)
            print(model.classes_)
            print(model.predict(new))
            print(model.predict_proba(new).round(3))
            ''', result='''
            [0 1]
            [1 0 1 1]
            [[0.031 0.969]
             [1.    0.   ]
             [0.441 0.559]
             [0.061 0.939]]
            ''', run=True, chain=True),
        P('''Column 1 of predict_proba is the probability of class 1, benign. Rows one, two and four are confident.
           Row three is predicted benign with probability 0.559, barely over the line. predict reports all four
           the same way; the probabilities show that one of them deserves a second look.'''),
        H('Choosing the threshold'),
        P('''The 0.5 threshold treats both mistakes as equally bad. In screening they are not: telling a patient with
           a malignant tumour that it is benign is far worse than ordering an extra biopsy. Requiring more
           confidence before saying benign trades false alarms for fewer missed cancers.'''),
        CODE('python', '''
            proba = model.predict_proba(X_test)[:, 1]
            for t in [0.5, 0.9]:
                pred = (proba >= t).astype(int)
                missed = int(((pred == 1) & (y_test == 0)).sum())
                print(f"threshold {t}: {int(pred.sum())} called benign, {missed} malignant among them")
            ''', result='''
            threshold 0.5: 90 called benign, 1 malignant among them
            threshold 0.9: 79 called benign, 0 malignant among them
            ''', run=True, chain=True),
        P('''At 0.9, eleven fewer biopsies are called benign and the one malignant case that slipped through at 0.5
           is now caught. Whether that trade is right is a medical and ethical decision, not a modelling one. The
           threshold must be chosen on validation data or by cross-validation, never on the test set, and the
           Classification course shows how to choose it from precision-recall curves and with
           TunedThresholdClassifierCV.'''),
        H('Saving and reloading the whole pipeline'),
        P('''A model is useful only if the program that serves predictions can load exactly what you evaluated.
           joblib saves a fitted pipeline, scaler statistics and all, to one file.'''),
        CODE('python', '''
            import joblib

            joblib.dump(model, "cancer_model.joblib")
            loaded = joblib.load("cancer_model.joblib")
            print((loaded.predict(X_test) == model.predict(X_test)).all())
            print(list(loaded.feature_names_in_[:3]))
            try:
                loaded.predict(new.drop(columns="mean radius"))
            except ValueError as e:
                print("ValueError:", str(e).splitlines()[0])
            ''', result='''
            True
            ['mean radius', 'mean texture', 'mean perimeter']
            ValueError: The feature names should match those that were passed during fit.
            ''', run=True, chain=True),
        P('''The reloaded pipeline predicts identically. Because it was trained on a DataFrame, it remembers the
           column names in feature_names_in_ and refuses input with a column missing, instead of silently
           predicting from shifted columns. That check is worth keeping: send it DataFrames with named columns,
           not bare arrays.'''),
        WARN('''Loading a joblib or pickle file can execute arbitrary code, so only load files you created or
                fully trust, never one uploaded by a user. Record the scikit-learn version with the file, because a
                model saved with one version is not guaranteed to load in another. The skops format, covered in the
                MLOps course, offers a safer alternative.'''),
        H('Common mistakes'),
        LIST(
            'Engineering a feature that uses information from after the prediction moment, such as a total that includes future transactions.',
            'Computing a feature with statistics from the whole dataset, such as dividing by the overall mean, outside the pipeline.',
            'Encoding hour or month as a plain number for a distance-based model, so the end of the cycle is far from its start.',
            'Using predict when the decision needs probabilities, or keeping the 0.5 threshold when mistakes have unequal costs.',
            'Saving only the final estimator and rebuilding the preprocessing by hand in the serving code.',
        ),
        EX('ex1', 'Encode months on a circle',
           'Build a cyclical encoding and check that December sits next to January.',
           '''For months = np.array([1, 4, 7, 10, 12]), compute angle = 2 * np.pi * (months - 1) / 12 and stack the
              sine and cosine into a two-column array enc with np.column_stack. Print np.round(enc, 3) + 0.0 (adding
              0.0 turns a negative zero into a plain zero). Then print the Euclidean distance from December to
              January and from July to January, each to three decimals, as "December to January:" and
              "January to July:     " (five spaces).''',
           solution='''
            import numpy as np

            months = np.array([1, 4, 7, 10, 12])
            angle = 2 * np.pi * (months - 1) / 12
            enc = np.column_stack([np.sin(angle), np.cos(angle)])
            print(np.round(enc, 3) + 0.0)
            jan, jul, dec = enc[0], enc[2], enc[4]
            print(f"December to January: {np.linalg.norm(dec - jan):.3f}")
            print(f"January to July:     {np.linalg.norm(jul - jan):.3f}")
            ''',
           expected='''
            [[ 0.     1.   ]
             [ 1.     0.   ]
             [ 0.    -1.   ]
             [-1.     0.   ]
             [-0.5    0.866]]
            December to January: 0.518
            January to July:     2.000
            ''',
           hint='Subtracting 1 from the month puts January at angle 0, so it lands at (sin 0, cos 0) = (0, 1).',
           hints=['np.linalg.norm(a - b) is the straight-line distance between two points.'],
           checks=['np.column_stack(', 'np.sin(angle)', 'np.cos(angle)', 'np.linalg.norm('],
           starter='''
            import numpy as np

            months = np.array([1, 4, 7, 10, 12])
            ''',
           explanation='''On the circle December is 0.518 from January, the same distance as any two adjacent
              months, while July, six months away, is diametrically opposite at distance 2, the circle's diameter.
              As plain numbers, 12 and 1 would have been the farthest apart of all.'''),
        EX('ex2', 'Move the decision threshold',
           'See how the threshold trades one kind of mistake for the other.',
           '''Fit make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)) on the breast cancer split from
              the lesson (test_size=0.25, stratify=y, random_state=42). Take proba = the predicted probability of
              class 1 (benign) on the test set. For thresholds 0.5, 0.8 and 0.95, print how many test rows are
              called benign and how many of those are actually malignant (label 0), in the format
              "threshold 0.50: 90 called benign, 1 malignant among them".''',
           solution='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = load_breast_cancer(return_X_y=True, as_frame=True)
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.25, stratify=y, random_state=42)
            model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)
            proba = model.predict_proba(X_test)[:, 1]
            for t in [0.5, 0.8, 0.95]:
                pred = (proba >= t).astype(int)
                missed = int(((pred == 1) & (y_test.to_numpy() == 0)).sum())
                print(f"threshold {t:.2f}: {int(pred.sum())} called benign, {missed} malignant among them")
            ''',
           expected='''
            threshold 0.50: 90 called benign, 1 malignant among them
            threshold 0.80: 85 called benign, 1 malignant among them
            threshold 0.95: 69 called benign, 0 malignant among them
            ''',
           hint='predict_proba returns one column per class in the order of model.classes_; column 1 is class 1.',
           hints=['(pred == 1) & (y_test == 0) marks rows called benign that are really malignant.',
                  'Format the threshold with :.2f so 0.5 prints as 0.50.'],
           checks=['predict_proba(X_test)[:, 1]', '(proba >= t)', '(pred == 1) &'],
           starter='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import train_test_split
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            ''',
           explanation='''Raising the threshold makes the model say benign less often. Between 0.5 and 0.8 it drops
              five confident-enough benign calls but keeps the one malignant mistake, which has a probability above
              0.8. Only at 0.95 is that case excluded, at the cost of 21 benign tumours now sent for review. The
              right threshold depends on what each mistake costs, and must be chosen on validation data.'''),
        SUMMARY(
            'Feature engineering reshapes columns so known structure is easy to find: logs for skewed quantities, ratios for relative effects, date parts and cyclical encodings for time.',
            'Engineer what your model cannot build itself: linear models need logs and ratios; trees gain from ratios but not from monotone transforms.',
            'predict_proba gives probabilities in the order of classes_; predict applies a 0.5 threshold that you should move when mistakes have unequal costs.',
            'Save and load the whole fitted pipeline, pass DataFrames with named columns, and load model files only from trusted sources.',
        ),
    ])

LESSONS = [L4, L5, L6]

QUIZ = quiz('tm-q1', 'Module 2 quiz: Training and predicting', 'm2', difficulty='Intermediate', minutes=14, questions=[
    Q('scenario', '''Five-fold cross-validation gives a random forest an RMSE of 41.2 (fold standard deviation 3.0) and
       a Ridge regression 41.9 (standard deviation 2.6). The model must explain each prediction to loan officers.
       What is the best decision?''',
      ['Choose the forest, because 41.2 is lower than 41.9', 'Choose Ridge: the scores are within noise, and it is simpler and easier to explain',
       'Run cross-validation again with a different seed until one model wins clearly', 'Choose neither, because both RMSE values are above 40'],
      1, '''The difference of 0.7 is far smaller than the fold-to-fold spread, so the data does not distinguish
       the models. With a requirement to explain decisions, the simpler, interpretable model is the better choice.
       Re-running until one wins is a form of tuning on noise.''',
      ('esl', 'Section 7.10, the one-standard-error rule')),
    Q('code-output', 'What does this print?',
      ['[51.2, 48.7]', '[-51.2, -48.7]', '[-48.7, -51.2]', 'A ValueError because RMSE cannot be negative'], 0,
      '''Scorers follow "higher is better", so cross_val_score returns negated RMSE values, here -51.2 and
       -48.7. Negating them gives the errors 51.2 and 48.7 in the original order.''',
      ('sklearn-cv', '3.1.1 Computing cross-validated metrics; the scoring parameter'),
      code='''
        # cross_val_score(..., cv=2, scoring="neg_root_mean_squared_error") returned [-51.2, -48.7]
        scores = np.array([-51.2, -48.7])
        print([float(v) for v in -scores])
        '''),
    Q('mcq', 'After model = LogisticRegression(C=0.5).fit(X_train, y_train), which of these was learned from the data?',
      ['C', 'max_iter', 'coef_', 'The class name LogisticRegression'], 2,
      '''Attributes ending in an underscore are learned during fit. C and max_iter are hyperparameters, set by
       you in the constructor before any data is seen.''',
      ('sklearn-compose', 'Estimator API: parameters and fitted attributes')),
    Q('find-the-bug', 'This code reports 0.93 accuracy on a dataset with random labels. What is the cause?',
      ['cv=5 is too few folds for 5,000 features', 'Features were selected using all labels before cross-validation, so the validation folds influenced the selection',
       'LogisticRegression cannot handle 30 features', 'SelectKBest must be given k equal to the number of rows'],
      1, '''SelectKBest saw every row's label, including those later used as validation folds, and kept the columns
       that happen to match them. Putting the selector inside a pipeline makes each fold select from its own
       training rows, and the score falls to chance.''',
      ('esl', 'Section 7.10.2, The wrong and right way to do cross-validation'),
      code='''
        X_sel = SelectKBest(f_classif, k=30).fit_transform(X, y)      # X has 5,000 columns
        print(cross_val_score(LogisticRegression(max_iter=1000), X_sel, y, cv=5).mean())
        '''),
    Q('multiple-answer', '''Which of these are data leakage? (1) Fitting a StandardScaler on all rows before splitting.
       (2) Predicting hospital readmission using "number of follow-up visits after discharge". (3) Fitting an
       imputer inside a pipeline that is cross-validated. (4) Choosing a model's depth by its test-set score.''',
      ['1 and 2 only', '1, 2 and 4', '2 and 4 only', 'All four'], 1,
      '''Statement 1 lets test rows shape training features; statement 2 uses information known only after the
       outcome; statement 4 uses the test set for a decision. Statement 3 is the correct practice: the imputer is
       refitted inside each fold.''',
      ('sklearn-pitfalls', '11.2 Data leakage')),
    Q('code-output', 'A pipeline was created with make_pipeline(StandardScaler(), Ridge()). Which call sets Ridge\'s alpha to 10?',
      ['pipe.set_params(alpha=10)', 'pipe.set_params(ridge__alpha=10)', 'pipe.ridge.alpha = 10', 'pipe.set_params(Ridge_alpha=10)'], 1,
      '''make_pipeline names steps after their lower-case class names, and nested parameters are addressed as
       step name, two underscores, parameter: ridge__alpha.''',
      ('sklearn-compose', '8.1.1.3 Access to nested parameters')),
    Q('true-false', 'True or false: adding log(income) as a feature changes the predictions of a decision tree that already uses income.',
      ['True', 'False'], 1,
      '''A logarithm preserves order, so every split a tree could make on log income it could already make on
       income at the corresponding threshold. Monotone transforms help linear and distance-based models, not
       trees.''',
      ('sklearn-tree', '1.10 Decision trees: tips on practical use')),
    Q('math', 'Hour of day h is encoded as (sin(2πh/24), cos(2πh/24)). What is the encoding of h = 6?',
      ['(0, 1)', '(1, 0)', '(0, -1)', '(-1, 0)'], 1,
      '''2π × 6 / 24 = π/2, a quarter of the circle. sin(π/2) = 1 and cos(π/2) = 0, so 06:00 maps to (1, 0).
       Midnight maps to (0, 1) and 18:00 to (-1, 0).''',
      ('pandas-timeseries', 'Time/date components')),
    Q('scenario', '''A fraud model outputs a probability of fraud. Missing a fraud costs about 50 times more than
       reviewing a legitimate payment. How should the threshold for flagging move relative to 0.5?''',
      ['Up, so only very confident cases are flagged', 'Down, so more payments are flagged and fewer frauds are missed',
       'Keep 0.5, because the model is calibrated', 'Set it on the test set to maximise accuracy'],
      1, '''When a missed positive is far more costly than a false alarm, flag at a lower probability: you accept
       more reviews to miss fewer frauds. The exact value should be chosen on validation data, not the test set.''',
      ('sklearn-threshold', '3.3 Tuning the decision threshold for class prediction')),
    Q('mcq', 'Why should a production service load the whole fitted pipeline rather than only the final model?',
      ['joblib cannot save a single estimator', 'The scaler means, imputer fill values and encoder categories learned in training are part of the model',
       'Pipelines predict faster than estimators', 'A pipeline does not need the same scikit-learn version'],
      1, '''The preprocessing steps learned statistics from the training rows. Rebuilding them by hand, or
       refitting them on incoming data, produces a different model from the one that was evaluated.''',
      ('sklearn-persistence', 'Model persistence')),
])
