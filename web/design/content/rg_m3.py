"""Regression in Depth, module 3: polynomial features, ridge, lasso and elastic net."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('rg-m3', 'Controlling Complexity')

L7 = lesson(
    'rg-l7', 'Polynomial Features and Splines', 'rg-m3',
    objectives=[
        'Fit curved relationships with polynomial features while keeping the model linear in its coefficients',
        'Show how training error and test error move as the polynomial degree grows',
        'Choose the degree by cross-validation inside a pipeline',
        'Explain why high-degree polynomials extrapolate badly and when splines are the better tool',
    ],
    prerequisites=[
        'Modules 1 and 2 of this course',
        'Training Your First Model: pipelines, cross-validation and learning curves',
    ],
    references=[
        ('isl', 'Chapter 7, Moving beyond linearity: polynomial regression and splines'),
        ('sklearn-preprocessing', '7.3.7 Generating polynomial features; SplineTransformer'),
        ('sklearn-cv', '3.1 Cross-validation: evaluating estimator performance'),
        ('esl', 'Section 5.2, Piecewise polynomials and splines'),
    ],
    blocks=[
        P('''Module 2 repaired a curved residual pattern by adding x squared. That idea generalises: add powers of a
           predictor, and products of predictors, and a linear model can fit curves and interactions. The model stays
           linear in its coefficients, so least squares, standard errors and everything else from this course still
           apply. The danger is equally general. Each added power gives the model more freedom to follow the training
           data, including its noise, and beyond some point extra freedom makes predictions worse. This lesson walks
           through that trade-off with polynomial features, shows how to choose the degree honestly, and introduces
           splines, which bend where the data need it without the wild swings of high-degree polynomials.'''),
        H('Polynomial features'),
        F(r'\hat{y} = b_0 + b_1 x + b_2 x^2 + \dots + b_d x^d',
          ('d', 'the degree of the polynomial'),
          ('b_j', 'coefficients estimated by ordinary least squares on the columns x, x squared, ..., x to the d')),
        P('''scikit-learn's PolynomialFeatures creates the columns. With several predictors it also creates every
           product up to the chosen degree, so with two predictors a and b, degree 2 gives a, b, a squared, a times b
           and b squared. The products are interaction terms, which lesson 2 introduced one at a time. The number of
           columns grows very quickly.'''),
        TABLE(['Original predictors', 'Degree', 'Columns generated (no bias column)'], [
            ['1', '3', '3'],
            ['10', '2', '65'],
            ['10', '3', '285'],
            ['100', '2', '5,150'],
        ]),
        P('''With 100 predictors, degree 2 already produces more columns than most datasets have rows. Polynomial
           expansion is therefore a tool for a handful of predictors, or for a few chosen interactions, and it almost
           always needs the regularisation of lessons 8 and 9. Because powers of a variable are on wildly different
           scales and strongly correlated with each other, standardise after expanding; the pipeline below does that.'''),
        H('Degree, training error and test error'),
        P('''The data below are 20 noisy observations of a smooth wave, with a large separate test set from the same
           process. Four pipelines fit polynomials of increasing degree.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.linear_model import LinearRegression
            from sklearn.metrics import root_mean_squared_error
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import PolynomialFeatures, StandardScaler

            rng = np.random.default_rng(150)
            x = np.sort(rng.uniform(0, 1, 20))
            y = np.sin(2 * np.pi * x) + rng.normal(0, 0.3, 20)
            x_test = rng.uniform(0, 1, 500)
            y_test = np.sin(2 * np.pi * x_test) + rng.normal(0, 0.3, 500)

            def poly_model(degree):
                return make_pipeline(PolynomialFeatures(degree, include_bias=False), StandardScaler(), LinearRegression())

            models = {}
            for d in [1, 3, 9, 15]:
                models[d] = poly_model(d).fit(x[:, None], y)
                train = root_mean_squared_error(y, models[d].predict(x[:, None]))
                test = root_mean_squared_error(y_test, models[d].predict(x_test[:, None]))
                print(f"degree {d:>2}: train RMSE {train:.3f}, test RMSE {test:.3f}")
            ''', result='''
            degree  1: train RMSE 0.491, test RMSE 0.545
            degree  3: train RMSE 0.230, test RMSE 0.313
            degree  9: train RMSE 0.116, test RMSE 0.421
            degree 15: train RMSE 0.109, test RMSE 0.566
            ''', run=True, chain=True),
        P('''Training error falls with every increase in degree, as it must: a higher-degree polynomial contains every
           lower-degree one as a special case. Test error falls from degree 1 to degree 3, then rises again. A straight
           line cannot follow the wave (underfitting, high bias); degree 3 captures its shape; degrees 9 and 15 fit the
           noise in 20 points (overfitting, high variance), and at degree 15 the model is as bad on new data as the
           straight line. The noise standard deviation is 0.3, so a test RMSE near 0.3 is close to the best any model
           could do, and degree 3 gets there.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            grid = np.linspace(0, 1, 400)
            fig, ax = plt.subplots()
            ax.scatter(x, y, s=22, color="#1F2937", zorder=3, label="20 training points")
            for d, color, style in [(1, "#0072B2", "-"), (3, "#009E73", "-"), (15, "#D55E00", "--")]:
                ax.plot(grid, models[d].predict(grid[:, None]), color=color, linestyle=style, label=f"degree {d}")
            ax.plot(grid, np.sin(2 * np.pi * grid), color="#9CA3AF", linewidth=1.2, linestyle=":", label="true curve")
            ax.set_ylim(-2, 2)
            ax.set_xlabel("x")
            ax.set_ylabel("y")
            ax.legend(loc="lower left", ncol=2)
            ''', result='', run=True, chain=True, figure='rg-poly-fits'),
        FIG('rg-poly-fits', 'Twenty dark points scattered around a dotted sine wave. A blue straight line cuts diagonally through them, missing the wave. A green degree-3 curve follows the wave closely. An orange dashed degree-15 curve passes near every point but wiggles sharply between them and swings far away near the edges.',
            '''Polynomials of degree 1, 3 and 15 fitted to the same 20 points. Degree 1 underfits, degree 3 follows the
               true curve, and degree 15 chases the noise, with large swings between and beyond the points.'''),
        H('Choosing the degree with cross-validation'),
        P('''The test set above is a luxury used only for teaching; in practice the degree is a hyperparameter to choose
           with cross-validation on the training data, keeping the test set for the final estimate. Putting
           PolynomialFeatures inside the pipeline means each fold creates and scales its own features from its own
           training part, so nothing leaks.'''),
        CODE('python', '''
            from sklearn.model_selection import GridSearchCV, KFold

            search = GridSearchCV(poly_model(1), {"polynomialfeatures__degree": list(range(1, 11))},
                                  cv=KFold(5, shuffle=True, random_state=0), scoring="neg_root_mean_squared_error")
            search.fit(x[:, None], y)
            cv_rmse = -search.cv_results_["mean_test_score"]
            cv_se = search.cv_results_["std_test_score"] / np.sqrt(5)
            print("cross-validated RMSE, degrees 1 to 10:", np.round(cv_rmse, 3))
            print("standard error of each estimate:      ", np.round(cv_se, 3))
            print(f"best degree {search.best_params_['polynomialfeatures__degree']}, "
                  f"test RMSE of the chosen model {root_mean_squared_error(y_test, search.predict(x_test[:, None])):.3f}")
            ''', result='''
            cross-validated RMSE, degrees 1 to 10: [0.552 0.724 0.266 0.246 0.377 1.379 5.216 3.324 2.199 0.982]
            standard error of each estimate:       [0.081 0.136 0.035 0.038 0.136 0.764 4.033 2.457 1.564 0.574]
            best degree 4, test RMSE of the chosen model 0.334
            ''', run=True, chain=True),
        P('''Using only the 20 training points, cross-validation rejects degrees 1 and 2 clearly and the high degrees
           emphatically, with errors up to 5.2. It narrowly prefers degree 4 (0.246) to degree 3 (0.266), and on the
           test data degree 4 scores 0.334 against degree 3's 0.313. That is not a failure of cross-validation: the
           two scores differ by less than their standard errors, about 0.04, so the data cannot really tell them
           apart. The parameter name follows scikit-learn's convention for pipelines: the step name, two underscores,
           then the parameter.'''),
        H('The one-standard-error rule'),
        P('''When several candidates score within noise of each other, a widely used convention is the
           one-standard-error rule: find the best cross-validated score, add one standard error to it, and choose the
           simplest model whose score falls below that line. Here the best score is 0.246 with a standard error of
           0.038, so the line is at 0.284. Degrees 1 and 2 are above it and degree 3, at 0.266, is below it, so the
           rule chooses degree 3, which is the better model on the test data. The rule encodes a sensible preference:
           when the data cannot distinguish two models, prefer the one with less freedom to go wrong on new data. It
           applies to any complexity setting, including the penalty strengths of the next two lessons.'''),
        H('More data supports more complexity'),
        P('''Overfitting is not a property of a degree on its own; it depends on how much data the model has to learn
           from. The same three polynomials, fitted to larger samples from the same process, tell a different
           story.'''),
        CODE('python', '''
            rng2 = np.random.default_rng(151)
            x_big_test = rng2.uniform(0, 1, 2000)
            y_big_test = np.sin(2 * np.pi * x_big_test) + rng2.normal(0, 0.3, 2000)
            for size in [20, 200, 2000]:
                x_n = rng2.uniform(0, 1, size)
                y_n = np.sin(2 * np.pi * x_n) + rng2.normal(0, 0.3, size)
                scores = [root_mean_squared_error(y_big_test, poly_model(d).fit(x_n[:, None], y_n).predict(x_big_test[:, None]))
                          for d in [3, 9, 15]]
                print(f"n = {size:>4}: test RMSE for degrees 3, 9, 15: " + " ".join(f"{s:.3f}" for s in scores))
            ''', result='''
            n =   20: test RMSE for degrees 3, 9, 15: 0.327 0.340 0.376
            n =  200: test RMSE for degrees 3, 9, 15: 0.306 0.300 0.303
            n = 2000: test RMSE for degrees 3, 9, 15: 0.299 0.293 0.293
            ''', run=True, chain=True),
        P('''With 20 points, degree 15 is the worst of the three. With 2,000 points, degrees 9 and 15 are slightly better
           than degree 3, because a cubic cannot follow a sine wave exactly and there is now enough data to pin down
           the extra coefficients. All three approach 0.3, the noise level, below which no model can go. The best
           complexity is therefore a property of the data set, not of the problem, and it must be chosen again when
           the amount of data changes substantially.'''),
        H('Polynomials extrapolate badly'),
        P('''Outside the range of the training data a polynomial is dominated by its highest power, which heads off to
           plus or minus infinity. A degree-15 polynomial can swing violently just beyond the last data point.'''),
        CODE('python', '''
            for d in [3, 15]:
                print(f"degree {d:>2} prediction at x = 1.1: {models[d].predict([[1.1]])[0]:.2f}")
            print(f"true value at x = 1.1: {np.sin(2 * np.pi * 1.1):.2f}")
            print(f"largest absolute coefficient, degree 15: {np.abs(models[15][-1].coef_).max():.0f}")
            ''', result='''
            degree  3 prediction at x = 1.1: 1.61
            degree 15 prediction at x = 1.1: -167.44
            true value at x = 1.1: 0.59
            largest absolute coefficient, degree 15: 621
            ''', run=True, chain=True),
        P('''Even the sensible degree-3 model misses at x = 1.1, predicting 1.61 where the truth is 0.59, because it
           cannot know how the wave continues beyond the data. The degree-15 model predicts -167, an absurd value just
           10% beyond the range of the training data. Its coefficients are also enormous, up to 621 for standardised
           features: large positive and negative terms cancel almost exactly inside the training
           range and stop cancelling outside it. Huge, alternating coefficients are a classic symptom of overfitting,
           and they are exactly what ridge regression, in the next lesson, penalises.'''),
        H('Splines: flexibility where it is needed'),
        P('''A spline joins several low-degree polynomials, usually cubics, at points called knots, so that the joined
           curve is smooth. Each piece only has to describe its own stretch of the data, so a spline can follow local
           bends without the global wiggles of one high-degree polynomial, and its behaviour at the edges is much
           tamer. scikit-learn's SplineTransformer creates spline basis columns that a linear model then combines;
           the number of knots plays the role of the degree as a complexity setting.'''),
        CODE('python', '''
            from sklearn.model_selection import cross_val_score
            from sklearn.preprocessing import SplineTransformer

            spline = make_pipeline(SplineTransformer(n_knots=4, degree=3, extrapolation="linear"), LinearRegression())
            spline_cv = -cross_val_score(spline, x[:, None], y, cv=KFold(5, shuffle=True, random_state=0),
                                         scoring="neg_root_mean_squared_error").mean()
            spline.fit(x[:, None], y)
            print(f"spline with 4 knots: cross-validated RMSE {spline_cv:.3f}, "
                  f"test RMSE {root_mean_squared_error(y_test, spline.predict(x_test[:, None])):.3f}, "
                  f"prediction at x = 1.1: {spline.predict([[1.1]])[0]:.2f}")
            ''', result='''
            spline with 4 knots: cross-validated RMSE 0.327, test RMSE 0.325, prediction at x = 1.1: 0.10
            ''', run=True, chain=True),
        P('''The spline is about as accurate as the best polynomials on test data, and beyond the data it continues in a
           straight line, predicting 0.10 at x = 1.1 instead of 1.61 or -167. That is still wrong, since no model can
           know what happens outside the data, but it fails gently. Its real advantages show on larger problems: it
           adapts locally and stays stable as you add knots. With very few points per fold, though, adding knots can
           make it unstable too; with this sample, six knots already overfit. Generalised additive models extend the idea to many predictors, each
           with its own smooth curve, which keeps the model interpretable: you can plot the shape of every effect.'''),
        H('Polynomials in several variables'),
        P('''With one predictor, a polynomial is a curve. With two, a degree-2 polynomial is a curved surface, a bowl or
           a saddle, and the product term lets the slope in one direction change as you move in the other. That is
           powerful, but every added predictor multiplies the number of shapes the model can take, and the regions
           where the data are sparse, the corners of the predictor space, are exactly where a polynomial surface bends
           most freely. Before trusting a multivariable polynomial, check where the training data actually lie, and
           be especially wary of predictions for combinations of inputs that never occur together in the data, such
           as a very old building in a newly developed district.'''),
        H('Interactions without powers'),
        P('''Sometimes you want the products of predictors but not their squares: the effect of floor area may depend on
           the district, or the effect of a drug on the dose of another, without any reason to expect curvature in
           each variable alone. PolynomialFeatures(degree=2, interaction_only=True) generates only the products,
           which keeps the number of columns lower and the model easier to read. For a categorical predictor such as
           district, the interaction with a numeric predictor gives each category its own slope, as the formula
           area:district did in module 1. As with all added terms, ask whether there is a reason to expect the
           interaction, and confirm with cross-validation that it improves predictions on new data.'''),
        H('Where curved terms come from'),
        P('''Domain knowledge is the best guide to which curves to allow. Crop yields rise with fertiliser and then
           level off, a pattern a logarithm or a spline describes well. Electricity demand in Nouakchott rises on both
           cold winter nights and hot summer afternoons, a U shape in temperature that a squared term captures. Prices
           per square metre often fall for very large properties. A curve that matches a known mechanism generalises
           far better than one found by trying degrees until a metric improves, and it is easier to explain to the
           people who will use the model.'''),
        H('Common mistakes'),
        LIST(
            'Choosing the degree by training error, which always prefers the highest degree.',
            'Generating polynomial features before splitting or outside the pipeline, which leaks scaling information.',
            'Expanding many predictors to a high degree and fitting without regularisation.',
            'Extrapolating a polynomial beyond the range of the data.',
            'Reading individual coefficients of a high-degree polynomial; only the curve as a whole has a meaning.',
        ),
        EX('ex1', 'Counting polynomial features',
           'See how fast the number of columns grows.',
           '''Fit PolynomialFeatures(degree=2, include_bias=False) on a 1-by-4 array of zeros and print n_output_features_;
              do the same for degree 3. Then fit degree 2 on a 1-by-2 array and print its feature names for the inputs
              ["a", "b"] as a list.''',
           solution='''
            import numpy as np
            from sklearn.preprocessing import PolynomialFeatures

            print(PolynomialFeatures(2, include_bias=False).fit(np.zeros((1, 4))).n_output_features_,
                  PolynomialFeatures(3, include_bias=False).fit(np.zeros((1, 4))).n_output_features_)
            pf = PolynomialFeatures(2, include_bias=False).fit(np.zeros((1, 2)))
            print(pf.get_feature_names_out(["a", "b"]).tolist())
            ''',
           expected='''
            14 34
            ['a', 'b', 'a^2', 'a b', 'b^2']
            ''',
           hint='n_output_features_ is available after fit.',
           hints=['get_feature_names_out accepts the input names as a list.'],
           checks=['PolynomialFeatures(2, include_bias=False)', 'get_feature_names_out'],
           starter='''
            import numpy as np
            from sklearn.preprocessing import PolynomialFeatures
            ''',
           explanation='''Four predictors become 14 columns at degree 2 (4 linear, 4 squares, 6 products) and 34 at
              degree 3. The names show the products explicitly: a b is the interaction term.'''),
        EX('ex2', 'Pick the degree by cross-validation',
           'Compare cross-validated RMSE across degrees.',
           '''The starter creates 40 noisy points from a cubic curve. For degrees 1 to 6, compute the mean 5-fold
              cross-validated RMSE (KFold(5, shuffle=True, random_state=0)) of a pipeline PolynomialFeatures(degree,
              include_bias=False), StandardScaler(), LinearRegression(). Print one line per degree with three decimals,
              then the best degree.''',
           solution='''
            import numpy as np
            from sklearn.linear_model import LinearRegression
            from sklearn.model_selection import KFold, cross_val_score
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import PolynomialFeatures, StandardScaler

            rng = np.random.default_rng(31)
            x = rng.uniform(-2, 2, 40)
            y = x ** 3 - 2 * x + rng.normal(0, 1, 40)
            cv = KFold(5, shuffle=True, random_state=0)
            scores = {}
            for d in range(1, 7):
                model = make_pipeline(PolynomialFeatures(d, include_bias=False), StandardScaler(), LinearRegression())
                scores[d] = -cross_val_score(model, x[:, None], y, cv=cv, scoring="neg_root_mean_squared_error").mean()
                print(f"degree {d}: {scores[d]:.3f}")
            print("best degree:", min(scores, key=scores.get))
            ''',
           expected='''
            degree 1: 1.533
            degree 2: 1.662
            degree 3: 0.934
            degree 4: 0.981
            degree 5: 0.992
            degree 6: 1.082
            best degree: 3
            ''',
           hint='cross_val_score returns negated RMSE values for this scorer; flip the sign.',
           hints=['min(scores, key=scores.get) returns the key with the smallest value.'],
           checks=['cross_val_score', 'PolynomialFeatures(d, include_bias=False)', 'min(scores, key=scores.get)'],
           starter='''
            import numpy as np
            from sklearn.linear_model import LinearRegression
            from sklearn.model_selection import KFold, cross_val_score
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import PolynomialFeatures, StandardScaler

            rng = np.random.default_rng(31)
            x = rng.uniform(-2, 2, 40)
            y = x ** 3 - 2 * x + rng.normal(0, 1, 40)
            ''',
           explanation='''Degrees 1 and 2 cannot follow the S-shaped cubic; from degree 3 the cross-validated error is
              close to the noise level of 1, and higher degrees add nothing but variance.'''),
        SUMMARY(
            'Polynomial features let a linear model fit curves and interactions; the model stays linear in its coefficients.',
            'Training error always falls with degree; test error falls and then rises.',
            'Choose the degree by cross-validation with the features generated inside the pipeline.',
            'High-degree polynomials have huge coefficients and extrapolate wildly.',
            'Splines bend locally and behave better at the edges; domain knowledge is the best guide to curvature.',
        ),
    ])

L8 = lesson(
    'rg-l8', 'Ridge Regression', 'rg-m3',
    objectives=[
        'State the ridge objective and explain how the penalty shrinks coefficients',
        'Compute ridge coefficients from the closed-form solution and match scikit-learn',
        'Read a coefficient path and choose the penalty strength with RidgeCV',
        'Explain why predictors must be standardised and when ridge improves on least squares',
    ],
    prerequisites=[
        'Lessons 5 and 7 of this course',
        'Statistical Inference: the bias and variance of an estimator',
    ],
    references=[
        ('isl', 'Section 6.2.1, Ridge regression'),
        ('esl', 'Section 3.4.1, Ridge regression'),
        ('sklearn-linear', '1.1.2 Ridge regression and classification'),
        ('sklearn-toy', 'Diabetes dataset'),
    ],
    blocks=[
        P('''Least squares is unbiased, but when predictors are many, correlated or expanded into polynomials, its
           coefficients have enormous variance: lesson 5 watched them swing wildly across bootstrap samples, and lesson
           7 saw coefficients in the thousands. Ridge regression trades a little bias for a large reduction in
           variance. It adds a penalty on the size of the coefficients to the least-squares objective, so the fit has
           to justify every unit of coefficient it uses. This lesson derives ridge, computes it by hand, follows the
           coefficients as the penalty grows, and tests on the diabetes data whether it actually predicts better.'''),
        H('The objective'),
        F(r'\hat{\beta}^{\text{ridge}} = \underset{\beta}{\arg\min} \; \sum_{i=1}^{n}\big(y_i - \beta_0 - x_i^{\top}\beta\big)^2 + \alpha \sum_{j=1}^{p}\beta_j^2',
          (r'\alpha', 'the penalty strength, alpha in scikit-learn; alpha = 0 gives ordinary least squares'),
          (r'\sum_j \beta_j^2', 'the squared L2 norm of the coefficients; the intercept is not penalised'),
          ('p', 'the number of predictors')),
        P('''The first term rewards fitting the data; the second punishes large coefficients. With alpha = 0 the answer is
           ordinary least squares. As alpha grows, the coefficients shrink towards zero, though never exactly to zero,
           and the model becomes simpler and more stable. For very large alpha every coefficient is nearly zero and the
           model predicts roughly the mean. Somewhere in between lies the best trade-off for prediction, which
           cross-validation finds.'''),
        F(r'\hat{\beta}^{\text{ridge}} = (X^{\top}X + \alpha I)^{-1} X^{\top} y',
          ('I', 'the identity matrix'),
          (r'\alpha I', 'adding alpha to the diagonal, which also makes the matrix invertible even under perfect collinearity')),
        P('''The closed form shows why ridge cures multicollinearity. Least squares needs the inverse of X transpose X,
           which is unstable or impossible when predictors are nearly or exactly collinear. Adding alpha to the diagonal
           makes the matrix well conditioned, so the solution exists and is stable. The formula assumes centred data
           with no intercept column; scikit-learn handles the intercept separately.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.linear_model import Ridge

            rng = np.random.default_rng(151)
            A = rng.normal(size=(20, 3))
            b = A @ np.array([1.0, -2.0, 0.5]) + rng.normal(0, 0.5, 20)
            alpha = 2.0
            by_hand = np.linalg.solve(A.T @ A + alpha * np.eye(3), A.T @ b)
            print(np.round(by_hand, 4), np.round(Ridge(alpha=alpha, fit_intercept=False).fit(A, b).coef_, 4))
            ''', result='''
            [ 0.8553 -1.8268  0.5218] [ 0.8553 -1.8268  0.5218]
            ''', run=True, chain=True),
        H('Standardise first'),
        P('''The penalty treats every coefficient alike, but a coefficient's size depends on its predictor's units. A
           coefficient per square metre and a coefficient per hectare describe the same effect with numbers ten
           thousand times apart, and ridge would penalise them completely differently. Standardising every predictor
           to mean 0 and standard deviation 1 puts them on an equal footing, so the penalty reflects importance rather
           than units. Do it inside a pipeline so that the scaling is learned from training folds only. One-hot
           columns are sometimes left unscaled; either choice is defensible if it is made consistently.'''),
        H('The coefficient path'),
        CODE('python', '''
            import matplotlib.pyplot as plt
            from sklearn.datasets import load_diabetes
            from sklearn.preprocessing import StandardScaler

            data = load_diabetes()
            Xs = StandardScaler().fit_transform(data.data)
            target = data.target
            alphas = np.logspace(-2, 4, 60)
            path = np.array([Ridge(alpha=a).fit(Xs, target).coef_ for a in alphas])
            for a in [0.01, 10, 1000, 10000]:
                coef = Ridge(alpha=a).fit(Xs, target).coef_
                print(f"alpha {a:>8}: size of coefficient vector {np.linalg.norm(coef):6.1f}, bmi {coef[2]:5.1f}")

            fig, ax = plt.subplots()
            for j, name in enumerate(data.feature_names):
                ax.plot(alphas, path[:, j], linewidth=1.5,
                        color="#0072B2" if name in ("bmi", "s5") else "#9CA3AF")
            ax.set_xscale("log")
            ax.axhline(0, color="#1F2937", linewidth=0.8)
            ax.set_xlabel("alpha (log scale)")
            ax.set_ylabel("standardised coefficient")
            ax.text(0.012, path[0, 2] + 2, "bmi")
            ax.text(0.012, path[0, 8] + 2, "s5")
            ''', result='''
            alpha     0.01: size of coefficient vector   65.4, bmi  24.7
            alpha       10: size of coefficient vector   42.6, bmi  24.6
            alpha     1000: size of coefficient vector   17.4, bmi   9.9
            alpha    10000: size of coefficient vector    3.6, bmi   1.8
            ''', run=True, chain=True, figure='rg-ridge-path'),
        FIG('rg-ridge-path', 'Ten lines, one per diabetes feature, plotted against alpha on a logarithmic axis from 0.01 to 10,000. At the left the lines are spread between about -40 and +40; as alpha increases they converge smoothly towards zero, reaching it at the right. Two lines, labelled bmi and s5, are highlighted in blue and stay large the longest.',
            '''Ridge coefficient paths for the ten standardised diabetes features. As the penalty grows, all coefficients
               shrink smoothly towards zero; the most useful predictors, body mass index and s5, keep their size
               longest. No coefficient becomes exactly zero.'''),
        P('''Read the plot from left to right. At small alpha the coefficients equal least squares. As alpha grows the
           coefficients of weak or redundant predictors collapse first, and some cross zero along the way: correlated
           predictors such as the blood serum measurements s1 and s2 stop fighting each other. The strongest
           predictors, body mass index and s5, hold out longest. At alpha = 10,000 everything is close to zero. The
           path shows the whole family of models from which cross-validation chooses one.'''),
        H('Does ridge predict better?'),
        P('''Lesson 7 warned that polynomial expansion needs regularisation. Here is the test: degree-2 polynomial
           features of the ten diabetes predictors give 65 columns for 331 training patients. Compare plain least
           squares on those columns, ridge with alpha chosen by cross-validation, and the simple linear model from
           module 1.'''),
        CODE('python', '''
            from sklearn.linear_model import LinearRegression, RidgeCV
            from sklearn.metrics import root_mean_squared_error
            from sklearn.model_selection import train_test_split
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import PolynomialFeatures

            X_tr, X_te, y_tr, y_te = train_test_split(data.data, target, test_size=0.25, random_state=0)
            ols_poly = make_pipeline(PolynomialFeatures(2, include_bias=False), StandardScaler(), LinearRegression())
            ridge_poly = make_pipeline(PolynomialFeatures(2, include_bias=False), StandardScaler(),
                                       RidgeCV(alphas=np.logspace(-2, 4, 49)))
            linear = LinearRegression()
            for name, model in [("least squares, 65 features", ols_poly), ("ridge, 65 features", ridge_poly),
                                ("least squares, 10 features", linear)]:
                model.fit(X_tr, y_tr)
                print(f"{name:<27} train RMSE {root_mean_squared_error(y_tr, model.predict(X_tr)):5.1f}  "
                      f"test RMSE {root_mean_squared_error(y_te, model.predict(X_te)):5.1f}")
            print(f"alpha chosen by RidgeCV: {ridge_poly[-1].alpha_:.1f}")
            ''', result='''
            least squares, 65 features  train RMSE  47.0  test RMSE  61.3
            ridge, 65 features          train RMSE  49.8  test RMSE  57.3
            least squares, 10 features  train RMSE  52.7  test RMSE  56.4
            alpha chosen by RidgeCV: 100.0
            ''', run=True, chain=True),
        P('''Least squares on 65 columns fits the training data best and the test data worst: it overfits. Ridge gives
           up some training fit and gains four points of test RMSE, which is exactly the trade it is designed to make.
           Yet the plain ten-feature model is better than both. On this dataset the interactions and squares carry
           little real signal, and even well-regularised extra features cost a little. That is an honest and common
           result: regularisation makes a flexible model safe, but it does not create signal that is not there.
           RidgeCV uses an efficient form of leave-one-out cross-validation by default, which makes searching many
           alphas cheap.'''),
        H('What ridge costs'),
        P('''Ridge's gain in stability is paid for with bias. In the closed-form example above, the true coefficients
           were 1, -2 and 0.5, and ridge with alpha = 2 estimated 0.855, -1.827 and 0.522: the two larger coefficients
           are pulled towards zero. On average over many samples ridge coefficients are too small in magnitude, by an
           amount that grows with alpha and shrinks as the sample grows, because the penalty is fixed while the
           evidence in the data accumulates. For prediction this is usually a good trade, since the variance saved is
           larger than the bias added. For estimating the size of a particular effect it is not, which is why ridge
           coefficients should not be reported as effect sizes.'''),
        H('Ridge or dropping features?'),
        P('''A common alternative to regularisation is to drop features until the model stops overfitting. Dropping is
           an all-or-nothing decision: each feature is either fully in or fully out, and the choice is itself noisy,
           since it depends on which features happen to look useful in this sample. Ridge makes a continuous decision
           instead, keeping every feature but trusting each one in proportion to the evidence for it. When many
           features each carry a little signal, as with the interactions of the diabetes data, ridge usually predicts
           better than any subset. When a few features carry nearly all the signal and the rest are noise, dropping,
           or the lasso of the next lesson, can do as well or better and produces a simpler model.'''),
        H('Effective degrees of freedom'),
        P('''A useful way to see what alpha does is to count how many parameters the model effectively uses. For least
           squares, the answer is the number of columns. For ridge it is smaller, and it can be computed from the
           singular values of the standardised design matrix: each direction in the data contributes a fraction
           between 0 and 1, close to 1 for directions with plenty of variation and close to 0 for directions the
           penalty suppresses.'''),
        F(r'\mathrm{df}(\alpha) = \sum_{j} \frac{d_j^2}{d_j^2 + \alpha}',
          ('d_j', 'the singular values of the centred, standardised predictor matrix'),
          (r'\mathrm{df}(\alpha)', 'the effective number of parameters: the number of columns when alpha is 0, falling towards 0 as alpha grows')),
        CODE('python', '''
            expanded = StandardScaler().fit_transform(PolynomialFeatures(2, include_bias=False).fit_transform(data.data))
            singular = np.linalg.svd(expanded - expanded.mean(axis=0), compute_uv=False)
            print(f"columns {expanded.shape[1]}, rank {np.linalg.matrix_rank(expanded)}")
            for a in [0.01, 1, 10, 100, 1000, 10000]:
                print(f"alpha {a:>8}: effective degrees of freedom {np.sum(singular ** 2 / (singular ** 2 + a)):5.1f}")
            ''', result='''
            columns 65, rank 64
            alpha     0.01: effective degrees of freedom  62.5
            alpha        1: effective degrees of freedom  57.5
            alpha       10: effective degrees of freedom  49.4
            alpha      100: effective degrees of freedom  34.6
            alpha     1000: effective degrees of freedom  13.6
            alpha    10000: effective degrees of freedom   2.5
            ''', run=True, chain=True),
        P('''At the penalty RidgeCV chose, alpha = 100, the 65 columns behave like about 35 free parameters. The matrix
           has rank 64, not 65, because sex takes only two values, so sex squared is an exact linear function of sex:
           perfect collinearity, which ridge handles without complaint while least squares must fall back on a
           pseudo-inverse. Even at alpha = 0.01 the effective count is 62.5, because a few directions in these data
           have almost no variation and are suppressed by the smallest penalty. Effective degrees of freedom make
           ridge comparable with other models: a ridge model with 35 effective parameters is about as flexible as a
           least-squares model with 35 columns.'''),
        H('Ridge as a prior'),
        P('''There is a Bayesian reading of ridge that helps intuition. Least squares is maximum likelihood with normal
           errors, as Mathematics for ML showed. Adding the squared penalty corresponds to also assuming, before seeing
           any data, that each coefficient is drawn from a normal distribution centred on zero. The ridge solution is
           then the most probable set of coefficients after seeing the data. A larger alpha means a narrower prior, a
           stronger belief that coefficients are small. This explains why ridge never sets a coefficient exactly to
           zero: a normal prior makes small values likely but gives no special weight to exactly zero.'''),
        H('Ridge everywhere'),
        P('''The same L2 penalty appears under other names throughout machine learning. LogisticRegression applies it by
           default, controlled by C, the inverse of alpha. Neural networks call it weight decay. Gradient-boosted
           trees, in XGBoost's reg_lambda parameter, apply it to the values in their leaves. In each case it does the
           same job: it discourages large parameters that fit the training data's noise, trading a little bias for a
           larger reduction in variance. Once you understand ridge regression, you understand the most common form of
           regularisation in the field.'''),
        H('A practical recipe'),
        LIST(
            'Put the scaler and the model in one pipeline so that every fold scales with its own training data.',
            'Search alpha on a logarithmic grid wide enough that the best value is not at either end.',
            'Score with the metric that matches the decision, for example RMSE or MAE.',
            'Prefer the largest alpha within one standard error of the best score when results are close.',
            'Report test performance once, on data not used for any choice.',
        ),
        H('When to use ridge'),
        LIST(
            'Many predictors relative to observations, or predictors expanded into polynomials or interactions.',
            'Strongly correlated predictors whose individual coefficients are unstable.',
            'When every predictor is expected to matter a little, rather than a few mattering a lot.',
            'As the default for linear models in prediction pipelines: with alpha chosen by cross-validation it rarely does worse than least squares and often does better.',
        ),
        P('''Ridge has costs too. The coefficients are biased towards zero, so they understate effects, and the usual
           standard errors and p-values from module 1 no longer apply. Use ridge for prediction and for stabilising
           models; when the goal is to estimate and test a particular effect, plain least squares on a carefully chosen
           set of predictors, with robust standard errors, is usually the better tool.'''),
        H('Common mistakes'),
        LIST(
            'Fitting ridge on unscaled predictors, which penalises them according to their units.',
            'Scaling the whole dataset before splitting, instead of inside the pipeline.',
            'Choosing alpha on the test set.',
            'Interpreting ridge coefficients and their p-values as unbiased effect estimates.',
            'Expecting regularisation to rescue features that carry no signal.',
        ),
        EX('ex1', 'Ridge from the closed form',
           'Match scikit-learn with the normal equations plus a penalty.',
           '''For the matrix A and target b built in the starter, compute the ridge solution (A^T A + alpha I)^(-1) A^T b with
              np.linalg.solve for alpha = 2, and print it rounded to four decimals next to the coefficients of
              Ridge(alpha=2.0, fit_intercept=False).''',
           solution='''
            import numpy as np
            from sklearn.linear_model import Ridge

            rng = np.random.default_rng(151)
            A = rng.normal(size=(20, 3))
            b = A @ np.array([1.0, -2.0, 0.5]) + rng.normal(0, 0.5, 20)
            alpha = 2.0
            by_hand = np.linalg.solve(A.T @ A + alpha * np.eye(3), A.T @ b)
            print(np.round(by_hand, 4), np.round(Ridge(alpha=alpha, fit_intercept=False).fit(A, b).coef_, 4))
            ''',
           expected='''
            [ 0.8553 -1.8268  0.5218] [ 0.8553 -1.8268  0.5218]
            ''',
           hint='np.eye(3) is the 3 by 3 identity matrix.',
           hints=['fit_intercept=False matches the formula, which has no intercept.'],
           checks=['A.T @ A + alpha * np.eye(3)', 'Ridge(alpha=alpha, fit_intercept=False)'],
           starter='''
            import numpy as np
            from sklearn.linear_model import Ridge

            rng = np.random.default_rng(151)
            A = rng.normal(size=(20, 3))
            b = A @ np.array([1.0, -2.0, 0.5]) + rng.normal(0, 0.5, 20)
            ''',
           explanation='''The two agree to four decimals. Compared with the true coefficients 1, -2 and 0.5, the larger
              ones are pulled slightly towards zero: that is the shrinkage ridge applies.'''),
        EX('ex2', 'Choose alpha with RidgeCV',
           'Let cross-validation pick the penalty.',
           '''The starter creates 60 observations with 30 predictors, of which only the first three matter. Fit
              make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3, 3, 25))) and print the chosen alpha with
              three decimals. Then print, with three decimals, the test RMSE of this pipeline and of plain
              LinearRegression on the test data from the starter.''',
           solution='''
            import numpy as np
            from sklearn.linear_model import LinearRegression, RidgeCV
            from sklearn.metrics import root_mean_squared_error
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            rng = np.random.default_rng(32)
            X = rng.normal(size=(60, 30))
            y = X[:, 0] * 3 - X[:, 1] * 2 + X[:, 2] + rng.normal(0, 2, 60)
            X_test = rng.normal(size=(500, 30))
            y_test = X_test[:, 0] * 3 - X_test[:, 1] * 2 + X_test[:, 2] + rng.normal(0, 2, 500)
            ridge = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3, 3, 25))).fit(X, y)
            print(f"alpha {ridge[-1].alpha_:.3f}")
            ols = LinearRegression().fit(X, y)
            print(f"ridge test RMSE {root_mean_squared_error(y_test, ridge.predict(X_test)):.3f}, "
                  f"least squares {root_mean_squared_error(y_test, ols.predict(X_test)):.3f}")
            ''',
           expected='''
            alpha 5.623
            ridge test RMSE 2.501, least squares 2.702
            ''',
           hint='The chosen value is stored in the alpha_ attribute of the last pipeline step.',
           hints=['ridge[-1] is the RidgeCV step of the pipeline.'],
           checks=['RidgeCV(alphas=np.logspace(-3, 3, 25))', 'alpha_'],
           starter='''
            import numpy as np
            from sklearn.linear_model import LinearRegression, RidgeCV
            from sklearn.metrics import root_mean_squared_error
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler

            rng = np.random.default_rng(32)
            X = rng.normal(size=(60, 30))
            y = X[:, 0] * 3 - X[:, 1] * 2 + X[:, 2] + rng.normal(0, 2, 60)
            X_test = rng.normal(size=(500, 30))
            y_test = X_test[:, 0] * 3 - X_test[:, 1] * 2 + X_test[:, 2] + rng.normal(0, 2, 500)
            ''',
           explanation='''With 30 predictors and only 60 observations, least squares fits a lot of noise; ridge shrinks
              the 27 useless coefficients, and its test RMSE, 2.50, is about 7% lower than least squares' 2.70. The noise
              standard deviation of 2 is the floor that no model can beat.'''),
        SUMMARY(
            'Ridge adds alpha times the sum of squared coefficients to the least-squares objective.',
            'Its closed form adds alpha to the diagonal of X transpose X, which stabilises correlated predictors.',
            'Coefficients shrink smoothly towards zero as alpha grows, but never reach exactly zero.',
            'Standardise inside a pipeline and choose alpha by cross-validation, for example with RidgeCV.',
            'Ridge reduces variance and often improves prediction, but it cannot create signal and its coefficients are biased.',
        ),
    ])

L9 = lesson(
    'rg-l9', 'Lasso and Elastic Net', 'rg-m3',
    objectives=[
        'State the lasso objective and explain why the L1 penalty sets some coefficients exactly to zero',
        'Fit LassoCV and ElasticNetCV in pipelines and read which features they keep',
        'Show that lasso selection is unstable among correlated predictors',
        'Choose between ridge, lasso and elastic net for a given goal',
    ],
    prerequisites=[
        'Lesson 8 of this course: ridge regression',
        'Mathematics for ML: vector norms',
    ],
    references=[
        ('isl', 'Section 6.2.2, The lasso'),
        ('esl', 'Sections 3.4.2 and 3.4.3, The lasso and elastic net'),
        ('sklearn-linear', '1.1.3 Lasso and 1.1.5 Elastic-Net'),
        ('sklearn-feature-selection', '1.13.4 Feature selection using SelectFromModel'),
    ],
    blocks=[
        P('''Ridge shrinks every coefficient but keeps them all. Often you would rather have a model that uses only the
           predictors that matter, both because it is easier to explain and because collecting fewer variables is
           cheaper in production. The lasso, short for least absolute shrinkage and selection operator, changes one
           detail of ridge, the square in the penalty becomes an absolute value, and that change makes it set some
           coefficients exactly to zero. It fits and selects at the same time. This lesson explains why, fits it to the
           diabetes data, shows its main weakness with correlated predictors, and introduces the elastic net, which
           combines both penalties.'''),
        H('The objective'),
        F(r'\hat{\beta}^{\text{lasso}} = \underset{\beta}{\arg\min} \; \frac{1}{2n}\sum_{i=1}^{n}\big(y_i - \beta_0 - x_i^{\top}\beta\big)^2 + \alpha \sum_{j=1}^{p}\lvert\beta_j\rvert',
          (r'\sum_j \lvert\beta_j\rvert', 'the L1 norm of the coefficients'),
          (r'\alpha', 'the penalty strength; scikit-learn scales the squared-error term by 1/(2n), so lasso alphas are not comparable with ridge alphas')),
        H('Why the absolute value produces zeros'),
        P('''Consider one coefficient whose least-squares value is z, with standardised, uncorrelated predictors. Ridge
           divides it by a factor: z becomes z / (1 + alpha), smaller but never zero. The lasso subtracts instead: it
           moves z towards zero by a fixed amount and stops at zero if it would cross. This operation is called soft
           thresholding. Any coefficient whose least-squares value is smaller than the threshold becomes exactly zero,
           and the others shrink by the same constant amount.'''),
        F(r'S_\lambda(z) = \operatorname{sign}(z)\,\max\big(\lvert z\rvert - \lambda,\; 0\big)',
          ('z', 'the unpenalised estimate'),
          (r'\lambda', 'the threshold, which grows with alpha')),
        P('''A geometric picture gives the same answer. Minimising the loss subject to a budget on the coefficients
           means finding where the loss contours first touch the budget region. For ridge the region is a circle (a
           sphere in more dimensions), smooth everywhere, so the touching point is rarely on an axis. For the lasso it
           is a diamond with corners on the axes, and the contours usually touch at a corner, where some coefficients
           are exactly zero. In many dimensions the diamond has very many corners and edges, so many coefficients end
           up at zero.'''),
        CODE('python', '''
            import numpy as np

            def soft_threshold(z, lam):
                return np.sign(z) * np.maximum(np.abs(z) - lam, 0) + 0.0

            z = np.array([3.0, -0.5, 1.2, -2.0, 0.2])
            print("soft threshold:", soft_threshold(z, 1.0))
            print("ridge-style shrink:", np.round(z / (1 + 1.0), 2))
            ''', result='''
            soft threshold: [ 2.   0.   0.2 -1.   0. ]
            ridge-style shrink: [ 1.5  -0.25  0.6  -1.    0.1 ]
            ''', run=True, chain=True),
        P('''With threshold 1, the two small values become exactly zero and the others move one unit towards zero. The
           ridge-style shrinkage halves everything and keeps all five non-zero. Adding 0.0 in the code turns the -0.0
           that NumPy produces for negative values into a plain 0.0.'''),
        H('How the lasso is solved'),
        P('''The absolute value has a corner at zero, so the lasso objective has no derivative there and no closed-form
           solution. scikit-learn solves it by coordinate descent: it cycles through the coefficients, and for each one
           it computes the least-squares update holding the others fixed and then applies soft thresholding. Each
           single step is cheap, and the cycles continue until no coefficient changes by more than a small tolerance.
           Strongly correlated predictors slow convergence, because changing one coefficient keeps changing what the
           others should be. When scikit-learn warns that the objective did not converge, raise max_iter, as the code
           in this lesson does, or check that the predictors are scaled; do not ignore the warning, because an
           unconverged solution can keep features the true solution would drop.'''),
        H('The lasso path'),
        CODE('python', '''
            from sklearn.datasets import load_diabetes
            from sklearn.linear_model import Lasso
            from sklearn.preprocessing import StandardScaler

            data = load_diabetes()
            Xs = StandardScaler().fit_transform(data.data)
            for a in [0.1, 1, 5, 20]:
                coef = Lasso(alpha=a, max_iter=50_000).fit(Xs, data.target).coef_
                kept = [data.feature_names[j] for j in np.flatnonzero(coef)]
                print(f"alpha {a:>4}: {len(kept)} features kept: {kept}")
            ''', result='''
            alpha  0.1: 9 features kept: ['age', 'sex', 'bmi', 'bp', 's1', 's2', 's4', 's5', 's6']
            alpha    1: 7 features kept: ['sex', 'bmi', 'bp', 's1', 's3', 's5', 's6']
            alpha    5: 5 features kept: ['sex', 'bmi', 'bp', 's3', 's5']
            alpha   20: 3 features kept: ['bmi', 'bp', 's5']
            ''', run=True, chain=True),
        P('''As the penalty grows, features drop out one by one, and the last three standing, body mass index, blood
           pressure and the serum measurement s5, form a small, readable model. Notice that s3 is absent at alpha 0.1,
           present at alpha 1 and 5, and gone at 20, while s1 and s2 disappear early: the serum measurements are
           correlated, and the lasso keeps whichever subset fits best at each penalty level, which can change in
           surprising ways. That behaviour is the subject of a later section.'''),
        H('Lasso with cross-validation'),
        CODE('python', '''
            from sklearn.linear_model import ElasticNetCV, LassoCV
            from sklearn.metrics import root_mean_squared_error
            from sklearn.model_selection import train_test_split
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import PolynomialFeatures

            X_tr, X_te, y_tr, y_te = train_test_split(data.data, data.target, test_size=0.25, random_state=0)
            lasso = make_pipeline(PolynomialFeatures(2, include_bias=False), StandardScaler(),
                                  LassoCV(cv=5, random_state=0, max_iter=50_000)).fit(X_tr, y_tr)
            coef = lasso[-1].coef_
            names = lasso[0].get_feature_names_out(data.feature_names)
            print(f"alpha {lasso[-1].alpha_:.3f}: {np.sum(coef != 0)} of {coef.size} features kept, "
                  f"test RMSE {root_mean_squared_error(y_te, lasso.predict(X_te)):.1f}")
            top = np.argsort(-np.abs(coef))[:5]
            print("largest:", [(str(names[j]), round(float(coef[j]), 1)) for j in top])
            ''', result='''
            alpha 3.253: 18 of 65 features kept, test RMSE 56.9
            largest: [('bmi', 28.5), ('s5', 23.7), ('bp', 10.0), ('s3', -7.7), ('age sex', 6.1)]
            ''', run=True, chain=True),
        P('''From the 65 degree-2 features, cross-validation chooses a penalty that keeps 18, with test RMSE 56.9: much
           better than least squares on all 65 (61.3 in lesson 8) and slightly better than ridge on the same features
           (57.3), though still not better than the simple ten-feature model (56.4). Its largest coefficients are the
           same three main effects the path singled out, plus a modest age-by-sex interaction. A sparse model of this
           kind is far easier to inspect than ridge's 65 non-zero coefficients.'''),
        H('Unstable selection among correlated predictors'),
        P('''When two predictors carry nearly the same information, the lasso tends to keep one and drop the other, and
           which one it keeps can depend on tiny details of the sample. The simulation below has two almost identical
           predictors, both copies of the same underlying signal, and one independent predictor. It refits the lasso on
           200 bootstrap resamples and records how often each predictor is selected.'''),
        CODE('python', '''
            rng = np.random.default_rng(152)
            n = 100
            signal = rng.normal(size=n)
            x1 = signal + rng.normal(0, 0.02, n)       # two near-copies of the same signal
            x2 = signal + rng.normal(0, 0.02, n)
            x3 = rng.normal(size=n)                    # an independent predictor
            y = 2 * signal + x3 + rng.normal(0, 1, n)
            X = np.column_stack([x1, x2, x3])
            picked, both = np.zeros(3), 0
            for _ in range(200):
                i = rng.integers(0, n, n)
                c = Lasso(alpha=0.5).fit(X[i], y[i]).coef_
                picked += np.abs(c) > 1e-8
                both += np.all(np.abs(c[:2]) > 1e-8)
            print(f"selection frequency x1 {picked[0] / 200:.3f}, x2 {picked[1] / 200:.3f}, x3 {picked[2] / 200:.3f}")
            print(f"share of resamples keeping both copies {both / 200:.3f}")
            ''', result='''
            selection frequency x1 0.465, x2 0.685, x3 1.000
            share of resamples keeping both copies 0.150
            ''', run=True, chain=True),
        P('''The independent predictor is selected every time. The two copies take turns: each is kept in roughly half
           to two thirds of the resamples, and both together only 15% of the time. Predictions barely differ, since
           either copy carries the signal, but a report that says "the lasso selected x2, so x1 does not matter" would
           be wrong half the time. Treat lasso selection as one useful model, not as a discovery of which variables are
           truly relevant, and check stability by resampling before drawing conclusions about individual predictors.'''),
        H('Shrinkage bias and refitting'),
        P('''The lasso shrinks the coefficients it keeps as well as zeroing the others, so even the selected effects are
           biased towards zero. A common practical response, sometimes called the relaxed lasso, is to use the lasso
           only to choose the features and then refit ordinary least squares, or a lightly penalised model, on those
           features alone. The refitted coefficients are less biased and often predict slightly better. Two cautions
           apply. The refit must happen inside cross-validation together with the selection, or the estimate of its
           performance will be optimistic. And the usual standard errors of the refitted model are still invalid,
           because the features were chosen by looking at the same data, the problem discussed at the end of this
           lesson.'''),
        H('Stability selection'),
        P('''The simulation suggests a remedy. Instead of trusting one lasso fit, refit it on many random subsamples of
           the data and record how often each feature is selected. Features chosen in, say, 80% or more of the
           subsamples are stable; features that come and go are not. This idea, called stability selection, turns the
           lasso's weakness into a diagnostic. It does not resolve which of two near-duplicates matters, because the
           data contain no information about that, but it shows honestly that the choice between them is arbitrary,
           which is exactly what a reader of the analysis needs to know.'''),
        H('Elastic net'),
        F(r'\alpha\Big(\rho \sum_j \lvert\beta_j\rvert + \frac{1 - \rho}{2}\sum_j \beta_j^2\Big)',
          (r'\rho', 'the mixing parameter, l1_ratio in scikit-learn: 1 gives the lasso, 0 gives ridge'),
          (r'\alpha', 'the overall penalty strength')),
        P('''The elastic net adds both penalties. The L1 part still produces zeros; the L2 part makes correlated
           predictors share their weight instead of competing, so groups of related predictors tend to enter or leave
           together. ElasticNetCV searches over both the strength and the mix.'''),
        CODE('python', '''
            enet = make_pipeline(PolynomialFeatures(2, include_bias=False), StandardScaler(),
                                 ElasticNetCV(l1_ratio=[0.1, 0.5, 0.9, 1.0], cv=5, random_state=0, max_iter=50_000))
            enet.fit(X_tr, y_tr)
            print(f"chosen l1_ratio {enet[-1].l1_ratio_}, alpha {enet[-1].alpha_:.3f}, "
                  f"{np.sum(enet[-1].coef_ != 0)} features kept, test RMSE {root_mean_squared_error(y_te, enet.predict(X_te)):.1f}")
            ''', result='''
            chosen l1_ratio 1.0, alpha 3.253, 18 features kept, test RMSE 56.9
            ''', run=True, chain=True),
        P('''Here cross-validation prefers a pure lasso, l1_ratio 1.0, so the elastic net gives the same model. On other
           data, especially with groups of strongly correlated predictors such as repeated measurements, spectra or
           genes, a mixture usually wins. Including l1_ratio = 1.0 in the grid lets the search fall back on the lasso
           when that is best.'''),
        H('Choosing a penalty'),
        TABLE(['Goal or situation', 'Usual choice'], [
            ['Best prediction, many small effects', 'ridge'],
            ['A small model with few features, easy to explain or cheap to collect', 'lasso'],
            ['Groups of correlated predictors that should enter together', 'elastic net'],
            ['More predictors than observations', 'lasso or elastic net; ridge also works for prediction'],
            ['Estimating and testing a particular effect', 'none: least squares on a planned set of predictors'],
        ]),
        H('The lasso as a selection step'),
        P('''The lasso is often used to choose features for another model. scikit-learn's SelectFromModel wraps a fitted
           estimator and keeps the features whose coefficients are non-zero, or above a threshold, and it can sit
           inside a pipeline in front of any model. The selection must happen inside cross-validation, as part of the
           pipeline, for the same reason as scaling: choosing features on all the data and then cross-validating the
           second model leaks information and gives an optimistic score. A related limit is worth knowing. When there
           are more features than observations, the lasso can select at most as many features as there are
           observations, which is one reason the elastic net, which has no such limit, is preferred for very wide data
           such as gene expression.'''),
        H('Inference after selection'),
        P('''A tempting workflow is to let the lasso pick the features and then report least-squares p-values for the
           selected ones. Those p-values are invalid: the same data were used to choose the variables that look
           strongest, so the selected effects look more significant than they are, the multiple-testing problem from
           Statistical Inference in another form. Either split the data, selecting on one part and estimating on the
           other, or use methods built for post-selection inference. For prediction, none of this matters; for claims
           about which variables matter, it matters a great deal.'''),
        H('A practical recipe'),
        LIST(
            'Start with ridge as the baseline for prediction; try the lasso when a smaller model has value.',
            'Scale inside a pipeline, search alpha with LassoCV or ElasticNetCV, and raise max_iter if warned.',
            'Check selection stability by refitting on resamples before naming "important" features.',
            'Include l1_ratio = 1.0 in elastic-net searches so that the pure lasso remains a candidate.',
            'Keep the test set for one final estimate of the chosen model.',
        ),
        H('Common mistakes'),
        LIST(
            'Treating the set of features the lasso keeps as the set that truly matters.',
            'Fitting the lasso on unscaled predictors.',
            'Comparing alpha values between Ridge and Lasso, which scale their objectives differently.',
            'Reporting ordinary p-values for features chosen by the lasso on the same data.',
            'Forgetting to raise max_iter when the solver warns that it has not converged.',
        ),
        EX('ex1', 'Soft thresholding',
           'Implement the operation at the heart of the lasso.',
           '''Write soft_threshold(z, lam) returning sign(z) × max(|z| - lam, 0), adding 0.0 so that negative zeros print
              as 0. Print the result for z = [2.5, -0.3, 0.8, -1.5] with lam = 0.5 and with lam = 1.0.''',
           solution='''
            import numpy as np

            def soft_threshold(z, lam):
                return np.sign(z) * np.maximum(np.abs(z) - lam, 0) + 0.0

            z = np.array([2.5, -0.3, 0.8, -1.5])
            print(soft_threshold(z, 0.5))
            print(soft_threshold(z, 1.0))
            ''',
           expected='''
            [ 2.   0.   0.3 -1. ]
            [ 1.5  0.   0.  -0.5]
            ''',
           hint='np.maximum compares element by element; np.sign restores the sign.',
           hints=['Values whose absolute size is below lam become zero.'],
           checks=['np.sign(z)', 'np.maximum(np.abs(z) - lam, 0)'],
           starter='''
            import numpy as np

            def soft_threshold(z, lam):
                ...
            ''',
           explanation='''A larger threshold removes more values and shrinks the survivors further: exactly what a larger
              lasso alpha does to coefficients.'''),
        EX('ex2', 'How many features survive?',
           'Count non-zero lasso coefficients as the penalty grows.',
           '''Standardise the diabetes predictors and, for alpha in [0.1, 1, 5, 20], fit Lasso(alpha=alpha,
              max_iter=50_000) and print the alpha and the number of non-zero coefficients, one line each.''',
           solution='''
            import numpy as np
            from sklearn.datasets import load_diabetes
            from sklearn.linear_model import Lasso
            from sklearn.preprocessing import StandardScaler

            data = load_diabetes()
            Xs = StandardScaler().fit_transform(data.data)
            for alpha in [0.1, 1, 5, 20]:
                coef = Lasso(alpha=alpha, max_iter=50_000).fit(Xs, data.target).coef_
                print(alpha, int(np.sum(coef != 0)))
            ''',
           expected='''
            0.1 9
            1 7
            5 5
            20 3
            ''',
           hint='np.sum(coef != 0) counts the non-zero coefficients.',
           hints=['Scaling matters: without it the penalty would hit features according to their units.'],
           checks=['Lasso(alpha=alpha, max_iter=50_000)', 'coef != 0'],
           starter='''
            import numpy as np
            from sklearn.datasets import load_diabetes
            from sklearn.linear_model import Lasso
            from sklearn.preprocessing import StandardScaler
            ''',
           explanation='''Features leave the model as the penalty grows, from 9 of 10 down to 3. Cross-validation, as in
              LassoCV, chooses where along this path to stop.'''),
        SUMMARY(
            'The lasso penalises the sum of absolute coefficients and sets some exactly to zero.',
            'Soft thresholding, and the corners of the L1 diamond, explain the zeros.',
            'LassoCV picks the penalty; the kept features form a smaller, more readable model.',
            'Among correlated predictors lasso selection is unstable; do not read it as proof of relevance.',
            'The elastic net mixes both penalties and keeps correlated groups together; choose the penalty from the goal.',
        ),
    ])

LESSONS = [L7, L8, L9]

QUIZ = quiz('rg-m3-quiz', 'Module 3 quiz: Controlling complexity', 'rg-m3', difficulty='Intermediate', minutes=12, questions=[
    Q('mcq', 'As the degree of a polynomial regression increases, what happens to the training error?',
      ['It always decreases or stays the same', 'It always increases', 'It first increases, then decreases', 'It is unaffected'], 0,
      '''A higher-degree polynomial contains the lower-degree ones, so it can always fit the training data at least as well.''',
      ('isl', 'Chapter 7')),
    Q('math', 'How many columns does PolynomialFeatures(degree=2, include_bias=False) create from 3 predictors?',
      ['9', '6', '12', '3'], 0,
      '''3 linear terms, 3 squares and 3 pairwise products give 9.''',
      ('sklearn-preprocessing', 'PolynomialFeatures')),
    Q('scenario', 'A degree-12 polynomial fits the training data almost perfectly and has coefficients in the thousands. What does this suggest?',
      ['An excellent model', 'Overfitting; regularise or lower the degree, chosen by cross-validation', 'Underfitting', 'A data leak'], 1,
      '''Huge alternating coefficients and near-perfect training fit are classic signs of overfitting.''',
      ('isl', 'Section 6.2')),
    Q('mcq', 'Why should predictors be standardised before ridge or lasso?',
      ['To make the model faster', 'Because the penalty treats coefficients alike, and their sizes depend on the units of the predictors',
       'Because scikit-learn requires it', 'To remove outliers'], 1,
      '''Without scaling, the penalty depends on the arbitrary units of each predictor.''',
      ('sklearn-linear', 'Ridge regression')),
    Q('true-false', 'True or false: ridge regression sets the coefficients of useless predictors exactly to zero.',
      ['True', 'False'], 1,
      '''Ridge shrinks coefficients towards zero but never exactly to zero; the lasso does.''',
      ('isl', 'Section 6.2.1')),
    Q('code-output', 'What does this print?',
      ['[ 1.  0. -2.]', '[ 2.  0.5 -3.]', '[ 1.  0.5 -2.]', '[ 2.  0. -3.]'], 0,
      '''Soft thresholding by 1: 2 becomes 1, 0.5 becomes 0 and -3 becomes -2.''',
      ('esl', 'Section 3.4.3'),
      code='''
        import numpy as np
        z = np.array([2.0, 0.5, -3.0])
        print(np.sign(z) * np.maximum(np.abs(z) - 1.0, 0) + 0.0)
        '''),
    Q('scenario', '''Two predictors are near-copies of each other. On different bootstrap samples, the lasso keeps one or the
       other. A colleague reports that only the selected one matters. What is wrong?''',
      ['Nothing', 'Lasso selection among correlated predictors is unstable; either could carry the signal',
       'The lasso always keeps both', 'Bootstrap samples cannot be used with the lasso'], 1,
      '''Selection among near-duplicates depends on small sample details; it is not evidence that the other is irrelevant.''',
      ('isl', 'Section 6.2.2')),
    Q('mcq', 'What does the l1_ratio parameter of ElasticNet control?',
      ['The number of folds', 'The mix between the L1 (lasso) and L2 (ridge) penalties', 'The learning rate', 'The polynomial degree'], 1,
      '''l1_ratio = 1 is the lasso and 0 is ridge; values in between mix them.''',
      ('sklearn-linear', 'Elastic-Net')),
    Q('scenario', 'An analyst uses the lasso to select variables and then reports ordinary least-squares p-values for them, on the same data. Why is this a problem?',
      ['p-values cannot be computed after the lasso', 'The selection used the same data, so the selected effects look more significant than they are',
       'The lasso coefficients are always zero', 'It is not a problem'], 1,
      '''Selecting the strongest-looking variables and then testing them on the same data inflates significance.''',
      ('isl', 'Section 6.2.2')),
    Q('multiple-answer', '''Which statements are true? (1) Polynomial features should be generated inside the cross-validation
       pipeline. (2) Splines extrapolate more tamely than high-degree polynomials. (3) Regularisation can create signal that
       the features do not contain. (4) RidgeCV chooses alpha by cross-validation.''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''Regularisation reduces variance; it cannot add information that is not in the data.''',
      ('isl', 'Chapter 6')),
])

FINAL = quiz('rg-final', 'Final quiz: Regression in Depth', 'rg-m3', difficulty='Intermediate', minutes=25, questions=[
    Q('mcq', 'What is the least-squares slope in simple linear regression?',
      ['cov(x, y) / var(x)', 'var(y) / var(x)', 'cov(x, y) / var(y)', 'mean(y) / mean(x)'], 0,
      '''The slope is the covariance divided by the variance of x.''',
      ('isl', 'Section 3.1.1')),
    Q('scenario', 'Which interval should accompany a prediction for one specific new house?',
      ['A confidence interval for the slope', 'A confidence interval for the mean at that input', 'A prediction interval', 'No interval'], 2,
      '''A single case varies around the average; the prediction interval accounts for that.''',
      ('statsmodels-regression', 'get_prediction')),
    Q('mcq', 'In a model with district dummies and Arafat as the reference, what is the intercept?',
      ['The average over all districts', 'The prediction for a house in Arafat with all numeric predictors at zero',
       'The Arafat premium', 'Always zero'], 1,
      '''The reference category's effect is absorbed into the intercept.''',
      ('isl', 'Section 3.3.1')),
    Q('true-false', 'True or false: a regression coefficient from observational data measures the effect of changing that variable.',
      ['True', 'False'], 1,
      '''It is an association holding the other included variables constant; omitted variables can bias it.''',
      ('openintro-ims', 'Chapter 8')),
    Q('math', 'A model has R squared 0.75 with n = 41 observations and p = 10 predictors. What is the adjusted R squared?',
      ['0.667', '0.750', '0.700', '0.625'], 0,
      '''1 - 0.25 × 40 / 30 = 1 - 0.333 = 0.667.''',
      ('isl', 'Section 6.1.3')),
    Q('scenario', 'One test prediction is wildly wrong. Which metric will change the most?',
      ['MAE', 'RMSE', 'Both equally', 'Neither'], 1,
      '''Squaring gives large errors much more weight in RMSE.''',
      ('sklearn-metrics', 'Regression metrics')),
    Q('mcq', 'Residuals fan out as the fitted values grow. Which assumption is violated?',
      ['Linearity', 'Independence', 'Equal variance', 'No multicollinearity'], 2,
      '''A fan shape means the error variance changes with the level.''',
      ('isl', 'Section 3.3.3')),
    Q('scenario', 'Monthly sales data show a Durbin-Watson statistic of 0.7. What should you be cautious about?',
      ['The coefficients are biased', 'The naive standard errors are probably too small because errors are autocorrelated',
       'R squared is negative', 'Nothing'], 1,
      '''Positive autocorrelation makes naive standard errors and intervals too optimistic.''',
      ('statsmodels-regression', 'durbin_watson')),
    Q('math', 'A predictor has VIF 25. Roughly by what factor is its standard error inflated?',
      ['5', '25', '2.5', '625'], 0,
      '''The standard error inflates by the square root of the VIF.''',
      ('statsmodels-vif', 'variance_inflation_factor')),
    Q('mcq', 'Which point is most influential?',
      ['High leverage and small residual', 'Low leverage and large residual', 'High leverage and large residual', 'A point at the centre of the data'], 2,
      '''Influence needs both an unusual input and a departure from the pattern.''',
      ('isl', 'Section 3.3.3')),
    Q('scenario', 'Several unusual points sit together and none has a large residual. What phenomenon could explain this?',
      ['Swamping', 'Masking', 'Shrinkage', 'Regression to the mean'], 1,
      '''A group of outliers can pull the fit towards itself and hide each other.''',
      ('nist-outliers', 'Detection of outliers')),
    Q('mcq', 'How should the polynomial degree be chosen?',
      ['By training R squared', 'By cross-validation with the features generated inside the pipeline', 'Always degree 2', 'By the number of predictors'], 1,
      '''Training error always prefers the highest degree; cross-validation estimates performance on new data.''',
      ('sklearn-cv', 'Cross-validation')),
    Q('scenario', 'You need a model that uses as few of 200 candidate sensors as possible, because each sensor costs money. Which method fits best?',
      ['Ridge', 'Lasso or elastic net', 'Polynomial regression', 'Ordinary least squares'], 1,
      '''The L1 penalty sets many coefficients exactly to zero, producing a sparse model.''',
      ('sklearn-linear', 'Lasso')),
    Q('find-the-bug', 'This pipeline is meant to choose alpha fairly, but its cross-validation score is optimistic. What is wrong?',
      ['RidgeCV cannot be used here', 'The scaler was fitted on all the data before cross-validation', 'alpha must be an integer', 'Nothing'], 1,
      '''Scaling before splitting lets information from validation folds into training; put the scaler inside the pipeline.''',
      ('sklearn-cv', 'Data leakage in cross-validation'),
      code='''
        X_scaled = StandardScaler().fit_transform(X)
        scores = cross_val_score(Ridge(alpha=1.0), X_scaled, y, cv=5)
        '''),
    Q('true-false', 'True or false: regularisation can make a flexible model safe, but it cannot create signal the features do not contain.',
      ['True', 'False'], 0,
      '''On the diabetes data, regularised 65-feature models still did not beat the simple ten-feature model.''',
      ('isl', 'Chapter 6')),
    Q('multiple-answer', '''Which statements are true? (1) Robust (HC3) standard errors change the coefficients. (2) Huber
       regression limits the pull of gross outliers. (3) Centring x before squaring reduces the correlation between x and x
       squared. (4) Multicollinearity mainly harms interpretation, not prediction.''',
      ['2, 3 and 4', '1 and 2', '1, 3 and 4', 'All four'], 0,
      '''Robust standard errors change only the uncertainty estimates, not the coefficients.''',
      ('statsmodels-regression', 'Robust covariance')),
])
