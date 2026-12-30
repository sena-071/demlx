"""Regression in Depth, module 1: least squares, multiple regression and metrics."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('rg-m1', 'Fitting and Measuring')

L1 = lesson(
    'rg-l1', 'Ordinary Least Squares', 'rg-m1',
    objectives=[
        'State the simple linear regression model and the least-squares criterion',
        'Compute the slope and intercept by hand and confirm them with scikit-learn and gradient descent',
        'Read standard errors, confidence intervals and p-values for coefficients from statsmodels',
        'Distinguish a confidence interval for the mean from a prediction interval for a new case, and avoid extrapolation',
    ],
    prerequisites=[
        'Mathematics for ML: derivatives, gradient descent and least squares',
        'Statistical Inference: confidence intervals and t-tests',
    ],
    references=[
        ('isl', 'Sections 3.1.1 to 3.1.3, Simple linear regression'),
        ('statsmodels-regression', 'Linear regression: OLS'),
        ('sklearn-linear', '1.1.1 Ordinary least squares'),
        ('openintro-ims', 'Chapter 7, Linear regression with a single predictor'),
    ],
    blocks=[
        P('''Linear regression is the oldest and still one of the most useful tools in machine learning. It predicts a
           number, a price, a demand, a yield, from one or more inputs, and it does so in a way you can inspect:
           every coefficient has a meaning, every prediction can be traced, every assumption can be checked. More
           flexible models often predict better, but they are judged against linear regression, and many of the ideas
           they rely on, residuals, regularisation, the bias-variance trade-off, are clearest here. This lesson fits a
           straight line by ordinary least squares, the method that gives the course its first module, and shows how to
           tell how much the fitted line can be trusted.'''),
        P('''The running example is synthetic: monthly rents for 80 flats in Nouakchott, in thousands of ouguiya, with
           floor areas from about 40 to 250 square metres. The data were generated with a true slope of 0.45 thousand
           ouguiya per square metre, so you can see how close least squares gets to the truth.'''),
        H('The model'),
        F(r'y_i = \beta_0 + \beta_1 x_i + \varepsilon_i',
          ('y_i, x_i', 'the target and the input for observation i'),
          (r'\beta_0, \beta_1', 'the intercept and the slope: unknown numbers to estimate'),
          (r'\varepsilon_i', 'the error: everything about y_i that the line does not explain')),
        P('''The model says that, on average, the target changes by beta_1 for each unit of x, and that individual
           observations scatter around that average line. Fitting the model means choosing estimates b_0 and b_1. For any
           choice, the residual of observation i is the vertical distance from the point to the line, the observed
           value minus the fitted value. Ordinary least squares chooses the line that makes the sum of squared residuals
           as small as possible.'''),
        F(r'(b_0, b_1) = \underset{\beta_0, \beta_1}{\arg\min} \sum_{i=1}^{n} (y_i - \beta_0 - \beta_1 x_i)^2',
          ('b_0, b_1', 'the least-squares estimates'),
          (r'y_i - \beta_0 - \beta_1 x_i', 'the residual of observation i for a candidate line')),
        P('''Why squares? Squaring makes every residual positive, so errors above and below the line cannot cancel. It
           punishes large errors more than small ones. It makes the criterion smooth, so calculus finds the minimum
           exactly. And, as Mathematics for ML showed, it is the maximum-likelihood criterion when the errors are
           normally distributed. The price is sensitivity to outliers, which module 2 examines.'''),
        H('What the error term contains'),
        P('''The error is not a mistake; it is everything about rent that floor area does not capture. Location, the
           age and condition of the building, whether the flat has air conditioning or a generator, how hard the
           landlord bargains, and plain chance all land in epsilon. Measurement error in rent also lands there. The
           model assumes these influences average out to zero at every floor area and do not change systematically
           with it. If they do, for example if large flats are mostly in expensive districts, then part of the
           district effect is credited to area, and the slope no longer describes area alone. Lesson 2 shows this
           happening and how adding the missing variable changes the coefficients.'''),
        H('The solution by hand'),
        P('''Setting the two partial derivatives of the criterion to zero gives a closed-form answer. The slope is the
           covariance of x and y divided by the variance of x, and the intercept places the line so that it passes
           through the point of means.'''),
        F(r'b_1 = \frac{\sum_{i}(x_i - \bar{x})(y_i - \bar{y})}{\sum_{i}(x_i - \bar{x})^2}, \qquad b_0 = \bar{y} - b_1 \bar{x}',
          (r'\bar{x}, \bar{y}', 'the means of x and y'),
          ('b_1', 'equivalently, cov(x, y) / var(x)')),
        CODE('python', '''
            import numpy as np
            from sklearn.linear_model import LinearRegression

            rng = np.random.default_rng(100)
            area = rng.uniform(40, 250, 80).round()                       # square metres
            rent = (15 + 0.45 * area + rng.normal(0, 12, 80)).round(1)    # thousand MRU per month, synthetic

            x_bar, y_bar = area.mean(), rent.mean()
            slope = np.sum((area - x_bar) * (rent - y_bar)) / np.sum((area - x_bar) ** 2)
            intercept = y_bar - slope * x_bar
            print(f"by hand: slope {slope:.4f}, intercept {intercept:.3f}")

            model = LinearRegression().fit(area[:, None], rent)
            print(f"sklearn: slope {model.coef_[0]:.4f}, intercept {model.intercept_:.3f}, "
                  f"R2 {model.score(area[:, None], rent):.3f}")
            ''', result='''
            by hand: slope 0.4586, intercept 14.426
            sklearn: slope 0.4586, intercept 14.426, R2 0.847
            ''', run=True, chain=True),
        P('''The hand calculation and scikit-learn agree. Each extra square metre adds about 0.46 thousand ouguiya, 459
           ouguiya, to the monthly rent, close to the true 0.45. The intercept, 14.4, is the predicted rent of a flat
           of zero square metres, which is not a meaningful quantity; it simply positions the line. R squared, 0.85,
           says the line accounts for 85% of the variation in rent; lesson 3 discusses it properly. Note that
           scikit-learn wants a two-dimensional input, one row per observation and one column per feature, hence
           area[:, None].'''),
        H('Slope, correlation and regression to the mean'),
        P('''In simple regression the slope and the correlation coefficient are two views of the same quantity: the
           slope equals r times the standard deviation of y divided by the standard deviation of x, and R squared is
           exactly r squared. Because r is less than 1 in absolute value, a flat that is two standard deviations above
           average in area is predicted to be less than two standard deviations above average in rent. Francis
           Galton noticed the same pattern in the heights of parents and children in the 1880s and called it
           regression towards the mean, which is where the word regression comes from. It is a statistical fact, not
           a force: extreme observations are partly extreme by chance, and the chance part does not repeat.'''),
        H('Two properties of the least-squares line'),
        CODE('python', '''
            residuals = rent - model.predict(area[:, None])
            print(f"residuals sum to zero: {abs(residuals.sum()) < 1e-9}")
            print(f"line passes through the means: {np.isclose(model.predict([[x_bar]])[0], y_bar)}")
            print(f"residual standard deviation {residuals.std(ddof=2):.2f}")
            ''', result='''
            residuals sum to zero: True
            line passes through the means: True
            residual standard deviation 11.16
            ''', run=True, chain=True),
        P('''With an intercept in the model, the residuals always sum to zero and the line always passes through the
           point of means. Both follow from setting the derivative with respect to the intercept to zero. The residual
           standard deviation, 11.2, estimates the spread of the errors around the line, close to the 12 used to
           simulate them. It divides by n - 2 because two parameters were estimated, the same logic as dividing by
           n - 1 for a sample variance.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            fig, ax = plt.subplots()
            fitted = model.predict(area[:, None])
            ax.vlines(area, fitted, rent, color="#9CA3AF", linewidth=1, label="residuals")
            ax.scatter(area, rent, s=16, zorder=3, label="flats")
            grid = np.array([[40], [250]])
            ax.plot(grid[:, 0], model.predict(grid), color="#D55E00", label="least-squares line")
            ax.set_xlabel("floor area (square metres)")
            ax.set_ylabel("monthly rent (thousand MRU)")
            ax.legend(loc="upper left")
            ''', result='', run=True, chain=True, figure='rg-ols-fit'),
        FIG('rg-ols-fit', 'A scatter plot of 80 flats, rent rising with floor area from about 30 at 40 square metres to about 130 at 250 square metres. An orange straight line runs through the middle of the cloud. Thin grey vertical segments connect each point to the line.',
            '''The least-squares line and its residuals, the vertical grey segments. Least squares chooses the line that
               makes the sum of the squared lengths of these segments as small as possible.'''),
        H('Gradient descent reaches the same line'),
        P('''Mathematics for ML minimised this same criterion by gradient descent. For a quick check, standardise the
           area so that gradient descent converges fast, run it, and convert the coefficients back to the original
           units.'''),
        CODE('python', '''
            z = (area - x_bar) / area.std()
            b0 = b1 = 0.0
            for _ in range(500):
                error = b0 + b1 * z - rent
                b0 -= 0.1 * 2 * error.mean()
                b1 -= 0.1 * 2 * (error * z).mean()
            print(f"gradient descent: slope {b1 / area.std():.4f}, intercept {b0 - b1 * x_bar / area.std():.3f}")
            ''', result='''
            gradient descent: slope 0.4586, intercept 14.426
            ''', run=True, chain=True),
        P('''Gradient descent arrives at the same slope and intercept. For linear regression the closed form is cheaper,
           and scikit-learn's LinearRegression uses a direct least-squares solver. scikit-learn's SGDRegressor uses
           stochastic gradient descent instead, which suits datasets too large to fit in memory; because it updates on
           one example at a time in random order, its answer lands close to, but not exactly on, the least-squares
           solution.'''),
        H('How precise are the coefficients?'),
        P('''A different sample of 80 flats would give a slightly different line. Statistical Inference taught you to
           measure that uncertainty with standard errors and confidence intervals, and statsmodels reports them for
           every coefficient. Under the standard assumptions, independent errors with constant spread, each
           coefficient divided by its standard error follows a t distribution, which gives a t statistic and a p-value
           for the null hypothesis that the true coefficient is zero.'''),
        CODE('python', '''
            import pandas as pd
            import statsmodels.api as sm

            ols = sm.OLS(rent, sm.add_constant(area)).fit()
            table = pd.DataFrame({"coef": ols.params, "std err": ols.bse, "t": ols.tvalues, "p": ols.pvalues,
                                  "ci low": ols.conf_int()[:, 0], "ci high": ols.conf_int()[:, 1]},
                                 index=["const", "area"])
            print(table.round(4).to_string())
            ''', result='''
                      coef  std err        t       p  ci low  ci high
            const  14.4258   3.5574   4.0551  0.0001  7.3435  21.5080
            area    0.4586   0.0221  20.7433  0.0000  0.4146   0.5026
            ''', run=True, chain=True),
        P('''The slope's 95% confidence interval runs from 0.415 to 0.503 thousand ouguiya per square metre, and it
           contains the true value, 0.45. The p-value for the slope is tiny, which only says that rent is clearly
           related to area, hardly a surprise. The interval is the useful output: it says how large the effect
           plausibly is. statsmodels' full summary, printed with ols.summary(), contains these numbers and more; the
           compact table above keeps only the columns you need most often.'''),
        H('Predicting a new flat: two kinds of interval'),
        P('''For a flat of 120 square metres there are two different questions. What is the average rent of all such
           flats? And what rent should one particular flat of that size expect? The first has a narrow confidence
           interval, because averages are estimated precisely. The second needs a prediction interval, which adds the
           scatter of individual flats around the line and is always wider.'''),
        CODE('python', '''
            frame = ols.get_prediction(np.array([[1, 120.0]])).summary_frame(alpha=0.05)
            print(frame[["mean", "mean_ci_lower", "mean_ci_upper", "obs_ci_lower", "obs_ci_upper"]].round(2).to_string(index=False))
            ''', result='''
             mean  mean_ci_lower  mean_ci_upper  obs_ci_lower  obs_ci_upper
            69.46          66.63          72.29         47.06         91.86
            ''', run=True, chain=True),
        P('''The average rent of 120 square-metre flats is estimated at 69.5 thousand ouguiya, with a confidence
           interval from 66.6 to 72.3. A single such flat, however, could plausibly rent for anything from 47 to 92.
           Quoting the narrow interval when a landlord asks what their own flat will fetch is a common and serious
           mistake. Prediction intervals from this formula assume normally distributed errors with constant spread,
           assumptions you will check in module 2.'''),
        H('Do not extrapolate'),
        P('''The data cover flats from 43 to 250 square metres. The line will happily predict the rent of a 1,000
           square-metre villa, 473 thousand ouguiya, but nothing in the data supports that number: very large
           properties are a different market, and the relationship may bend or break outside the observed range. A
           regression describes the data it was fitted on. Predictions far outside the range of the inputs are
           guesses dressed as calculations.'''),
        WARN('''A regression coefficient describes an association in the data, not the effect of an intervention.
                Adding a room to a flat will not necessarily raise its rent by the coefficient of rooms: flats with
                more rooms differ in many other ways. Lesson 2 shows how other variables change coefficients.'''),
        H('Reporting a simple regression'),
        P('''A useful report states the model, the estimate with its interval and units, the fit, the data and its
           limits, in plain words: "Across 80 flats in Nouakchott with floor areas from 43 to 250 square metres, each
           additional square metre was associated with 0.46 thousand ouguiya more monthly rent (95% CI 0.41 to 0.50).
           Floor area explained 85% of the variation in rent; the typical deviation from the line was 11 thousand
           ouguiya. The data are observational, so the slope describes the market, not the effect of enlarging a
           flat." Every number in that paragraph came from the code above, and every caveat is one the reader needs
           to use the result correctly.'''),
        H('Common mistakes'),
        LIST(
            'Interpreting the intercept when x = 0 is far outside the data.',
            'Quoting a confidence interval for the mean when a prediction interval for one case is needed.',
            'Predicting far outside the range of the training inputs.',
            'Treating a small p-value for the slope as evidence that the model is good or that the effect is large.',
            'Passing a one-dimensional array to scikit-learn, which expects one row per observation and one column per feature.',
        ),
        EX('ex1', 'Slope and intercept from the formula',
           'Fit a line by hand and check it with np.polyfit.',
           '''For the six points (x, y) given, compute the least-squares slope as the sum of products of deviations
              divided by the sum of squared deviations of x, and the intercept as mean(y) - slope × mean(x). Print both
              with four decimals, then np.polyfit(x, y, 1) rounded to four decimals.''',
           solution='''
            import numpy as np

            x = np.array([1, 2, 3, 4, 5, 6], dtype=float)
            y = np.array([3.1, 4.9, 7.2, 8.8, 11.1, 12.9])
            b1 = np.sum((x - x.mean()) * (y - y.mean())) / np.sum((x - x.mean()) ** 2)
            b0 = y.mean() - b1 * x.mean()
            print(f"slope {b1:.4f}, intercept {b0:.4f}")
            print("polyfit:", np.round(np.polyfit(x, y, 1), 4))
            ''',
           expected='''
            slope 1.9771, intercept 1.0800
            polyfit: [1.9771 1.08  ]
            ''',
           hint='Compute the deviations from the means first.',
           hints=['np.polyfit returns the slope first and the intercept second.'],
           checks=['(x - x.mean()) * (y - y.mean())', 'y.mean() - b1 * x.mean()', 'np.polyfit(x, y, 1)'],
           starter='''
            import numpy as np

            x = np.array([1, 2, 3, 4, 5, 6], dtype=float)
            y = np.array([3.1, 4.9, 7.2, 8.8, 11.1, 12.9])
            ''',
           explanation='''The formula and np.polyfit agree: the line is y = 1.08 + 1.977 x. Computing it once by hand
              shows that a least-squares slope is just a ratio of a covariance to a variance.'''),
        EX('ex2', 'Residuals and R squared',
           'Check the residual property and compute R squared.',
           '''Using the same data and the fitted slope and intercept, compute the residuals, print the absolute value of
              their sum with six decimals, and print R squared = 1 - (sum of squared residuals) / (total sum of squares
              about the mean of y) with four decimals, in the format shown.''',
           solution='''
            import numpy as np

            x = np.array([1, 2, 3, 4, 5, 6], dtype=float)
            y = np.array([3.1, 4.9, 7.2, 8.8, 11.1, 12.9])
            b1 = np.sum((x - x.mean()) * (y - y.mean())) / np.sum((x - x.mean()) ** 2)
            b0 = y.mean() - b1 * x.mean()
            res = y - (b0 + b1 * x)
            r2 = 1 - np.sum(res ** 2) / np.sum((y - y.mean()) ** 2)
            print(f"sum of residuals {abs(res.sum()):.6f}, R2 {r2:.4f}")
            ''',
           expected='''
            sum of residuals 0.000000, R2 0.9984
            ''',
           hint='The residual is the observed y minus the fitted value b0 + b1 x.',
           hints=['abs() avoids printing a tiny negative number such as -0.000000.'],
           checks=['y - (b0 + b1 * x)', 'np.sum((y - y.mean()) ** 2)'],
           starter='''
            import numpy as np

            x = np.array([1, 2, 3, 4, 5, 6], dtype=float)
            y = np.array([3.1, 4.9, 7.2, 8.8, 11.1, 12.9])
            ''',
           explanation='''The residuals cancel exactly, as they must with an intercept, and the line explains 99.8% of
              the variation. Such a high R squared is typical of small, clean, made-up data and rare in real data.'''),
        SUMMARY(
            'Ordinary least squares picks the line that minimises the sum of squared residuals.',
            'The slope is cov(x, y) / var(x); the line passes through the point of means and residuals sum to zero.',
            'Closed form, scikit-learn and gradient descent give the same answer.',
            'Standard errors and confidence intervals say how precisely each coefficient is estimated.',
            'A prediction interval for one case is much wider than a confidence interval for the mean; never extrapolate far beyond the data.',
        ),
    ])

L2 = lesson(
    'rg-l2', 'Multiple Regression and Interpreting Coefficients', 'rg-m1',
    objectives=[
        'Fit a multiple regression with statsmodels formulas and with a scikit-learn pipeline',
        'Interpret a coefficient as an association holding the other predictors constant',
        'Encode categorical predictors with dummy variables and interpret their coefficients against a reference level',
        'Test whether an interaction is supported, and explain why coefficients are not causal effects',
    ],
    prerequisites=[
        'Lesson 1 of this course: ordinary least squares',
        'Training Your First Model: one-hot encoding and pipelines',
    ],
    references=[
        ('isl', 'Section 3.2, Multiple linear regression, and 3.3.1, Qualitative predictors'),
        ('statsmodels-regression', 'Fitting models using R-style formulas'),
        ('sklearn-compose', 'ColumnTransformer for heterogeneous data'),
        ('sklearn-preprocessing', 'OneHotEncoder'),
    ],
    blocks=[
        P('''Rent depends on more than floor area. Location, age, the number of rooms and many other features matter,
           and they are related to each other: bigger houses have more rooms, some districts have newer buildings.
           Multiple regression includes several predictors at once, and with them comes the most misunderstood idea in
           applied statistics: what a coefficient means when other variables are in the model. This lesson fits
           multiple regressions on synthetic house prices for three districts of Nouakchott, shows how coefficients
           change when predictors are added, encodes districts as dummy variables, and tests an interaction.'''),
        H('The model'),
        F(r'y_i = \beta_0 + \beta_1 x_{i1} + \beta_2 x_{i2} + \dots + \beta_p x_{ip} + \varepsilon_i \qquad\Longleftrightarrow\qquad y = X\beta + \varepsilon',
          ('x_{ij}', 'the value of predictor j for observation i'),
          (r'\beta_j', 'the coefficient of predictor j'),
          ('X', 'the data matrix with a first column of ones for the intercept')),
        P('''The least-squares estimates solve the normal equations from Mathematics for ML, X transpose X b = X
           transpose y. Geometrically, the model is no longer a line but a flat surface in several dimensions, and
           least squares tilts it to pass as close as possible to all the points. The data below were generated with a
           price that rises by 9 thousand ouguiya per square metre and by 30 per room, falls by 12 per year of age, and
           carries a district premium of 400 for Ksar and 900 for Tevragh Zeina relative to Arafat.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            import statsmodels.formula.api as smf

            rng = np.random.default_rng(101)
            n = 300
            district = rng.choice(["Tevragh Zeina", "Ksar", "Arafat"], n, p=[0.3, 0.3, 0.4])
            area = rng.uniform(60, 300, n).round()
            rooms = np.clip(np.round(area / 45 + rng.normal(0, 0.8, n)), 1, 8)
            age = rng.uniform(0, 40, n).round()
            premium = pd.Series(district).map({"Tevragh Zeina": 900, "Ksar": 400, "Arafat": 0}).to_numpy()
            price = (500 + 9 * area + 30 * rooms - 12 * age + premium + rng.normal(0, 250, n)).round()  # thousand MRU
            houses = pd.DataFrame(dict(price=price, area=area, rooms=rooms, age=age, district=district))
            houses["district"] = pd.Categorical(houses["district"], categories=["Arafat", "Ksar", "Tevragh Zeina"])
            print(houses.head(4).to_string(index=False))
            print(f"correlation of area and rooms {houses[['area', 'rooms']].corr().iloc[0, 1]:.2f}")
            ''', result='''
             price  area  rooms  age district
            2058.0 228.0    6.0 39.0   Arafat
            2766.0 213.0    5.0 17.0     Ksar
            1323.0 135.0    3.0 34.0   Arafat
            1655.0 127.0    2.0 39.0     Ksar
            correlation of area and rooms 0.87
            ''', run=True, chain=True),
        H('Holding other variables constant'),
        CODE('python', '''
            alone = smf.ols("price ~ rooms", houses).fit()
            several = smf.ols("price ~ area + rooms + age", houses).fit()
            print(f"rooms alone: coefficient {alone.params['rooms']:.1f}, R2 {alone.rsquared:.3f}")
            print(pd.DataFrame({"coef": several.params, "ci low": several.conf_int()[0],
                                "ci high": several.conf_int()[1]}).round(2).to_string())
            print(f"R2 {several.rsquared:.3f}")
            ''', result='''
            rooms alone: coefficient 355.2, R2 0.519
                          coef  ci low  ci high
            Intercept  1022.92  850.81  1195.03
            area          9.37    7.88    10.85
            rooms        10.82  -50.17    71.81
            age         -16.86  -21.37   -12.35
            R2 0.711
            ''', run=True, chain=True),
        P('''On its own, each extra room is associated with 355 thousand ouguiya more. With area in the model, the
           coefficient of rooms drops to 11, with an interval from -50 to 72. Both numbers are correct answers to
           different questions. The first compares houses with more rooms to houses with fewer, and houses with more
           rooms are also much bigger: the 355 mostly reflects area. The second compares houses of the same area and
           age that differ in rooms, which is a much smaller effect and, because rooms and area are so strongly
           correlated (0.87), a poorly estimated one. In multiple regression, a coefficient is the expected change in
           the target for a one-unit change in that predictor, holding the other predictors in the model constant.'''),
        P('''Notice also that the age interval, from -21 to -12, does not quite contain the true value of -12. The
           district premiums are missing from this model, and their large effect is lumped into the error, which makes
           every estimate noisier. With 95% intervals, about one in twenty misses the truth even in a correct model;
           an incomplete model makes misses more likely.'''),
        H('Omitted variable bias'),
        P('''The age coefficient above, -16.9, is further from the truth than the full model's will be. When a variable
           that affects the target is left out, its effect is absorbed by any included predictor that is correlated
           with it. The size of the distortion is roughly the omitted variable's effect multiplied by how strongly it
           is associated with the included predictor. If, say, older houses were concentrated in the cheaper district,
           leaving district out would make age look more harmful than it is, because age would carry part of the
           district discount. In this simulation district was assigned independently of age, so leaving it out mainly
           adds noise rather than bias; in real housing data such independence is rare. Omitted variable bias is the
           main reason why coefficients from observational data should be read with caution.'''),
        H('Categorical predictors'),
        P('''District is a category, not a number. Regression handles it with dummy variables: one indicator column per
           category except a reference category, here Arafat, whose effect is absorbed into the intercept. Each dummy
           coefficient is the expected difference from the reference district, holding the other predictors constant.
           In a statsmodels formula, a categorical column is encoded automatically; the order of the pandas categories
           decides the reference level.'''),
        CODE('python', '''
            full = smf.ols("price ~ area + rooms + age + district", houses).fit()
            print(pd.DataFrame({"coef": full.params, "ci low": full.conf_int()[0],
                                "ci high": full.conf_int()[1]}).round(1).to_string())
            print(f"R2 {full.rsquared:.3f}")
            ''', result='''
                                        coef  ci low  ci high
            Intercept                  507.4   402.9    611.9
            district[T.Ksar]           427.4   357.0    497.8
            district[T.Tevragh Zeina]  942.1   870.4   1013.8
            area                         9.2     8.3     10.0
            rooms                       26.1    -7.9     60.2
            age                        -12.9   -15.4    -10.4
            R2 0.912
            ''', run=True, chain=True),
        P('''A house in Tevragh Zeina is expected to cost about 942 thousand ouguiya more than an otherwise similar house
           in Arafat, and one in Ksar about 427 more, both close to the true premiums. Adding district raised R squared
           from 0.71 to 0.91, and every interval became narrower, because less of the variation is left in the error.
           The rooms coefficient, 26, is now close to the true 30, but its interval still spans zero: the data cannot
           separate rooms from area precisely. Module 2 returns to this problem, called multicollinearity.'''),
        WARN('''Never include a dummy for every category together with an intercept. The dummies would add up to the
                intercept column, the normal equations would have no unique solution, and software would either fail
                or silently drop a column. This is the dummy variable trap.'''),
        H('Reading a regression table aloud'),
        P('''A good test of understanding is to read each row as a sentence. Intercept, 507: the predicted price of a
           house in Arafat with zero area, zero rooms and age zero, which is a mathematical anchor rather than a real
           house. Area, 9.2: among houses in the same district with the same number of rooms and the same age, each
           extra square metre is associated with about 9.2 thousand ouguiya more. Age, -12.9: each extra year, with
           the other variables fixed, is associated with about 12.9 thousand less. District, Tevragh Zeina, 942: an
           otherwise identical house in Tevragh Zeina is expected to cost about 942 thousand more than in Arafat. If
           you cannot say a row in a sentence like these, you are not ready to report it.'''),
        H('Comparing coefficients across predictors'),
        P('''Raw coefficients cannot be compared to decide which predictor matters most, because they are in different
           units: 9.2 per square metre and -12.9 per year are not comparable numbers. Standardising every numeric
           predictor to mean 0 and standard deviation 1 makes each coefficient the change for a one-standard-deviation
           change in the predictor. On these data that gives about 666 for area, 19 for rooms and -198 for age, which
           says that area varies over a range that matters far more than age does. Standardised coefficients inherit
           every problem of the raw ones, though: with correlated predictors such as area and rooms they are just as
           unstable, and they depend on how spread out each predictor happens to be in this sample.'''),
        H('The same model in scikit-learn'),
        P('''For prediction pipelines, scikit-learn fits the same model. A ColumnTransformer one-hot encodes the
           district, dropping the first category to match the reference coding, and passes the numeric columns
           through.'''),
        CODE('python', '''
            from sklearn.compose import ColumnTransformer
            from sklearn.linear_model import LinearRegression
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import OneHotEncoder

            encode = ColumnTransformer(
                [("district", OneHotEncoder(categories=[["Arafat", "Ksar", "Tevragh Zeina"]], drop="first"), ["district"])],
                remainder="passthrough")
            pipe = make_pipeline(encode, LinearRegression())
            pipe.fit(houses[["area", "rooms", "age", "district"]], houses["price"])
            names = [name.split("__")[1] for name in pipe[0].get_feature_names_out()]
            print(dict(zip(names, pipe[1].coef_.round(1).tolist())), round(float(pipe[1].intercept_), 1))
            ''', result='''
            {'district_Ksar': 427.4, 'district_Tevragh Zeina': 942.1, 'area': 9.2, 'rooms': 26.1, 'age': -12.9} 507.4
            ''', run=True, chain=True),
        P('''The coefficients match statsmodels exactly. Use statsmodels when you want inference, standard errors and
           intervals; use scikit-learn when the model is one step in a pipeline that must be cross-validated and
           deployed. For prediction-only pipelines it is also common to keep every category (no drop) and add
           regularisation, which module 3 covers.'''),
        H('Interactions'),
        P('''The model so far assumes that an extra square metre adds the same amount in every district. An interaction
           term lets the slope of area differ by district. In a formula, area * district adds the main effects and
           their products.'''),
        CODE('python', '''
            inter = smf.ols("price ~ area * district + rooms + age", houses).fit()
            terms = [t for t in inter.params.index if ":" in t]
            print(pd.DataFrame({"coef": inter.params[terms], "p": inter.pvalues[terms]}).round(3).to_string())
            ''', result='''
                                             coef      p
            area:district[T.Ksar]           0.222  0.656
            area:district[T.Tevragh Zeina] -0.601  0.248
            ''', run=True, chain=True),
        P('''The interaction coefficients are small and their p-values large: the data give no evidence that the price
           per square metre differs by district, which is correct, because the simulation used the same slope
           everywhere. Adding terms that the data do not support makes a model harder to interpret and its predictions
           noisier. Include an interaction when you have a reason to expect one, for instance land being far more
           expensive in one district, and keep it when the data support it.'''),
        H('Predicting with intervals'),
        CODE('python', '''
            new = pd.DataFrame(dict(area=[150], rooms=[3], age=[10], district=["Ksar"]))
            frame = full.get_prediction(new).summary_frame()
            print(frame[["mean", "mean_ci_lower", "mean_ci_upper", "obs_ci_lower", "obs_ci_upper"]].round(0).to_string(index=False))
            ''', result='''
              mean  mean_ci_lower  mean_ci_upper  obs_ci_lower  obs_ci_upper
            2257.0         2195.0         2318.0        1747.0        2766.0
            ''', run=True, chain=True),
        P('''A 150 square-metre, three-room, ten-year-old house in Ksar is predicted at about 2.26 million ouguiya, with a
           prediction interval from 1.75 to 2.77 million for an individual house. As in lesson 1, the confidence
           interval for the average of such houses is much narrower.'''),
        H('How many predictors can the data support?'),
        P('''Each coefficient is estimated from the same finite data, and the more coefficients a model has, the less
           information is available for each. A widely used rule of thumb asks for at least 10 to 20 observations per
           estimated coefficient for stable estimates; with 300 houses, a few dozen terms is the practical ceiling,
           and far fewer if the predictors are correlated. Every dummy and every interaction counts as a coefficient,
           so a categorical variable with 50 levels is expensive. When the number of candidate predictors approaches
           the number of observations, ordinary least squares overfits badly, and the regularised methods of module 3
           become necessary.'''),
        H('Coefficients are not causal effects'),
        P('''It is tempting to read a coefficient as "what would happen if we changed x". That reading is justified only
           if every common cause of x and y is in the model and the relationship is correctly specified, which
           observational data almost never guarantee. The rooms example showed how much a coefficient changes when a
           related variable enters. A variable that is left out but affects both a predictor and the target, such as
           building quality, biases the coefficient of that predictor. Use multiple regression to describe and
           predict; claim causal effects only with randomised experiments or with careful causal designs whose
           assumptions you state.'''),
        H('Common mistakes'),
        LIST(
            'Reading a coefficient without saying which other variables are held constant.',
            'Comparing raw coefficients of predictors measured in different units as if they were importances.',
            'Falling into the dummy variable trap by keeping every category alongside an intercept.',
            'Adding interactions and polynomial terms without a reason or without evidence.',
            'Treating coefficients from observational data as the effects of interventions.',
        ),
        EX('ex1', 'Fit and read a multiple regression',
           'Use a statsmodels formula.',
           '''The starter builds a synthetic dataset of 100 homes with area, age and price. Fit price ~ area + age with
              smf.ols, print the coefficients rounded to two decimals with to_string(), then print the 95% confidence
              interval for age in the format shown.''',
           solution='''
            import numpy as np
            import pandas as pd
            import statsmodels.formula.api as smf

            rng = np.random.default_rng(5)
            n = 100
            homes = pd.DataFrame({"area": rng.uniform(50, 250, n).round(), "age": rng.uniform(0, 30, n).round()})
            homes["price"] = (300 + 8 * homes.area - 10 * homes.age + rng.normal(0, 100, n)).round()
            fit = smf.ols("price ~ area + age", homes).fit()
            print(fit.params.round(2).to_string())
            lo, hi = fit.conf_int().loc["age"]
            print(f"age 95% CI [{lo:.2f}, {hi:.2f}]")
            ''',
           expected='''
            Intercept    313.41
            area           7.79
            age           -8.60
            age 95% CI [-10.96, -6.24]
            ''',
           hint='fit.conf_int() returns a DataFrame with one row per coefficient.',
           hints=['.loc["age"] selects the row for age; it has two values, the lower and upper limits.'],
           checks=['smf.ols("price ~ area + age", homes)', 'conf_int()'],
           starter='''
            import numpy as np
            import pandas as pd
            import statsmodels.formula.api as smf

            rng = np.random.default_rng(5)
            n = 100
            homes = pd.DataFrame({"area": rng.uniform(50, 250, n).round(), "age": rng.uniform(0, 30, n).round()})
            homes["price"] = (300 + 8 * homes.area - 10 * homes.age + rng.normal(0, 100, n)).round()
            ''',
           explanation='''Holding area constant, each year of age is associated with a price about 8.6 lower, and the
              interval, -11.0 to -6.2, contains the true -10. Area and age were generated independently here, so the
              coefficients are estimated precisely.'''),
        EX('ex2', 'Dummy variables by hand',
           'Encode a category and fit with scikit-learn.',
           '''For the six cars given, create dummies for fuel with pd.get_dummies(..., drop_first=True, dtype=float) on
              the columns age and fuel, fit LinearRegression, and print the column names, the coefficients rounded to
              three decimals and the intercept rounded to three decimals.''',
           solution='''
            import numpy as np
            import pandas as pd
            from sklearn.linear_model import LinearRegression

            cars = pd.DataFrame({"price": [9.5, 7.2, 12.1, 8.0, 10.4, 6.9], "age": [3, 6, 2, 5, 4, 7],
                                 "fuel": ["diesel", "petrol", "diesel", "petrol", "diesel", "petrol"]})
            X = pd.get_dummies(cars[["age", "fuel"]], drop_first=True, dtype=float)
            lr = LinearRegression().fit(X, cars.price)
            print(list(X.columns), np.round(lr.coef_, 3), round(lr.intercept_, 3))
            ''',
           expected='''
            ['age', 'fuel_petrol'] [-0.7 -1.2] 12.767
            ''',
           hint='drop_first=True keeps one dummy for a two-category column.',
           hints=['diesel comes first alphabetically, so it becomes the reference category.'],
           checks=['pd.get_dummies', 'drop_first=True', 'LinearRegression()'],
           starter='''
            import numpy as np
            import pandas as pd
            from sklearn.linear_model import LinearRegression

            cars = pd.DataFrame({"price": [9.5, 7.2, 12.1, 8.0, 10.4, 6.9], "age": [3, 6, 2, 5, 4, 7],
                                 "fuel": ["diesel", "petrol", "diesel", "petrol", "diesel", "petrol"]})
            ''',
           explanation='''Holding age constant, a petrol car is predicted 1.2 cheaper than a diesel car, and each year of
              age lowers the price by 0.7. With six cars these numbers are illustrations, not estimates to rely on.'''),
        SUMMARY(
            'A multiple regression coefficient is an association holding the other predictors in the model constant.',
            'Coefficients change when correlated predictors enter; both versions answer different questions.',
            'Categorical predictors become dummy variables measured against a reference level.',
            'Interactions let one predictor\'s slope depend on another; include them for a reason and keep them only with evidence.',
            'Coefficients from observational data are not causal effects.',
        ),
    ])

L3 = lesson(
    'rg-l3', 'Regression Metrics', 'rg-m1',
    objectives=[
        'Compute MAE, MSE, RMSE, R squared, adjusted R squared and MAPE by hand and with scikit-learn',
        'Compare every model with a simple baseline before trusting its metrics',
        'Explain how outliers, small targets and extra features affect each metric',
        'Choose a metric that matches the decision the model supports, and estimate it with cross-validation',
    ],
    prerequisites=[
        'Lessons 1 and 2 of this course',
        'Training Your First Model: train-test splits and cross-validation',
    ],
    references=[
        ('sklearn-metrics', '3.4.6 Regression metrics'),
        ('isl', 'Section 3.1.3, Assessing the accuracy of the model, and 6.1.3, Choosing the optimal model'),
        ('sklearn-toy', 'Diabetes dataset'),
        ('sklearn-cv', '3.1 Cross-validation'),
    ],
    blocks=[
        P('''A regression model produces numbers, and every number it produces is somewhat wrong. Metrics summarise how
           wrong, but each summarises in a different way, and the choice matters: a model that wins on one metric can
           lose on another. This lesson defines the common metrics, computes them on a real dataset, and shows the
           situations in which each misleads. The dataset is scikit-learn's bundled diabetes data: ten baseline
           measurements, such as age, body mass index and blood pressure, for 442 patients, and a measure of disease
           progression one year later, ranging from 25 to 346.'''),
        H('The definitions'),
        F(r'\mathrm{MAE} = \frac{1}{n}\sum_{i}\lvert y_i - \hat{y}_i\rvert, \qquad \mathrm{RMSE} = \sqrt{\frac{1}{n}\sum_{i}(y_i - \hat{y}_i)^2}',
          (r'\hat{y}_i', 'the prediction for observation i'),
          ('MAE', 'mean absolute error: the typical size of an error, in the units of y'),
          ('RMSE', 'root mean squared error: also in the units of y, but weighting large errors more')),
        F(r'R^2 = 1 - \frac{\sum_{i}(y_i - \hat{y}_i)^2}{\sum_{i}(y_i - \bar{y})^2}, \qquad \bar{R}^2 = 1 - (1 - R^2)\frac{n-1}{n-p-1}',
          ('R^2', 'the share of the variance of y explained, compared with always predicting the mean'),
          (r'\bar{R}^2', 'adjusted R squared, which penalises the number of predictors p'),
          ('n', 'the number of observations')),
        P('''MSE, the mean squared error, is RMSE without the square root; it is what least squares minimises, but its
           units are squared, so RMSE is easier to report. MAPE, the mean absolute percentage error, divides each error
           by the true value and averages, which gives a unit-free percentage but misbehaves near zero, as you will see.
           R squared compares the model's squared error with that of the simplest possible model, a constant equal to
           the mean: 0 means no better than the mean, 1 means perfect.'''),
        H('Always start with a baseline'),
        CODE('python', '''
            import numpy as np
            from sklearn.datasets import load_diabetes
            from sklearn.dummy import DummyRegressor
            from sklearn.linear_model import LinearRegression
            from sklearn.metrics import (mean_absolute_error, mean_absolute_percentage_error, r2_score,
                                         root_mean_squared_error)
            from sklearn.model_selection import train_test_split

            X, y = load_diabetes(return_X_y=True, as_frame=True)
            X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0)
            for name, model in [("mean baseline", DummyRegressor()), ("linear regression", LinearRegression())]:
                p = model.fit(X_tr, y_tr).predict(X_te)
                r2 = round(r2_score(y_te, p), 3) + 0.0
                print(f"{name:<18} MAE {mean_absolute_error(y_te, p):5.1f}  RMSE {root_mean_squared_error(y_te, p):5.1f}  "
                      f"R2 {r2:6.3f}  MAPE {mean_absolute_percentage_error(y_te, p):.3f}")
            ''', result='''
            mean baseline      MAE  58.3  RMSE  70.5  R2  0.000  MAPE 0.526
            linear regression  MAE  45.1  RMSE  56.4  R2  0.359  MAPE 0.380
            ''', run=True, chain=True),
        P('''The baseline predicts the training mean for every patient. Linear regression cuts the typical error from 58
           to 45 points and explains about 36% of the variance on the test set. Is that good? On its own the number
           cannot say; against the baseline it is a clear but modest improvement, which is honest for a hard medical
           prediction from ten measurements. Reporting a metric without a baseline invites readers to imagine that an
           RMSE of 56 is either excellent or terrible.'''),
        CODE('python', '''
            p = LinearRegression().fit(X_tr, y_tr).predict(X_te)
            e = y_te - p
            mae = np.mean(np.abs(e))
            rmse = np.sqrt(np.mean(e ** 2))
            r2 = 1 - np.sum(e ** 2) / np.sum((y_te - y_te.mean()) ** 2)
            print(f"by hand: MAE {mae:.1f}, RMSE {rmse:.1f}, R2 {r2:.3f}")
            ''', result='''
            by hand: MAE 45.1, RMSE 56.4, R2 0.359
            ''', run=True, chain=True),
        P('''The formulas reproduce scikit-learn's numbers. One subtlety: the test-set R squared uses the mean of the
           test targets in its denominator. That is the convention scikit-learn follows, and it means R squared on a
           test set compares the model with a constant it could not have known in advance.'''),
        H('Errors in context'),
        P('''An RMSE of 56 means little until it is set against the scale of the target. The diabetes progression
           measure has a standard deviation of about 77 and ranges from 25 to 346, so the model's typical error is
           still a large fraction of the natural variation, which is what an R squared of 0.36 also says. For
           communication, it often helps to express errors relative to something the audience knows: the error as a
           share of the typical value, the share of predictions within an acceptable band, or the error of the current
           method the model would replace. A forecast of hospital admissions with an MAE of three patients a day is
           excellent for a ward of 20 beds and useless for a ward of five.'''),
        H('Large errors: RMSE versus MAE'),
        CODE('python', '''
            errors = e.to_numpy()
            worse = errors.copy()
            worse[np.argmax(np.abs(worse))] *= 4            # make the single largest error four times larger
            print(f"MAE {np.mean(np.abs(errors)):.1f} -> {np.mean(np.abs(worse)):.1f}, "
                  f"RMSE {np.sqrt(np.mean(errors ** 2)):.1f} -> {np.sqrt(np.mean(worse ** 2)):.1f}")
            ''', result='''
            MAE 45.1 -> 49.5, RMSE 56.4 -> 82.1
            ''', run=True, chain=True),
        P('''Changing one error out of 111 raises MAE by 10% but RMSE by 46%. Squaring gives large errors great weight.
           That is the right behaviour when large errors are disproportionately costly, for instance underestimating
           the load on an electricity grid, and the wrong behaviour when a few targets are recording mistakes. RMSE is
           always at least as large as MAE; a big gap between them is itself a sign that a few errors are much larger
           than the rest.'''),
        H('R squared can be negative'),
        P('''On training data with an intercept, R squared lies between 0 and 1. On new data it can be negative, which
           means the model does worse than predicting the mean. A constant prediction 60 points too high gives
           R squared = -0.705 on this test set. Negative test R squared is a strong sign of overfitting, leakage
           between training and test data gone wrong in reverse, or a mismatch between the training and test
           populations.'''),
        H('Adjusted R squared and its limits'),
        P('''On training data, adding any predictor, even pure noise, can only raise R squared, because least squares can
           always use a new column to fit the training data a little better. Adjusted R squared subtracts a penalty for
           each predictor. Does it protect you? Add random noise columns to the diabetes data and see.'''),
        CODE('python', '''
            def adjusted_r2(r2, n, p):
                return 1 - (1 - r2) * (n - 1) / (n - p - 1)

            rng = np.random.default_rng(0)
            n_tr = len(y_tr)
            for k in [0, 10, 40]:
                noise_tr, noise_te = rng.normal(size=(n_tr, k)), rng.normal(size=(len(y_te), k))
                A_tr = np.column_stack([X_tr.to_numpy(), noise_tr])
                A_te = np.column_stack([X_te.to_numpy(), noise_te])
                m = LinearRegression().fit(A_tr, y_tr)
                r2_tr = m.score(A_tr, y_tr)
                print(f"{k:>2} noise columns: train R2 {r2_tr:.3f}, adjusted {adjusted_r2(r2_tr, n_tr, A_tr.shape[1]):.3f}, "
                      f"test R2 {m.score(A_te, y_te):.3f}")
            ''', result='''
             0 noise columns: train R2 0.555, adjusted 0.542, test R2 0.359
            10 noise columns: train R2 0.574, adjusted 0.547, test R2 0.366
            40 noise columns: train R2 0.625, adjusted 0.558, test R2 0.241
            ''', run=True, chain=True),
        P('''Training R squared climbs from 0.555 to 0.625 as useless columns are added. Adjusted R squared climbs too,
           only more slowly. The test set tells the truth: with 40 noise columns, test R squared falls from 0.36 to
           0.24. Adjusted R squared corrects for the number of predictors under assumptions that do not cover
           searching through many candidate columns, so it is a weak guard. Held-out data, a test set or
           cross-validation, is the reliable check.'''),
        H('One number hides the pattern'),
        P('''Two models with the same RMSE can fail in completely different ways. One may be slightly wrong everywhere;
           the other may be excellent for most patients and badly wrong for a small group, for instance the patients
           with the most advanced disease, who may matter most. A single metric cannot show this. Always look at the
           residuals as well, plotted against the prediction and against important variables, and compute the metric
           separately for groups the decision cares about: regions, age bands, product lines. A model whose error is
           twice as large in one district as in another may be unacceptable even if its overall RMSE is the best on
           offer, and an overall metric is dominated by the largest groups in the data.'''),
        H('A metric has uncertainty too'),
        P('''A test set is a sample, so a metric computed on it is an estimate with its own sampling error. The bootstrap
           from Statistical Inference gives an interval: resample the test cases with replacement, recompute the
           metric, and take the middle 95% of the results.'''),
        CODE('python', '''
            boot = np.random.default_rng(1)
            errors_arr = e.to_numpy()
            boot_rmse = [np.sqrt(np.mean(boot.choice(errors_arr, len(errors_arr)) ** 2)) for _ in range(2000)]
            print(f"test RMSE {np.sqrt(np.mean(errors_arr ** 2)):.1f}, bootstrap 95% interval "
                  f"[{np.percentile(boot_rmse, 2.5):.1f}, {np.percentile(boot_rmse, 97.5):.1f}]")
            ''', result='''
            test RMSE 56.4, bootstrap 95% interval [48.7, 64.1]
            ''', run=True, chain=True),
        P('''With 111 test patients the interval runs from about 49 to 64, fifteen points of RMSE. Two models whose test RMSEs differ by
           one or two points cannot be told apart on this test set. When comparing two models, bootstrap the
           difference in their errors on the same resampled cases, which is far more precise than comparing two
           separate intervals, for the same reason that paired tests beat unpaired ones.'''),
        H('MAPE and small targets'),
        P('''Percentage errors are easy to explain to non-specialists, but they explode when true values are small. For
           true values 2, 100 and 200 and predictions 4, 110 and 190, the errors of 2, 10 and 10 become 100%, 10% and 5%,
           and the MAPE of 38% is dominated by the smallest case. MAPE is undefined when a true value is zero, and it
           penalises over-prediction and under-prediction differently. Use it only when targets are well away from
           zero, such as monthly sales of established products.'''),
        H('The loss you train with and the metric you report'),
        P('''The loss a model minimises during training and the metric you report need not be the same. Ordinary least
           squares minimises squared error because it is smooth and has a closed-form solution, yet you may report MAE
           because stakeholders understand it better. What matters is consistency where it counts: when you tune
           hyperparameters or choose between models, select on the metric that reflects the decision, not on whatever
           the library uses by default. If late deliveries cost in proportion to the minutes of delay, select models on
           MAE; if a single very late delivery loses a customer, RMSE or the share of large errors is closer to the
           truth. A model chosen on the wrong metric can be the best model for a question nobody asked.'''),
        H('Choosing a metric for the decision'),
        TABLE(['Situation', 'Suitable metric', 'Why'], [
            ['Cost of an error grows with its size, roughly linearly', 'MAE', 'average error in the units of the target'],
            ['Large errors are especially harmful', 'RMSE', 'weights large errors heavily'],
            ['Explaining how much variation a model captures', 'R squared, on held-out data', 'relative to predicting the mean'],
            ['Targets on very different scales, all well above zero', 'MAPE or a log-scale error', 'unit-free'],
            ['Under- and over-prediction cost differently', 'a custom cost, or quantile loss', 'matches the real asymmetry'],
        ]),
        P('''Whatever the metric, report it on data the model did not see during training, next to a baseline, and with
           an idea of its uncertainty. Cross-validation gives all three: it averages the metric over several held-out
           folds and shows how much it varies.'''),
        CODE('python', '''
            from sklearn.model_selection import KFold, cross_val_score

            cv = KFold(5, shuffle=True, random_state=0)
            rmse_folds = -cross_val_score(LinearRegression(), X, y, cv=cv, scoring="neg_root_mean_squared_error")
            print(np.round(rmse_folds, 1), f"mean {rmse_folds.mean():.1f}, sd {rmse_folds.std():.1f}")
            ''', result='''
            [58.5 53.8 54.4 53.4 52.5] mean 54.5, sd 2.1
            ''', run=True, chain=True),
        P('''Across five folds, RMSE ranges from 52.5 to 58.5. A single train-test split could have reported any of
           these, so a difference of one or two points between two models on one split means little. scikit-learn's
           scorers follow a "greater is better" convention, which is why error metrics are returned negated and the
           code flips the sign.'''),
        H('Common mistakes'),
        LIST(
            'Reporting a metric without a baseline.',
            'Quoting training R squared as if it described performance on new data.',
            'Trusting adjusted R squared to protect against adding many candidate predictors.',
            'Using MAPE when some true values are near zero.',
            'Declaring a winner from a difference smaller than the variation between cross-validation folds.',
        ),
        EX('ex1', 'Three metrics by hand',
           'Compute MAE, RMSE and R squared and check them against scikit-learn.',
           '''For the true values yt and predictions yp, compute MAE, RMSE and R squared from their formulas and print them
              with three decimals, then print the same three numbers from mean_absolute_error, root_mean_squared_error and
              r2_score, in the format shown.''',
           solution='''
            import numpy as np
            from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error

            yt = np.array([12.0, 15.0, 9.0, 20.0, 14.0])
            yp = np.array([11.0, 17.0, 10.0, 16.0, 14.5])
            e = yt - yp
            print(f"MAE {np.mean(np.abs(e)):.3f}, RMSE {np.sqrt(np.mean(e ** 2)):.3f}, "
                  f"R2 {1 - np.sum(e ** 2) / np.sum((yt - yt.mean()) ** 2):.3f}")
            print(f"sklearn: {mean_absolute_error(yt, yp):.3f} {root_mean_squared_error(yt, yp):.3f} {r2_score(yt, yp):.3f}")
            ''',
           expected='''
            MAE 1.700, RMSE 2.110, R2 0.663
            sklearn: 1.700 2.110 0.663
            ''',
           hint='The errors are 1, -2, -1, 4 and -0.5.',
           hints=['R squared divides the sum of squared errors by the sum of squared deviations of yt from its mean.'],
           checks=['np.mean(np.abs(e))', 'np.sqrt(np.mean(e ** 2))', 'r2_score(yt, yp)'],
           starter='''
            import numpy as np
            from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error

            yt = np.array([12.0, 15.0, 9.0, 20.0, 14.0])
            yp = np.array([11.0, 17.0, 10.0, 16.0, 14.5])
            ''',
           explanation='''The single error of 4 makes RMSE, 2.11, noticeably larger than MAE, 1.70. R squared says the
              predictions capture about two thirds of the variation around the mean.'''),
        EX('ex2', 'Adjusted R squared',
           'Write the formula and see how n and p change the penalty.',
           '''Write adjusted_r2(r2, n, p) = 1 - (1 - r2)(n - 1)/(n - p - 1). Print, with four decimals and separated by
              spaces, the adjusted value for R squared = 0.80 with (n, p) = (50, 3), (50, 20) and (500, 20).''',
           solution='''
            def adjusted_r2(r2, n, p):
                return 1 - (1 - r2) * (n - 1) / (n - p - 1)

            print(f"{adjusted_r2(0.80, 50, 3):.4f} {adjusted_r2(0.80, 50, 20):.4f} {adjusted_r2(0.80, 500, 20):.4f}")
            ''',
           expected='''
            0.7870 0.6621 0.7916
            ''',
           hint='The penalty factor (n - 1)/(n - p - 1) grows as p approaches n.',
           hints=['With n = 500, twenty predictors cost very little.'],
           checks=['(n - 1) / (n - p - 1)'],
           starter='''
            def adjusted_r2(r2, n, p):
                ...
            ''',
           explanation='''Twenty predictors on 50 observations cut 0.80 to 0.66; on 500 observations they barely matter.
              The penalty reflects the ratio of predictors to observations, not the number of predictors alone.'''),
        SUMMARY(
            'MAE is the typical error; RMSE weights large errors more; both are in the units of the target.',
            'R squared compares the model with predicting the mean and can be negative on new data.',
            'Always compare with a baseline, on held-out data, and look at the variation across folds.',
            'Adjusted R squared is a weak guard against extra predictors; held-out evaluation is the real one.',
            'MAPE breaks down near zero; choose the metric that matches the cost of errors in the decision.',
        ),
    ])

LESSONS = [L1, L2, L3]

QUIZ = quiz('rg-m1-quiz', 'Module 1 quiz: Fitting and measuring', 'rg-m1', difficulty='Intermediate', minutes=12, questions=[
    Q('mcq', 'What does ordinary least squares minimise?',
      ['The sum of absolute residuals', 'The sum of squared residuals', 'The largest residual', 'The number of misclassified points'],
      1, '''OLS chooses the coefficients that minimise the sum of squared vertical distances to the line.''',
      ('isl', 'Section 3.1.1')),
    Q('math', 'For a dataset, cov(x, y) = 12 and var(x) = 4, with means x̄ = 5 and ȳ = 20. What are the least-squares slope and intercept?',
      ['Slope 3, intercept 5', 'Slope 3, intercept 15', 'Slope 0.33, intercept 18.3', 'Slope 48, intercept -220'], 0,
      '''b1 = 12 / 4 = 3 and b0 = 20 - 3 × 5 = 5.''',
      ('isl', 'Equation 3.4')),
    Q('true-false', 'True or false: with an intercept in the model, the least-squares residuals sum to zero.',
      ['True', 'False'], 0,
      '''Setting the derivative with respect to the intercept to zero forces the residuals to sum to zero.''',
      ('openintro-ims', 'Chapter 7')),
    Q('scenario', 'A landlord asks what rent their particular 120 square-metre flat should expect. Which interval should you give?',
      ['The confidence interval for the mean rent at 120 square metres', 'The prediction interval at 120 square metres',
       'The confidence interval for the slope', 'No interval; just the fitted value'], 1,
      '''One flat varies around the average, so the wider prediction interval is the honest answer.''',
      ('statsmodels-regression', 'get_prediction')),
    Q('scenario', '''Price regressed on rooms alone gives a coefficient of 355; adding floor area changes it to 11. What is the
       best explanation?''',
      ['A software error', 'Rooms and area are strongly correlated; the second coefficient compares houses of the same area',
       'The first model is always right', 'Area has no effect'], 1,
      '''Each coefficient holds the other predictors in the model constant, so they answer different questions.''',
      ('isl', 'Section 3.2.1')),
    Q('mcq', 'A model has a district variable with categories Arafat (reference), Ksar and Tevragh Zeina. What does the coefficient of district[T.Ksar] mean?',
      ['The average price in Ksar', 'The expected difference between Ksar and Arafat, holding other predictors constant',
       'The difference between Ksar and Tevragh Zeina', 'The share of houses in Ksar'], 1,
      '''Dummy coefficients are differences from the reference category.''',
      ('isl', 'Section 3.3.1')),
    Q('code-output', 'What does this print (to one decimal)?',
      ['MAE 2.0, RMSE 2.6', 'MAE 2.6, RMSE 2.0', 'MAE 2.0, RMSE 2.0', 'MAE 3.0, RMSE 4.0'], 0,
      '''The errors are 0, 2 and 4: MAE = 6 / 3 = 2.0 and RMSE = sqrt(20 / 3) = 2.58.''',
      ('sklearn-metrics', 'Regression metrics'),
      code='''
        import numpy as np
        e = np.array([10, 12, 14]) - np.array([10, 10, 10])
        print(f"MAE {np.mean(np.abs(e)):.1f}, RMSE {np.sqrt(np.mean(e ** 2)):.1f}")
        '''),
    Q('true-false', 'True or false: R squared on a test set can be negative.',
      ['True', 'False'], 0,
      '''A model that does worse than predicting the mean has negative R squared on new data.''',
      ('sklearn-metrics', 'r2_score')),
    Q('scenario', 'Forecasting daily sales, some days have sales close to zero. Why is MAPE a poor choice?',
      ['It is not available in scikit-learn', 'Percentage errors explode for small true values and are undefined at zero',
       'It is always smaller than MAE', 'It ignores large errors'], 1,
      '''Dividing by tiny true values makes those days dominate the average.''',
      ('sklearn-metrics', 'mean_absolute_percentage_error')),
    Q('multiple-answer', '''Which statements are true? (1) Adding a noise feature cannot lower training R squared. (2) Adjusted
       R squared reliably detects overfitting from many candidate features. (3) RMSE is at least as large as MAE. (4) A
       baseline helps judge whether a metric is good.''',
      ['1, 3 and 4', '1 and 2', '2 and 4', 'All four'], 0,
      '''Adjusted R squared rose in the lesson even as test performance fell; held-out data are the reliable check.''',
      ('isl', 'Section 6.1.3')),
])
