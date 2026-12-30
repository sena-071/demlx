"""Regression in Depth, module 2: assumptions, residuals, multicollinearity and influence."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('rg-m2', 'Checking the Model')

L4 = lesson(
    'rg-l4', 'Assumptions and Residual Analysis', 'rg-m2',
    objectives=[
        'State the assumptions behind linear regression and what goes wrong when each fails',
        'Read residual-versus-fitted plots to spot curvature and unequal spread',
        'Test for unequal variance and autocorrelation with the Breusch-Pagan and Durbin-Watson statistics',
        'Respond to violations with added terms, transformations and robust standard errors',
    ],
    prerequisites=[
        'Module 1 of this course',
        'Statistical Inference: hypothesis tests and confidence intervals',
    ],
    references=[
        ('isl', 'Section 3.3.3, Potential problems'),
        ('statsmodels-regression', 'Regression diagnostics and robust covariance (HC3, HAC)'),
        ('nist-eda', '4.4.4 How can I tell if a model fits my data?'),
        ('openintro-ims', 'Chapter 8, Conditions for least-squares lines'),
    ],
    blocks=[
        P('''Least squares will fit a line to any data, including data for which a line is the wrong model. The
           coefficients, standard errors, intervals and p-values that come with the fit rest on assumptions, and when
           those assumptions fail, the numbers can mislead without any warning. This lesson states the assumptions,
           shows what each failure looks like in the residuals, tests for the two most common ones, and gives the
           standard repairs. The habit to build is simple: never report a regression without looking at its
           residuals.'''),
        H('Four assumptions'),
        TABLE(['Assumption', 'Meaning', 'If it fails'], [
            ['Linearity', 'the average of y is a linear function of the predictors', 'predictions are biased in parts of the range'],
            ['Independence', 'errors of different observations are unrelated', 'standard errors are too small; intervals too narrow'],
            ['Equal variance (homoscedasticity)', 'errors have the same spread everywhere', 'standard errors are wrong; prediction intervals too narrow in some places, too wide in others'],
            ['Normality', 'errors are roughly normally distributed', 'small-sample intervals and prediction intervals are inaccurate'],
        ]),
        P('''The assumptions are not equally important. Linearity matters most: if the model's shape is wrong, its
           predictions are wrong. Independence and equal variance affect the uncertainty estimates rather than the
           coefficients themselves. Normality matters least for coefficients, because the central limit theorem makes
           their sampling distributions nearly normal in moderate samples, but it matters for prediction intervals,
           which describe single observations. None of the assumptions concerns the distribution of the predictors or
           of y itself; they concern the errors.'''),
        H('Residuals reveal problems'),
        P('''The errors are unknown, but the residuals estimate them. The most useful single diagnostic is a plot of
           residuals against fitted values. For a well-specified model it is a shapeless horizontal band around zero.
           A curve means the model misses non-linearity; a fan, widening from left to right, means unequal variance.
           The code below simulates all three situations.'''),
        CODE('python', '''
            import numpy as np
            import statsmodels.api as sm

            rng = np.random.default_rng(110)
            n = 200
            x = rng.uniform(0, 10, n)
            datasets = {
                "well specified": 2 + 1.5 * x + rng.normal(0, 1.5, n),
                "curved": 2 + 0.3 * x ** 2 + rng.normal(0, 1.5, n),
                "fan-shaped": 2 + 1.5 * x + rng.normal(0, 0.3 + 0.4 * x, n),
            }
            X = sm.add_constant(x)
            fits = {}
            for name, y in datasets.items():
                fits[name] = sm.OLS(y, X).fit()
                bp_p = sm.stats.diagnostic.het_breuschpagan(fits[name].resid, X)[1]
                print(f"{name:<15} R2 {fits[name].rsquared:.3f}  Breusch-Pagan p {bp_p:.4f}")
            ''', result='''
            well specified  R2 0.880  Breusch-Pagan p 0.8394
            curved          R2 0.928  Breusch-Pagan p 0.9033
            fan-shaped      R2 0.701  Breusch-Pagan p 0.0000
            ''', run=True, chain=True),
        CODE('python', '''
            import matplotlib.pyplot as plt

            fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), sharey=False)
            for ax, (name, fit) in zip(axes, fits.items()):
                ax.scatter(fit.fittedvalues, fit.resid, s=10)
                ax.axhline(0, color="#D55E00", linewidth=1.5)
                ax.set_title(name)
                ax.set_xlabel("fitted value")
            axes[0].set_ylabel("residual")
            fig.tight_layout()
            ''', result='', run=True, chain=True, figure='rg-residual-patterns'),
        FIG('rg-residual-patterns', 'Three residual-versus-fitted scatter plots. Left, well specified: a horizontal band of points evenly scattered around zero. Middle, curved: the residuals form a U shape, positive at both ends and negative in the middle. Right, fan-shaped: the residuals are tightly packed near zero at small fitted values and spread out widely at large fitted values.',
            '''Residuals against fitted values. A shapeless band (left) is what a good model leaves behind. A U shape
               (middle) means the model misses curvature. A fan (right) means the error spread grows with the fitted
               value.'''),
        P('''Two lessons hide in the numbers. First, the curved data have the highest R squared of the three, 0.93: a
           high R squared does not mean the model is right, only that it captures much of the variance. The residual
           plot shows plainly that a straight line is the wrong shape. Second, the Breusch-Pagan test detects the fan
           (p < 0.0001) but not the curve, because it tests only whether the spread of the residuals depends on the
           predictors. No single test replaces looking at the plot.'''),
        H('Why the errors, not y'),
        P('''A common misunderstanding is that linear regression needs a normally distributed target. It does not. If
           floor areas are skewed, with many small flats and a few very large ones, rents will be skewed too, even when
           the errors around the line are perfectly normal. Testing y for normality, and transforming it because a
           histogram of y looks skewed, can damage a model that was fine. The assumptions concern what is left over
           after the predictors have done their work, which is why every check in this lesson uses residuals. A skewed
           target is a reason to look at the residuals carefully, not a diagnosis in itself.'''),
        H('Residuals against each predictor'),
        P('''A plot against fitted values mixes all the predictors together. Plotting the residuals against each
           predictor separately shows which one is responsible for a pattern: a curve against age but not against area
           says the age effect is non-linear. For a predictor that is not in the model, a pattern says it should be.
           statsmodels can also draw component-plus-residual plots, plot_ccpr, which add a predictor's fitted
           contribution back to the residuals so that the shape of that predictor's effect becomes visible. These plots
           are how a regression is improved one step at a time, guided by evidence rather than by trying every
           transformation.'''),
        H('Repairing curvature'),
        P('''When residuals curve, the model needs a term that can bend. Adding x squared keeps the model linear in its
           coefficients, so least squares still applies, while letting the fitted relationship curve. Module 3 covers
           polynomial features in general.'''),
        CODE('python', '''
            y_curve = datasets["curved"]
            quad = sm.OLS(y_curve, sm.add_constant(np.column_stack([x, x ** 2]))).fit()
            print("coefficients:", np.round(quad.params, 3), f"R2 {quad.rsquared:.3f}")
            ''', result='''
            coefficients: [1.594 0.216 0.281] R2 0.973
            ''', run=True, chain=True),
        P('''With the squared term, R squared rises to 0.97 and the coefficients approach the true values used in the
           simulation, an intercept of 2, no linear term and 0.3 for the square, within the noise of 200 points. Other
           common repairs for curvature are a logarithm of x when its effect flattens out, or splitting x into ranges
           when there is a threshold.'''),
        H('Repairing unequal variance'),
        P('''There are two standard responses to a fan. The first keeps the model and fixes the standard errors.
           Heteroscedasticity-consistent standard errors, often called robust or sandwich standard errors, remain
           valid when the error variance changes. statsmodels computes them with cov_type="HC3". The coefficients do
           not change; only their uncertainty does.'''),
        CODE('python', '''
            y_fan = datasets["fan-shaped"]
            classic = sm.OLS(y_fan, X).fit()
            robust = sm.OLS(y_fan, X).fit(cov_type="HC3")
            print(f"slope {classic.params[1]:.3f}: classic SE {classic.bse[1]:.4f}, robust HC3 SE {robust.bse[1]:.4f}")
            ''', result='''
            slope 1.451: classic SE 0.0673, robust HC3 SE 0.0780
            ''', run=True, chain=True),
        P('''The classic standard error understates the uncertainty by about 14% here, so its confidence interval would
           be too narrow. The second response transforms the target. When errors grow in proportion to the level, as
           with incomes, prices and sales, the logarithm often turns a fan into an even band, and the model then
           describes percentage changes. In a log-log model the slope is an elasticity: the percentage change in y for
           a 1% change in x.'''),
        CODE('python', '''
            rng = np.random.default_rng(111)
            income = np.exp(rng.normal(10, 0.6, n))
            spending = np.exp(1.0 + 0.8 * np.log(income) + rng.normal(0, 0.3, n))
            raw = sm.OLS(spending, sm.add_constant(income)).fit()
            logs = sm.OLS(np.log(spending), sm.add_constant(np.log(income))).fit()
            bp = lambda fit, exog: sm.stats.diagnostic.het_breuschpagan(fit.resid, exog)[1]
            print(f"raw scale Breusch-Pagan p {bp(raw, sm.add_constant(income)):.1e}; "
                  f"log scale p {bp(logs, sm.add_constant(np.log(income))):.3f}")
            print(f"elasticity {logs.params[1]:.3f}, 95% CI {np.round(logs.conf_int()[1], 3)}")
            ''', result='''
            raw scale Breusch-Pagan p 4.2e-06; log scale p 0.117
            elasticity 0.804, 95% CI [0.735 0.873]
            ''', run=True, chain=True),
        P('''On the raw scale the spread of spending grows strongly with income; on the log scale there is no evidence
           of unequal variance. The elasticity, 0.80, says that a household with 10% more income spends about 8% more,
           matching the 0.8 used in the simulation. Predictions on the log scale must be transformed back with the
           exponential, which gives a median rather than a mean; for a mean, a small correction is needed.'''),
        H('Independence and autocorrelation'),
        P('''Observations collected over time are often not independent: a high error today makes a high error tomorrow
           more likely. The Durbin-Watson statistic measures the correlation between consecutive residuals. It is
           close to 2 when there is none, falls towards 0 with positive autocorrelation, and rises towards 4 with
           negative autocorrelation.'''),
        F(r'DW = \frac{\sum_{t=2}^{n}(e_t - e_{t-1})^2}{\sum_{t=1}^{n} e_t^2}',
          ('e_t', 'the residual of the t-th observation in time order'),
          ('DW', 'about 2(1 - r), where r is the correlation between consecutive residuals')),
        CODE('python', '''
            from statsmodels.stats.stattools import durbin_watson

            rng = np.random.default_rng(112)
            e = np.zeros(n)
            for t in range(1, n):
                e[t] = 0.8 * e[t - 1] + rng.normal(0, 1)          # each error carries over 80% of the last
            t_idx = np.arange(n)
            y_ts = 5 + 0.05 * t_idx + e
            trend = sm.OLS(y_ts, sm.add_constant(t_idx)).fit()
            hac = sm.OLS(y_ts, sm.add_constant(t_idx)).fit(cov_type="HAC", cov_kwds={"maxlags": 10})
            print(f"Durbin-Watson: independent errors {durbin_watson(fits['well specified'].resid):.2f}, "
                  f"autocorrelated {durbin_watson(trend.resid):.2f}")
            print(f"trend SE: naive {trend.bse[1]:.4f}, autocorrelation-robust {hac.bse[1]:.4f}")
            ''', result='''
            Durbin-Watson: independent errors 2.12, autocorrelated 0.68
            trend SE: naive 0.0016, autocorrelation-robust 0.0026
            ''', run=True, chain=True),
        P('''With autocorrelated errors, the naive standard error of the trend is about 40% too small: 200 correlated
           observations carry less information than 200 independent ones. Autocorrelation-robust (HAC) standard
           errors correct for it. For forecasting, a better response is a model that uses the autocorrelation, with
           lagged values as predictors, which the Advanced ML course covers. Clustered data, such as several pupils
           from the same school, raise the same problem across groups instead of across time.'''),
        H('Normality'),
        P('''A quantile-quantile (Q-Q) plot of the residuals against a normal distribution should be close to a straight
           line; statsmodels draws one with sm.qqplot(fit.resid, line="s"). The Shapiro-Wilk test, scipy.stats.shapiro,
           gives p = 0.47 for the well-specified data above, no evidence against normality. With large samples these
           tests flag trivial departures, so the plot is more useful than the p-value. Heavy tails matter most for
           prediction intervals, which assume that extreme errors are as rare as a normal distribution says.'''),
        H('Choosing between repairs'),
        P('''When several repairs are possible, prefer the one that matches how the data were generated. Effects that
           act in percentages, such as price rises and income effects, call for logarithms. A physical threshold, such
           as a crop that suffers only above a certain temperature, calls for a term that switches on at that
           threshold. A smooth bend with no obvious mechanism calls for a squared term or a spline. Robust standard
           errors are a safe addition in almost every case, because they cost little when variance is constant and
           protect you when it is not. Change one thing at a time and look at the residuals again after each change,
           so that you know which repair made the difference.'''),
        H('Diagnostics when the goal is prediction'),
        P('''If a model is used only to predict, wrong standard errors may not matter, but residual analysis still pays.
           Curvature in the residuals means predictions are biased in part of the range, which a better feature can
           fix. Residuals that grow with the prediction mean the model is least reliable exactly where values are
           largest, which a user of the predictions needs to know. Residuals that cluster by region, by month or by
           customer type point to a missing feature or to a group the model serves badly. In a machine learning
           workflow, compute these diagnostics on validation data rather than on the training data, because a
           flexible model can make its training residuals look perfect while its validation residuals tell the real
           story.'''),
        H('A checking routine'),
        LIST(
            'Plot residuals against fitted values: look for curves and fans.',
            'Plot residuals against each predictor and against time or group, if there is one.',
            'Check a Q-Q plot when you will report prediction intervals.',
            'Use robust (HC3) standard errors as a default when you report inference on observational data.',
            'Fix the model shape first; then decide whether the uncertainty estimates need repair.',
        ),
        H('Common mistakes'),
        LIST(
            'Taking a high R squared as evidence that the model is correctly specified.',
            'Testing the normality of y or of the predictors instead of the residuals.',
            'Relying on a single test instead of looking at residual plots.',
            'Ignoring time order or grouping, which makes standard errors far too small.',
            'Back-transforming log predictions with the exponential and calling the result a mean.',
        ),
        EX('ex1', 'Robust standard errors',
           'Compare classic and HC3 standard errors on data with growing spread.',
           '''With rng = np.random.default_rng(8), draw x = rng.uniform(1, 20, 150) and y = 4 + 2x + noise whose standard
              deviation is 0.5x (rng.normal(0, 0.5 * x, 150)). Fit OLS twice, once with the default covariance and once
              with cov_type="HC3". Print the slope and both standard errors, then the Breusch-Pagan p-value, in the
              format shown.''',
           solution='''
            import numpy as np
            import statsmodels.api as sm

            rng = np.random.default_rng(8)
            x = rng.uniform(1, 20, 150)
            y = 4 + 2 * x + rng.normal(0, 0.5 * x, 150)
            fit = sm.OLS(y, sm.add_constant(x)).fit()
            robust = sm.OLS(y, sm.add_constant(x)).fit(cov_type="HC3")
            print(f"slope {fit.params[1]:.3f}, classic SE {fit.bse[1]:.4f}, robust SE {robust.bse[1]:.4f}")
            bp = sm.stats.diagnostic.het_breuschpagan(fit.resid, sm.add_constant(x))[1]
            print(f"Breusch-Pagan p {bp:.2e}")
            ''',
           expected='''
            slope 2.036, classic SE 0.0935, robust SE 0.1115
            Breusch-Pagan p 9.14e-08
            ''',
           hint='rng.normal accepts an array of standard deviations, one per draw.',
           hints=['het_breuschpagan returns four numbers; the second is the p-value of the LM test.'],
           checks=['cov_type="HC3"', 'het_breuschpagan'],
           starter='''
            import numpy as np
            import statsmodels.api as sm

            rng = np.random.default_rng(8)
            ''',
           explanation='''The slope is the same under both covariance estimates; only the standard error changes, and
              the robust one is about 19% larger. The Breusch-Pagan test confirms the unequal spread that the
              simulation built in.'''),
        EX('ex2', 'Durbin-Watson by hand',
           'Compute the statistic from a sequence of residuals.',
           '''For the ten residuals res, in time order, compute DW = sum of squared differences of consecutive residuals
              divided by the sum of squared residuals, and print it with three decimals next to statsmodels'
              durbin_watson(res).''',
           solution='''
            import numpy as np
            from statsmodels.stats.stattools import durbin_watson

            res = np.array([0.5, 0.8, 0.6, 0.9, -0.2, -0.6, -0.9, -0.4, 0.1, 0.3])
            dw = np.sum(np.diff(res) ** 2) / np.sum(res ** 2)
            print(f"by hand {dw:.3f}, statsmodels {durbin_watson(res):.3f}")
            ''',
           expected='''
            by hand 0.629, statsmodels 0.629
            ''',
           hint='np.diff(res) gives the consecutive differences.',
           hints=['A value far below 2 means consecutive residuals tend to have the same sign.'],
           checks=['np.diff(res)', 'durbin_watson(res)'],
           starter='''
            import numpy as np
            from statsmodels.stats.stattools import durbin_watson

            res = np.array([0.5, 0.8, 0.6, 0.9, -0.2, -0.6, -0.9, -0.4, 0.1, 0.3])
            ''',
           explanation='''The residuals come in runs, four positive, four negative, then positive again, so consecutive
              values are similar and DW is low, 0.63. Standard errors from this regression would be too optimistic.'''),
        SUMMARY(
            'Linearity, independence, equal variance and normality of errors underpin regression inference.',
            'Plot residuals against fitted values: curves mean a wrong shape, fans mean unequal variance.',
            'A high R squared does not show that the model is correctly specified.',
            'Repair shape with added terms or transformations; repair uncertainty with HC3 or HAC standard errors.',
            'Time order and grouping break independence and make naive standard errors too small.',
        ),
    ])

L5 = lesson(
    'rg-l5', 'Multicollinearity', 'rg-m2',
    objectives=[
        'Explain multicollinearity and why it inflates the standard errors of coefficients',
        'Compute variance inflation factors by hand and with statsmodels',
        'Show by bootstrapping that collinear coefficients are unstable while predictions are not',
        'Choose a remedy: drop, combine, collect more varied data, or regularise',
    ],
    prerequisites=[
        'Lessons 1, 2 and 4 of this course',
        'Statistical Inference: the bootstrap',
    ],
    references=[
        ('statsmodels-vif', 'variance_inflation_factor'),
        ('isl', 'Section 3.3.3, Collinearity'),
        ('sklearn-linear', '1.1.2 Ridge regression and classification'),
        ('openintro-ims', 'Chapter 8, Multiple regression: collinearity'),
    ],
    blocks=[
        P('''Lesson 2 saw the coefficient of rooms swing from 355 to 11 when floor area entered the model, with an
           interval that included zero. The cause was multicollinearity: two predictors that carry almost the same
           information. Multicollinearity does not bias least squares and does not hurt predictions within the range
           of the data, but it makes individual coefficients unstable, imprecise and sometimes of the wrong sign.
           Because many analyses are interested precisely in individual coefficients, it is one of the most important
           problems to recognise. This lesson measures it, shows its effects by simulation and resampling, and
           compares the remedies.'''),
        H('Why correlated predictors are hard to separate'),
        P('''A coefficient measures the effect of one predictor holding the others constant. If two predictors almost
           always move together, the data contain very few examples where one changes and the other does not, so
           there is little information about their separate effects. Least squares can raise one coefficient and
           lower the other by almost the same amount and fit nearly as well; small changes in the data then move the
           estimates a long way. The data below have rooms almost determined by floor area.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            import statsmodels.api as sm
            from statsmodels.stats.outliers_influence import variance_inflation_factor

            rng = np.random.default_rng(120)
            n = 120
            area = rng.uniform(60, 300, n)
            rooms = area / 45 + rng.normal(0, 0.35, n)
            age = rng.uniform(0, 40, n)
            price = 500 + 9 * area + 30 * rooms - 12 * age + rng.normal(0, 250, n)    # thousand MRU, synthetic
            X = pd.DataFrame(dict(area=area, rooms=rooms, age=age))
            Xc = sm.add_constant(X)
            print(f"correlation of area and rooms {np.corrcoef(area, rooms)[0, 1]:.3f}")

            with_rooms = sm.OLS(price, Xc).fit()
            without = sm.OLS(price, Xc[["const", "area", "age"]]).fit()
            print(pd.DataFrame({"coef": with_rooms.params, "se": with_rooms.bse}).round(2).to_string())
            print(pd.DataFrame({"coef": without.params, "se": without.bse}).round(2).to_string())
            print(f"R2 with rooms {with_rooms.rsquared:.4f}, without {without.rsquared:.4f}")
            ''', result='''
            correlation of area and rooms 0.969
                     coef     se
            const  419.13  70.51
            area    11.12   1.43
            rooms  -43.93  62.54
            age    -12.44   2.05
                     coef     se
            const  419.63  70.35
            area    10.15   0.36
            age    -12.47   2.05
            R2 with rooms 0.8756, without 0.8751
            ''', run=True, chain=True),
        P('''With rooms in the model, the standard error of area is 1.43; without rooms it is 0.36, four times smaller.
           The rooms coefficient is -44, although the simulation gave each extra room a true effect of +30: the
           estimate has the wrong sign, and its standard error of 63 means the data cannot even tell its direction.
           A reader who took the table at face value would conclude that extra rooms lower the price. Meanwhile R
           squared barely changes: rooms adds almost nothing that area does not already provide. The age
           coefficient is unaffected, because age is unrelated to the other two.'''),
        H('Where multicollinearity comes from'),
        P('''Some collinearity is built into the world: bigger houses have more rooms, older customers have longer
           histories, richer regions have more of almost everything. Some is built by the analyst. Derived variables
           are a common source: a total together with all its parts, a ratio together with its numerator and
           denominator, or the same quantity in two units. Polynomial and interaction terms are strongly correlated
           with the variables they are built from. Economic and environmental series that trend over time, such as
           population, prices and electricity use, are correlated simply because they all grow. And small samples can
           show strong correlations that would weaken with more data. Knowing the source tells you which remedy makes
           sense.'''),
        H('The variance inflation factor'),
        P('''The variance inflation factor (VIF) of a predictor measures how much its coefficient's variance is inflated
           by its correlation with the other predictors. Regress the predictor on all the others; if that regression
           has R squared R_j squared, the VIF is one over one minus it. A VIF of 1 means no inflation; the standard
           error is inflated by the square root of the VIF.'''),
        F(r'\mathrm{VIF}_j = \frac{1}{1 - R_j^2}',
          ('R_j^2', 'the R squared from regressing predictor j on all the other predictors'),
          (r'\sqrt{\mathrm{VIF}_j}', 'the factor by which the standard error of coefficient j is inflated')),
        CODE('python', '''
            vif = pd.Series([variance_inflation_factor(Xc.values, i) for i in range(1, Xc.shape[1])], index=X.columns)
            print(vif.round(1).to_string())
            ''', result='''
            area     16.5
            rooms    16.5
            age       1.0
            ''', run=True, chain=True),
        P('''Area and rooms both have VIF 16.5, so their standard errors are inflated about fourfold, the square root
           of 16.5, which matches the jump from 0.36 to 1.43 above. Common rules of thumb treat VIFs above 5 or 10 as
           a concern, but the right question is whether the inflated standard errors stop you answering the question
           you care about. Note that variance_inflation_factor expects the design matrix to include the constant column;
           without it the VIFs are wrong.'''),
        H('Unstable coefficients, stable predictions'),
        P('''The bootstrap makes the instability visible. Resample the 120 houses with replacement 500 times, refit each
           time, and look at the spread of the coefficients and of a prediction.'''),
        CODE('python', '''
            boot = np.random.default_rng(121)
            coefs, pred_with, pred_without = [], [], []
            new = pd.DataFrame(dict(const=[1.0], area=[150.0], rooms=[150 / 45], age=[10.0]))
            for _ in range(500):
                i = boot.integers(0, n, n)
                fit = sm.OLS(price[i], Xc.iloc[i]).fit()
                coefs.append(fit.params[["area", "rooms"]].to_numpy())
                pred_with.append(fit.predict(new)[0])
                fit2 = sm.OLS(price[i], Xc.iloc[i][["const", "area", "age"]]).fit()
                pred_without.append(fit2.predict(new[["const", "area", "age"]])[0])
            coefs = np.array(coefs)
            print(f"area coefficient, middle 95%: {np.percentile(coefs[:, 0], [2.5, 97.5]).round(1)}")
            print(f"rooms coefficient, middle 95%: {np.percentile(coefs[:, 1], [2.5, 97.5]).round(1)}")
            print(f"correlation between the two estimates {np.corrcoef(coefs.T)[0, 1]:.2f}; "
                  f"share with a negative rooms coefficient {np.mean(coefs[:, 1] < 0):.2f}")
            print(f"prediction sd for a typical house: with rooms {np.std(pred_with):.1f}, without {np.std(pred_without):.1f}")
            ''', result='''
            area coefficient, middle 95%: [ 8.7 13.2]
            rooms coefficient, middle 95%: [-139.8   65.1]
            correlation between the two estimates -0.95; share with a negative rooms coefficient 0.81
            prediction sd for a typical house: with rooms 31.3, without 31.2
            ''', run=True, chain=True),
        P('''Across resamples the rooms coefficient ranges from about -140 to +65, and in 81% of resamples it has the
           wrong sign. The two estimates are correlated at -0.95: when one goes up, the other comes down to
           compensate, because the data only pin down their combined effect. Yet the prediction for a typical house is just as stable with rooms in the model
           as without it. That is the essential point. Multicollinearity is a problem for interpretation, not for
           prediction, as long as new data keep the same relationship between the predictors. A model used on houses
           whose room count no longer tracks their area, for example after a building boom in studio flats, would lose
           that protection.'''),
        H('Perfect collinearity'),
        P('''When one predictor is an exact linear combination of others, the normal equations have no unique solution.
           Typical causes are the dummy variable trap from lesson 2, a column recorded in two units such as square
           metres and square feet, or a total included with all its parts. The matrix X transpose X is then singular:
           NumPy's rank function reports fewer independent columns than the matrix has. statsmodels still returns an
           answer, using a pseudo-inverse, but the individual coefficients are arbitrary, and its summary warns that
           the design matrix may be singular.'''),
        CODE('python', '''
            dup = Xc.copy()
            dup["area_twice"] = 2 * dup["area"]
            print(f"rank {np.linalg.matrix_rank(dup.values)} of {dup.shape[1]} columns")
            ''', result='''
            rank 4 of 5 columns
            ''', run=True, chain=True),
        H('Collinearity among several variables'),
        P('''Pairwise correlations can all be moderate while three or more predictors together are nearly linearly
           dependent, for example when one predictor is close to the sum of two others. VIFs catch this, because each
           auxiliary regression uses all the other predictors at once. Another global measure is the condition number
           of the design matrix, the ratio of its largest to its smallest singular value, which statsmodels prints at
           the bottom of every regression summary; values above about 30 for standardised predictors suggest that some
           combination of predictors is close to redundant. A large condition number on unscaled data can simply
           reflect different units, so standardise before reading it.'''),
        H('Centring polynomial terms'),
        P('''A variable and its square are highly correlated when the variable is positive: as x grows, so does x
           squared. Subtracting the mean before squaring, called centring, removes most of that correlation without
           changing the fitted curve at all.'''),
        CODE('python', '''
            import numpy as np
            import statsmodels.api as sm

            rng = np.random.default_rng(140)
            x = rng.uniform(0, 10, 200)
            xc = x - x.mean()
            y = 1 + 0.5 * x + 0.2 * x ** 2 + rng.normal(0, 1, 200)
            raw = sm.OLS(y, sm.add_constant(np.column_stack([x, x ** 2]))).fit()
            centred = sm.OLS(y, sm.add_constant(np.column_stack([xc, xc ** 2]))).fit()
            print(f"correlation of x and x squared {np.corrcoef(x, x ** 2)[0, 1]:.3f}, after centring {np.corrcoef(xc, xc ** 2)[0, 1]:.3f}")
            print(f"standard error of the linear term: raw {raw.bse[1]:.3f}, centred {centred.bse[1]:.3f}")
            print(f"identical fitted values: {np.allclose(raw.fittedvalues, centred.fittedvalues)}")
            ''', result='''
            correlation of x and x squared 0.968, after centring -0.018
            standard error of the linear term: raw 0.095, centred 0.024
            identical fitted values: True
            ''', run=True),
        P('''The fit is identical, so predictions do not change, but the linear coefficient is estimated four times more
           precisely, because after centring it means something different and well defined: the slope at the average
           x rather than the slope at x = 0, which may lie outside the data. The same trick helps with interaction
           terms. It is a reminder that some collinearity is an artefact of how variables are coded.'''),
        H('Remedies'),
        TABLE(['Remedy', 'When it fits', 'Cost'], [
            ['Drop one of the correlated predictors', 'they measure the same thing', 'you cannot speak about the dropped one'],
            ['Combine them, for example area per room', 'a combination has a clear meaning', 'a different question is answered'],
            ['Collect data where they vary independently', 'possible in an experiment or a targeted survey', 'time and money'],
            ['Regularise with ridge regression', 'prediction matters more than individual coefficients', 'coefficients are biased towards zero'],
            ['Principal components', 'many correlated predictors', 'components are hard to interpret'],
            ['Do nothing', 'only prediction matters, or the collinear variables are controls', 'none, if you do not interpret them'],
        ]),
        CODE('python', '''
            from sklearn.linear_model import LinearRegression, Ridge
            from sklearn.preprocessing import StandardScaler

            Xs = StandardScaler().fit_transform(X)
            ols_coefs, ridge_coefs = [], []
            for _ in range(300):
                i = boot.integers(0, n, n)
                ols_coefs.append(LinearRegression().fit(Xs[i], price[i]).coef_[:2])
                ridge_coefs.append(Ridge(alpha=10).fit(Xs[i], price[i]).coef_[:2])
            print(f"bootstrap sd of standardised area and rooms coefficients: "
                  f"OLS {np.array(ols_coefs).std(axis=0).round(1)}, ridge {np.array(ridge_coefs).std(axis=0).round(1)}")
            ''', result='''
            bootstrap sd of standardised area and rooms coefficients: OLS [71.7 71.4], ridge [25.2 22.8]
            ''', run=True, chain=True),
        P('''Ridge regression, module 3's subject, cuts the variability of both coefficients by about two thirds by
           sharing the effect between the correlated predictors instead of letting them fight over it. It does so by
           accepting some bias, which is the bias-variance trade-off from Statistical Inference applied to
           coefficients.'''),
        H('A worked decision'),
        P('''Return to the housing data and suppose two different people ask questions. A valuer wants to predict the
           price of houses like those in the data. For her, the model with both area and rooms is fine: predictions are
           stable, and the collinearity costs nothing. A developer wants to know whether splitting a large flat into
           more rooms raises its value. For him, these data cannot answer: they contain almost no houses with the same
           area and a different number of rooms, so no method applied to them can separate the two effects reliably.
           The honest response is to say so and to suggest data that would help, such as listings of renovated flats
           or a survey that deliberately includes unusual layouts, rather than to report the unstable coefficient as
           if it were an answer.'''),
        H('Collinearity and feature importance'),
        P('''The same problem reappears in machine learning under another name. Feature importance methods struggle with
           correlated features. Permutation importance shuffles one feature at a time; when a correlated partner still
           carries the information, the model loses little, and both features can look unimportant although together
           they are essential. Tree models choose between near-duplicate features almost arbitrarily from split to
           split, so their built-in importances can credit one and ignore the other. SHAP values, covered in the
           Advanced ML course, share credit more evenly but still cannot say which of two duplicates "really" matters,
           because the data contain no information to decide. Group correlated features and interpret them together.'''),
        WARN('''Do not drop a variable just because its coefficient is not significant in a model with a collinear
                partner. Its partner may be absorbing its effect. Decide what to include from the question you are
                answering and from domain knowledge, not from p-values in a collinear model.'''),
        H('Common mistakes'),
        LIST(
            'Interpreting the sign or size of coefficients of strongly correlated predictors.',
            'Computing VIFs without the constant column.',
            'Treating a VIF threshold as a rule rather than a prompt to think about the question.',
            'Removing a variable because it is "not significant" when its partner is absorbing its effect.',
            'Assuming that predictions stay stable after the correlation between predictors changes.',
        ),
        EX('ex1', 'VIF by hand',
           'Compute a variance inflation factor from an auxiliary regression.',
           '''Using the area, rooms and age data built in the starter, regress area on rooms and age with statsmodels,
              take its R squared, and compute VIF = 1/(1 - R squared). Print the R squared with four decimals, then the
              VIF and statsmodels' variance_inflation_factor for area (column 1 of the design matrix with a constant),
              both with two decimals.''',
           solution='''
            import numpy as np
            import pandas as pd
            import statsmodels.api as sm
            from statsmodels.stats.outliers_influence import variance_inflation_factor

            rng = np.random.default_rng(120)
            n = 120
            area = rng.uniform(60, 300, n)
            rooms = area / 45 + rng.normal(0, 0.35, n)
            age = rng.uniform(0, 40, n)
            X = pd.DataFrame(dict(area=area, rooms=rooms, age=age))
            r2 = sm.OLS(X.area, sm.add_constant(X[["rooms", "age"]])).fit().rsquared
            print(f"R2 of area on the others {r2:.4f}, VIF {1 / (1 - r2):.2f}, "
                  f"statsmodels {variance_inflation_factor(sm.add_constant(X).values, 1):.2f}")
            ''',
           expected='''
            R2 of area on the others 0.9394, VIF 16.51, statsmodels 16.51
            ''',
           hint='The auxiliary regression has area as the target and the other predictors as inputs.',
           hints=['sm.add_constant(X).values puts the constant in column 0, so area is column 1.'],
           checks=['sm.OLS(X.area', '1 / (1 - r2)', 'variance_inflation_factor'],
           starter='''
            import numpy as np
            import pandas as pd
            import statsmodels.api as sm
            from statsmodels.stats.outliers_influence import variance_inflation_factor

            rng = np.random.default_rng(120)
            n = 120
            area = rng.uniform(60, 300, n)
            rooms = area / 45 + rng.normal(0, 0.35, n)
            age = rng.uniform(0, 40, n)
            X = pd.DataFrame(dict(area=area, rooms=rooms, age=age))
            ''',
           explanation='''Rooms and age explain 94% of the variation in area, so area's VIF is 16.5. The hand
              calculation shows exactly what the library computes.'''),
        EX('ex2', 'Find the near-duplicates',
           'Screen a correlation matrix for highly correlated pairs.',
           '''The starter builds weather data with temperature in Celsius and in Fahrenheit, humidity, wind and a
              "feels like" temperature. Take the absolute correlation matrix and print every pair of distinct columns
              with absolute correlation above 0.9, as a list of (column, column, correlation rounded to 3) tuples, each
              pair once.''',
           solution='''
            import numpy as np
            import pandas as pd

            rng = np.random.default_rng(9)
            m = 200
            temp = rng.normal(30, 4, m)
            df = pd.DataFrame({"temp_c": temp, "temp_f": temp * 1.8 + 32 + rng.normal(0, 0.5, m),
                               "humidity": rng.uniform(10, 60, m), "wind": rng.gamma(2, 3, m)})
            df["feels_like"] = df.temp_c + 0.05 * df.humidity + rng.normal(0, 0.8, m)
            c = df.corr().abs()
            pairs = [(a, b, round(float(c.loc[a, b]), 3))
                     for i, a in enumerate(c.columns) for b in c.columns[i + 1:] if c.loc[a, b] > 0.9]
            print(pairs)
            ''',
           expected='''
            [('temp_c', 'temp_f', 0.998), ('temp_c', 'feels_like', 0.966), ('temp_f', 'feels_like', 0.964)]
            ''',
           hint='Loop over the columns and compare each only with the columns after it.',
           hints=['float(...) turns a NumPy number into a plain Python float so the list prints cleanly.'],
           checks=['df.corr().abs()', 'c.columns[i + 1:]'],
           starter='''
            import numpy as np
            import pandas as pd

            rng = np.random.default_rng(9)
            m = 200
            temp = rng.normal(30, 4, m)
            df = pd.DataFrame({"temp_c": temp, "temp_f": temp * 1.8 + 32 + rng.normal(0, 0.5, m),
                               "humidity": rng.uniform(10, 60, m), "wind": rng.gamma(2, 3, m)})
            df["feels_like"] = df.temp_c + 0.05 * df.humidity + rng.normal(0, 0.8, m)
            ''',
           explanation='''The two temperature columns are the same measurement in different units; keep one. "Feels
              like" is derived from temperature and humidity, so it is collinear with temperature by construction.
              Pairwise correlations miss collinearity among three or more variables, which is why VIFs are also
              needed.'''),
        SUMMARY(
            'Multicollinearity makes coefficients imprecise and unstable without biasing them or harming predictions.',
            'The VIF, 1/(1 - R_j squared), says how much a coefficient\'s variance is inflated.',
            'Collinear coefficients trade off against each other; bootstrapping shows the instability directly.',
            'Perfect collinearity leaves no unique solution: watch for dummy traps and duplicated units.',
            'Drop, combine, collect better data or regularise, depending on whether interpretation or prediction matters.',
        ),
    ])

L6 = lesson(
    'rg-l6', 'Outliers, Leverage and Influence', 'rg-m2',
    objectives=[
        'Distinguish outliers in y, high-leverage points in x, and influential points',
        'Compute leverage, studentised residuals and Cook\'s distance with statsmodels and leverage by hand',
        'Interpret rules of thumb for these measures without treating them as deletion rules',
        'Fit a robust regression with HuberRegressor and decide what to report',
    ],
    prerequisites=[
        'Lessons 1 and 4 of this course',
        'Data Cleaning with Pandas: outliers and data errors',
    ],
    references=[
        ('isl', 'Section 3.3.3, Outliers and high-leverage points'),
        ('statsmodels-regression', 'OLSInfluence: hat_matrix_diag, cooks_distance'),
        ('nist-outliers', '1.3.5.17 Detection of outliers'),
        ('sklearn-linear', '1.1.16 Robustness regression: outliers and modelling errors'),
    ],
    blocks=[
        P('''A single unusual observation can change a regression completely, or not at all, depending on where it sits.
           Squared errors give large residuals great weight, and points far from the other inputs have great power to
           tilt the line. This lesson separates three ideas that are often confused, outliers, leverage and influence,
           measures each, and discusses the hard part: what to do once you have found such a point. The answer is
           almost never "delete it and move on".'''),
        H('Three kinds of unusual point'),
        LIST(
            'An outlier has a target far from what the model predicts: a large residual.',
            'A high-leverage point has unusual predictor values, far from the centre of the other inputs.',
            'An influential point changes the fitted model noticeably when it is removed. Influence needs both: some leverage and some departure from the pattern.',
        ),
        P('''The code below fits a clean dataset of 40 points, then adds one unusual point at a time: an outlier at a
           typical x, a point with extreme x that lies on the fitted line, and a point with extreme x that lies far
           from it.'''),
        CODE('python', '''
            import numpy as np
            import statsmodels.api as sm

            rng = np.random.default_rng(130)
            n = 40
            x = rng.uniform(0, 10, n)
            y = 3 + 2 * x + rng.normal(0, 1.5, n)
            clean = sm.OLS(y, sm.add_constant(x)).fit()
            b0, b1 = clean.params
            print(f"clean slope {b1:.3f}")
            cases = {"outlier in y, typical x": (5.0, b0 + b1 * 5 + 15),
                     "extreme x, in line": (25.0, b0 + b1 * 25),
                     "extreme x, off the line": (25.0, b0 + b1 * 25 - 30)}
            for name, (x_new, y_new) in cases.items():
                fit = sm.OLS(np.append(y, y_new), sm.add_constant(np.append(x, x_new))).fit()
                infl = fit.get_influence()
                print(f"{name:<24} slope {fit.params[1]:.3f}  leverage {infl.hat_matrix_diag[-1]:.3f}  "
                      f"studentised residual {round(infl.resid_studentized_external[-1], 2) + 0.0:6.2f}  "
                      f"Cook's D {infl.cooks_distance[0][-1]:.3f}")
            ''', result='''
            clean slope 2.093
            outlier in y, typical x  slope 2.119  leverage 0.025  studentised residual  13.15  Cook's D 0.414
            extreme x, in line       slope 2.093  leverage 0.598  studentised residual   0.00  Cook's D 0.000
            extreme x, off the line  slope 1.233  leverage 0.598  studentised residual -16.89  Cook's D 25.590
            ''', run=True, chain=True),
        P('''The outlier at a typical x has a huge residual but low leverage, and it barely moves the slope (2.093 to
           2.119). The point with extreme x that follows the pattern has high leverage, 0.6, but no influence: it simply
           confirms the line. The point with extreme x that breaks the pattern has both, and it drags the slope from
           2.09 to 1.23. Only this last point is truly dangerous, and Cook's distance, 25.6, singles it out.'''),
        H('The measures'),
        F(r'h_i = \frac{1}{n} + \frac{(x_i - \bar{x})^2}{\sum_{j}(x_j - \bar{x})^2}',
          ('h_i', 'the leverage of observation i in a simple regression: how far its x lies from the mean of x'),
          (r'\sum_i h_i', 'the leverages always add up to the number of coefficients, so their mean is (p + 1)/n')),
        F(r'D_i = \frac{e_i^2}{(p+1)\, s^2} \cdot \frac{h_i}{(1 - h_i)^2}',
          ('D_i', "Cook's distance: how much all fitted values change when observation i is removed"),
          ('e_i', 'the residual of observation i'),
          ('s^2', 'the residual variance; p is the number of predictors')),
        P('''Cook's distance multiplies a residual term by a leverage term, which is why influence needs both. The
           studentised residual divides each residual by an estimate of its own standard deviation computed without
           that observation, so values beyond about 3 in absolute value are unusual if the errors are normal.'''),
        TABLE(['Measure', 'Common rule of thumb', 'What it flags'], [
            ['Leverage h_i', 'above 2 or 3 times the mean leverage (p + 1)/n', 'unusual predictor values'],
            ['Studentised residual', 'absolute value above 3', 'unusual target given the predictors'],
            ["Cook's distance", 'above 4/n for a closer look; above 1 for serious influence', 'points that change the fit'],
        ]),
        H('Leverage in several dimensions'),
        P('''With several predictors, leverage measures how unusual a point's whole combination of inputs is, not each
           input separately. A 300 square-metre house is common in the data and so is a one-room house, but a 300
           square-metre house with one room may be unique, and it would have high leverage although neither value is
           extreme on its own. Leverages are the diagonal of the hat matrix, H = X (X transpose X) inverse X transpose,
           the matrix that turns observed y into fitted values; statsmodels exposes them as hat_matrix_diag. Leverage is
           closely related to the Mahalanobis distance of a point from the centre of the predictors, which takes their
           correlations into account. Scatter plots of one predictor at a time cannot reveal such points, which is why
           the leverage values themselves are worth computing.'''),
        H('Rules of thumb on real data'),
        CODE('python', '''
            from sklearn.datasets import load_diabetes

            X, target = load_diabetes(return_X_y=True, as_frame=True)
            fit = sm.OLS(target, sm.add_constant(X)).fit()
            infl = fit.get_influence()
            cooks = infl.cooks_distance[0]
            lev = infl.hat_matrix_diag
            print(f"n {len(target)}: Cook's D above 4/n {np.sum(cooks > 4 / len(target))}, "
                  f"largest {cooks.max():.3f}, above 1 {np.sum(cooks > 1)}")
            print(f"mean leverage {lev.mean():.4f}, above twice the mean {np.sum(lev > 2 * lev.mean())}")
            ''', result='''
            n 442: Cook's D above 4/n 22, largest 0.024, above 1 0
            mean leverage 0.0249, above twice the mean 26
            ''', run=True, chain=True),
        P('''On the diabetes data, the 4/n rule flags 22 patients, 5% of the sample, yet the largest Cook's distance is
           only 0.024 and none comes close to 1. In data with no real problems, lenient thresholds always flag a few
           percent of points. They are prompts to look at those rows, not a list of rows to delete. Removing every
           flagged point and refitting would simply flag a new set.'''),
        H('Masking and swamping'),
        P('''Single-point diagnostics can fail when unusual points come in groups. Two or three wild points close
           together can pull the line towards themselves so effectively that none of them has a large residual, which
           is called masking. Removing one point at a time and refitting does not help, because each remaining point
           still protects the others. The opposite problem, swamping, occurs when a group of outliers distorts the fit
           so much that ordinary points start to look unusual. Robust regression methods, and plotting the data before
           modelling, are the practical defences. Groups of unusual points often have a shared cause worth finding: a
           faulty sensor, a single data-entry operator, or a distinct sub-population such as commercial buildings in
           a dataset meant to contain homes.'''),
        H('Influence on a single coefficient'),
        P('''Cook's distance summarises how much all fitted values change when a point is removed. Sometimes the
           question is narrower: does one point drive the coefficient you care about? DFBETAS measures exactly that, the
           change in each coefficient when the observation is dropped, in units of that coefficient's standard error.
           statsmodels provides it as get_influence().dfbetas, one column per coefficient. A common rule of thumb flags
           absolute values above 2 divided by the square root of n. A point can have a modest Cook's distance overall
           yet move one coefficient a great deal, which matters when that coefficient is the headline of a report.'''),
        H('Sensitivity analysis'),
        P('''The most persuasive way to deal with doubtful points is to show that they do not matter, or to show exactly
           how much they matter. Fit the model with all the data, then without the flagged points, and perhaps with a
           robust method, and put the key estimates side by side. If the conclusions agree, report the full-data model
           and mention the check. If they disagree, report both and explain the difference: that disagreement is
           itself a finding. Readers trust an analysis more when it shows its sensitivity openly than when it presents
           a single, suspiciously clean answer.'''),
        H('Unusual targets: errors or signal?'),
        P('''Before treating an extreme value as a nuisance, ask whether it is the most important value in the data. A
           record rainfall in the Sahel, a fraudulent transaction, an unusually productive farm or a hospital with very
           high mortality may be exactly what an analysis exists to find. Heavy-tailed targets such as incomes and
           insurance claims produce extreme values naturally; there, a log transformation or a model of the median
           may describe the data better than deletion. The question is always whether the value is wrong or merely
           rare. Wrong values should be corrected; rare values should be kept and, often, studied separately.'''),
        H('What to do with an influential point'),
        LIST(
            'Check whether it is an error: a typing mistake, a unit mix-up such as metres recorded as centimetres, or a duplicate. Fix errors at the source.',
            'Check whether it belongs to the population you want to model. A palace in a dataset of family homes may be legitimately excluded, with the exclusion stated.',
            'If it is genuine and in scope, keep it. Report the results with and without it, or use a method that is less sensitive to it.',
            'Never delete points only because the model fits better without them.',
        ),
        H('Robust regression'),
        P('''Robust regression methods reduce the weight of points with large residuals. scikit-learn's HuberRegressor
           uses squared loss for small residuals and absolute loss for large ones, so a single wild point cannot
           dominate. The figure compares ordinary least squares with and without the influential point and the Huber
           fit with it.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt
            from sklearn.linear_model import HuberRegressor, LinearRegression

            x_all = np.append(x, 25.0)
            y_all = np.append(y, b0 + b1 * 25 - 30)
            ols_all = LinearRegression().fit(x_all[:, None], y_all)
            huber = HuberRegressor().fit(x_all[:, None], y_all)
            print(f"OLS slope with the point {ols_all.coef_[0]:.3f}, Huber slope {huber.coef_[0]:.3f}, clean OLS {b1:.3f}")

            fig, ax = plt.subplots()
            ax.scatter(x, y, s=16, label="40 typical points")
            ax.scatter([25.0], [b0 + b1 * 25 - 30], s=60, marker="D", color="#D55E00", label="influential point")
            grid = np.array([[0.0], [26.0]])
            ax.plot(grid[:, 0], b0 + b1 * grid[:, 0], color="#009E73", label="OLS without the point")
            ax.plot(grid[:, 0], ols_all.predict(grid), color="#D55E00", linestyle="--", label="OLS with the point")
            ax.plot(grid[:, 0], huber.predict(grid), color="#CC79A7", linestyle=":", linewidth=2.5, label="Huber with the point")
            ax.set_xlabel("x")
            ax.set_ylabel("y")
            ax.legend(loc="upper left")
            ''', result='''
            OLS slope with the point 1.233, Huber slope 1.986, clean OLS 2.093
            ''', run=True, chain=True, figure='rg-influence'),
        FIG('rg-influence', 'A scatter of 40 points rising along a line for x from 0 to 10, and one isolated diamond at x = 25, far below where the line would reach. A solid green line fits the 40 points and continues upwards. A dashed orange line, fitted with the diamond included, is pulled down and is visibly flatter. A dotted pink Huber line lies almost on top of the green line.',
            '''One point with high leverage and a large residual drags the least-squares line (dashed) far from the
               pattern of the other 40 points. Huber regression (dotted) gives it little weight and stays close to the
               fit without it (solid).'''),
        P('''Huber regression recovers a slope of 1.99 with the point included, close to the clean estimate, while
           ordinary least squares is pulled down to 1.23. Robust methods are a good default when occasional gross
           errors are expected, for example in sensor data. They are not a licence to stop investigating: the point
           may be the most interesting observation in the dataset.'''),
        H('Influence beyond linear regression'),
        P('''The same concerns apply to other models in different forms. Tree-based models are insensitive to extreme
           predictor values, because a split only asks whether a value is above or below a threshold, but with squared
           loss they remain sensitive to extreme targets. scikit-learn's gradient boosting accepts loss="huber" or
           loss="absolute_error" for that reason. Evaluation is affected too: one or two extreme test cases can
           dominate a test RMSE, so compare it with MAE and inspect the largest errors before concluding that one
           model is better than another. Whatever you decide about unusual points, write it down, together with the
           number of rows affected, so that someone else can reproduce the analysis and challenge the decision.'''),
        H('Common mistakes'),
        LIST(
            'Equating an outlier with an influential point; influence needs leverage too.',
            'Deleting every point above a rule-of-thumb threshold.',
            'Removing points to improve R squared without a documented reason.',
            'Forgetting to check leverage in several dimensions at once, where a point can be unusual in combination though typical on each predictor.',
            'Checking points one at a time when several unusual points may be masking each other.',
            'Treating rare but genuine extreme values as errors because they do not fit the model.',
        ),
        EX('ex1', 'Leverage by hand',
           'Compute the leverage of each point in a simple regression.',
           '''For the six x values given (y is also given for statsmodels), compute h = 1/n + (x - mean)^2 / sum of squared
              deviations of x. Print h rounded to three decimals, whether it matches statsmodels' hat_matrix_diag
              (np.allclose), and the sum of h rounded to three decimals.''',
           solution='''
            import numpy as np
            import statsmodels.api as sm

            x = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 15.0])
            y = np.array([2.1, 3.9, 6.2, 8.1, 9.8, 31.0])
            h = 1 / len(x) + (x - x.mean()) ** 2 / np.sum((x - x.mean()) ** 2)
            hs = sm.OLS(y, sm.add_constant(x)).fit().get_influence().hat_matrix_diag
            print(np.round(h, 3), np.allclose(h, hs), round(h.sum(), 3))
            ''',
           expected='''
            [0.29  0.236 0.197 0.174 0.167 0.936] True 2.0
            ''',
           hint='Leverage depends only on x, not on y.',
           hints=['The leverages add up to the number of coefficients, 2 here.'],
           checks=['(x - x.mean()) ** 2', 'hat_matrix_diag'],
           starter='''
            import numpy as np
            import statsmodels.api as sm

            x = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 15.0])
            y = np.array([2.1, 3.9, 6.2, 8.1, 9.8, 31.0])
            ''',
           explanation='''The point at x = 15 has leverage 0.94: the fitted line must pass almost through it. Its y
              happens to follow the pattern, so it is not influential, but any error in it would move the whole
              line.'''),
        EX('ex2', 'Huber against least squares',
           'Fit both to data with one gross error.',
           '''Ten points lie exactly on y = 2x + 1, except that the last y has been recorded as 60. Fit LinearRegression and
              HuberRegressor (default settings) and print both slopes with three decimals in the format shown.''',
           solution='''
            import numpy as np
            from sklearn.linear_model import HuberRegressor, LinearRegression

            x = np.arange(1, 11, dtype=float)
            y = 2 * x + 1
            y[-1] = 60.0
            print(f"OLS slope {LinearRegression().fit(x[:, None], y).coef_[0]:.3f}, "
                  f"Huber slope {HuberRegressor().fit(x[:, None], y).coef_[0]:.3f}")
            ''',
           expected='''
            OLS slope 4.127, Huber slope 2.000
            ''',
           hint='Both estimators need a two-dimensional x: x[:, None].',
           hints=['The true slope is 2.'],
           checks=['HuberRegressor()', 'LinearRegression()'],
           starter='''
            import numpy as np
            from sklearn.linear_model import HuberRegressor, LinearRegression

            x = np.arange(1, 11, dtype=float)
            y = 2 * x + 1
            y[-1] = 60.0
            ''',
           explanation='''One bad value doubles the least-squares slope, because it sits at the end of the range where
              leverage is highest. Huber ignores it almost completely. The right fix is still to find out why the value
              is 60.'''),
        SUMMARY(
            'Outliers have large residuals; high-leverage points have unusual inputs; influential points change the fit.',
            'Leverage depends on x alone; Cook\'s distance combines residual and leverage.',
            'Rules of thumb flag a few percent of points even in clean data: they prompt a look, not a deletion.',
            'Fix errors, state exclusions, and report results with and without genuine influential points.',
            'Robust regression such as HuberRegressor limits the pull of gross errors.',
        ),
    ])

LESSONS = [L4, L5, L6]

QUIZ = quiz('rg-m2-quiz', 'Module 2 quiz: Checking the model', 'rg-m2', difficulty='Intermediate', minutes=12, questions=[
    Q('mcq', 'A residual-versus-fitted plot shows a clear U shape. What does it suggest?',
      ['Unequal variance', 'The model misses curvature in the relationship', 'Autocorrelation', 'Perfect fit'], 1,
      '''A systematic curve in the residuals means the model's shape is wrong; add a term that can bend.''',
      ('isl', 'Section 3.3.3, Non-linearity')),
    Q('true-false', 'True or false: a regression with R squared 0.93 must be correctly specified.',
      ['True', 'False'], 1,
      '''The curved example had the highest R squared of the three and the wrong shape.''',
      ('nist-eda', 'Model validation')),
    Q('scenario', 'Residuals spread out more as fitted values increase. Which response keeps the coefficients but fixes their uncertainty?',
      ['Drop the largest residuals', 'Use heteroscedasticity-robust (HC3) standard errors', 'Add more predictors', 'Use R squared instead'], 1,
      '''Robust standard errors stay valid under unequal variance; the coefficients themselves are unchanged.''',
      ('statsmodels-regression', 'Robust covariance')),
    Q('mcq', 'A Durbin-Watson statistic of 0.6 on time-ordered residuals indicates what?',
      ['No autocorrelation', 'Positive autocorrelation', 'Negative autocorrelation', 'Unequal variance'], 1,
      '''Values well below 2 mean consecutive residuals tend to be similar.''',
      ('statsmodels-regression', 'durbin_watson')),
    Q('math', 'A predictor has R_j squared = 0.9 when regressed on the other predictors. What is its VIF, and by what factor is its standard error inflated?',
      ['VIF 10, standard error about 3.2 times larger', 'VIF 0.9, no inflation', 'VIF 1.11, standard error about 1.05 times larger', 'VIF 9, standard error 9 times larger'], 0,
      '''VIF = 1/(1 - 0.9) = 10, and the standard error inflates by the square root, about 3.16.''',
      ('statsmodels-vif', 'variance_inflation_factor')),
    Q('scenario', 'Two predictors are correlated at 0.97. What happens to predictions for new data with the same relationship between them?',
      ['They become very unstable', 'They stay about as stable as with one predictor; it is the coefficients that are unstable',
       'They are always biased', 'They cannot be computed'], 1,
      '''The bootstrap in the lesson showed stable predictions and wildly unstable coefficients.''',
      ('isl', 'Section 3.3.3, Collinearity')),
    Q('find-the-bug', 'These VIFs all come out strangely. What is wrong?',
      ['VIF needs the target', 'The design matrix lacks the constant column', 'range should start at 0', 'VIF only works for two predictors'], 1,
      '''variance_inflation_factor expects the design matrix to include the constant; without it the auxiliary regressions have no intercept.''',
      ('statsmodels-vif', 'variance_inflation_factor'),
      code='''
        vifs = [variance_inflation_factor(X.values, i) for i in range(X.shape[1])]
        '''),
    Q('mcq', 'Which point is most likely to be influential?',
      ['A point with a large residual at an average x', 'A point with extreme x that lies on the fitted line',
       'A point with extreme x and a large residual', 'A point at the mean of x and y'], 2,
      '''Influence needs both leverage and a departure from the pattern.''',
      ('isl', 'Section 3.3.3, High-leverage points')),
    Q('scenario', '''An analyst removes all 22 points with Cook's distance above 4/n, refits, and reports the higher R squared.
       What is the problem?''',
      ['Nothing', 'Lenient thresholds flag a few percent of points even in clean data; deleting them to improve the fit biases the results',
       'Cook\'s distance cannot be computed for 442 points', 'R squared always falls after removal'], 1,
      '''Rules of thumb are prompts to investigate; removal needs a documented reason such as a data error.''',
      ('nist-outliers', 'Detection of outliers')),
    Q('multiple-answer', '''Which statements are true? (1) Leverage depends only on the predictor values. (2) Huber
       regression reduces the weight of points with large residuals. (3) Normality of y itself is a regression
       assumption. (4) Autocorrelated errors make naive standard errors too small.''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''The normality assumption concerns the errors, not y.''',
      ('isl', 'Section 3.3.3')),
])
