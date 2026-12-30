"""Classification in Depth, module 1: logistic regression, k-nearest neighbours, Naive Bayes and SVMs."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('cl-m1', 'Classifiers and Their Boundaries')

L1 = lesson(
    'cl-l1', 'Logistic Regression in Depth', 'cl-m1',
    objectives=[
        'Explain odds, log-odds and the sigmoid, and why logistic regression models log-odds linearly',
        'Interpret coefficients as odds ratios with confidence intervals',
        'Fit regularised logistic regression in scikit-learn and explain the C parameter',
        'Recognise perfect separation and why accuracy can hide an unhelpful model',
    ],
    prerequisites=[
        'Regression in Depth: multiple regression and its interpretation',
        'Mathematics for ML: likelihood and log loss',
    ],
    references=[
        ('isl', 'Section 4.3, Logistic regression'),
        ('sklearn-linear', '1.1.11 Logistic regression'),
        ('statsmodels-regression', 'Discrete choice models: Logit'),
        ('esl', 'Section 4.4, Logistic regression'),
    ],
    blocks=[
        P('''Most classification questions are really questions about probability. Will this borrower repay? Is this
           transaction fraudulent? Will this patient be readmitted? Logistic regression answers them with a model that
           is simple enough to read coefficient by coefficient and strong enough to be the baseline every other
           classifier must beat. It is also the building block of neural networks: a single neuron with a sigmoid
           output is a logistic regression. This lesson builds the model from odds, fits it to a synthetic microfinance
           dataset, interprets its coefficients as odds ratios, regularises it, and shows two traps: perfect
           separation, and an accuracy score that hides a model which never predicts the rare class.'''),
        H('Why not ordinary regression?'),
        P('''You could code the outcome as 0 and 1 and fit a straight line. The fitted values would then be read as
           probabilities, but a line keeps going: for very high or very low inputs it predicts probabilities above 1
           or below 0, which mean nothing. It also assumes that a one-unit change in a predictor moves the probability
           by the same amount everywhere, whereas in reality an extra thousand ouguiya of income matters far more to a
           borrower at the edge of default than to one who is safely solvent. Logistic regression fixes both problems
           by modelling a transformed quantity that can take any value, the log-odds, and mapping it back to a
           probability through an S-shaped curve.'''),
        H('Odds and log-odds'),
        P('''If an event has probability p, its odds are p divided by 1 - p. A probability of 0.2 is odds of 0.25, one
           to four; a probability of 0.5 is odds of 1; a probability of 0.8 is odds of 4. Odds run from 0 to infinity.
           Their logarithm, the log-odds or logit, runs from minus infinity to plus infinity, with 0 at p = 0.5, so it
           can sensibly be modelled as a linear function of the predictors. The sigmoid function inverts the logit and
           turns any log-odds back into a probability between 0 and 1.'''),
        F(r'\log\frac{p}{1-p} = \beta_0 + \beta_1 x_1 + \dots + \beta_k x_k, \qquad p = \sigma(z) = \frac{1}{1 + e^{-z}}',
          ('p', 'the probability of the positive class, here a loan default'),
          (r'\frac{p}{1-p}', 'the odds of the positive class'),
          ('z', 'the linear predictor, the log-odds'),
          (r'\sigma', 'the sigmoid (logistic) function')),
        P('''There is no closed-form solution like the normal equations. The coefficients are chosen by maximum
           likelihood, which, as Mathematics for ML showed, is the same as minimising log loss. The loss is convex, so
           iterative solvers reliably find the single best answer.'''),
        H('A microfinance example'),
        P('''The data below are synthetic, generated for teaching: 600 small loans from a microfinance institution in
           Nouakchott, with the borrower's monthly income and the loan size in thousand ouguiya, the number of earlier
           loans repaid, and whether the borrower holds a savings account. About 11% of loans default.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            import statsmodels.formula.api as smf

            rng = np.random.default_rng(200)
            n = 600
            income = rng.gamma(4, 15, n)                 # thousand MRU per month
            loan = rng.uniform(20, 200, n)               # thousand MRU
            prior = rng.poisson(1.5, n)                  # earlier loans repaid
            savings = rng.random(n) < 0.4
            z = -1.0 - 0.04 * income + 0.015 * loan - 0.35 * prior - 0.8 * savings
            default = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
            df = pd.DataFrame(dict(income=income.round(1), loan=loan.round(0), prior_loans=prior,
                                   savings=savings.astype(int), default=default))
            print(df.head().to_string())
            print("default rate", round(df.default.mean(), 3))
            ''', result='''
               income   loan  prior_loans  savings  default
            0    64.5   84.0            1        0        0
            1    41.7   22.0            3        0        0
            2    89.6   46.0            1        0        0
            3    47.1  163.0            1        0        0
            4    35.6   59.0            0        1        0
            default rate 0.115
            ''', run=True, chain=True),
        H('Coefficients as odds ratios'),
        P('''statsmodels fits the model with a formula and reports standard errors and p-values, as it did for linear
           regression. Because the model is linear in log-odds, each coefficient is the change in log-odds for a
           one-unit change in its predictor, holding the others fixed. Exponentiating it gives an odds ratio, the
           factor by which the odds are multiplied, which is far easier to explain.'''),
        CODE('python', '''
            fit = smf.logit("default ~ income + loan + prior_loans + savings", data=df).fit(disp=0)
            ci = np.exp(fit.conf_int())
            table = pd.DataFrame({"coef": fit.params, "odds ratio": np.exp(fit.params),
                                  "OR low": ci[0], "OR high": ci[1], "p": fit.pvalues})
            print(table.round(3).to_string())
            ''', result='''
                          coef  odds ratio  OR low  OR high      p
            Intercept   -0.959       0.383   0.138    1.065  0.066
            income      -0.046       0.955   0.942    0.969  0.000
            loan         0.017       1.017   1.011    1.024  0.000
            prior_loans -0.597       0.550   0.417    0.727  0.000
            savings     -0.653       0.521   0.284    0.953  0.034
            ''', run=True, chain=True),
        P('''Read each row as a sentence. Income: each extra thousand ouguiya of monthly income multiplies the odds of
           default by 0.955, a 4.5% reduction, with the other variables fixed. Over ten thousand ouguiya that compounds
           to 0.955 to the power 10, about 0.63, so the odds fall by over a third. Loan size: each extra thousand
           ouguiya borrowed multiplies the odds by 1.017. Prior loans: each earlier loan repaid roughly halves the odds
           (0.55). Savings: holding a savings account multiplies the odds by 0.52, though the interval, 0.28 to 0.95,
           is wide. These are associations in observational data, just as in linear regression: savings might proxy
           for financial discipline rather than cause better repayment.'''),
        WARN('''An odds ratio is not a ratio of probabilities. Halving the odds turns a probability of 0.5 into 0.33,
                but a probability of 0.05 into about 0.026. When you report results to non-specialists, convert to
                predicted probabilities for concrete cases rather than quoting "half as likely".'''),
        H('From coefficients to a prediction'),
        CODE('python', '''
            applicant = pd.DataFrame(dict(income=[40.0], loan=[150.0], prior_loans=[0], savings=[0]))
            b = fit.params
            log_odds = b["Intercept"] + b["income"] * 40 + b["loan"] * 150
            print(f"log-odds {log_odds:.3f}, probability by hand {1 / (1 + np.exp(-log_odds)):.3f}, "
                  f"statsmodels {fit.predict(applicant)[0]:.3f}")
            ''', result='''
            log-odds -0.209, probability by hand 0.448, statsmodels 0.448
            ''', run=True, chain=True),
        P('''A first-time borrower earning 40 thousand a month and asking for 150 thousand has a predicted default
           probability of about 45%, four times the average. The figure shows how the predicted probability falls
           with income for borrowers with and without savings, holding the loan at 100 thousand and one prior loan.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            grid = np.linspace(5, 160, 200)
            fig, ax = plt.subplots()
            for s, color, style in [(0, "#D55E00", "-"), (1, "#0072B2", "--")]:
                frame = pd.DataFrame(dict(income=grid, loan=100.0, prior_loans=1, savings=s))
                ax.plot(grid, fit.predict(frame), color=color, linestyle=style,
                        label="with savings" if s else "no savings")
            ax.set_xlabel("monthly income (thousand MRU)")
            ax.set_ylabel("predicted probability of default")
            ax.set_ylim(0, 1)
            ax.legend()
            ''', result='', run=True, chain=True, figure='cl-sigmoid'),
        FIG('cl-sigmoid', 'Two falling S-shaped curves of predicted default probability against monthly income from 5 to 160 thousand ouguiya. The solid orange curve, for borrowers without savings, starts near 0.5 at low income and falls towards zero by about 100 thousand. The dashed blue curve, for borrowers with savings, starts lower, near 0.35, and falls faster.',
            '''Predicted probability of default against income, for a 100 thousand ouguiya loan and one prior loan.
               The effect of income on the probability is largest at low incomes, where the curve is steepest, and
               almost vanishes at high incomes.'''),
        P('''The curves show why logistic regression suits probabilities: an extra 10 thousand ouguiya of income lowers
           the default probability a lot for low earners and hardly at all for high earners, although the odds ratio
           is the same everywhere. The decision boundary, where the probability is exactly 0.5, is the set of inputs
           where the log-odds are zero. That set is a straight line, or a flat plane in more dimensions, so logistic
           regression is a linear classifier: it can only separate classes with a straight boundary unless you add
           transformed features such as squares and interactions.'''),
        H('Is the log-odds really linear?'),
        P('''The model assumes that each predictor shifts the log-odds by the same amount per unit everywhere. That can
           fail: default risk might be flat for incomes above 80 thousand and steep below 30. A simple check is to cut
           a predictor into bins, such as deciles, compute the observed default rate in each bin, convert it to
           log-odds, and plot it against the bin's midpoint. A roughly straight pattern supports the model; a bend
           suggests a transformation such as a logarithm of income, or a spline term like those of Regression in
           Depth. With small samples the binned rates are noisy, so look for clear, consistent shapes rather than
           reacting to every wiggle.'''),
        H('Interactions'),
        P('''An interaction lets the effect of one predictor depend on another. In a formula, loan * savings adds the
           product term loan:savings, so the odds ratio for loan size can differ between borrowers with and without
           savings. Interactions in logistic regression are easy to misread, because a constant interaction on the
           log-odds scale still produces different changes in probability at different baseline risks. Plot predicted
           probabilities for representative cases, as in the figure above, rather than interpreting the interaction
           coefficient alone.'''),
        H('Regularisation in scikit-learn'),
        P('''scikit-learn's LogisticRegression applies an L2 penalty by default, exactly like ridge regression in the
           previous course. Its strength is set by C, the inverse of the penalty: small C means strong regularisation
           and coefficients pulled towards zero; large C means weak regularisation. As with ridge, standardise the
           predictors so that the penalty treats them alike.'''),
        CODE('python', '''
            from sklearn.linear_model import LogisticRegression
            from sklearn.metrics import accuracy_score, log_loss
            from sklearn.model_selection import train_test_split
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X = df[["income", "loan", "prior_loans", "savings"]]
            y = df["default"]
            X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
            for C in [0.001, 0.01, 0.1, 1, 100]:
                model = make_pipeline(StandardScaler(), LogisticRegression(C=C)).fit(X_tr, y_tr)
                print(f"C {C:>6}: coefficients {np.round(model[-1].coef_[0], 3)}, "
                      f"test log loss {log_loss(y_te, model.predict_proba(X_te)[:, 1]):.4f}, "
                      f"accuracy {accuracy_score(y_te, model.predict(X_te)):.3f}")
            ''', result='''
            C  0.001: coefficients [-0.034  0.035 -0.017 -0.008], test log loss 0.3483, accuracy 0.887
            C   0.01: coefficients [-0.255  0.25  -0.137 -0.05 ], test log loss 0.3208, accuracy 0.887
            C    0.1: coefficients [-0.862  0.726 -0.452 -0.121], test log loss 0.2882, accuracy 0.900
            C      1: coefficients [-1.296  0.976 -0.635 -0.149], test log loss 0.2875, accuracy 0.887
            C    100: coefficients [-1.395  1.025 -0.67  -0.154], test log loss 0.2887, accuracy 0.887
            ''', run=True, chain=True),
        P('''Very strong regularisation (C = 0.001) shrinks every coefficient almost to zero and gives poor probabilities.
           From C = 0.1 upwards the log loss settles near 0.288 and the coefficients approach the unregularised
           values. The standardised coefficients can be compared with each other: income and loan size matter most,
           savings least. Choose C by cross-validation, for example with LogisticRegressionCV, scoring on log loss when
           probabilities matter.'''),
        H('Accuracy can hide an unhelpful model'),
        CODE('python', '''
            baseline = np.full(len(y_te), y_tr.mean())
            print(f"always predicting 'no default': accuracy {1 - y_te.mean():.3f}, log loss {log_loss(y_te, baseline):.4f}")
            ''', result='''
            always predicting 'no default': accuracy 0.887, log loss 0.3535
            ''', run=True, chain=True),
        P('''Look at the accuracy column again. Four of the five models score exactly 0.887, the same as a rule that
           predicts "no default" for everyone. With an 11% default rate, the predicted probability rarely exceeds 0.5,
           so the default threshold of 0.5 almost never flags a default. The model has learned something real, its log
           loss is 0.288 against the baseline's 0.354, but accuracy at a 0.5 threshold cannot show it. Module 3 of this
           course deals with exactly this: metrics for rare classes, and thresholds chosen for the decision rather
           than left at 0.5.'''),
        H('Perfect separation'),
        P('''If some combination of predictors separates the classes perfectly, every positive above a line and every
           negative below it, the likelihood keeps improving as the coefficients grow, and unregularised maximum
           likelihood never converges. statsmodels raises a PerfectSeparationError or warns that the solution may not
           exist; scikit-learn's default penalty keeps the coefficients finite, but their size then depends entirely on
           C.'''),
        CODE('python', '''
            x_sep = np.arange(1, 9, dtype=float)[:, None]
            y_sep = np.array([0, 0, 0, 0, 1, 1, 1, 1])
            for C in [1, 100, 1e6]:
                coef = LogisticRegression(C=C, max_iter=10_000).fit(x_sep, y_sep).coef_[0][0]
                print(f"C {C:>9}: slope {coef:.2f}")
            ''', result='''
            C         1: slope 1.17
            C       100: slope 5.65
            C 1000000.0: slope 18.38
            ''', run=True, chain=True),
        P('''In real data, separation usually means a leaked feature, such as a column recorded after the outcome, or a
           rare category in which every case has the same label. Investigate before trusting the model.'''),
        H('More than two classes'),
        P('''With K classes, multinomial logistic regression fits one set of coefficients per class and turns the K
           linear scores into probabilities with the softmax function, which exponentiates each score and divides by
           the total. scikit-learn does this automatically when the target has more than two values.'''),
        CODE('python', '''
            from sklearn.datasets import load_iris

            X_iris, y_iris = load_iris(return_X_y=True)
            multi = make_pipeline(StandardScaler(), LogisticRegression()).fit(X_iris, y_iris)
            print(multi.predict_proba(X_iris[[0, 60, 120]]).round(3))
            print("coefficient matrix shape:", multi[-1].coef_.shape)
            ''', result='''
            [[0.985 0.015 0.   ]
             [0.022 0.962 0.016]
             [0.    0.023 0.977]]
            coefficient matrix shape: (3, 4)
            ''', run=True, chain=True),
        P('''Each row of probabilities sums to 1, and the coefficient matrix has one row per species and one column per
           measurement.'''),
        H('Where logistic regression earns its place'),
        P('''Credit scoring is the classic home of logistic regression, and microfinance lenders across West Africa use
           scorecards built on it. The reasons are practical. Each coefficient can be checked by a credit officer
           against experience; a regulator can audit how a decision was reached; a rejected applicant can be told
           which factors mattered; and the model is stable when retrained on new data. A flexible model that is two
           points more accurate may not be worth losing those properties. Even when a more complex model is deployed,
           a well-built logistic regression remains the baseline against which its added value, and its added risk,
           should be judged.'''),
        H('Common mistakes'),
        LIST(
            'Reading an odds ratio as a ratio of probabilities.',
            'Forgetting that C is the inverse of the penalty strength: smaller C means more regularisation.',
            'Fitting regularised logistic regression on unscaled predictors.',
            'Judging a model for a rare outcome by accuracy at the 0.5 threshold.',
            'Ignoring separation warnings, which often point to leakage.',
        ),
        EX('ex1', 'Odds, log-odds and back',
           'Convert probabilities to odds and log-odds, then invert.',
           '''For p = [0.1, 0.5, 0.8], compute the odds p / (1 - p), the log-odds, and the sigmoid of the log-odds. Print
              the three arrays rounded to three decimals on one line.''',
           solution='''
            import numpy as np

            p = np.array([0.1, 0.5, 0.8])
            odds = p / (1 - p)
            log_odds = np.log(odds)
            back = 1 / (1 + np.exp(-log_odds))
            print(np.round(odds, 3), np.round(log_odds, 3), np.round(back, 3))
            ''',
           expected='''
            [0.111 1.    4.   ] [-2.197  0.     1.386] [0.1 0.5 0.8]
            ''',
           hint='The log-odds of p = 0.5 is exactly 0.',
           hints=['The sigmoid 1 / (1 + exp(-z)) undoes the logit.'],
           checks=['p / (1 - p)', 'np.log(odds)', 'np.exp(-log_odds)'],
           starter='''
            import numpy as np

            p = np.array([0.1, 0.5, 0.8])
            ''',
           explanation='''Probabilities below 0.5 have negative log-odds and those above have positive log-odds. Applying
              the sigmoid recovers the original probabilities exactly.'''),
        EX('ex2', 'Odds ratios for exam success',
           'Fit a logistic regression and report odds ratios and a prediction.',
           '''The starter simulates 400 students with weekly study hours and whether they attended revision classes.
              Fit smf.logit("passed ~ hours + attended", data=df), print the odds ratios rounded to three decimals as a
              dictionary, then the predicted probability of passing, rounded to three decimals, for a student who
              studies 5 hours and attended.''',
           solution='''
            import numpy as np
            import pandas as pd
            import statsmodels.formula.api as smf

            rng = np.random.default_rng(23)
            n = 400
            hours = rng.uniform(0, 10, n)
            attended = rng.random(n) < 0.6
            z = -3 + 0.5 * hours + 1.0 * attended
            passed = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
            df = pd.DataFrame(dict(hours=hours, attended=attended.astype(int), passed=passed))
            fit = smf.logit("passed ~ hours + attended", data=df).fit(disp=0)
            print(np.exp(fit.params).round(3).to_dict())
            print(round(float(fit.predict(pd.DataFrame(dict(hours=[5.0], attended=[1])))[0]), 3))
            ''',
           expected='''
            {'Intercept': 0.051, 'hours': 1.664, 'attended': 3.243}
            0.677
            ''',
           hint='np.exp(fit.params) turns log-odds coefficients into odds ratios.',
           hints=['fit.predict accepts a DataFrame with the same column names as the formula.'],
           checks=['smf.logit("passed ~ hours + attended"', 'np.exp(fit.params)'],
           starter='''
            import numpy as np
            import pandas as pd
            import statsmodels.formula.api as smf

            rng = np.random.default_rng(23)
            n = 400
            hours = rng.uniform(0, 10, n)
            attended = rng.random(n) < 0.6
            z = -3 + 0.5 * hours + 1.0 * attended
            passed = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
            df = pd.DataFrame(dict(hours=hours, attended=attended.astype(int), passed=passed))
            ''',
           explanation='''The true values were exp(0.5) = 1.65 per hour and exp(1.0) = 2.72 for attending; the estimates
              are close. Each extra hour multiplies the odds of passing by about 1.66, and attending by about 3.2.'''),
        SUMMARY(
            'Logistic regression models the log-odds as a linear function and maps it to a probability with the sigmoid.',
            'Exponentiated coefficients are odds ratios; convert to probabilities for concrete cases when reporting.',
            'scikit-learn regularises by default; C is the inverse penalty strength, and predictors should be standardised.',
            'Accuracy at a 0.5 threshold can equal a do-nothing baseline for a rare class; log loss shows what was learned.',
            'Perfect separation drives coefficients to infinity and often signals leakage; softmax extends the model to many classes.',
        ),
    ])

L2 = lesson(
    'cl-l2', 'k-Nearest Neighbours and Naive Bayes', 'cl-m1',
    objectives=[
        'Classify by majority vote of the nearest neighbours and explain the role of k and of scaling',
        'Explain the curse of dimensionality and its effect on distance-based methods',
        'Apply Bayes\' theorem with the naive independence assumption, by hand and with scikit-learn',
        'Compare the decision boundaries and probability quality of kNN, Naive Bayes and logistic regression',
    ],
    prerequisites=[
        'Lesson 1 of this course',
        'Mathematics for ML: vectors and distances, and Bayes\' theorem',
    ],
    references=[
        ('sklearn-neighbors', '1.6.2 Nearest neighbors classification'),
        ('sklearn-nb', '1.9 Naive Bayes'),
        ('isl', 'Sections 2.2.3 and 4.4.4, K-nearest neighbours and naive Bayes'),
        ('esl', 'Section 2.5, Local methods in high dimensions'),
    ],
    blocks=[
        P('''Logistic regression draws a straight boundary and summarises the data in a handful of coefficients. The two
           classifiers in this lesson take very different routes. k-nearest neighbours keeps the whole training set
           and classifies a new case by looking at the most similar past cases, so its boundary can take any shape.
           Naive Bayes applies Bayes' theorem with a bold simplifying assumption, that features are independent within
           each class, which makes it extremely fast and surprisingly effective, especially for text. Both are worth
           knowing for their own sake and because they illustrate ideas that recur everywhere: the role of distance
           and scaling, the bias-variance dial, and the difference between a good classifier and good
           probabilities.'''),
        H('k-nearest neighbours'),
        P('''To classify a new point, find the k training points closest to it and take a majority vote of their labels.
           The share of neighbours in each class serves as a probability estimate. There is no training step beyond
           storing the data, which is why kNN is called a lazy learner; all the work happens at prediction time. The
           only choices are k, the distance measure, usually Euclidean, and optionally whether closer neighbours get
           larger votes (weights="distance").'''),
        F(r'\hat{P}(y = c \mid x) = \frac{1}{k}\sum_{i \in N_k(x)} \mathbb{1}(y_i = c)',
          ('N_k(x)', 'the k training points nearest to x'),
          (r'\mathbb{1}(y_i = c)', '1 if neighbour i has class c, otherwise 0')),
        H('k controls the bias-variance trade-off'),
        P('''With k = 1 every training point is its own nearest neighbour, so training accuracy is perfect and the
           boundary wraps around every noisy point: low bias, high variance. With very large k the vote averages over
           a wide region, the boundary becomes smooth, and local structure is lost: high bias. The two-moons data,
           two interleaved crescents with noise, show the effect, compared with logistic regression and Naive
           Bayes.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.datasets import make_moons
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import StratifiedKFold, cross_val_score
            from sklearn.naive_bayes import GaussianNB
            from sklearn.neighbors import KNeighborsClassifier
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X, y = make_moons(400, noise=0.3, random_state=0)
            cv = StratifiedKFold(5, shuffle=True, random_state=0)
            models = {
                "logistic": make_pipeline(StandardScaler(), LogisticRegression()),
                "kNN k=1": make_pipeline(StandardScaler(), KNeighborsClassifier(1)),
                "kNN k=15": make_pipeline(StandardScaler(), KNeighborsClassifier(15)),
                "kNN k=100": make_pipeline(StandardScaler(), KNeighborsClassifier(100)),
                "Gaussian NB": GaussianNB(),
            }
            for name, model in models.items():
                cv_acc = cross_val_score(model, X, y, cv=cv).mean()
                train_acc = model.fit(X, y).score(X, y)
                print(f"{name:<12} train {train_acc:.3f}  cross-validated {cv_acc:.3f}")
            ''', result='''
            logistic     train 0.860  cross-validated 0.853
            kNN k=1      train 1.000  cross-validated 0.867
            kNN k=15     train 0.910  cross-validated 0.893
            kNN k=100    train 0.882  cross-validated 0.865
            Gaussian NB  train 0.858  cross-validated 0.853
            ''', run=True, chain=True),
        CODE('python', '''
            import matplotlib.pyplot as plt

            xx, yy = np.meshgrid(np.linspace(-2.2, 3.2, 300), np.linspace(-1.7, 2.2, 300))
            grid = np.c_[xx.ravel(), yy.ravel()]
            fig, axes = plt.subplots(2, 2, figsize=(8, 6.4), sharex=True, sharey=True)
            for ax, name in zip(axes.ravel(), ["logistic", "kNN k=1", "kNN k=15", "Gaussian NB"]):
                z = models[name].predict(grid).reshape(xx.shape)
                ax.contourf(xx, yy, z, levels=[-0.5, 0.5, 1.5], colors=["#D6E6F4", "#F7DCCB"])
                ax.scatter(X[y == 0, 0], X[y == 0, 1], s=9, color="#0072B2", marker="o")
                ax.scatter(X[y == 1, 0], X[y == 1, 1], s=11, color="#D55E00", marker="^")
                ax.set_title(name)
                ax.grid(False)
            fig.tight_layout()
            ''', result='', run=True, chain=True, figure='cl-boundaries'),
        FIG('cl-boundaries', 'Four panels of the same two interleaved crescents, blue circles and orange triangles, over shaded regions showing each model\'s predicted class. Logistic regression splits the plane with one straight diagonal line. kNN with k = 1 has a ragged boundary with small islands around individual points. kNN with k = 15 has a smooth curved boundary that follows the crescents. Gaussian Naive Bayes has a gently curved boundary close to a line.',
            '''Decision regions on the two-moons data. Logistic regression can only draw a straight line; kNN with k = 1
               carves out islands around single noisy points; k = 15 follows the true curved shape; Gaussian Naive Bayes
               draws a smooth curve shaped by the class means and variances.'''),
        P('''k = 15 does best on cross-validation, 0.893, because it can bend with the crescents without chasing
           individual noisy points. The k = 1 model memorises the training data (training accuracy 1.000) and pays for
           it on new data; k = 100 is too smooth. Choose k by cross-validation, and remember that the best k grows
           with the size of the dataset: more data supports more local averaging.'''),
        H('Scaling is not optional'),
        P('''Distances add up differences across features, so a feature measured in large units dominates. In the wine
           dataset, one feature ranges from about 11 to 15 and another, proline, from 278 to 1,680; without scaling, the
           nearest neighbours are essentially the wines with the most similar proline, and the other twelve
           measurements are ignored.'''),
        CODE('python', '''
            from sklearn.datasets import load_wine

            X_wine, y_wine = load_wine(return_X_y=True)
            raw = cross_val_score(KNeighborsClassifier(5), X_wine, y_wine, cv=cv).mean()
            scaled = cross_val_score(make_pipeline(StandardScaler(), KNeighborsClassifier(5)), X_wine, y_wine, cv=cv).mean()
            print(f"kNN on wine: raw features {raw:.3f}, standardised {scaled:.3f}")
            ''', result='''
            kNN on wine: raw features 0.663, standardised 0.961
            ''', run=True, chain=True),
        P('''Standardising lifts accuracy from 0.66 to 0.96. The scaler belongs inside the pipeline so that each
           cross-validation fold learns its means and standard deviations from its own training part.'''),
        H('Choosing k honestly'),
        CODE('python', '''
            from sklearn.model_selection import GridSearchCV

            search = GridSearchCV(make_pipeline(StandardScaler(), KNeighborsClassifier()),
                                  {"kneighborsclassifier__n_neighbors": [1, 3, 5, 7, 9, 15, 25, 51]}, cv=cv)
            search.fit(X_wine, y_wine)
            print("mean accuracy for k = 1, 3, 5, 7, 9, 15, 25, 51:", np.round(search.cv_results_["mean_test_score"], 3))
            print("best:", search.best_params_)
            ''', result='''
            mean accuracy for k = 1, 3, 5, 7, 9, 15, 25, 51: [0.955 0.955 0.961 0.955 0.961 0.967 0.983 0.961]
            best: {'kneighborsclassifier__n_neighbors': 25}
            ''', run=True, chain=True),
        P('''The search picks k = 25, but every value from 1 to 51 scores between 0.955 and 0.983. With 178 wines, one
           fold holds about 36, so a single misclassified wine moves a fold's accuracy by almost three points; the
           differences between these k values are mostly noise. Report the chosen model with that uncertainty in mind,
           and, if you need a single number for the chosen model's performance, estimate it with nested
           cross-validation or a separate test set, because the best score of a search is optimistic: it was selected
           for being high.'''),
        H('Distances and weights'),
        P('''Euclidean distance is the default, but not the only choice. Manhattan distance, the sum of absolute
           differences, is less dominated by a single large difference. For text and other sparse count data, cosine
           distance compares the direction of two vectors and ignores their length, so a long and a short document on
           the same subject count as close. With weights="distance", closer neighbours get larger votes, which helps
           when k is large. Mixed numeric and categorical data need a distance that handles both, or a careful
           encoding; one-hot columns and standardised numbers do not automatically sit on comparable scales.'''),
        H('Neighbours beyond classification'),
        P('''The same idea predicts numbers: KNeighborsRegressor averages the targets of the nearest neighbours. It also
           fills gaps: KNNImputer replaces a missing value with the average of that feature among the most similar
           complete rows, which often preserves relationships between features better than filling with the column
           mean. Recommendation systems use nearest neighbours to find similar customers or products. In each case the
           same cautions apply: scale the features, choose k by validation, and remember the curse of
           dimensionality.'''),
        H('The curse of dimensionality'),
        P('''Nearest-neighbour methods rely on the nearest points being genuinely closer than the rest. In high
           dimensions that stops being true. The simulation measures, for one point among 500 uniform random points,
           the distance to its nearest and its farthest neighbour as the number of dimensions grows.'''),
        CODE('python', '''
            rng = np.random.default_rng(210)
            for d in [2, 10, 100, 1000]:
                points = rng.uniform(size=(500, d))
                dist = np.linalg.norm(points[1:] - points[0], axis=1)
                print(f"{d:>4} dimensions: nearest {dist.min():.2f}, farthest {dist.max():.2f}, ratio {dist.max() / dist.min():.2f}")
            ''', result='''
               2 dimensions: nearest 0.01, farthest 0.95, ratio 179.85
              10 dimensions: nearest 0.53, farthest 1.86, ratio 3.52
             100 dimensions: nearest 2.92, farthest 4.59, ratio 1.57
            1000 dimensions: nearest 12.33, farthest 13.56, ratio 1.10
            ''', run=True, chain=True),
        P('''In two dimensions the nearest point is 180 times closer than the farthest; in 1,000 dimensions it is only
           10% closer, so "nearest" carries almost no information. Real data are rarely uniform, and their effective
           dimension is often much lower than the number of columns, which is why kNN still works on many tabular
           problems. But with hundreds of features, reduce the dimension first, for example with the principal
           component analysis of the Unsupervised Learning course, or choose a different model.'''),
        H('Naive Bayes'),
        P('''Bayes' theorem gives the probability of a class given the features from the probability of the features
           given the class. Estimating the joint distribution of many features is hopeless with limited data, so Naive
           Bayes assumes that the features are independent within each class. The likelihood then factorises into a
           product of one-dimensional distributions, each easy to estimate.'''),
        F(r'P(c \mid x_1, \dots, x_d) \propto P(c)\prod_{j=1}^{d} P(x_j \mid c)',
          ('P(c)', 'the prior probability of class c, its share of the training data'),
          (r'P(x_j \mid c)', 'the distribution of feature j within class c: normal for GaussianNB, word frequencies for MultinomialNB'),
          (r'\propto', 'proportional to; divide by the sum over classes to get probabilities')),
        P('''The assumption is almost always false: in a spam filter the words "free" and "prize" are not independent.
           Yet the classifier often works well, because to classify correctly it only needs the right class to have
           the highest score, not accurate probabilities. A small text example shows every step.'''),
        CODE('python', '''
            from sklearn.feature_extraction.text import CountVectorizer
            from sklearn.naive_bayes import MultinomialNB

            docs = ["win cash now", "cash prize win", "meeting at noon", "lunch at noon today",
                    "win a free prize", "project meeting today"]
            spam = np.array([1, 1, 0, 0, 1, 0])
            vec = CountVectorizer()
            counts = vec.fit_transform(docs)
            nb = MultinomialNB(alpha=1.0).fit(counts, spam)
            print(vec.get_feature_names_out().tolist())
            print(nb.predict_proba(vec.transform(["free cash today", "noon meeting"])).round(3))
            ''', result='''
            ['at', 'cash', 'free', 'lunch', 'meeting', 'noon', 'now', 'prize', 'project', 'today', 'win']
            [[0.302 0.698]
             [0.891 0.109]]
            ''', run=True, chain=True),
        P('''Check the first message by hand. The default vectoriser drops one-letter words, so "a" is not in the
           vocabulary, which has 11 words. Spam messages contain 9 word occurrences and normal messages 10. With
           Laplace smoothing (alpha = 1), the probability of a word in a class is its count plus 1, divided by the
           class total plus 11. For spam: cash 3/20, free 2/20, today 1/20; for normal: cash 1/21, free 1/21, today
           3/21. The priors are equal, 3 of 6 each. The spam score is 0.15 × 0.10 × 0.05 = 0.00075 and the normal score
           is 0.0476 × 0.0476 × 0.1429 = 0.000324, so the probability of spam is 0.00075 / (0.00075 + 0.000324) =
           0.698, exactly what scikit-learn reports. Smoothing matters: without it, a word never seen in one class
           would give that class a probability of zero, however strong the rest of the evidence.'''),
        H('Gaussian Naive Bayes'),
        P('''For continuous features, GaussianNB assumes that each feature follows a normal distribution within each
           class. Training consists of computing, for every class, the mean and variance of every feature, which is why
           it takes a single pass over the data. To score a new point, it evaluates each feature's normal density
           under each class, multiplies them with the prior, and normalises. Because each variance is estimated
           separately per class, the boundary between two classes is a curve, a quadratic, rather than a line, which is
           what the figure above shows. A tiny amount, var_smoothing, is added to every variance so that a feature that
           happens to be constant in one class does not produce a division by zero.'''),
        H('Good classifier, overconfident probabilities'),
        CODE('python', '''
            from sklearn.datasets import load_breast_cancer

            X_bc, y_bc = load_breast_cancer(return_X_y=True)
            logistic = make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000))
            print(f"cross-validated accuracy: Gaussian NB {cross_val_score(GaussianNB(), X_bc, y_bc, cv=cv).mean():.3f}, "
                  f"logistic {cross_val_score(logistic, X_bc, y_bc, cv=cv).mean():.3f}")
            p_nb = GaussianNB().fit(X_bc, y_bc).predict_proba(X_bc)[:, 1]
            p_lr = logistic.fit(X_bc, y_bc).predict_proba(X_bc)[:, 1]
            extreme = lambda p: np.mean((p < 0.01) | (p > 0.99))
            print(f"share of probabilities below 0.01 or above 0.99: NB {extreme(p_nb):.3f}, logistic {extreme(p_lr):.3f}")
            ''', result='''
            cross-validated accuracy: Gaussian NB 0.939, logistic 0.979
            share of probabilities below 0.01 or above 0.99: NB 0.958, logistic 0.738
            ''', run=True, chain=True),
        P('''The 30 breast cancer features are strongly correlated, radius, perimeter and area measure nearly the same
           thing, so Naive Bayes counts the same evidence several times and becomes extremely confident: 96% of its
           probabilities are below 1% or above 99%. It is still a respectable classifier, 0.94 accuracy, but its
           probabilities should not be used as risk estimates without calibration, which module 3 covers. On wine,
           where the features are less redundant, Gaussian Naive Bayes reaches 0.97, close to the best models.'''),
        H('When to use which'),
        TABLE(['', 'k-nearest neighbours', 'Naive Bayes'], [
            ['Training cost', 'none: stores the data', 'one pass over the data'],
            ['Prediction cost', 'high: distances to many training points', 'very low'],
            ['Boundary', 'any shape, controlled by k', 'smooth, from per-class distributions'],
            ['Needs scaling', 'yes', 'no'],
            ['High dimensions', 'struggles', 'copes well, especially sparse text'],
            ['Probabilities', 'coarse: multiples of 1/k', 'often overconfident'],
            ['Typical use', 'small tabular data, recommendation, a similarity baseline', 'text classification, very fast baselines'],
        ]),
        H('Common mistakes'),
        LIST(
            'Using kNN without scaling the features.',
            'Choosing k by training accuracy, which always prefers k = 1.',
            'Applying kNN to hundreds of raw features without reducing the dimension.',
            'Treating Naive Bayes probabilities as calibrated risks.',
            'Turning off smoothing in Naive Bayes, which lets one unseen word veto a class.',
        ),
        EX('ex1', 'kNN by hand',
           'Find the three nearest neighbours and take a vote.',
           '''For the seven training points and the query point q = (3.2, 2.6) in the starter, compute Euclidean distances,
              find the indices of the three nearest points with np.argsort, and print the distances rounded to three
              decimals, the indices, their labels, and the majority label. Then print scikit-learn's predict_proba for
              KNeighborsClassifier(3) rounded to three decimals.''',
           solution='''
            import numpy as np
            from sklearn.neighbors import KNeighborsClassifier

            X = np.array([[1.0, 1.0], [2.0, 1.0], [4.0, 3.0], [5.0, 4.0], [1.5, 2.0], [4.5, 5.0], [3.0, 1.0]])
            y = np.array([0, 0, 1, 1, 0, 1, 0])
            q = np.array([3.2, 2.6])
            d = np.linalg.norm(X - q, axis=1)
            nearest = np.argsort(d)[:3]
            print(np.round(d, 3), nearest, y[nearest], np.bincount(y[nearest]).argmax())
            print(KNeighborsClassifier(3).fit(X, y).predict_proba([q]).round(3))
            ''',
           expected='''
            [2.72  2.    0.894 2.28  1.803 2.729 1.612] [2 6 4] [1 0 0] 0
            [[0.667 0.333]]
            ''',
           hint='np.linalg.norm(X - q, axis=1) gives one distance per row.',
           hints=['np.bincount counts the labels; argmax picks the most common.'],
           checks=['np.linalg.norm(X - q, axis=1)', 'np.argsort(d)[:3]', 'KNeighborsClassifier(3)'],
           starter='''
            import numpy as np
            from sklearn.neighbors import KNeighborsClassifier

            X = np.array([[1.0, 1.0], [2.0, 1.0], [4.0, 3.0], [5.0, 4.0], [1.5, 2.0], [4.5, 5.0], [3.0, 1.0]])
            y = np.array([0, 0, 1, 1, 0, 1, 0])
            q = np.array([3.2, 2.6])
            ''',
           explanation='''The single nearest point belongs to class 1, but two of the three nearest belong to class 0, so
              1-NN and 3-NN disagree. The probability 0.667 is simply two votes out of three.'''),
        EX('ex2', 'Naive Bayes by hand',
           'Reproduce a Naive Bayes posterior from word counts.',
           '''Two classes have equal priors. With Laplace smoothing the word probabilities are: spam, cash 3/20, free 2/20,
              today 1/20; normal, cash 1/21, free 1/21, today 3/21. Compute both scores for the message "free cash today"
              and the posterior probability of spam, and print it rounded to three decimals.''',
           solution='''
            spam_score = 0.5 * (3 / 20) * (2 / 20) * (1 / 20)
            normal_score = 0.5 * (1 / 21) * (1 / 21) * (3 / 21)
            print(round(spam_score / (spam_score + normal_score), 3))
            ''',
           expected='''
            0.698
            ''',
           hint='Multiply the prior by each word probability, then normalise.',
           hints=['The equal priors cancel, but including them keeps the method general.'],
           checks=['spam_score / (spam_score + normal_score)'],
           starter='''
            spam_score = ...
            normal_score = ...
            ''',
           explanation='''"Today" points towards normal mail, but "cash" and "free" point more strongly towards spam, so
              the product favours spam about 70 to 30, matching MultinomialNB.'''),
        SUMMARY(
            'kNN predicts by majority vote of the k nearest training points; its boundary can take any shape.',
            'Small k overfits and large k underfits; choose k by cross-validation and always scale the features.',
            'In high dimensions distances concentrate and nearest neighbours lose their meaning.',
            'Naive Bayes multiplies per-feature likelihoods under an independence assumption, with smoothing for unseen values.',
            'Naive Bayes is fast and often accurate, but its probabilities are usually overconfident.',
        ),
    ])

L3 = lesson(
    'cl-l3', 'Support Vector Machines', 'cl-m1',
    objectives=[
        'Explain the maximum-margin idea, support vectors and the soft margin controlled by C',
        'Compute the hinge loss and relate it to the SVM objective',
        'Use kernels, especially the RBF kernel, and tune C and gamma together by cross-validation',
        'Decide when an SVM is a good choice and how to obtain probabilities from it',
    ],
    prerequisites=[
        'Lessons 1 and 2 of this course',
        'Mathematics for ML: dot products and norms',
    ],
    references=[
        ('sklearn-svm', '1.4 Support vector machines'),
        ('isl', 'Chapter 9, Support vector machines'),
        ('esl', 'Chapter 12, Support vector machines and flexible discriminants'),
        ('sklearn-cv', '3.2 Tuning the hyper-parameters of an estimator'),
    ],
    blocks=[
        P('''When two classes can be separated by a straight line, there are usually infinitely many such lines.
           Logistic regression picks one by maximising the likelihood; a support vector machine picks the one that
           leaves the widest possible gap, or margin, between the classes. That single idea, together with the kernel
           trick that lets the same machinery draw curved boundaries, made SVMs the leading method for many
           classification problems before boosted trees and deep learning. They remain strong on small and medium
           datasets with many features, and the concepts they introduced, margins, hinge loss and kernels, appear
           throughout machine learning. This lesson builds the idea geometrically, then tunes a kernel SVM honestly.'''),
        H('The widest street'),
        P('''Picture the boundary as the centre line of a street, with each class on its own side. The SVM chooses the
           street that is as wide as possible without any training point standing on it. The points on the edges of
           the street are the support vectors: they alone determine the boundary, and moving any other point,
           without crossing the edge, changes nothing. A wide margin is a form of caution: a boundary far from all
           training points is less likely to be crossed by small changes in new data.'''),
        F(r'f(x) = w^{\top}x + b, \qquad \text{predict } +1 \text{ if } f(x) > 0, \qquad \text{margin width} = \frac{2}{\lVert w \rVert}',
          ('w', 'the weight vector, perpendicular to the boundary'),
          ('b', 'the offset'),
          (r'\lVert w \rVert', 'the length of w; a smaller w means a wider margin')),
        CODE('python', '''
            import numpy as np
            import matplotlib.pyplot as plt
            from sklearn.datasets import make_blobs
            from sklearn.svm import SVC

            X, y = make_blobs(40, centers=[[-1.5, -1], [1.5, 1]], cluster_std=0.7, random_state=3)
            svm = SVC(kernel="linear", C=1000).fit(X, y)
            w, b = svm.coef_[0], svm.intercept_[0]
            print(f"w {np.round(w, 3)}, b {b:.3f}, margin width {2 / np.linalg.norm(w):.3f}, "
                  f"support vectors {len(svm.support_)}, training accuracy {svm.score(X, y):.1f}")

            fig, ax = plt.subplots()
            ax.scatter(X[y == 0, 0], X[y == 0, 1], color="#0072B2", s=22, marker="o", label="class 0")
            ax.scatter(X[y == 1, 0], X[y == 1, 1], color="#D55E00", s=26, marker="^", label="class 1")
            xs = np.linspace(-4, 4, 50)
            for offset, style in [(0, "-"), (1, "--"), (-1, "--")]:
                ax.plot(xs, (offset - b - w[0] * xs) / w[1], color="#1F2937", linestyle=style, linewidth=1.5)
            sv = svm.support_vectors_
            ax.scatter(sv[:, 0], sv[:, 1], s=140, facecolors="none", edgecolors="#1F2937", linewidths=1.5,
                       label="support vectors")
            ax.set_xlim(-4, 4)
            ax.set_ylim(-3.5, 3.5)
            ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1), borderaxespad=0)
            ''', result='''
            w [1.672 1.134], b 0.202, margin width 0.990, support vectors 3, training accuracy 1.0
            ''', run=True, chain=True, figure='cl-svm-margin'),
        FIG('cl-svm-margin', 'Two clusters of points, blue circles at the lower left and orange triangles at the upper right. A solid diagonal line separates them, with two dashed parallel lines on either side marking the edges of the margin. Three points, ringed with black circles, lie exactly on the dashed lines: the support vectors.',
            '''A maximum-margin linear SVM. The solid line is the boundary; the dashed lines are the edges of the
               margin. Only the three ringed points, the support vectors, determine where the boundary lies.'''),
        P('''Of 40 training points, only 3 are support vectors. You could delete the other 37 and refit, and the boundary
           would not move. This makes SVMs compact once trained, and it explains their robustness to points far from
           the boundary.'''),
        H('The soft margin and the hinge loss'),
        P('''Real classes overlap, so no street is empty. The soft-margin SVM allows points inside the margin or on the
           wrong side, at a price. The price is the hinge loss: zero for a point correctly classified beyond the
           margin, and growing linearly as the point moves into the margin and across the boundary. The parameter C
           sets how expensive violations are compared with a narrow margin.'''),
        F(r'\min_{w,\,b}\; \frac{1}{2}\lVert w \rVert^2 + C\sum_{i=1}^{n}\max\big(0,\; 1 - y_i f(x_i)\big)',
          (r'y_i \in \{-1, +1\}', 'the label, coded as minus one or plus one'),
          (r'\max(0,\, 1 - y_i f(x_i))', 'the hinge loss of point i'),
          ('C', 'the cost of violations: large C fits the training data closely, small C prefers a wide margin')),
        CODE('python', '''
            labels = np.array([1, 1, -1, -1, 1])
            scores = np.array([2.0, 0.4, -1.5, 0.3, -0.2])
            hinge = np.maximum(0, 1 - labels * scores)
            print("hinge losses", hinge, "mean", round(hinge.mean(), 2))
            ''', result='''
            hinge losses [0.  0.6 0.  1.3 1.2] mean 0.62
            ''', run=True, chain=True),
        P('''The first and third points are correct and beyond the margin, so they cost nothing. The second is correct but
           inside the margin (score 0.4 rather than at least 1), costing 0.6. The fourth and fifth are on the wrong
           side and cost more than 1. Compare log loss: it never reaches zero, so logistic regression is influenced
           a little by every point, whereas the hinge loss ignores points that are comfortably correct. The objective
           has the same shape as ridge regression: a loss plus a penalty on the size of w. C plays the role of
           1/alpha, which is why small C means strong regularisation in both SVC and LogisticRegression.'''),
        H('Kernels: curved boundaries'),
        P('''A linear SVM can be made to draw curves by adding transformed features, such as squares and products, as in
           polynomial regression. The kernel trick does this implicitly. The SVM solution depends on the data only
           through dot products between pairs of points, and a kernel function replaces those dot products with
           another measure of similarity, which corresponds to a dot product in a much larger, sometimes infinite,
           feature space that is never computed. The most widely used is the radial basis function (RBF) kernel.'''),
        F(r'K(x, x\') = \exp\big(-\gamma \lVert x - x\' \rVert^2\big)',
          (r'K(x, x\')', 'the similarity between two points: 1 when they coincide, falling towards 0 with distance'),
          (r'\gamma', 'how quickly similarity falls off: large gamma means only very close points count')),
        P('''A small example shows that a kernel really is a dot product in a larger space. The polynomial kernel
           (x · z) squared, for two-dimensional points, equals the dot product of the explicit features x1 squared,
           square root of 2 times x1 x2, and x2 squared. The kernel needs one dot product of length 2; the explicit
           route needs the three-dimensional features. For higher degrees and more inputs the explicit feature space
           grows enormously, and for the RBF kernel it is infinite, while the kernel stays one cheap calculation.'''),
        CODE('python', '''
            x_a = np.array([1.0, 2.0])
            z_b = np.array([3.0, 4.0])
            phi = lambda v: np.array([v[0] ** 2, np.sqrt(2) * v[0] * v[1], v[1] ** 2])
            print(f"kernel (x . z)^2 = {(x_a @ z_b) ** 2:.1f}, explicit feature map = {phi(x_a) @ phi(z_b):.1f}")
            ''', result='''
            kernel (x . z)^2 = 121.0, explicit feature map = 121.0
            ''', run=True, chain=True),
        P('''With the RBF kernel, the decision function is a weighted sum of bumps centred on the support vectors. Gamma
           sets the width of the bumps and C sets how hard the model tries to classify every training point. The two
           interact, so they must be tuned together.'''),
        CODE('python', '''
            import pandas as pd
            from sklearn.datasets import make_moons
            from sklearn.model_selection import GridSearchCV, StratifiedKFold
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            X_m, y_m = make_moons(400, noise=0.3, random_state=0)
            cv = StratifiedKFold(5, shuffle=True, random_state=0)
            search = GridSearchCV(make_pipeline(StandardScaler(), SVC()),
                                  {"svc__C": [0.1, 1, 10, 100], "svc__gamma": [0.1, 1, 10]}, cv=cv).fit(X_m, y_m)
            results = pd.DataFrame(search.cv_results_)
            print(results.pivot(index="param_svc__C", columns="param_svc__gamma", values="mean_test_score").round(3).to_string())
            print("best:", search.best_params_, round(search.best_score_, 3))
            ''', result='''
            param_svc__gamma   0.1    1.0    10.0
            param_svc__C
            0.1               0.855  0.888  0.893
            1.0               0.860  0.903  0.883
            10.0              0.882  0.882  0.880
            100.0             0.895  0.885  0.847
            best: {'svc__C': 1, 'svc__gamma': 1} 0.903
            ''', run=True, chain=True),
        P('''The best combination, C = 1 and gamma = 1, reaches 0.903, slightly better than the best kNN in lesson 2.
           The worst corner of the grid, C = 100 and gamma = 10, combines narrow bumps with a high price on errors, so
           it fits every wiggle of the noise and falls to 0.847. Note the diagonal pattern: a large C can be partly
           offset by a small gamma, which is why the two must be searched together, on a logarithmic grid.'''),
        CODE('python', '''
            for C, gamma in [(0.1, 0.1), (1, 1), (100, 10)]:
                model = make_pipeline(StandardScaler(), SVC(C=C, gamma=gamma)).fit(X_m, y_m)
                print(f"C {C:>5}, gamma {gamma:>4}: support vectors {model[-1].n_support_.sum()}, "
                      f"training accuracy {model.score(X_m, y_m):.3f}")
            ''', result='''
            C   0.1, gamma  0.1: support vectors 217, training accuracy 0.858
            C     1, gamma    1: support vectors 116, training accuracy 0.910
            C   100, gamma   10: support vectors 144, training accuracy 0.965
            ''', run=True, chain=True),
        P('''The heavily regularised model keeps more than half the points as support vectors: its wide, soft margin
           contains many of them. The overfitted model has the highest training accuracy and the lowest
           cross-validated accuracy, the familiar pattern.'''),
        H('Scaling, again'),
        CODE('python', '''
            from sklearn.datasets import load_wine
            from sklearn.model_selection import cross_val_score

            X_w, y_w = load_wine(return_X_y=True)
            print(f"RBF SVM on wine: raw {cross_val_score(SVC(), X_w, y_w, cv=cv).mean():.3f}, "
                  f"standardised {cross_val_score(make_pipeline(StandardScaler(), SVC()), X_w, y_w, cv=cv).mean():.3f}")
            ''', result='''
            RBF SVM on wine: raw 0.657, standardised 0.983
            ''', run=True, chain=True),
        P('''The RBF kernel is built on distances, so it suffers from unscaled features exactly as kNN does. With
           standardisation, the SVM is the best model on wine so far.'''),
        H('Reading a linear SVM'),
        P('''A linear SVM has a weight per feature, like logistic regression, and with standardised features the signs
           and relative sizes of the weights show which features push a case towards each class. The weights have no
           probabilistic meaning, though: there is no odds ratio and no standard error, and because only the support
           vectors shape the boundary, the weights describe the region near the boundary rather than the data as a
           whole. Kernel SVMs have no per-feature weights at all; to explain them you need model-agnostic tools such
           as permutation importance, which module 2 introduces.'''),
        H('How an SVM is trained'),
        P('''Finding the maximum-margin boundary is a quadratic optimisation problem with constraints, one per training
           point. It is usually solved in its dual form, in which each training point has a weight that is zero for
           every point outside the margin, which is why only the support vectors survive, and in which the data appear
           only through kernel values between pairs of points. scikit-learn's SVC uses the libsvm library, which
           solves the dual by repeatedly optimising two weights at a time. Because the problem is convex, the answer
           does not depend on a random start, unlike neural networks: the same data and settings always give the same
           boundary.'''),
        H('Probabilities and scale'),
        P('''An SVM outputs a score, the signed distance from the boundary, available through decision_function, not a
           probability. SVC(probability=True) fits an extra logistic model to the scores, called Platt scaling, using
           internal cross-validation. That makes training several times slower and the resulting probabilities can
           occasionally disagree with predict near the boundary. If you need well-calibrated probabilities, logistic
           regression or a calibrated boosted model is usually a better starting point.'''),
        P('''Kernel SVM training time grows roughly with the square of the number of rows or worse, and the kernel
           matrix must fit in memory, so SVC becomes impractical beyond a few tens of thousands of rows. For large
           datasets use LinearSVC, or SGDClassifier(loss="hinge"), which train linear SVMs in time proportional to the
           data size, and add curvature through feature engineering or kernel approximations such as Nystroem.'''),
        H('Beyond classification'),
        P('''The margin idea extends to other tasks. Support vector regression, SVR, fits a function that keeps as many
           points as possible inside a tube of width epsilon around it, ignoring errors smaller than epsilon and
           penalising larger ones linearly; it shares C, the kernels and the need for scaling. OneClassSVM learns a
           boundary around normal data with no labels at all and flags points outside it, a method the Unsupervised
           Learning course returns to under anomaly detection. When classes are imbalanced, SVC(class_weight=
           "balanced") raises the cost of errors on the rare class, a technique module 3 discusses for all
           classifiers.'''),
        H('Choosing among the classifiers of this module'),
        TABLE(['Classifier', 'Boundary', 'Scaling', 'Probabilities', 'Interpretability', 'Large data'], [
            ['Logistic regression', 'linear (curves with added features)', 'needed with regularisation', 'good', 'high: odds ratios', 'excellent'],
            ['k-nearest neighbours', 'any shape', 'essential', 'coarse', 'by example', 'slow to predict'],
            ['Naive Bayes', 'smooth', 'not needed', 'overconfident', 'moderate', 'excellent'],
            ['Linear SVM', 'linear', 'needed', 'none built in', 'moderate', 'good with LinearSVC'],
            ['RBF SVM', 'flexible, smooth', 'essential', 'via Platt scaling', 'low', 'poor beyond tens of thousands of rows'],
        ]),
        P('''No classifier wins everywhere; the moons, wine and breast cancer results in this module each crowned a
           different model. In practice, start with regularised logistic regression as the baseline, try a flexible
           model, and, for tabular data, the tree ensembles of module 2, which usually come out on top. Choose by
           cross-validation on a metric that reflects the decision, with constraints on speed, memory and
           explainability in mind.'''),
        H('Common mistakes'),
        LIST(
            'Training an RBF SVM on unscaled features.',
            'Tuning C and gamma separately, or on a linear rather than logarithmic grid.',
            'Treating decision_function scores as probabilities.',
            'Using kernel SVC on hundreds of thousands of rows instead of a linear SVM or another model.',
            'Forgetting that small C means strong regularisation.',
        ),
        EX('ex1', 'Hinge loss by hand',
           'Compute the hinge loss for a set of scores.',
           '''For labels [1, -1, 1, -1] and scores [1.5, -0.5, -0.3, 2.0], compute max(0, 1 - y × score) for each point and
              print the losses and their mean rounded to three decimals.''',
           solution='''
            import numpy as np

            labels = np.array([1, -1, 1, -1])
            scores = np.array([1.5, -0.5, -0.3, 2.0])
            hinge = np.maximum(0, 1 - labels * scores)
            print(hinge, round(hinge.mean(), 3))
            ''',
           expected='''
            [0.  0.5 1.3 3. ] 1.2
            ''',
           hint='Multiply each label by its score: a product of at least 1 costs nothing.',
           hints=['np.maximum compares element by element with 0.'],
           checks=['np.maximum(0, 1 - labels * scores)'],
           starter='''
            import numpy as np

            labels = np.array([1, -1, 1, -1])
            scores = np.array([1.5, -0.5, -0.3, 2.0])
            ''',
           explanation='''The first point is safely correct. The second is correct but inside the margin. The third and
              fourth are misclassified, and the fourth, far on the wrong side, costs the most.'''),
        EX('ex2', 'Tune C for a linear SVM',
           'Choose the regularisation strength by cross-validation.',
           '''On the breast cancer data, run GridSearchCV over make_pipeline(StandardScaler(), SVC(kernel="linear")) with C in
              [0.001, 0.01, 0.1, 1, 10] and StratifiedKFold(5, shuffle=True, random_state=0). Print each C with its mean
              cross-validated accuracy rounded to three decimals, then the best parameters.''',
           solution='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import GridSearchCV, StratifiedKFold
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            from sklearn.svm import SVC

            X, y = load_breast_cancer(return_X_y=True)
            search = GridSearchCV(make_pipeline(StandardScaler(), SVC(kernel="linear")),
                                  {"svc__C": [0.001, 0.01, 0.1, 1, 10]},
                                  cv=StratifiedKFold(5, shuffle=True, random_state=0)).fit(X, y)
            for C, score in zip(search.cv_results_["param_svc__C"], search.cv_results_["mean_test_score"]):
                print(C, round(score, 3))
            print(search.best_params_)
            ''',
           expected='''
            0.001 0.939
            0.01 0.97
            0.1 0.977
            1.0 0.975
            10.0 0.963
            {'svc__C': 0.1}
            ''',
           hint='The parameter name for a pipeline step is the step name, two underscores, then the parameter.',
           hints=['cv_results_ holds the tried values and the mean scores in the same order.'],
           checks=['SVC(kernel="linear")', '"svc__C"', 'GridSearchCV'],
           starter='''
            from sklearn.datasets import load_breast_cancer
            from sklearn.model_selection import GridSearchCV, StratifiedKFold
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            from sklearn.svm import SVC

            X, y = load_breast_cancer(return_X_y=True)
            ''',
           explanation='''Too small a C underfits and too large a C begins to overfit; C = 0.1 is best, though 0.1 and 1
              differ by less than the noise in five-fold estimates.'''),
        SUMMARY(
            'An SVM chooses the boundary with the widest margin; only the support vectors determine it.',
            'The soft margin trades margin width against hinge-loss violations, with C as the cost of violations.',
            'Kernels such as RBF draw curved boundaries; tune C and gamma together on a logarithmic grid.',
            'Scale the features, and use decision_function scores or Platt scaling rather than assuming probabilities.',
            'Kernel SVMs suit small and medium data; use linear SVMs or other models at large scale.',
        ),
    ])

LESSONS = [L1, L2, L3]

QUIZ = quiz('cl-m1-quiz', 'Module 1 quiz: Classifiers and their boundaries', 'cl-m1', difficulty='Intermediate', minutes=12, questions=[
    Q('math', 'A probability of 0.8 corresponds to which odds and log-odds?',
      ['Odds 4, log-odds about 1.386', 'Odds 0.8, log-odds about -0.223', 'Odds 0.25, log-odds about -1.386', 'Odds 1.25, log-odds about 0.223'], 0,
      '''Odds are 0.8 / 0.2 = 4, and log(4) is about 1.386.''',
      ('isl', 'Section 4.3')),
    Q('mcq', 'A logistic regression coefficient for "has savings" is -0.65. What is the best interpretation?',
      ['Savings lower the default probability by 0.65', 'Savings multiply the odds of default by about 0.52, other variables fixed',
       'Savings cause 65% fewer defaults', 'Savings have no effect'], 1,
      '''exp(-0.65) is about 0.52, an odds ratio; it describes odds, not probabilities, and an association, not a cause.''',
      ('isl', 'Section 4.3.3')),
    Q('scenario', '''A default model with an 11% default rate has the same accuracy as always predicting "no default". Its
       log loss is clearly better than the baseline's. What is the most likely explanation?''',
      ['The model learned nothing', 'Its probabilities are informative but rarely exceed 0.5, so the default threshold never flags defaults',
       'Log loss is broken', 'The data are leaked'], 1,
      '''Better log loss shows real learning; the 0.5 threshold hides it for a rare class.''',
      ('sklearn-metrics', 'Log loss')),
    Q('true-false', 'True or false: in scikit-learn\'s LogisticRegression, a larger C means stronger regularisation.',
      ['True', 'False'], 1,
      '''C is the inverse of the penalty strength; smaller C means stronger regularisation.''',
      ('sklearn-linear', 'Logistic regression')),
    Q('mcq', 'What happens to kNN as k increases from 1 to a very large value?',
      ['Variance rises and bias falls', 'The boundary becomes smoother: variance falls and bias rises', 'Nothing changes', 'Training accuracy rises'], 1,
      '''k = 1 memorises the data; very large k averages over wide regions.''',
      ('isl', 'Section 2.2.3')),
    Q('scenario', 'kNN on raw wine features scores 0.66; after standardising, 0.96. Why?',
      ['Standardising removes outliers', 'One feature in large units dominated the distances before scaling',
       'kNN needs normally distributed data', 'The test set changed'], 1,
      '''Distances add up differences across features, so unscaled large-unit features dominate.''',
      ('sklearn-neighbors', 'Nearest neighbors classification')),
    Q('code-output', 'What does this print?',
      ['[0.  0.5 2. ]', '[1.  0.5 0. ]', '[0.  1.5 2. ]', '[0.  0.5 0. ]'], 0,
      '''Products y × score are 1.5, 0.5 and -1.0, giving losses 0, 0.5 and 2.''',
      ('sklearn-svm', 'Mathematical formulation'),
      code='''
        import numpy as np
        y = np.array([1, 1, -1])
        s = np.array([1.5, 0.5, 1.0])
        print(np.maximum(0, 1 - y * s))
        '''),
    Q('mcq', 'In an RBF-kernel SVM, what does a very large gamma do?',
      ['Makes the boundary almost linear', 'Makes each support vector\'s influence very local, risking overfitting',
       'Removes the need for C', 'Speeds up training'], 1,
      '''Large gamma means similarity falls off quickly, so the boundary can wrap tightly around points.''',
      ('sklearn-svm', 'RBF kernel parameters')),
    Q('find-the-bug', 'This Naive Bayes model assigns probability zero to spam for any message containing a word never seen in spam. What is wrong?',
      ['MultinomialNB cannot handle text', 'Smoothing has been turned off with alpha=0', 'The vectoriser is wrong', 'Priors are missing'], 1,
      '''Without Laplace smoothing, an unseen word has probability zero, which vetoes the whole class.''',
      ('sklearn-nb', 'Multinomial Naive Bayes'),
      code='''
        model = MultinomialNB(alpha=0).fit(word_counts, labels)
        '''),
    Q('multiple-answer', '''Which statements are true? (1) Only support vectors determine a fitted SVM boundary. (2) Naive Bayes
       probabilities are often overconfident when features are correlated. (3) Kernel SVC scales easily to millions of rows.
       (4) In high dimensions, nearest and farthest neighbours become similarly distant.''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''Kernel SVC training grows at least quadratically with the number of rows.''',
      ('isl', 'Chapter 9')),
])
