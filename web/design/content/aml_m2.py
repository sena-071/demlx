"""Applied ML, module 2: why combining models works, stacking, and comparing models honestly."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('aml-m2', 'Combining and Choosing Models')

LOANS = '''
    import numpy as np
    import pandas as pd

    def make_loans(n, seed):
        """Synthetic microfinance loans with a known default mechanism. Generated for teaching."""
        rng = np.random.default_rng(seed)
        income = rng.lognormal(10.5, 0.6, n)                     # monthly income, MRU
        loan = income * rng.uniform(0.1, 1.2, n)
        ratio = loan / income
        age = rng.integers(20, 65, n)
        years = rng.integers(0, 15, n)                           # years as a client
        prior_late = rng.poisson(0.6, n)                         # late repayments on earlier loans
        region = rng.integers(0, 4, n)
        savings_group = rng.random(n) < 0.4                      # member of a savings group
        z = (-1.2 + 2.2 * (ratio - 0.6) + 0.55 * prior_late - 0.08 * years
             + 0.9 * ((age < 26) & (ratio > 0.8)) - 0.8 * savings_group
             + np.array([0, 0.5, -0.3, 0.9])[region] + 0.6 * np.sin(age / 4))
        default = rng.random(n) < 1 / (1 + np.exp(-z))
        return pd.DataFrame(dict(income=income.round(0), loan=loan.round(0), age=age, years_client=years,
                                 prior_late=prior_late, region=region, savings_group=savings_group.astype(int),
                                 default=default.astype(int)))
'''

FIELDS = '''
    import numpy as np
    import pandas as pd

    def make_fields(n, seed):
        """Synthetic maize fields in the Sahel with a known yield mechanism. Generated for teaching."""
        rng = np.random.default_rng(seed)
        rain = rng.gamma(6, 90, n)                               # seasonal rainfall, mm
        fert = rng.uniform(0, 120, n)                            # nitrogen, kg per hectare
        sand = rng.uniform(20, 85, n)                            # sand content of the soil, %
        plant_day = rng.integers(0, 40, n)                       # days after the onset of the rains
        lat = rng.uniform(12, 16.5, n)
        lon = rng.uniform(-12, -2, n)
        water = np.minimum(rain, 700) / 700
        yld = (300 + 2400 * water ** 1.5 * (1 - 0.004 * np.maximum(sand - 50, 0) * 1.0)
               + 14 * fert * water - 0.06 * fert ** 2 - 18 * plant_day
               + 250 * np.sin(lon) + rng.normal(0, 220, n))
        return pd.DataFrame(dict(rain_mm=rain.round(0), fert_kg=fert.round(0), sand_pct=sand.round(0),
                                 plant_day=plant_day, lat=lat.round(2), lon=lon.round(2),
                                 yield_kg=np.maximum(yld, 0).round(0)))
'''

L4 = lesson(
    'aml-l4', 'Why Ensembles Work: Voting and Averaging', 'aml-m2',
    objectives=[
        'Explain with the binomial model and the variance of an average why combining models reduces error',
        'Show that correlation between models limits what an ensemble can gain',
        'Use the ambiguity decomposition to measure how much an ensemble gains from diversity',
        'Build hard and soft voting ensembles from different model families and judge whether they are worth it',
    ],
    prerequisites=[
        'Classification in Depth: random forests and gradient boosting',
        'Training Your First Model: cross-validation',
        'Mathematics for ML: variance and expectation',
    ],
    references=[
        ('esl', 'Sections 8.7 Bagging and 8.8 Model averaging and stacking'),
        ('sklearn-ensemble', 'Voting classifier and voting regressor'),
        ('isl', 'Chapter 8.2, Bagging, random forests, boosting'),
        ('scipy-stats', 'scipy.stats.binom'),
    ],
    blocks=[
        P('''Classification in Depth built ensembles from many copies of one kind of model: bagging and random forests
           average hundreds of trees trained on resampled data, and boosting adds trees one after another to correct the
           errors of the trees before. This module asks the broader questions behind those methods. Why does combining
           models help at all? How much can it help, and what limits the gain? How should different kinds of model, a
           logistic regression, a nearest-neighbour model and a gradient-boosted model, be combined? And once several
           candidates exist, how do we decide honestly which one is best? This lesson answers the first questions with a
           little probability and a realistic credit-scoring problem; lesson 5 covers stacking, and lesson 6 the
           statistics of comparing models.'''),
        H('The wisdom of independent voters'),
        P('''Imagine M classifiers, each correct 65% of the time on a yes-or-no question, and suppose, unrealistically, that
           their mistakes are independent. A majority vote is correct whenever more than half of them are correct, and
           the number correct follows a binomial distribution. The probability that the majority is right is the sum of
           the binomial probabilities above M/2.'''),
        F(r'P(\text{majority correct}) = \sum_{k > M/2} \binom{M}{k} p^k (1 - p)^{M - k}',
          (r'M', 'the number of classifiers, odd so that there are no ties'),
          (r'p', 'the accuracy of each classifier'),
          (r'k', 'the number of classifiers that are correct')),
        CODE('python', '''
            from scipy.stats import binom

            for m in [1, 5, 25, 101]:
                p_majority = 1 - binom.cdf(m // 2, m, 0.65)
                print(f"{m:>3} independent voters, each right 65% of the time: majority right {p_majority:.3f}")
            ''', result='''
              1 independent voters, each right 65% of the time: majority right 0.650
              5 independent voters, each right 65% of the time: majority right 0.765
             25 independent voters, each right 65% of the time: majority right 0.940
            101 independent voters, each right 65% of the time: majority right 0.999
            ''', run=True, chain=True),
        P('''With independent errors, five mediocre voters reach 77% and a hundred and one reach 99.9%. This is the
           argument, known since Condorcet's jury theorem of 1785, that makes ensembles attractive. The catch is the word
           independent. Models trained on the same data, with the same features, to predict the same target, make many
           of the same mistakes, because the hard cases are hard for all of them. The rest of this lesson is about how
           much that matters.'''),
        H('Correlation limits the gain'),
        P('''The same point can be made with continuous errors. Suppose each of M models has prediction error with variance
           sigma squared, and every pair of models has error correlation rho. The variance of the averaged error is then a
           shared part that no amount of averaging removes and an independent part that shrinks with M.'''),
        F(r'\operatorname{Var}\Big(\frac{1}{M}\sum_{i=1}^{M} e_i\Big) = \rho\,\sigma^2 + \frac{1 - \rho}{M}\,\sigma^2',
          (r'e_i', 'the prediction error of model i'),
          (r'\sigma^2', 'the error variance of each model'),
          (r'\rho', 'the correlation between the errors of any two models')),
        CODE('python', '''
            import numpy as np
            import matplotlib.pyplot as plt

            rng = np.random.default_rng(800)
            M = 25
            for rho in [0.0, 0.5, 0.9]:
                shared = rng.normal(size=(20000, 1))
                own = rng.normal(size=(20000, M))
                errors = np.sqrt(rho) * shared + np.sqrt(1 - rho) * own      # each error has variance 1
                print(f"correlation {rho}: variance of the average of {M} errors {errors.mean(axis=1).var():.3f}, "
                      f"formula {rho + (1 - rho) / M:.3f}")
            models = np.arange(1, 51)
            fig, ax = plt.subplots(figsize=(8, 4))
            for rho, color in [(0.0, "#0072B2"), (0.5, "#D55E00"), (0.9, "#009E73")]:
                ax.plot(models, rho + (1 - rho) / models, color=color, linewidth=2)
                ax.text(51, rho + (1 - rho) / 50, f"correlation {rho}", color="#1F2937", va="center")
            ax.set_xlabel("number of models averaged")
            ax.set_ylabel("variance of the averaged error")
            ax.set_xlim(0, 63)
            ax.set_ylim(0, 1.05)
            ''', result='''
            correlation 0.0: variance of the average of 25 errors 0.039, formula 0.040
            correlation 0.5: variance of the average of 25 errors 0.516, formula 0.520
            correlation 0.9: variance of the average of 25 errors 0.903, formula 0.904
            ''', run=True, chain=True, figure='aml-correlation'),
        FIG('aml-correlation', 'A line chart of the variance of an averaged error against the number of models averaged, from 1 to 50. All three lines start at 1. The line for correlation 0 falls quickly towards zero. The line for correlation 0.5 falls to about 0.5 and flattens. The line for correlation 0.9 barely falls, staying near 0.9.',
            '''Variance of the average of M model errors, each with variance 1, for three levels of correlation between them.
               Averaging removes only the independent part of the error; the shared part sets a floor.'''),
        P('''The simulation matches the formula. With independent errors, averaging 25 models cuts the variance by a factor
           of 25. With a correlation of 0.5, the variance can never fall below 0.5, however many models are averaged; with
           0.9, averaging barely helps. Random forests exist because of this formula: by giving each tree a random subset
           of features at every split, they deliberately lower the correlation between trees, accepting slightly worse
           individual trees in exchange for a much better average.'''),
        H('Diversity, measured exactly'),
        P('''For squared error there is an exact identity, the ambiguity decomposition, that says how much a weighted average
           of models gains. The error of the ensemble equals the average error of its members minus the average spread of
           the members around the ensemble's prediction. The spread, called the ambiguity, is never negative, so the
           ensemble is never worse than the average member, and it is better by exactly as much as the members disagree.'''),
        F(r'(\bar{f} - y)^2 = \sum_i w_i (f_i - y)^2 - \sum_i w_i (f_i - \bar{f})^2, \qquad \bar{f} = \sum_i w_i f_i',
          (r'f_i', 'the prediction of model i'),
          (r'w_i', 'non-negative weights that sum to 1'),
          (r'\bar{f}', 'the ensemble prediction')),
        P('''The identity follows from expanding the squares, in the same way as the decomposition of a variance into a mean
           square minus a squared mean. It carries a useful warning: diversity only helps if it does not cost too much
           individual accuracy. Adding a model that disagrees with the others because it is wrong increases the ambiguity
           and the average member error together.'''),
        H('Four models for a credit decision'),
        P('''A microfinance institution wants to estimate the probability that a borrower defaults. The synthetic data has a
           known mechanism: the loan-to-income ratio, earlier late payments, years as a client, membership of a savings
           group and the region all matter, along with an interaction for young borrowers with large loans and a
           non-linear effect of age. No single model family matches all of that exactly, which is the situation in which
           combining families can help. Four models are trained on the same 70% of 6,000 loans.'''),
        CODE('python', LOANS + '''
    from sklearn.compose import make_column_transformer
    from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import accuracy_score, log_loss, roc_auc_score
    from sklearn.model_selection import train_test_split
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

    loans = make_loans(6000, 810)
    print(f"default rate {loans.default.mean():.3f}")
    X, y = loans.drop(columns="default"), loans.default
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)

    def add_features(frame):
        frame = frame.copy()
        frame["ratio"] = frame.loan / frame.income
        frame["log_income"] = np.log(frame.income)
        return frame.drop(columns=["income", "loan"])

    features = FunctionTransformer(add_features)
    encode = make_column_transformer((OneHotEncoder(), ["region"]), remainder=StandardScaler())
    models = {
        "logistic": make_pipeline(features, encode, LogisticRegression(max_iter=1000)),
        "knn": make_pipeline(features, encode, KNeighborsClassifier(50)),
        "forest": make_pipeline(features, RandomForestClassifier(300, min_samples_leaf=5, random_state=0, n_jobs=1)),
        "boosting": make_pipeline(features, HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05,
                                                                           random_state=0)),
    }
    probabilities = {}
    for name, model in models.items():
        p = model.fit(X_train, y_train).predict_proba(X_test)[:, 1]
        probabilities[name] = p
        print(f"{name:<9} AUC {roc_auc_score(y_test, p):.4f}  log loss {log_loss(y_test, p):.4f}  "
              f"accuracy {accuracy_score(y_test, p > 0.5):.4f}")
''', result='''
default rate 0.273
logistic  AUC 0.7727  log loss 0.4909  accuracy 0.7544
knn       AUC 0.7518  log loss 0.5056  accuracy 0.7483
forest    AUC 0.7652  log loss 0.4950  accuracy 0.7578
boosting  AUC 0.7635  log loss 0.5054  accuracy 0.7656
''', run=True, chain=True),
        P('''The four models are close. Logistic regression has the best AUC and log loss, because most of the mechanism is
           additive on the log-odds scale; gradient boosting has the best accuracy at the 0.5 threshold; the nearest-neighbour
           model is weakest. None of them is clearly dominant, which is the most promising situation for an ensemble.'''),
        H('Hard and soft voting'),
        P('''There are two ways to combine classifiers by voting. Hard voting takes the majority of the predicted labels.
           Soft voting averages the predicted probabilities and thresholds the average. Soft voting uses more information,
           how confident each model is, and usually performs better, provided the probabilities are on comparable scales.
           A model with badly calibrated probabilities, such as an uncalibrated support vector machine or naive Bayes, can
           dominate a soft vote; calibrating it first, as Classification in Depth showed, fixes that.'''),
        CODE('python', '''
            from sklearn.ensemble import VotingClassifier

            members = np.array(list(probabilities.values()))
            average = members.mean(axis=0)
            print(f"soft vote: AUC {roc_auc_score(y_test, average):.4f}  log loss {log_loss(y_test, average):.4f}  "
                  f"accuracy {accuracy_score(y_test, average > 0.5):.4f}")
            hard = (members > 0.5).mean(axis=0) > 0.5
            print(f"hard vote: accuracy {accuracy_score(y_test, hard):.4f}")
            voting = VotingClassifier(list(models.items()), voting="soft").fit(X_train, y_train)
            print(f"VotingClassifier(voting='soft'): AUC {roc_auc_score(y_test, voting.predict_proba(X_test)[:, 1]):.4f}")
            truth = y_test.to_numpy()
            ensemble_error = np.mean((average - truth) ** 2)
            member_error = np.mean(((members - truth) ** 2).mean(axis=0))
            ambiguity = np.mean(((members - average) ** 2).mean(axis=0))
            print(f"Brier score: ensemble {ensemble_error:.5f} = average member {member_error:.5f} "
                  f"- ambiguity {ambiguity:.5f}")
            ''', result='''
            soft vote: AUC 0.7767  log loss 0.4875  accuracy 0.7661
            hard vote: accuracy 0.7600
            VotingClassifier(voting='soft'): AUC 0.7767
            Brier score: ensemble 0.16099 = average member 0.16497 - ambiguity 0.00398
            ''', run=True, chain=True),
        P('''The soft vote beats every member on all three measures, but only just: AUC rises from 0.7727 to 0.7767 and log
           loss falls from 0.4909 to 0.4875. The hard vote's accuracy, 0.760, lies between the members'. scikit-learn's
           VotingClassifier refits the four models and reproduces the manual average exactly.'''),
        P('''The ambiguity decomposition, applied to the Brier score, which is the squared error of a probability, shows why
           the gain is small. The members' average Brier score is 0.16497; their disagreement is only 0.00398; the ensemble
           scores the difference, 0.16099, to the last digit. The four models agree closely because most of what they
           cannot predict is genuine randomness: a borrower with a 27% risk defaults or not by chance, and no model and no
           ensemble can predict which. Averaging reduces the part of the error that comes from each model's estimation
           mistakes, not the noise in the outcome.'''),
        H('Creating diversity'),
        P('''Since the gain from combining equals the members' disagreement, ensembles are built by deliberately creating
           disagreement without sacrificing too much accuracy. There are five common levers. Different model families, as
           in this lesson, make different assumptions: a linear model, a nearest-neighbour model and a tree ensemble fail in
           different places. Different training subsets, as in bagging, expose each member to different noise. Different
           feature sets, as in the feature sampling of random forests or in models built from separate data sources, give
           each member a different view. Different hyperparameters, such as shallow and deep trees, trade bias against
           variance differently. And different random seeds, for models whose training is random, such as neural networks
           or stochastic gradient boosting, produce members that differ only through chance in training.'''),
        P('''Seed ensembles are the cheapest and are widely used for neural networks, where two runs with different seeds can
           disagree noticeably on individual predictions even when their overall accuracy is the same. Averaging five runs
           smooths that disagreement away and makes predictions more stable from one retraining to the next. That benefit
           matters in production even when the gain in accuracy is small: users notice when a model's output for the same
           input changes after every retraining.'''),
        H('Weights and selection'),
        P('''An average can be weighted, giving more influence to better models. Weights are themselves parameters, however,
           and choosing them on the test set leaks information; they must be chosen on validation data or by
           cross-validation, which is exactly what stacking, the subject of the next lesson, does systematically. A common
           and robust alternative is to select a few strong, diverse models and weight them equally: simple averages are
           hard to beat, because estimated weights are noisy and tend to overfit when the members perform similarly.'''),
        P('''A popular middle way between equal weights and learned weights is ensemble selection, proposed by Caruana and
           colleagues: start from the best single model and greedily add, one at a time, whichever model from a library
           most improves a validation score, allowing the same model to be added more than once so that it gains weight.
           The validation data used for selection must then be kept apart from the data used to report the final score.'''),
        H('When combining is worth it'),
        TABLE(['Situation', 'Expected gain from combining'], [
            ['Members similar in accuracy, errors not too correlated', 'worthwhile, and often the best single improvement available'],
            ['One member much better than the rest', 'small or negative for an equal-weight average; consider using the best model alone'],
            ['Members are variants of one model (different seeds, small tweaks)', 'small, unless the model is unstable, as deep trees are'],
            ['Outcome dominated by irreducible noise', 'small: averaging cannot remove noise in the outcome'],
            ['Models from different families, or trained on different features', 'largest diversity, often the largest gain'],
        ]),
        P('''Gains must also be weighed against costs. An ensemble of four models takes four times the computation to
           train and to serve, four times the monitoring, and is harder to explain: a loan officer can be shown the
           coefficients of a logistic regression, but not easily the reasoning of four models at once. In this example the
           ensemble improves AUC by 0.004 over logistic regression, a difference smaller than the variation between
           cross-validation folds. Many teams would ship the logistic regression, and lesson 6 shows how to decide whether
           such a difference is real. Ensembles shine in competitions, where the last thousandth of a point matters, and in
           applications where a small improvement in accuracy is worth a great deal and the operational cost is
           acceptable.'''),
        H('Ensembles for regression'),
        P('''Everything in this lesson applies to regression, where the ambiguity decomposition is exact for the squared
           error of the predictions themselves. scikit-learn's VotingRegressor averages the predictions of its members,
           optionally with weights. A median can replace the mean when some members occasionally produce wild predictions,
           at the cost of losing the clean decomposition. For prediction intervals, averaging point forecasts is not enough:
           the spread between members describes how much they disagree, not how uncertain the outcome is, and an ensemble
           whose members agree can still be badly wrong if they share a blind spot.'''),
        H('Common mistakes'),
        LIST(
            'Assuming that many models must beat one, without measuring the correlation between their errors.',
            'Averaging probabilities from models with very different calibration.',
            'Choosing ensemble weights on the test set.',
            'Adding weak models for diversity when their errors raise the average member error more than the ambiguity.',
            'Reporting a tiny ensemble gain without checking whether it exceeds the variation between folds.',
        ),
        EX('ex1', 'Three independent voters',
           'Compute the accuracy of a majority vote with the binomial formula.',
           '''Three independent classifiers are each correct with probability 0.7. Compute the probability that the
              majority is correct, first with the formula (exactly two correct, or all three) and then with
              scipy.stats.binom, and print both rounded to three decimals.''',
           solution='''
            from scipy.stats import binom

            by_formula = 3 * 0.7 ** 2 * 0.3 + 0.7 ** 3
            by_binom = 1 - binom.cdf(1, 3, 0.7)
            print(round(by_formula, 3), round(by_binom, 3))
            ''',
           expected='''
            0.784 0.784
            ''',
           hint='There are three ways for exactly two of the three classifiers to be correct.',
           hints=['The majority is right when at least two are right, so subtract the probability of at most one from 1.'],
           checks=['binom.cdf(1, 3, 0.7)'],
           starter='''
            from scipy.stats import binom
            ''',
           explanation='''Three voters at 70% give a majority that is right 78.4% of the time, but only if their errors are
              independent. Correlated errors pull the figure back towards 70%.'''),
        EX('ex2', 'The ambiguity decomposition',
           'Verify the identity on three small regression models.',
           '''For targets y = [3, 5, 4] and three models' predictions f1 = [2.5, 5.5, 4.0], f2 = [3.5, 4.0, 5.0] and
              f3 = [3.0, 6.0, 3.5], compute the mean squared error of their equal-weight average, the average of the three
              members' mean squared errors, and the mean ambiguity (the average squared spread of the members around the
              ensemble). Print the three values rounded to four decimals.''',
           solution='''
            import numpy as np

            y = np.array([3, 5, 4], dtype=float)
            f = np.array([[2.5, 5.5, 4.0], [3.5, 4.0, 5.0], [3.0, 6.0, 3.5]])
            ensemble = f.mean(axis=0)
            ensemble_error = np.mean((ensemble - y) ** 2)
            member_error = np.mean((f - y) ** 2)
            ambiguity = np.mean((f - ensemble) ** 2)
            print(round(ensemble_error, 4), round(member_error, 4), round(ambiguity, 4))
            ''',
           expected='''
            0.0185 0.4444 0.4259
            ''',
           hint='With equal weights, every average in the decomposition is a plain mean over models and points.',
           hints=['The first value should equal the second minus the third.'],
           checks=['f.mean(axis=0)', '(f - ensemble) ** 2'],
           starter='''
            import numpy as np

            y = np.array([3, 5, 4], dtype=float)
            f = np.array([[2.5, 5.5, 4.0], [3.5, 4.0, 5.0], [3.0, 6.0, 3.5]])
            ''',
           explanation='''Here the members disagree a great deal and their errors largely cancel, so the ensemble's error,
              0.0185, is a small fraction of the average member's, 0.4444. Real models rarely disagree this much.'''),
        SUMMARY(
            'Majority votes and averages beat their members when the members\' errors are not perfectly correlated.',
            'Correlation between errors sets a floor that no number of models can break.',
            'The ambiguity decomposition: ensemble error equals average member error minus the members\' disagreement.',
            'Soft voting averages probabilities and usually beats hard voting, if the probabilities are calibrated.',
            'Weigh small ensemble gains against fold-to-fold variation and the costs of serving and explaining many models.',
        ),
    ])

L5 = lesson(
    'aml-l5', 'Stacking', 'aml-m2',
    objectives=[
        'Explain stacking as learning how to combine models from their out-of-fold predictions',
        'Show how fitting the combiner on in-sample predictions leaks information and rewards overfitting',
        'Build a stack by hand with cross_val_predict and with StackingRegressor, and read its weights',
        'Choose the meta-learner and decide when stacking is worth its cost',
    ],
    prerequisites=[
        'Lesson 4 of this course',
        'Regression in Depth: ridge regression and splines',
    ],
    references=[
        ('esl', 'Section 8.8, Model averaging and stacking'),
        ('sklearn-ensemble', 'Stacked generalization'),
        ('sklearn-cv', 'cross_val_predict'),
        ('sklearn-linear', 'Non-negative least squares'),
    ],
    blocks=[
        P('''Lesson 4 combined models with fixed, equal weights. Stacking, introduced by David Wolpert in 1992 as stacked
           generalisation, learns the combination instead: a second-level model, the meta-learner, takes the predictions of
           the first-level models as its features and learns how much to trust each. The idea is simple. The details that
           make it work, above all the use of out-of-fold predictions, are where most stacking goes wrong, and this lesson
           shows the failure as well as the fix.'''),
        P('''The problem is to predict maize yields for fields in the Sahel from seasonal rainfall, nitrogen fertiliser, soil
           texture, planting date and location. The synthetic data has a known structure: yield rises steeply with rainfall
           up to about 700 mm and then levels off, fertiliser helps more when water is available, sandy soils yield less,
           late planting costs yield, and there is a smooth east-west gradient. The noise has a standard deviation of 220
           kg per hectare, so no model can achieve a root mean squared error much below 220.'''),
        CODE('python', FIELDS + '''
    fields = make_fields(3000, 820)
    print(f"{len(fields)} fields; yield mean {fields.yield_kg.mean():.0f} kg per hectare, sd {fields.yield_kg.std():.0f}")
''', result='''
3000 fields; yield mean 1769 kg per hectare, sd 925
''', run=True, chain=True),
        H('Five different models'),
        P('''Five first-level models are chosen to be different: a ridge regression, which can only fit straight lines; ridge
           regression on spline features, which can fit smooth curves in each variable separately; k nearest neighbours,
           which averages similar fields; a random forest; and gradient boosting. For each, the code records three errors:
           on the test set, on the training data it was fitted to, and on out-of-fold predictions for the training data,
           where each training row is predicted by a model fitted to the other four-fifths.'''),
        CODE('python', '''
            from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
            from sklearn.linear_model import RidgeCV
            from sklearn.metrics import root_mean_squared_error as rmse
            from sklearn.model_selection import KFold, cross_val_predict, train_test_split
            from sklearn.neighbors import KNeighborsRegressor
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import SplineTransformer, StandardScaler

            X, y = fields.drop(columns="yield_kg"), fields.yield_kg
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=0)
            base = {
                "ridge": make_pipeline(StandardScaler(), RidgeCV()),
                "splines": make_pipeline(SplineTransformer(n_knots=6), RidgeCV()),
                "knn": make_pipeline(StandardScaler(), KNeighborsRegressor(15)),
                "forest": RandomForestRegressor(300, random_state=0, n_jobs=1),
                "boosting": HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, random_state=0),
            }
            names = list(base)
            folds = KFold(5, shuffle=True, random_state=0)
            test_pred, in_sample, out_of_fold, test_rmse = {}, {}, {}, {}
            for name, model in base.items():
                model.fit(X_train, y_train)
                test_pred[name], in_sample[name] = model.predict(X_test), model.predict(X_train)
                out_of_fold[name] = cross_val_predict(model, X_train, y_train, cv=folds)
                test_rmse[name] = rmse(y_test, test_pred[name])
                print(f"{name:<9} test {test_rmse[name]:6.1f}   in-sample {rmse(y_train, in_sample[name]):6.1f}   "
                      f"out-of-fold {rmse(y_train, out_of_fold[name]):6.1f}")
            ''', result='''
            ridge     test  445.0   in-sample  442.7   out-of-fold  448.3
            splines   test  260.3   in-sample  250.8   out-of-fold  256.6
            knn       test  350.9   in-sample  330.0   out-of-fold  366.5
            forest    test  259.2   in-sample   97.9   out-of-fold  270.6
            boosting  test  243.2   in-sample  111.8   out-of-fold  249.5
            ''', run=True, chain=True),
        P('''Gradient boosting is the best single model on the test set, 243 kg per hectare; splines and the forest follow
           closely; ridge regression, unable to bend, is far behind. The crucial column is the comparison between in-sample
           and out-of-fold errors. For the linear models they are almost the same. For the forest, the in-sample error is
           98 while the out-of-fold error is 271: a random forest nearly memorises its training data, so its predictions on
           that data say nothing about how it will do on new fields. The out-of-fold errors, by contrast, track the test
           errors closely, which is exactly the property a meta-learner needs.'''),
        H('A leak, and the fix'),
        P('''The meta-learner here is a linear regression with non-negative coefficients, positive=True, a standard choice:
           its coefficients are the weights given to each model, and forbidding negative weights prevents the unstable
           solutions that highly correlated features produce. The first version fits it naively, on the in-sample
           predictions. The second fits it on the out-of-fold predictions. Both are then evaluated on the test set, using
           the first-level models fitted to all the training data.'''),
        CODE('python', '''
            from sklearn.linear_model import LinearRegression

            def stack_matrix(predictions):
                return np.column_stack([predictions[name] for name in names])

            average_rmse = rmse(y_test, stack_matrix(test_pred).mean(axis=1))
            print(f"simple average of all five: {average_rmse:.1f}")
            leaky = LinearRegression(positive=True).fit(stack_matrix(in_sample), y_train)
            leaky_rmse = rmse(y_test, leaky.predict(stack_matrix(test_pred)))
            print("in-sample weights:   ", ", ".join(f"{n} {w:.2f}" for n, w in zip(names, leaky.coef_)),
                  f"-> test {leaky_rmse:.1f}")
            honest = LinearRegression(positive=True).fit(stack_matrix(out_of_fold), y_train)
            honest_rmse = rmse(y_test, honest.predict(stack_matrix(test_pred)))
            print("out-of-fold weights: ", ", ".join(f"{n} {w:.2f}" for n, w in zip(names, honest.coef_)),
                  f"-> test {honest_rmse:.1f}")
            ''', result='''
            simple average of all five: 267.4
            in-sample weights:    ridge 0.00, splines 0.00, knn 0.00, forest 0.90, boosting 0.12 -> test 254.9
            out-of-fold weights:  ridge 0.00, splines 0.41, knn 0.04, forest 0.07, boosting 0.49 -> test 237.7
            ''', run=True, chain=True),
        P('''The simple average is worse than gradient boosting alone, 267 against 243, because the weak ridge and
           nearest-neighbour models pull it away from the good ones: the trap described in lesson 4. The leaky stack sees
           that the forest's in-sample predictions are almost perfect, gives it 90% of the weight, and scores 255 on the
           test set, again worse than the best single model. The meta-learner has learned to trust the model that
           memorised the training data, which is the opposite of what we want.'''),
        P('''The honest stack, fitted on out-of-fold predictions, gives 49% of the weight to boosting and 41% to splines, a
           little to the forest and nearest neighbours, and nothing to plain ridge regression. Its test error, 238, beats
           every single model. Boosting and splines make different kinds of error, the one piecewise-constant and the other
           smooth, so they complement each other, and the out-of-fold predictions let the meta-learner discover this. The
           improvement over boosting is 5.5 kg per hectare against a noise floor of 220; in squared terms, about a quarter of
           the error that boosting left above the noise floor has been removed.'''),
        WARN('''Any parameter of the combination, whether weights, a meta-learner or the choice of which models to include,
           must be learned from predictions on data the first-level models did not train on. In-sample predictions reward
           overfitting.'''),
        H('StackingRegressor'),
        P('''scikit-learn automates the procedure. StackingRegressor and StackingClassifier compute out-of-fold predictions
           with the cross-validation scheme given in cv, fit the final estimator on them, and then refit every first-level
           model on all the training data for use at prediction time. With the same folds and meta-learner as the manual
           version, it produces the same weights. For classification, the stacked features are predicted probabilities, or
           decision-function values, set with stack_method.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt
            from matplotlib.patches import Patch
            from sklearn.ensemble import StackingRegressor

            stack = StackingRegressor(list(base.items()), final_estimator=LinearRegression(positive=True), cv=folds)
            stack_rmse = rmse(y_test, stack.fit(X_train, y_train).predict(X_test))
            print(f"StackingRegressor test RMSE {stack_rmse:.1f}; weights {stack.final_estimator_.coef_.round(2).tolist()}")
            results = {**test_rmse, "simple average": average_rmse, "stack, in-sample weights": leaky_rmse,
                       "stack, out-of-fold weights": stack_rmse}
            fig, ax = plt.subplots(figsize=(8, 4.5))
            colors = ["#0072B2"] * len(names) + ["#D55E00"] * 3
            ax.barh(list(results), list(results.values()), color=colors, height=0.6)
            for i, value in enumerate(results.values()):
                ax.text(value + 4, i, f"{value:.0f}", va="center", color="#1F2937")
            ax.axvline(220, color="#9CA3AF", linestyle="--", linewidth=1)
            ax.text(224, -0.55, "noise standard deviation, 220", color="#1F2937", va="bottom")
            ax.invert_yaxis()
            ax.set_xlim(0, 520)
            ax.set_xlabel("test RMSE, kg per hectare (lower is better)")
            ax.legend(handles=[Patch(color="#0072B2", label="single model"), Patch(color="#D55E00", label="combination")],
                      loc="lower right")
            ''', result='''
            StackingRegressor test RMSE 237.7; weights [0.0, 0.41, 0.04, 0.07, 0.49]
            ''', run=True, chain=True, figure='aml-stacking'),
        FIG('aml-stacking', 'A horizontal bar chart of test RMSE in kg per hectare. Single models in blue: ridge 445, splines 260, knn 351, forest 259, boosting 243. Combinations in orange: simple average 267, stack with in-sample weights 255, stack with out-of-fold weights 238. A dashed grey line at 220 marks the noise standard deviation; the out-of-fold stack comes closest to it.',
            '''Test error of five single models and three ways of combining them, on synthetic maize yields. Only the stack
               whose weights were learned from out-of-fold predictions beats the best single model.'''),
        H('Stacking classifiers'),
        P('''For classification, StackingClassifier feeds the meta-learner the first-level models' predicted probabilities,
           or their decision-function values, chosen with stack_method. For a binary problem it keeps only the probability
           of the positive class from each model, since the two columns are perfectly collinear. A logistic regression is
           the usual meta-learner: it learns how much to trust each model and recalibrates the combined output at the same
           time, so the stack's probabilities are often better calibrated than any member's. Feeding it log-odds rather than
           probabilities, by transforming the stacked columns, can help when members produce many probabilities near 0 or 1,
           where differences that matter are compressed.'''),
        H('Choosing the meta-learner'),
        P('''The meta-learner should usually be simple. Its inputs, the first-level predictions, are few and highly
           correlated, so a flexible meta-learner overfits easily. A linear regression with non-negative weights, or a
           ridge regression, for regression problems, and a regularised logistic regression for classification, are the
           common defaults. A tree-based meta-learner can learn that different models are better in different regions,
           for example that splines are better for dry fields and boosting for wet ones, but it needs much more data to do
           so reliably. The passthrough option feeds the original features to the meta-learner alongside the predictions,
           which allows such region-dependent weighting with a linear meta-learner too, at a higher risk of overfitting.'''),
        TABLE(['Choice', 'Advantage', 'Risk'], [
            ['Non-negative linear weights', 'interpretable, stable, rarely overfits', 'cannot vary the weights across the feature space'],
            ['Ridge or logistic regression', 'handles correlated predictions well', 'negative weights can appear and are hard to explain'],
            ['Gradient boosting as meta-learner', 'can learn region-dependent combinations', 'overfits unless data are plentiful'],
            ['passthrough=True', 'meta-learner also sees the raw features', 'more parameters, more overfitting'],
        ]),
        H('Reading the weights'),
        P('''It is tempting to read the meta-learner's weights as a ranking of the first-level models. They are not quite
           that. Because the members' predictions are highly correlated, many different combinations of weights fit almost
           equally well, and small changes in the data can move weight between similar models, for example between the
           forest and boosting here. Non-negativity makes the weights more stable and easier to explain, but a model that
           receives zero weight may still be nearly as good as one that receives a lot; it simply adds nothing the others
           do not already provide. To judge a member's contribution, remove it and measure the change in the stack's
           cross-validated error.'''),
        H('Blending, and evaluating a stack'),
        P('''Blending is a cheaper variant: hold out a slice of the training data, fit the first-level models on the rest,
           and fit the meta-learner on their predictions for the held-out slice. It avoids fitting every model k times, but
           the meta-learner sees fewer rows and the first-level models less data. With the computing power of a laptop and
           data sets of a few thousand rows, full out-of-fold stacking is usually affordable.'''),
        P('''Evaluating a stack needs the same care as building one. The test set must not have been used to choose the
           first-level models, their hyperparameters or the meta-learner. If the stack itself is being compared with other
           candidates by cross-validation, the out-of-fold predictions must be generated inside each outer training fold,
           a nested procedure that lesson 6 explains, otherwise the outer score is optimistic. StackingRegressor inside
           cross_val_score does this automatically, because it recomputes its internal folds every time it is fitted.'''),
        H('Deeper stacks, and whether the gain is real'),
        P('''Competition solutions sometimes stack in several levels, with second-level models combined again by a third.
           Each level needs its own out-of-fold predictions, the opportunities for leakage multiply, and the gains shrink
           quickly. Outside competitions, a single level with a simple meta-learner captures nearly all of the benefit.'''),
        P('''A gain of 5.5 kg per hectare on one test split is also a single measurement. Before adopting the stack, the
           comparison with gradient boosting should be repeated over many splits, with the stack refitted inside each one,
           and judged with the corrected test of lesson 6. If the improvement is consistent across splits, it is real even
           if small; if it comes and goes, the simpler model should be kept.'''),
        H('When stacking is worth it'),
        P('''In this example stacking improved on the best single model by about 2%. That is typical: stacking is a refinement,
           not a rescue, and it cannot create information the first-level models lack. It is most useful when strong models
           of different families perform similarly and make different errors, and when a small gain in accuracy is
           valuable enough to justify training and maintaining several models. Its costs are the same as for any ensemble,
           more computation, monitoring and explanation, with the addition of a second layer that must be retrained
           whenever any first-level model changes. Many winning solutions to prediction competitions are stacks; far fewer
           production systems are, because the maintenance burden often outweighs the gain.'''),
        P('''A pragmatic sequence is to tune two or three strong, diverse models, compare a simple average and a non-negative
           linear stack of them by cross-validation, and keep the simplest option that is clearly better than the best
           single model. Clearly is the operative word: the next lesson shows how to tell a real improvement from
           variation between folds.'''),
        P('''Stacking also changes how a system is maintained. A stack is several models plus a combiner, each of which has
           its own version, training data and monitoring, and the combiner's weights are only valid for the exact
           first-level models it was fitted with. Version them together, retrain them together, and record which members
           were active for every prediction, so that a surprising output can be traced back to the model responsible.'''),
        H('Common mistakes'),
        LIST(
            'Fitting the meta-learner on in-sample predictions, which rewards the models that overfit most.',
            'Using a flexible meta-learner on a handful of highly correlated inputs.',
            'Including the test set in any step of choosing models, weights or the meta-learner.',
            'Expecting stacking to rescue weak first-level models.',
            'Forgetting that every change to a first-level model requires refitting the meta-learner.',
        ),
        EX('ex1', 'Out-of-fold predictions by hand',
           'Build the out-of-fold prediction vector that a meta-learner trains on.',
           '''For x = [1, 2, 3, 4, 5, 6] and y = [2.1, 3.9, 6.2, 7.8, 10.1, 12.0], use KFold(3) without shuffling. In each
              fold, fit a LinearRegression on the other rows and predict the held-out rows. Print the out-of-fold
              predictions rounded to two decimals, and check that cross_val_predict gives the same values by printing
              whether they are close (np.allclose).''',
           solution='''
            import numpy as np
            from sklearn.linear_model import LinearRegression
            from sklearn.model_selection import KFold, cross_val_predict

            x = np.arange(1, 7, dtype=float).reshape(-1, 1)
            y = np.array([2.1, 3.9, 6.2, 7.8, 10.1, 12.0])
            oof = np.zeros(len(y))
            for train_idx, test_idx in KFold(3).split(x):
                model = LinearRegression().fit(x[train_idx], y[train_idx])
                oof[test_idx] = model.predict(x[test_idx])
            print(oof.round(2).tolist())
            print(np.allclose(oof, cross_val_predict(LinearRegression(), x, y, cv=KFold(3))))
            ''',
           expected='''
            [2.13, 4.1, 6.02, 8.03, 9.85, 11.79]
            True
            ''',
           hint='Each row is predicted exactly once, by a model that did not see it.',
           hints=['oof[test_idx] = model.predict(x[test_idx]) fills one fold at a time.'],
           checks=['KFold(3).split(x)', 'cross_val_predict('],
           starter='''
            import numpy as np
            from sklearn.linear_model import LinearRegression
            from sklearn.model_selection import KFold, cross_val_predict

            x = np.arange(1, 7, dtype=float).reshape(-1, 1)
            y = np.array([2.1, 3.9, 6.2, 7.8, 10.1, 12.0])
            ''',
           explanation='''The first and last folds are extrapolations, so their predictions are a little further from the
              truth than an in-sample fit would suggest. That honesty is what makes out-of-fold predictions safe inputs for
              a meta-learner.'''),
        EX('ex2', 'Non-negative weights',
           'Fit a non-negative linear combination of two prediction columns.',
           '''Two models' out-of-fold predictions are a = [1, 2, 3, 4, 5] and b = [2, 1, 4, 3, 6], and the targets are
              y = [1.5, 1.5, 3.5, 3.5, 5.5]. Fit LinearRegression(positive=True, fit_intercept=False) on the two columns and
              print the weights rounded to two decimals as a list.''',
           solution='''
            import numpy as np
            from sklearn.linear_model import LinearRegression

            a = np.array([1, 2, 3, 4, 5], dtype=float)
            b = np.array([2, 1, 4, 3, 6], dtype=float)
            y = np.array([1.5, 1.5, 3.5, 3.5, 5.5])
            meta = LinearRegression(positive=True, fit_intercept=False).fit(np.column_stack([a, b]), y)
            print(meta.coef_.round(2).tolist())
            ''',
           expected='''
            [0.5, 0.5]
            ''',
           hint='Look at the targets: each one is exactly halfway between a and b.',
           hints=['np.column_stack([a, b]) makes the two-column feature matrix.'],
           checks=['positive=True'],
           starter='''
            import numpy as np
            from sklearn.linear_model import LinearRegression

            a = np.array([1, 2, 3, 4, 5], dtype=float)
            b = np.array([2, 1, 4, 3, 6], dtype=float)
            y = np.array([1.5, 1.5, 3.5, 3.5, 5.5])
            ''',
           explanation='''The targets are the exact average of the two models, so the meta-learner recovers equal weights.
              In real data the weights also reflect how much each model's errors overlap with the other's.'''),
        SUMMARY(
            'Stacking learns how to combine models by fitting a meta-learner to their predictions.',
            'The meta-learner must be trained on out-of-fold predictions; in-sample predictions reward overfitting.',
            'Simple, constrained meta-learners such as non-negative linear regression are the safe default.',
            'StackingRegressor and StackingClassifier handle the folds and the refitting automatically.',
            'Stacking is a refinement for strong, diverse models; weigh its gain against the cost of maintaining it.',
        ),
    ])

L6 = lesson(
    'aml-l6', 'Comparing and Selecting Models Honestly', 'aml-m2',
    objectives=[
        'Show how choosing the best of many settings makes its cross-validated score optimistic, and fix it with nested cross-validation',
        'Compare two models with paired fold scores and the corrected resampled t-test',
        'Compare two classifiers on one test set with McNemar\'s test',
        'Apply the one-standard-error rule and report a model comparison honestly',
    ],
    prerequisites=[
        'Lessons 4 and 5 of this course',
        'Statistical Inference: t-tests and p-values',
        'Training Your First Model: cross-validation',
    ],
    references=[
        ('sklearn-nested-cv', 'Nested versus non-nested cross-validation'),
        ('sklearn-grid-stats', 'Statistical comparison of models using grid search'),
        ('esl', 'Sections 7.10 Cross-validation and 7.10.3 the one-standard-error rule'),
        ('scipy-stats', 'scipy.stats.t and scipy.stats.binomtest'),
    ],
    blocks=[
        P('''Every modelling project ends with a choice: which model, with which settings, goes forward. The previous lessons
           produced differences of a few thousandths of AUC, or a few kilograms per hectare, between candidates. Are such
           differences real, or would another random split reverse them? And is the score of the chosen model an honest
           estimate of how it will perform, given that it was chosen because it scored best? This lesson covers the
           statistics of these questions: why selection makes scores optimistic, nested cross-validation, paired
           comparisons and their pitfalls, McNemar's test, the one-standard-error rule, and how to report the result.'''),
        H('The winner\'s curse'),
        P('''When many candidates are evaluated and the best one is picked, its score is biased upwards, because the
           selection favours candidates whose score was helped by luck. The effect is easiest to see when there is
           nothing to find. The code below creates ten data sets whose labels are pure coin flips, so the true accuracy of
           any model is 50%, and searches 64 combinations of hyperparameters for a support vector machine on each.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score
            from sklearn.svm import SVC

            grid = {"C": np.logspace(-2, 3, 8), "gamma": np.logspace(-4, 1, 8)}      # 64 candidate settings
            best, nested = [], []
            for seed in range(10):
                rng = np.random.default_rng(900 + seed)
                X = rng.normal(size=(120, 10))
                y = rng.integers(0, 2, 120)                                         # labels are pure noise
                inner = StratifiedKFold(5, shuffle=True, random_state=seed)
                outer = StratifiedKFold(5, shuffle=True, random_state=100 + seed)
                best.append(GridSearchCV(SVC(), grid, cv=inner).fit(X, y).best_score_)
                nested.append(cross_val_score(GridSearchCV(SVC(), grid, cv=inner), X, y, cv=outer).mean())
            print(f"best of 64 settings, cross-validated: mean {np.mean(best):.3f}, range {min(best):.3f} to {max(best):.3f}")
            print(f"nested cross-validation:             mean {np.mean(nested):.3f}, range {min(nested):.3f} to {max(nested):.3f}")
            ''', result='''
            best of 64 settings, cross-validated: mean 0.568, range 0.517 to 0.650
            nested cross-validation:             mean 0.509, range 0.442 to 0.583
            ''', run=True, chain=True),
        P('''The best cross-validated score averages 56.8% and reaches 65% on one data set, although there is nothing to
           learn. Each of the 64 settings has a cross-validated score that is an honest estimate on its own; picking the
           maximum of 64 noisy estimates is not. Nested cross-validation fixes this by treating the search as part of the
           model. An outer loop splits the data into folds; for each outer training set, the inner loop runs the whole
           grid search and picks the best setting; that choice is then evaluated on the outer test fold, which the search
           never saw. The nested scores average 50.9%, the truth, with a spread that shows how uncertain a score from 120
           rows is.'''),
        P('''With real signal the bias is usually smaller than here, but it grows with the number of candidates and shrinks
           with the size of the data. A team that tries hundreds of feature sets, models and settings on a few thousand rows
           and reports the best cross-validated score is reporting an optimistic number. The scikit-learn documentation
           makes the same point: choosing parameters that maximise a non-nested score biases the model to the data set.
           The nested score is the estimate to report; the inner search then provides the final model, refitted on all the
           data.'''),
        TIP('''In scikit-learn, nesting is a one-liner: pass a GridSearchCV or RandomizedSearchCV object to cross_val_score.
           The outer score evaluates the whole procedure, search included.'''),
        H('Comparing two models on the same folds'),
        P('''To compare two models, evaluate both on the same folds and look at the differences fold by fold. Pairing removes
           the variation that comes from some folds being easier than others, which affects both models equally. The
           example compares logistic regression with gradient boosting on 3,000 loans from the generator of lesson 4,
           using five-fold cross-validation repeated five times with different shuffles, 25 paired scores in all.'''),
        CODE('python', LOANS + '''
    from scipy import stats
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import RepeatedStratifiedKFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    loans = make_loans(3000, 811)
    X = loans.drop(columns="default").assign(ratio=lambda d: d.loan / d.income)
    y = loans.default
    logistic = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    boosting = HistGradientBoostingClassifier(max_iter=100, learning_rate=0.05, random_state=0)
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=5, random_state=0)
    auc_logistic = cross_val_score(logistic, X, y, cv=cv, scoring="roc_auc")
    auc_boosting = cross_val_score(boosting, X, y, cv=cv, scoring="roc_auc")
    d = auc_boosting - auc_logistic
    print(f"mean AUC: logistic {auc_logistic.mean():.4f}, boosting {auc_boosting.mean():.4f}; "
          f"boosting better in {np.mean(d > 0):.0%} of {len(d)} folds")
    k = len(d)
    t_naive = d.mean() / np.sqrt(d.var(ddof=1) / k)
    t_corrected = d.mean() / np.sqrt((1 / k + 1 / 4) * d.var(ddof=1))      # test/train = 1/4 with 5 folds
    for name, t in [("naive paired t-test", t_naive), ("corrected resampled t-test", t_corrected)]:
        print(f"{name:<27} t = {t:5.2f}, p = {2 * stats.t.sf(abs(t), k - 1):.3f}")
''', result='''
mean AUC: logistic 0.7585, boosting 0.7525; boosting better in 36% of 25 folds
naive paired t-test         t = -2.25, p = 0.034
corrected resampled t-test  t = -0.84, p = 0.411
''', run=True, chain=True),
        P('''Logistic regression has the higher mean AUC, by 0.006, and wins in 16 of the 25 folds. The naive paired t-test
           treats the 25 differences as independent and declares the difference significant, p = 0.034. It is wrong to do
           so. The 25 scores are not independent: every training set shares three-quarters of its rows with every other,
           and repeated cross-validation reuses the same rows again and again, so the differences are positively
           correlated and their variance is underestimated. Nadeau and Bengio proposed a correction that inflates the
           variance by a term for the overlap between training sets, the ratio of test to training size. The scikit-learn
           documentation's statistical comparison example uses the same correction. With it, p = 0.41: the data do not
           show a reliable difference.'''),
        F(r't = \frac{\bar{d}}{\sqrt{\Big(\frac{1}{k} + \frac{n_{\text{test}}}{n_{\text{train}}}\Big)\hat{\sigma}_d^2}}',
          (r'\bar{d}, \hat{\sigma}_d^2', 'the mean and sample variance of the k paired differences'),
          (r'n_{\text{test}} / n_{\text{train}}', 'the ratio of test to training rows in each split, 1/4 for five folds'),
          (r'k', 'the number of paired scores, compared with a t distribution on k - 1 degrees of freedom')),
        P('''The correction is a heuristic rather than an exact test, but it is far better calibrated than the naive test,
           which can declare almost any small difference significant if enough repeats are run: more repeats shrink the
           naive standard error without adding information. Repeating cross-validation is still useful, because it
           averages away the luck of a single shuffle, but it does not create independent evidence.'''),
        H('One test set: McNemar\'s test'),
        P('''When two classifiers are evaluated once on the same test set, the right comparison looks only at the cases where
           they disagree. Cases both get right, or both get wrong, say nothing about which is better. If the models were
           equally good, each disagreement would be equally likely to favour either, so the number won by one model follows
           a binomial distribution with probability one half. That is McNemar's test, in its exact form.'''),
        CODE('python', '''
            from sklearn.model_selection import train_test_split

            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.4, stratify=y, random_state=1)
            right_a = logistic.fit(X_train, y_train).predict(X_test) == y_test
            right_b = boosting.fit(X_train, y_train).predict(X_test) == y_test
            only_a, only_b = int((right_a & ~right_b).sum()), int((~right_a & right_b).sum())
            print(f"accuracy: logistic {right_a.mean():.4f}, boosting {right_b.mean():.4f}")
            print(f"both right {int((right_a & right_b).sum())}, only logistic {only_a}, only boosting {only_b}, "
                  f"both wrong {int((~right_a & ~right_b).sum())}")
            print(f"McNemar exact p-value {stats.binomtest(only_a, only_a + only_b, 0.5).pvalue:.3f}")
            ''', result='''
            accuracy: logistic 0.7600, boosting 0.7542
            both right 840, only logistic 72, only boosting 65, both wrong 223
            McNemar exact p-value 0.608
            ''', run=True, chain=True),
        P('''Of 1,200 test loans, the models agree on 1,063. Of the 137 disagreements, logistic regression wins 72 and boosting
           65, a split entirely consistent with chance, p = 0.61. An accuracy difference of 0.6 percentage points on 1,200
           cases sounds like evidence and is not. McNemar's test assumes a single fixed test set and a fixed pair of fitted
           models; it says nothing about how the comparison would change with different training data, which is what the
           cross-validated comparison addresses.'''),
        H('The one-standard-error rule'),
        P('''When a hyperparameter controls complexity, the setting with the best cross-validated score is often only
           marginally better than simpler settings, and the margin is noise. The one-standard-error rule, from The Elements
           of Statistical Learning, picks the simplest model whose score is within one standard error of the best. The
           standard error of a cross-validated mean is the standard deviation of the fold scores divided by the square
           root of the number of folds, itself an approximation since folds are not independent, but adequate for this
           purpose.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt
            from sklearn.tree import DecisionTreeClassifier

            folds = StratifiedKFold(10, shuffle=True, random_state=0)
            depths = list(range(1, 11))
            means, ses = [], []
            for depth in depths:
                tree = DecisionTreeClassifier(max_depth=depth, min_samples_leaf=20, random_state=0)
                scores = cross_val_score(tree, X, y, cv=folds, scoring="roc_auc")
                means.append(scores.mean())
                ses.append(scores.std(ddof=1) / np.sqrt(len(scores)))
            top = int(np.argmax(means))
            threshold = means[top] - ses[top]
            chosen = min(d for d, m in zip(depths, means) if m >= threshold)
            print(f"best depth {depths[top]} with AUC {means[top]:.4f} (standard error {ses[top]:.4f}); "
                  f"simplest depth within one standard error: {chosen}")
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.errorbar(depths, means, yerr=ses, color="#0072B2", marker="o", markersize=6, capsize=3, linewidth=2)
            ax.axhline(threshold, color="#9CA3AF", linestyle="--", linewidth=1)
            ax.annotate("best minus one standard error", xy=(8.5, threshold), xytext=(8.5, 0.672), color="#1F2937",
                        ha="center", arrowprops=dict(arrowstyle="->", color="#9CA3AF"))
            ax.set_xlabel("maximum tree depth")
            ax.set_ylabel("cross-validated ROC AUC")
            ''', result='''
            best depth 5 with AUC 0.7233 (standard error 0.0104); simplest depth within one standard error: 4
            ''', run=True, chain=True, figure='aml-one-se'),
        FIG('aml-one-se', 'A line chart with error bars of cross-validated ROC AUC against maximum tree depth from 1 to 10. AUC rises from about 0.65 at depth 1 to a peak of about 0.72 at depth 5, then declines slowly to about 0.70 at depth 10. A dashed horizontal line at about 0.713 marks the best score minus one standard error; depth 4 is the shallowest point above it.',
            '''Cross-validated AUC of decision trees by depth, with one standard error either side. Depth 5 scores best, but
               depth 4 is within one standard error of it and is the simpler choice.'''),
        P('''Depth 5 has the best mean AUC, 0.7233, but depth 4, at 0.7193, is within one standard error, and the rule
           chooses it. The rule expresses a preference: when the data cannot distinguish two models, take the simpler one,
           which is cheaper, easier to explain and usually more stable when the data change. It is a convention, not a
           theorem, and a project with a good reason to prefer the more complex model can override it, but it should do so
           knowingly.'''),
        H('Intervals and practical equivalence'),
        P('''A p-value answers whether a difference could be zero; an interval answers how large it plausibly is, which is
           usually more useful. Classification in Depth computed a paired bootstrap interval for an AUC difference on one
           test set, resampling the test rows and recomputing both models' scores on each resample; the same idea applies
           to any metric. For cross-validated comparisons, the corrected standard error of this lesson gives an approximate
           interval: the mean difference plus or minus about two corrected standard errors.'''),
        P('''Deciding in advance what difference matters sharpens the conclusion. If an AUC improvement smaller than 0.005 would
           not change any decision, that range is a region of practical equivalence. A comparison can then conclude that
           one model is better by a meaningful margin, that the models are practically equivalent, or that the data cannot
           yet tell, three outcomes that a significance test alone cannot separate. Benavoli and colleagues developed a
           Bayesian correlated t-test along these lines, using the same correction for overlapping training sets.'''),
        H('Many comparisons'),
        P('''Every additional comparison is another chance for luck to produce an apparently significant difference. If
           twenty models are compared with a baseline at the 5% level, one is expected to look significantly better even
           when none is. Corrections such as Bonferroni's, which divides the significance level by the number of
           comparisons, are conservative but honest. More useful in practice is to decide in advance which comparison
           matters, for instance the best tuned candidate against the current production model, and to treat the rest as
           exploration whose results need confirming on fresh data.'''),
        H('A selection workflow'),
        P('''In practice the pieces fit together as follows. Set aside a final test set at the start and do not look at it.
           Use cross-validation, nested if many settings are searched, to choose among a limited number of candidate
           approaches decided in advance. Compare the leading candidates with paired, corrected tests or intervals, and
           prefer the simpler one when they are practically equivalent. Record every candidate tried, with its settings and
           scores, in an experiment tracker such as the MLflow setup in the MLOps course, so that the number of comparisons
           is known. Only then evaluate the chosen model once on the test set, and report that number.'''),
        H('Reporting a comparison'),
        LIST(
            'State the evaluation design: the splitter, the number of folds and repeats, and whether selection was nested.',
            'Report the mean difference between models with an interval or a corrected test, not only each model\'s mean.',
            'Give the number of candidates tried, so that readers can judge the risk of a winner\'s curse.',
            'Report practical as well as statistical significance: is the difference large enough to matter for the decision?',
            'Keep a final test set, untouched until the very end, for a single confirmation of the chosen model.',
        ),
        P('''Applied to this module's examples, an honest summary would read: on the loan data, logistic regression and
           gradient boosting are indistinguishable in AUC under repeated cross-validation, corrected p = 0.41, and in
           accuracy on a held-out test set, McNemar p = 0.61; the soft-voting ensemble's gain of 0.004 AUC over logistic
           regression is smaller than the fold-to-fold variation. Given equal accuracy, the logistic regression is preferred
           for its simplicity and interpretability. That conclusion is less exciting than "the ensemble wins", and much
           more useful.'''),
        H('Common mistakes'),
        LIST(
            'Reporting the best cross-validated score of a search as the expected performance.',
            'Using a naive paired t-test on repeated cross-validation scores.',
            'Comparing models on different folds, which mixes fold difficulty into the comparison.',
            'Treating a small accuracy difference on one test set as decisive without McNemar\'s test or an interval.',
            'Running many comparisons and reporting only the ones that came out significant.',
        ),
        EX('ex1', 'The corrected resampled t statistic',
           'Compute the naive and corrected t statistics for paired fold differences.',
           '''Two models were compared with five-fold cross-validation repeated twice, giving the AUC differences
              d = [0.010, 0.004, 0.012, -0.002, 0.008, 0.006, 0.011, 0.003, 0.009, 0.005]. Compute the naive paired t
              statistic and the Nadeau-Bengio corrected statistic, using a test-to-training ratio of 1/4 and the sample
              variance with ddof=1. Print both rounded to two decimals.''',
           solution='''
            import numpy as np

            d = np.array([0.010, 0.004, 0.012, -0.002, 0.008, 0.006, 0.011, 0.003, 0.009, 0.005])
            k = len(d)
            t_naive = d.mean() / np.sqrt(d.var(ddof=1) / k)
            t_corrected = d.mean() / np.sqrt((1 / k + 1 / 4) * d.var(ddof=1))
            print(round(t_naive, 2), round(t_corrected, 2))
            ''',
           expected='''
            4.88 2.61
            ''',
           hint='The naive standard error is the standard deviation divided by the square root of k.',
           hints=['The corrected variance multiplies the sample variance by (1/k + 1/4).'],
           checks=['1 / k + 1 / 4', 'ddof=1'],
           starter='''
            import numpy as np

            d = np.array([0.010, 0.004, 0.012, -0.002, 0.008, 0.006, 0.011, 0.003, 0.009, 0.005])
            ''',
           explanation='''The correction nearly halves the t statistic. Here the difference survives it, since nine of the
              ten folds favour the same model, but many apparently significant results from repeated cross-validation
              do not.'''),
        EX('ex2', 'McNemar\'s exact test',
           'Test whether the disagreements between two classifiers favour one of them.',
           '''On a test set, model A is right and model B wrong on 15 cases, and model B is right and model A wrong on 5.
              Compute the exact two-sided McNemar p-value with scipy.stats.binomtest and print it rounded to three
              decimals.''',
           solution='''
            from scipy.stats import binomtest

            print(round(binomtest(15, 15 + 5, 0.5).pvalue, 3))
            ''',
           expected='''
            0.041
            ''',
           hint='Only the 20 disagreements matter; under the null hypothesis each favours A with probability one half.',
           hints=['binomtest(successes, trials, p) gives a two-sided p-value by default.'],
           checks=['binomtest(15'],
           starter='''
            from scipy.stats import binomtest
            ''',
           explanation='''Fifteen to five is unlikely under equal performance, p = 0.041, so model A is probably better on this
              kind of data, though with 20 disagreements the evidence is modest.'''),
        SUMMARY(
            'The best score of many candidates is optimistic; nested cross-validation gives an honest estimate.',
            'Compare models on the same folds and analyse the paired differences.',
            'Repeated cross-validation scores are correlated; use the corrected resampled t-test, not the naive one.',
            'On a single test set, McNemar\'s test uses only the cases where the models disagree.',
            'The one-standard-error rule prefers the simplest model the data cannot distinguish from the best.',
        ),
    ])

LESSONS = [L4, L5, L6]

QUIZ = quiz('aml-m2-quiz', 'Module 2 quiz: Combining and choosing models', 'aml-m2', difficulty='Advanced', minutes=12, questions=[
    Q('math', 'Twenty models each have error variance 1 and pairwise error correlation 0.6. What is the variance of their averaged error?',
      ['0.62', '0.05', '0.60', '0.68'], 0,
      '''0.6 + (1 - 0.6) / 20 = 0.6 + 0.02 = 0.62. The shared part, 0.6, cannot be averaged away.''',
      ('esl', 'Section 15.2, Definition of random forests')),
    Q('true-false', 'True or false: by the ambiguity decomposition, an equal-weight average of models can never have a larger squared error than the average squared error of its members.',
      ['True', 'False'], 0,
      '''The ambiguity term is never negative, so the ensemble error is at most the average member error.''',
      ('esl', 'Section 8.8, Model averaging and stacking')),
    Q('scenario', 'A stack\'s meta-learner, fitted on in-sample predictions, gives 90% of the weight to a random forest. What has most likely happened?',
      ['The forest is genuinely the best model', 'The forest memorised the training data, so its in-sample predictions look almost perfect', 'The meta-learner needs more regularisation only', 'The other models are miscalibrated'], 1,
      '''Fit the meta-learner on out-of-fold predictions instead.''',
      ('sklearn-ensemble', 'Stacked generalization')),
    Q('mcq', 'Why does soft voting usually beat hard voting?',
      ['It uses more models', 'It uses each model\'s confidence, not just its label', 'It always calibrates the members', 'It weights the best model more'], 1,
      '''Averaging probabilities keeps information that a majority of labels throws away.''',
      ('sklearn-ensemble', 'Voting classifier')),
    Q('scenario', 'A grid search over 200 settings reports a best cross-validated accuracy of 0.81. What is the honest estimate of the chosen model\'s accuracy?',
      ['0.81', 'The score from nested cross-validation, with the search inside each outer fold', 'The mean score over all 200 settings', 'The training accuracy'], 1,
      '''Selecting the maximum of many noisy scores biases it upwards.''',
      ('sklearn-nested-cv', 'Nested versus non-nested cross-validation')),
    Q('find-the-bug', 'This code compares two models with repeated cross-validation. What is wrong with the conclusion drawn from it?',
      ['Nothing', 'The naive paired t-test treats correlated fold scores as independent, so its p-value is too small', 'ttest_rel needs unpaired data', 'Ten repeats are too few'], 1,
      '''Use the corrected resampled t-test, which accounts for overlapping training sets.''',
      ('sklearn-grid-stats', 'Statistical comparison of models using grid search'),
      code='''
        cv = RepeatedKFold(n_splits=10, n_repeats=10, random_state=0)
        a = cross_val_score(model_a, X, y, cv=cv)
        b = cross_val_score(model_b, X, y, cv=cv)
        print(ttest_rel(a, b).pvalue)   # 0.003, so model A is better
        '''),
    Q('math', 'On a test set, two classifiers disagree on 40 cases: A is right on 24 and B on 16. Which quantity does McNemar\'s test examine?',
      ['The accuracies of A and B', 'Whether 24 out of 40 is consistent with a binomial probability of one half', 'The 40 cases plus all agreements', 'The difference in AUC'], 1,
      '''Only the discordant cases carry information about which model is better.''',
      ('scipy-stats', 'scipy.stats.binomtest')),
    Q('mcq', 'What does the one-standard-error rule choose?',
      ['The model with the best mean score', 'The simplest model whose score is within one standard error of the best', 'The model with the smallest standard error', 'The model one step simpler than the best'], 1,
      '''It prefers simplicity when the data cannot distinguish the candidates.''',
      ('esl', 'Section 7.10, Cross-validation')),
    Q('multiple-answer', '''Which statements about stacking are true? (1) The meta-learner should be trained on out-of-fold
       predictions. (2) A simple, constrained meta-learner is the usual default. (3) Stacking can create information that the
       first-level models lack. (4) StackingRegressor refits the first-level models on all the training data for prediction.''',
      ['1, 2 and 4', '1 and 3', '2, 3 and 4', 'All four'], 0,
      '''Stacking only combines what the first-level models already know.''',
      ('sklearn-ensemble', 'Stacked generalization')),
    Q('code-output', 'What does this print?',
      ['0.9', '0.784', '0.7', '0.343'], 1,
      '''At least two of three independent voters at 70%: 3 x 0.49 x 0.3 + 0.343 = 0.784.''',
      ('scipy-stats', 'scipy.stats.binom'),
      code='''
        from scipy.stats import binom
        print(round(1 - binom.cdf(1, 3, 0.7), 3))
        '''),
])
