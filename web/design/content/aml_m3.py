"""Applied ML, module 3: global explanations, SHAP and local explanations, fairness and responsible use."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('aml-m3', 'Explaining Models and Checking Fairness')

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
        ndvi = 0.15 + 0.5 * water + rng.normal(0, 0.04, n)       # satellite greenness: follows rain, no effect on yield
        return pd.DataFrame(dict(rain_mm=rain.round(0), ndvi=ndvi.round(3), fert_kg=fert.round(0),
                                 sand_pct=sand.round(0), plant_day=plant_day, lon=lon.round(2),
                                 yield_kg=np.maximum(yld, 0).round(0)))
'''

APPLICANTS = '''
    import numpy as np
    import pandas as pd

    def make_applicants(n, seed):
        """Synthetic microloan applicants. Generated for teaching; the mechanism is invented, not estimated."""
        rng = np.random.default_rng(seed)
        woman = rng.random(n) < 0.55
        formal = np.where(woman, rng.lognormal(9.3, 0.8, n), rng.lognormal(10.0, 0.7, n))     # declared salary, MRU a month
        informal = np.where(woman, rng.lognormal(9.8, 0.6, n), rng.lognormal(9.0, 0.6, n))   # trading income, undeclared
        mobile_money = informal * rng.lognormal(0, 0.3, n)                                    # monthly mobile-money inflows
        business_years = rng.integers(0, 12, n)
        savings_group = rng.random(n) < np.where(woman, 0.6, 0.25)
        prior_late = rng.poisson(0.5, n)
        loan = rng.uniform(5000, 60000, n)
        z = (-1.0 + 0.9 * np.log(loan / 20000) - 1.0 * (np.log(formal + informal) - 10.4) - 0.07 * business_years
             - 0.5 * savings_group + 0.5 * prior_late)
        default = rng.random(n) < 1 / (1 + np.exp(-z))
        return pd.DataFrame(dict(woman=woman.astype(int), formal_income=formal.round(0), mobile_money=mobile_money.round(0),
                                 business_years=business_years, savings_group=savings_group.astype(int),
                                 prior_late=prior_late, loan=loan.round(0), default=default.astype(int)))
'''

L7 = lesson(
    'aml-l7', 'Global Explanations: Importance, Dependence and Interactions', 'aml-m3',
    objectives=[
        'Distinguish what permutation importance, drop-column importance and grouped importance each measure',
        'Compute and read partial dependence and individual conditional expectation curves',
        'Detect interactions with two-way partial dependence and ICE curves',
        'Recognise when correlated features make importance and dependence plots misleading',
    ],
    prerequisites=[
        'Classification in Depth: impurity and permutation importance',
        'Lesson 4 of this course',
    ],
    references=[
        ('sklearn-permutation', 'Permutation feature importance, and misleading values on strongly correlated features'),
        ('sklearn-pdp', 'Partial dependence and individual conditional expectation plots'),
        ('molnar-iml', 'Chapters on partial dependence, ICE and accumulated local effects'),
        ('esl', 'Section 10.13.2, Partial dependence plots'),
    ],
    blocks=[
        P('''A model that predicts well is not yet a model that can be trusted. Before a crop-yield model guides advice to
           farmers, an agronomist will ask which inputs drive its predictions, whether it responds to rainfall and
           fertiliser in sensible ways, and whether it has learned anything absurd. This module covers the tools for
           answering such questions: global explanations, which describe the model as a whole, in this lesson; local
           explanations, which account for one prediction, in lesson 8; and fairness, the question of whether the model
           treats groups of people acceptably, in lesson 9.'''),
        P('''One principle runs through all three lessons. An explanation describes the model, not the world. If the model
           has learned a spurious pattern, a faithful explanation will faithfully report it. Explanations are therefore
           tools for auditing models, finding bugs and building justified trust, and they become statements about the
           world only when combined with knowledge of how the data were generated, which is the subject of causal
           inference rather than of this module.'''),
        H('A model with a decoy'),
        P('''The maize data of lesson 5 is extended with one more column: a satellite vegetation index, NDVI, which measures
           how green the fields look from space. In the generator, NDVI follows rainfall closely but has no effect on yield
           of its own; it is a symptom of rain, not a cause of yield. Real data is full of such columns, and they are the
           main source of confusion in explaining models. A gradient-boosted model is fitted to 70% of 4,000 fields.'''),
        CODE('python', FIELDS + '''
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.metrics import r2_score, root_mean_squared_error
    from sklearn.model_selection import train_test_split

    fields = make_fields(4000, 830)
    print(f"correlation between rainfall and NDVI: {fields.rain_mm.corr(fields.ndvi):.3f}")
    X, y = fields.drop(columns="yield_kg"), fields.yield_kg
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=0)
    model = HistGradientBoostingRegressor(max_iter=400, learning_rate=0.05, random_state=0).fit(X_train, y_train)
    baseline_r2 = r2_score(y_test, model.predict(X_test))
    print(f"test R squared {baseline_r2:.3f}, RMSE {root_mean_squared_error(y_test, model.predict(X_test)):.1f} kg per hectare")
''', result='''
correlation between rainfall and NDVI: 0.869
test R squared 0.929, RMSE 237.6 kg per hectare
''', run=True, chain=True),
        H('Three importance measures, three questions'),
        P('''Classification in Depth introduced permutation importance: shuffle one feature in the test data and measure how
           much the score falls. Here it is measured as the drop in R squared. Two variations answer different questions.
           Drop-column importance retrains the model without the feature and measures the loss, so it asks how much unique
           information the feature carries that the other features cannot replace. Grouped permutation shuffles several
           correlated features together, with the same permutation, and asks how much the model relies on the information
           they share.'''),
        CODE('python', '''
            from sklearn.inspection import permutation_importance

            result = permutation_importance(model, X_test, y_test, n_repeats=10, random_state=0, scoring="r2")
            importance = pd.Series(result.importances_mean, index=X.columns).sort_values(ascending=False)
            print("permutation importance (drop in R squared):")
            for name, value in importance.items():
                print(f"  {name:<10} {value:6.3f}")
            for column in ["rain_mm", "ndvi"]:
                refit = HistGradientBoostingRegressor(max_iter=400, learning_rate=0.05, random_state=0)
                refit.fit(X_train.drop(columns=column), y_train)
                loss = baseline_r2 - r2_score(y_test, refit.predict(X_test.drop(columns=column)))
                print(f"drop-column importance of {column}: {loss:.3f}")
            rng = np.random.default_rng(1)
            drops = []
            for _ in range(10):
                shuffled = X_test.copy()
                order = rng.permutation(len(shuffled))
                shuffled[["rain_mm", "ndvi"]] = X_test[["rain_mm", "ndvi"]].to_numpy()[order]
                drops.append(baseline_r2 - r2_score(y_test, model.predict(shuffled)))
            print(f"grouped permutation of rainfall and NDVI together: {np.mean(drops):.3f}")
            ''', result='''
            permutation importance (drop in R squared):
              rain_mm     1.622
              plant_day   0.099
              fert_kg     0.066
              lon         0.064
              sand_pct    0.015
              ndvi        0.000
            drop-column importance of rain_mm: 0.102
            drop-column importance of ndvi: -0.002
            grouped permutation of rainfall and NDVI together: 1.702
            ''', run=True, chain=True),
        P('''The answers look contradictory and are all correct. Permutation importance says the model relies overwhelmingly
           on rainfall: shuffling it drops R squared by 1.62, from 0.93 to well below zero. It says the model ignores NDVI,
           and indeed the trees found rainfall strictly more useful and never split on the noisier copy. Drop-column
           importance says rainfall carries little unique information, only 0.10 of R squared, because a model retrained
           without it learns to use NDVI instead. Grouped permutation, 1.70, measures the rain information as a whole,
           whichever column carries it.'''),
        P('''Which number to report depends on the question. To audit what this fitted model does, use permutation
           importance. To decide whether a data source is worth paying for, use drop-column importance: dropping the
           rainfall gauges would cost little if satellite data were available. To describe how much a kind of information
           matters, group the correlated features. Reporting only permutation importance for a model with correlated
           features, as is common, can make an essential source of information look worthless, as NDVI does here, or make
           one of two interchangeable columns look indispensable.'''),
        WARN('''Permuting one of two strongly correlated features creates rows that never occur in reality, such as a field
           with 150 mm of rain and lush green vegetation. The model's predictions for such rows are extrapolations, and
           importance computed from them partly measures how the model behaves outside the data.'''),
        H('Partial dependence'),
        P('''Importance says how much a feature matters, not how. Partial dependence shows the shape of the relationship: for
           each value of a feature, set that feature to the value in every row of the data, keep the other features as they
           are, and average the predictions. The result is the model's average prediction as a function of the one
           feature, with the influence of the others averaged over their observed distribution.'''),
        F(r'\hat{f}_S(x_S) = \frac{1}{n}\sum_{i=1}^{n} \hat{f}\big(x_S,\ x_C^{(i)}\big)',
          (r'x_S', 'the value of the feature, or features, of interest'),
          (r'x_C^{(i)}', 'the values of all the other features in row i'),
          (r'\hat{f}', 'the fitted model')),
        CODE('python', '''
            from sklearn.inspection import partial_dependence

            grid = np.array([200, 300, 400, 500, 600, 700, 800, 1000])
            curve = partial_dependence(model, X_test, ["rain_mm"], custom_values={"rain_mm": grid},
                                       kind="average", method="brute")["average"][0]
            print("rainfall, mm:      ", grid.tolist())
            print("partial dependence:", curve.round(0).astype(int).tolist())

            def true_average(rain):                        # the generator's rule, averaged over the test fields
                water = min(rain, 700) / 700
                s, fe, pdays, lo = X_test.sand_pct, X_test.fert_kg, X_test.plant_day, X_test.lon
                return np.mean(300 + 2400 * water ** 1.5 * (1 - 0.004 * np.maximum(s - 50, 0)) + 14 * fe * water
                               - 0.06 * fe ** 2 - 18 * pdays + 250 * np.sin(lo))

            print("true average:      ", [int(round(true_average(r))) for r in grid])
            ndvi_curve = partial_dependence(model, X_test, ["ndvi"], custom_values={"ndvi": np.array([0.2, 0.4, 0.6])},
                                            kind="average", method="brute")["average"][0]
            print("partial dependence on NDVI at 0.2, 0.4, 0.6:", ndvi_curve.round(0).astype(int).tolist())
            ''', result='''
            rainfall, mm:       [200, 300, 400, 500, 600, 700, 800, 1000]
            partial dependence: [393, 752, 1117, 1706, 2249, 2799, 2822, 2795]
            true average:       [285, 697, 1163, 1676, 2231, 2824, 2824, 2824]
            partial dependence on NDVI at 0.2, 0.4, 0.6: [1747, 1758, 1745]
            ''', run=True, chain=True),
        P('''Because the data are synthetic, the model's curve can be checked against the truth. The model has learned the
           rainfall response well: yield rises steeply from 200 to 700 mm and is flat above, as the generator specifies,
           with the largest errors at the dry end, where there are fewest fields. The NDVI curve is flat, confirming that
           this model does not use it. For a real model there is no truth to compare with, but a domain expert can judge
           whether the shape is plausible, and an implausible shape, such as yield falling with rainfall in a dry region,
           is a strong signal of leakage, a data error or overfitting.'''),
        TIP('''For tree ensembles, scikit-learn offers a fast method="recursion" for partial dependence. It works from the
           training data stored in the trees, so the rows passed in only set the grid, and for gradient boosting its
           values omit the model's initial constant. Use method="brute" when you need predictions on the original scale or
           curves for a subset of rows.'''),
        H('Individual conditional expectation'),
        P('''A partial dependence curve is an average, and averages hide disagreement. Individual conditional expectation,
           ICE, curves show the same calculation for each row separately: one curve per field, tracing how that field's
           prediction would change as the feature varies. If the curves are parallel, the average describes them all. If
           they cross or fan out, the feature's effect depends on other features: an interaction.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            fert_grid = np.linspace(0, 120, 13)
            average = partial_dependence(model, X_test, ["fert_kg"], custom_values={"fert_kg": fert_grid},
                                         kind="average", method="brute")["average"][0]
            print("average effect of fertiliser at 0, 30, 60, 90, 120 kg:", average[::3].round(0).astype(int).tolist())
            for label, subset in [("dry fields (under 300 mm)", X_test[X_test.rain_mm < 300]),
                                  ("wet fields (over 650 mm)", X_test[X_test.rain_mm > 650])]:
                ends = partial_dependence(model, subset, ["fert_kg"], custom_values={"fert_kg": np.array([0, 120])},
                                          kind="average", method="brute")["average"][0]
                print(f"{label}: {len(subset)} fields, 0 to 120 kg changes yield by {ends[1] - ends[0]:.0f}")
            sample = X_test.iloc[:200]
            ice = partial_dependence(model, sample, ["fert_kg"], custom_values={"fert_kg": fert_grid},
                                     kind="individual", method="brute")["individual"][0]
            change = ice[:, -1] - ice[:, 0]
            print(f"ICE: change from 0 to 120 kg ranges from {change.min():.0f} to {change.max():.0f}; "
                  f"negative for {np.mean(change < 0):.0%} of fields")
            fig, axes = plt.subplots(1, 2, figsize=(10, 4))
            rain_grid = np.linspace(100, 1100, 21)
            rain_curve = partial_dependence(model, X_test, ["rain_mm"], custom_values={"rain_mm": rain_grid},
                                            kind="average", method="brute")["average"][0]
            axes[0].plot(rain_grid, [true_average(r) for r in rain_grid], color="#9CA3AF", linestyle="--", linewidth=2,
                         label="true average")
            axes[0].plot(rain_grid, rain_curve, color="#0072B2", linewidth=2, label="partial dependence")
            axes[0].set_xlabel("seasonal rainfall, mm")
            axes[0].set_ylabel("predicted yield, kg per hectare")
            axes[0].legend(loc="lower right")
            for curve_values, rain in zip(ice, sample.rain_mm):
                color = "#D55E00" if rain < 400 else ("#0072B2" if rain > 600 else "#9CA3AF")
                axes[1].plot(fert_grid, curve_values, color=color, linewidth=0.8, alpha=0.6)
            axes[1].plot(fert_grid, average, color="#1F2937", linewidth=3)
            axes[1].plot([], [], color="#D55E00", label="ICE, under 400 mm")
            axes[1].plot([], [], color="#0072B2", label="ICE, over 600 mm")
            axes[1].plot([], [], color="#1F2937", linewidth=3, label="partial dependence")
            axes[1].set_xlabel("nitrogen fertiliser, kg per hectare")
            axes[1].legend(loc="upper left", fontsize=8)
            fig.tight_layout()
            ''', result='''
            average effect of fertiliser at 0, 30, 60, 90, 120 kg: [1477, 1672, 1832, 1856, 1798]
            dry fields (under 300 mm): 141 fields, 0 to 120 kg changes yield by -183
            wet fields (over 650 mm): 330 fields, 0 to 120 kg changes yield by 756
            ICE: change from 0 to 120 kg ranges from -426 to 1062; negative for 24% of fields
            ''', run=True, chain=True, figure='aml-pdp-ice'),
        FIG('aml-pdp-ice', 'Two panels. Left: predicted yield against seasonal rainfall; a blue partial dependence curve rises steeply from about 300 kg at 100 mm to about 2,800 kg at 700 mm and is flat beyond, closely following a grey dashed true-average curve. Right: many thin lines showing how each field\'s prediction changes with fertiliser from 0 to 120 kg; orange lines for dry fields are flat or falling, blue lines for wet fields rise steeply; a thick dark average curve rises gently and flattens.',
            '''Left: the model's partial dependence on rainfall against the generator's true average. Right: ICE curves for
               fertiliser, coloured by rainfall, with their average. The average hides that fertiliser helps wet fields and
               harms dry ones.'''),
        P('''The average curve says fertiliser helps up to about 90 kg and then slightly less, a gain of about 380 kg per
           hectare at the peak. The ICE curves reveal that the average describes almost no field. On wet fields, 120 kg
           of nitrogen raises the predicted yield by 756 kg; on dry fields, it lowers it by 183, and for 24% of the sampled
           fields the curve slopes down. This is the interaction in the generator: fertiliser pays only when there is water
           for the crop to use it, and has a cost of its own. Advice based on the average curve, to apply about 90 kg
           everywhere, would waste money and harm yields in dry areas.'''),
        H('Two features at once'),
        P('''A two-way partial dependence varies two features together and averages over the rest. The table it produces can
           be read directly: if the effect of one feature is the same at every level of the other, there is no interaction.
           A simple numerical check is the interaction contrast, the difference between the effect of the first feature
           at a high and a low level of the second.'''),
        CODE('python', '''
            two_way = partial_dependence(model, X_test, ["rain_mm", "fert_kg"],
                                         custom_values={"rain_mm": np.array([250, 450, 700]),
                                                        "fert_kg": np.array([0, 60, 120])},
                                         kind="average", method="brute")["average"][0]
            table = pd.DataFrame(two_way.round(0).astype(int), index=["250 mm", "450 mm", "700 mm"],
                                 columns=["0 kg", "60 kg", "120 kg"])
            print(table.to_string())
            ''', result='''
                    0 kg  60 kg  120 kg
            250 mm   538    633     393
            450 mm  1183   1443    1371
            700 mm  2318   2906    3037
            ''', run=True, chain=True),
        P('''Reading across the rows, 120 kg of fertiliser loses 145 kg per hectare at 250 mm of rain and gains 719 at 700 mm.
           The interaction contrast is 719 + 145 = 864 kg per hectare, more than twice the average effect of fertiliser
           at its best. Two-way plots become hard to read beyond pairs, so a practical workflow is to look at the ICE
           curves of the most important features, spot those that fan out, and examine the suspected pairs with two-way
           partial dependence or, as lesson 8 shows, with SHAP interaction values.'''),
        H('Correlated features and accumulated local effects'),
        P('''Partial dependence shares the weakness of permutation importance. To compute the curve for rainfall at 200 mm,
           every field in the data is assigned 200 mm of rain while keeping its own NDVI, including fields whose NDVI says
           they received 900 mm. Of the 4,000 fields, only one has less than 250 mm of rain and an NDVI above 0.4, yet the
           partial dependence calculation creates hundreds of such combinations. Here the model ignores NDVI, so no harm
           is done; a model that used both features would produce a curve partly built on impossible fields.'''),
        P('''Accumulated local effects, ALE, plots avoid this by working within narrow intervals of the feature: they
           average the change in prediction as the feature moves across each interval, using only rows whose value lies in
           that interval, and accumulate the changes. Because each row is moved only a little, the combinations stay close
           to the data. ALE plots are available in packages such as alibi and PyALE, and Molnar's Interpretable Machine
           Learning explains them in detail. When features are strongly correlated, prefer ALE or grouped analyses to plain
           partial dependence.'''),
        H('Explanations as a debugging tool'),
        P('''Global explanations are also among the best tools for finding bugs. A feature that dominates importance
           unexpectedly, such as a record identifier, a timestamp or a field filled in after the outcome was known, often
           signals leakage of the kind Models That Survive Contact described. A partial dependence curve with a sharp step
           at a round number may reveal a data-entry default, such as missing rainfall recorded as zero. Looking at
           explanations before celebrating a good score catches such problems early, while they are still cheap to fix.'''),
        H('Choosing a global explanation'),
        TABLE(['Question', 'Tool', 'Main caveat'], [
            ['Which features does this model rely on?', 'permutation importance on held-out data', 'correlated features share or steal credit'],
            ['What would we lose without this data source?', 'drop-column importance', 'one refit per feature; noisy for small effects'],
            ['How much does a kind of information matter?', 'grouped permutation', 'groups must be chosen with domain knowledge'],
            ['What shape is the relationship?', 'partial dependence, or ALE with correlated features', 'an average that can hide interactions'],
            ['Does the effect differ between rows?', 'ICE curves', 'cluttered with many rows; sample or centre them'],
            ['Do two features interact?', 'two-way partial dependence, SHAP interaction values', 'only pairs are easy to see'],
        ]),
        P('''Whichever tools are used, explanations should be computed on held-out data, reported alongside the model's
           accuracy, since explaining a poor model explains noise, and reviewed with people who know the domain. In the
           maize example, an agronomist would immediately recognise the rainfall plateau and the water-fertiliser
           interaction as real agronomy, which is exactly the kind of confirmation that builds justified trust in a
           model.'''),
        H('Common mistakes'),
        LIST(
            'Reading low permutation importance as proof that a feature carries no information, when a correlated feature covers for it.',
            'Computing importance on training data, where an overfit model relies on noise.',
            'Trusting an average partial dependence curve without checking ICE curves for interactions.',
            'Using the fast recursion method on a subset of rows and expecting the curve to change.',
            'Treating explanations of a model as causal effects in the world.',
        ),
        EX('ex1', 'Partial dependence and ICE by hand',
           'Average the predictions of a model with one feature fixed.',
           '''The model in the starter multiplies its two inputs. For the three rows given, compute the partial dependence of
              the model on the first feature at the values 2 and 5, by setting the first column to each value in every row
              and averaging the predictions. Also print the three ICE values at 5. Print the partial dependence as a list,
              then the ICE values as a list.''',
           solution='''
            import numpy as np

            def model(X):
                return X[:, 0] * X[:, 1]

            X = np.array([[1.0, 2.0], [2.0, 0.0], [3.0, 4.0]])
            pd_values = []
            for value in [2, 5]:
                modified = X.copy()
                modified[:, 0] = value
                pd_values.append(float(model(modified).mean()))
            ice = X.copy()
            ice[:, 0] = 5
            print(pd_values)
            print(model(ice).tolist())
            ''',
           expected='''
            [4.0, 10.0]
            [10.0, 0.0, 20.0]
            ''',
           hint='Copy the data before changing a column, so that each grid value starts from the original rows.',
           hints=['The partial dependence is the mean of the ICE values at the same grid point.'],
           checks=['modified[:, 0] = value', '.mean()'],
           starter='''
            import numpy as np

            def model(X):
                return X[:, 0] * X[:, 1]

            X = np.array([[1.0, 2.0], [2.0, 0.0], [3.0, 4.0]])
            ''',
           explanation='''The ICE values 10, 0 and 20 differ because the effect of the first feature depends on the second;
              their mean, 10, is the partial dependence. The second row shows how an average can describe no individual
              row well.'''),
        EX('ex2', 'An interaction contrast',
           'Measure an interaction from a two-way partial dependence table.',
           '''Using the two-way table from this lesson, with rainfall 250, 450 and 700 mm in the rows and fertiliser 0, 60
              and 120 kg in the columns, compute the interaction contrast between rainfall 250 and 700 mm and fertiliser
              0 and 120 kg: the effect of fertiliser at 700 mm minus its effect at 250 mm. Print the number.''',
           solution='''
            import numpy as np

            table = np.array([[538, 633, 393], [1183, 1443, 1371], [2318, 2906, 3037]])
            effect_wet = table[2, 2] - table[2, 0]
            effect_dry = table[0, 2] - table[0, 0]
            print(int(effect_wet - effect_dry))
            ''',
           expected='''
            864
            ''',
           hint='The effect of fertiliser at a given rainfall is the 120 kg column minus the 0 kg column.',
           hints=['At 700 mm the effect is 3037 - 2318; at 250 mm it is 393 - 538.'],
           checks=['table[2, 2] - table[2, 0]'],
           starter='''
            import numpy as np

            table = np.array([[538, 633, 393], [1183, 1443, 1371], [2318, 2906, 3037]])
            ''',
           explanation='''Without an interaction the contrast would be near zero. A contrast of 864 kg per hectare, larger
              than fertiliser's average effect, says that the effect of fertiliser depends strongly on rainfall.'''),
        SUMMARY(
            'Explanations describe the model, not the world; they audit models and build justified trust.',
            'Permutation, drop-column and grouped importance answer different questions when features are correlated.',
            'Partial dependence shows the average shape of a relationship; check it against domain knowledge.',
            'ICE curves and two-way partial dependence reveal interactions that averages hide.',
            'With correlated features, permutation-based tools extrapolate; prefer grouped analyses or ALE.',
        ),
    ])

L8 = lesson(
    'aml-l8', 'SHAP and Local Explanations', 'aml-m3',
    objectives=[
        'Compute Shapley values by enumerating coalitions, and state the properties that make them attractive',
        'Explain individual predictions with SHAP and verify that the values add up to the prediction',
        'Summarise SHAP values globally and find interactions with SHAP interaction values',
        'Explain the role of the background data and the limits of SHAP explanations',
    ],
    prerequisites=['Lesson 7 of this course', 'Classification in Depth: XGBoost'],
    references=[
        ('shap-paper', 'Lundberg and Lee (2017), sections 2 to 4'),
        ('shap-docs', 'TreeExplainer and the introduction to explainable AI with Shapley values'),
        ('molnar-iml', 'Chapters on Shapley values and SHAP'),
        ('xgboost-docs', 'Prediction: pred_contribs and pred_interactions'),
    ],
    blocks=[
        P('''Global explanations describe a model on average. Often the question is about one case: why did the model predict
           a poor harvest for this field, or why was this loan refused? Local explanations answer by dividing a single
           prediction among the features. The most widely used method, SHAP, rests on an idea from cooperative game theory
           published by Lloyd Shapley in 1953: how to share a payout fairly among players who cooperated to earn it. In a
           model, the players are the features, and the payout is the difference between this prediction and the average
           prediction.'''),
        H('Shapley values by hand'),
        P('''Take a small model, f(x1, x2, x3) = 3 x1 + 2 x2 x3, and the input x = (2, 1, 3), for which f = 12. To value a
           coalition S of features, fix those features at their values in x and set the others to a reference. The Shapley
           value of a feature averages its marginal contribution, the change in value when it joins a coalition, over all
           the orders in which features could join.'''),
        F(r'\phi_i = \sum_{S \subseteq N \setminus \{i\}} \frac{|S|!\,(n - |S| - 1)!}{n!}\Big(v(S \cup \{i\}) - v(S)\Big)',
          (r'\phi_i', 'the Shapley value of feature i'),
          (r'N, n', 'the set of all features and its size'),
          (r'v(S)', 'the expected model output when only the features in S are known')),
        CODE('python', '''
            import itertools
            import math
            import numpy as np

            def f(x):
                return 3 * x[..., 0] + 2 * x[..., 1] * x[..., 2]

            def shapley(model, x, background):
                n = len(x)
                phi = np.zeros(n)

                def value(S):                          # features in S take their values from x, the rest from the background
                    z = background.copy()
                    z[:, list(S)] = x[list(S)]
                    return model(z).mean()

                for i in range(n):
                    others = [j for j in range(n) if j != i]
                    for size in range(n):
                        for S in itertools.combinations(others, size):
                            weight = math.factorial(size) * math.factorial(n - size - 1) / math.factorial(n)
                            phi[i] += weight * (value(S + (i,)) - value(S))
                return phi

            x = np.array([2.0, 1.0, 3.0])
            print("reference point zero:", shapley(f, x, np.zeros((1, 3))).round(3).tolist())
            rng = np.random.default_rng(840)
            background = rng.normal(1, 1, size=(200, 3))
            phi = shapley(f, x, background)
            print("background of 200 rows:", phi.round(3).tolist(), f"sum {phi.sum():.3f}",
                  f"f(x) - average f {f(x) - f(background).mean():.3f}")
            ''', result='''
            reference point zero: [6.0, 3.0, 3.0]
            background of 200 rows: [2.822, -0.031, 3.969] sum 6.761 f(x) - average f 6.761
            ''', run=True, chain=True),
        P('''With a reference point of zero, the additive term 3 x1 is credited entirely to x1, 6, and the interaction term
           2 x2 x3, worth 6, is split equally between x2 and x3, 3 each. The three values add up to the prediction minus the
           reference prediction, 12 minus 0. With a background of 200 random rows instead of a single point, each value
           measures the feature's contribution relative to the average prediction over the background. The sum again
           matches exactly, 6.761, but the split changes: x2 = 1 is close to its background mean of 1, so it gets almost
           nothing, while x3 = 3 is far above its mean and gets most of the interaction. Shapley values always answer the
           question "compared with what?", and the background is the answer.'''),
        H('Why Shapley values'),
        P('''Shapley values are the only way of dividing the payout that satisfies four properties together, which is why
           they became the standard for local explanations.'''),
        TABLE(['Property', 'Meaning for a model explanation'], [
            ['Efficiency', 'the values add up to the prediction minus the average prediction'],
            ['Symmetry', 'two features that contribute identically in every coalition get equal values'],
            ['Dummy', 'a feature that never changes the output gets zero'],
            ['Additivity', 'for an ensemble that sums models, the values are the sums of each model\'s values'],
        ]),
        P('''The cost is computational. Exact calculation needs the value of every coalition, 2 to the power n of them, and
           each value is itself an average over the background. With 30 features that is over a billion coalitions. The SHAP
           library, introduced by Lundberg and Lee in 2017, offers ways around this: KernelSHAP estimates the values for any
           model by sampling coalitions and fitting a weighted linear regression; TreeSHAP computes them exactly for tree
           ensembles in time polynomial in the depth of the trees, by tracking how coalitions flow down each tree.'''),
        H('SHAP for a gradient-boosted model'),
        CODE('python', FIELDS + '''
    import shap
    import xgboost as xgb
    from sklearn.model_selection import train_test_split

    fields = make_fields(4000, 830)
    X, y = fields.drop(columns=["yield_kg", "ndvi"]), fields.yield_kg
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=0)
    model = xgb.XGBRegressor(n_estimators=400, learning_rate=0.05, max_depth=4, subsample=0.8, random_state=0)
    model.fit(X_train, y_train)
    explainer = shap.TreeExplainer(model)
    values = pd.DataFrame(explainer.shap_values(X_test), columns=X.columns, index=X_test.index)
    prediction = pd.Series(model.predict(X_test), index=X_test.index)
    print(f"expected value {float(explainer.expected_value):.1f}; mean training prediction {model.predict(X_train).mean():.1f}")
    gap = np.abs(float(explainer.expected_value) + values.sum(axis=1) - prediction).max()
    print(f"largest gap between base value + SHAP values and the prediction: {gap:.4f}")
    contributions = model.get_booster().predict(xgb.DMatrix(X_test), pred_contribs=True)
    print(f"largest difference from XGBoost's own TreeSHAP: {np.abs(contributions[:, :-1] - values.to_numpy()).max():.4f}")
    print("mean absolute SHAP value, kg per hectare:", values.abs().mean().round(0).astype(int).sort_values(ascending=False).to_dict())
''', result='''
expected value 1756.1; mean training prediction 1757.0
largest gap between base value + SHAP values and the prediction: 0.0049
largest difference from XGBoost's own TreeSHAP: 0.0000
mean absolute SHAP value, kg per hectare: {'rain_mm': 720, 'plant_day': 171, 'lon': 137, 'fert_kg': 104, 'sand_pct': 63}
''', run=True, chain=True),
        P('''The expected value, 1,756 kg per hectare, is the model's average prediction over the training data as seen by
           the trees. For every test field, the base value plus the five SHAP values reproduces the prediction to within
           0.005 kg, a rounding difference from single-precision arithmetic: efficiency holds. The values from the shap
           library and from XGBoost's built-in pred_contribs option agree exactly, since both implement TreeSHAP. Averaging
           the absolute values gives a global ranking, rainfall far ahead, then planting date, longitude, fertiliser and
           soil, in the units of the prediction, which makes it easier to communicate than a drop in R squared.'''),
        H('Explaining two fields'),
        CODE('python', '''
            dry = X_test.index[(X_test.rain_mm < 300) & (X_test.fert_kg > 80)][0]
            wet_late = X_test.index[(X_test.rain_mm > 650) & (X_test.plant_day > 30)][0]
            for label, i in [("dry field", dry), ("wet, late-planted field", wet_late)]:
                print(f"{label}: {X_test.loc[i].to_dict()}")
                print(f"  prediction {prediction[i]:.0f}, actual {y_test[i]:.0f}; base {float(explainer.expected_value):.0f} + "
                      + " + ".join(f"{name} {v:+.0f}" for name, v in values.loc[i].items()))
            ''', result='''
            dry field: {'rain_mm': 255.0, 'fert_kg': 112.0, 'sand_pct': 30.0, 'plant_day': 29.0, 'lon': -10.68}
              prediction 281, actual 110; base 1756 + rain_mm -1379 + fert_kg -55 + sand_pct +14 + plant_day -165 + lon +110
            wet, late-planted field: {'rain_mm': 1015.0, 'fert_kg': 71.0, 'sand_pct': 47.0, 'plant_day': 35.0, 'lon': -10.13}
              prediction 2880, actual 2834; base 1756 + rain_mm +1094 + fert_kg +95 + sand_pct +81 + plant_day -236 + lon +89
            ''', run=True, chain=True),
        P('''The dry field is predicted at 281 kg per hectare, almost 1,500 below average. The explanation attributes 1,379
           kg of the shortfall to its 255 mm of rain and 165 to late planting. Its 112 kg of fertiliser counts against it,
           -55, which matches the agronomy of lesson 7: on a dry field, heavy fertiliser does not pay. The wet field is
           predicted at 2,880, helped by rain, +1,094, and held back by planting 35 days after the onset of the rains,
           -236. An extension officer could use explanations like these to tell a farmer that planting earlier would have
           been worth about 200 kg, though, as the end of this lesson stresses, that reading treats the model as if it were
           causal.'''),
        H('Dependence and interactions'),
        CODE('python', '''
            import matplotlib.pyplot as plt

            fig, axes = plt.subplots(1, 2, figsize=(10, 4))
            axes[0].scatter(X_test.rain_mm, values.rain_mm, s=8, color="#0072B2", alpha=0.5)
            axes[0].set_xlabel("seasonal rainfall, mm")
            axes[0].set_ylabel("SHAP value for rainfall, kg per hectare")
            for label, mask, color in [("under 400 mm", X_test.rain_mm < 400, "#D55E00"),
                                       ("400 to 600 mm", (X_test.rain_mm >= 400) & (X_test.rain_mm <= 600), "#9CA3AF"),
                                       ("over 600 mm", X_test.rain_mm > 600, "#0072B2")]:
                axes[1].scatter(X_test.fert_kg[mask], values.fert_kg[mask], s=8, color=color, alpha=0.6, label=label)
            axes[1].set_xlabel("nitrogen fertiliser, kg per hectare")
            axes[1].set_ylabel("SHAP value for fertiliser")
            axes[1].legend(loc="upper left", fontsize=8)
            fig.tight_layout()
            interaction = np.abs(explainer.shap_interaction_values(X_test.iloc[:300])).mean(axis=0)
            pairs = sorted(((2 * interaction[a, b], X.columns[a], X.columns[b])
                            for a in range(5) for b in range(a + 1, 5)), reverse=True)[:3]
            print("strongest interactions (mean absolute interaction value, kg):",
                  [(round(float(v), 1), a, b) for v, a, b in pairs])
            ''', result='''
            strongest interactions (mean absolute interaction value, kg): [(82.7, 'rain_mm', 'fert_kg'), (27.6, 'rain_mm', 'sand_pct'), (22.9, 'rain_mm', 'plant_day')]
            ''', run=True, chain=True, figure='aml-shap'),
        FIG('aml-shap', 'Two scatter plots. Left: SHAP value for rainfall against rainfall; points rise steeply from about minus 1,500 at 100 mm to about plus 1,000 at 700 mm, then stay flat. Right: SHAP value for fertiliser against fertiliser, coloured by rainfall; all points rise from negative values at zero fertiliser to about plus 80 at 60 kg; beyond that, blue points for wet fields keep rising to about plus 200, grey points level off and orange points for dry fields fall back to around zero or below.',
            '''SHAP dependence plots. Left: the rainfall contribution reproduces the plateau above 700 mm. Right: beyond about 60 kg,
               the fertiliser contribution keeps growing only for wet fields, the interaction found in lesson 7.'''),
        P('''Plotting a feature's SHAP value against the feature itself gives a dependence plot, a local cousin of partial
           dependence in which each point is a real field. The rainfall plot recovers the plateau above 700 mm. The
           fertiliser plot, coloured by rainfall, shows the interaction directly: up to about 60 kg every field gains, but
           beyond that the contribution keeps rising for wet fields and falls back for dry ones, while going without
           fertiliser costs wet fields the most. SHAP interaction values split each prediction further, into a
           main effect for each feature and a share for each pair; averaged over 300 fields, the rainfall-fertiliser pair is
           by far the strongest, as the generator intends.'''),
        H('Explaining a whole population'),
        P('''Calling the explainer directly, explanation = explainer(X_test), returns a shap.Explanation object holding the
           values, the base values and the feature data together, and the library's plotting functions accept it. A
           waterfall plot, shap.plots.waterfall(explanation[0]), draws one prediction as a sequence of pushes up and down
           from the base value, the picture of the two fields above. A beeswarm plot, shap.plots.beeswarm(explanation),
           shows every row as a dot for every feature, positioned by its SHAP value and coloured by the feature's value, so
           that the direction and spread of each feature's effect across the population can be seen at once.'''),
        P('''Global summaries from SHAP should be cross-checked against permutation importance on held-out data. Here the
           two agree on the order, rainfall far ahead and soil last. When they disagree, the usual reasons are correlated
           features, where the two methods share credit differently, or overfitting, where SHAP faithfully explains a
           model's reliance on a feature that does not help it predict new data.'''),
        H('The background, and correlated features'),
        P('''Called with only a model, TreeExplainer uses its path-dependent algorithm, in which the reference distribution is
           implicitly the training data that flowed down each tree. Passing a background data set, as in
           shap.TreeExplainer(model, data=background), switches to the interventional algorithm, which breaks the link
           between features in the way partial dependence does. The two can give noticeably different values when
           features are correlated. Neither is wrong; they answer slightly different questions, and the choice should be
           stated when explanations are reported.'''),
        P('''Correlated features also make the split of credit between them somewhat arbitrary, for the reasons lesson 7
           showed. Had NDVI been included in this model, part of the rain's credit could have moved to it, and an
           explanation saying that a field's greenness lowered its predicted yield would be technically faithful to the
           model and misleading to a farmer. Grouping correlated features and summing their SHAP values, which is allowed
           because Shapley values are additive within a prediction, is a simple and honest remedy.'''),
        H('KernelSHAP for any model'),
        P('''For models that are not trees, such as support vector machines or neural networks, KernelSHAP estimates Shapley
           values from the model's predictions alone. It samples coalitions, evaluates the model with the absent features
           replaced by values from a background sample, and fits a weighted linear regression whose coefficients are the
           estimates; the weights, given by the Shapley kernel, make the regression's solution converge to the Shapley
           values. It is slow, since each explanation needs many model evaluations for each background row, so the
           background is usually summarised to a few dozen rows, for example with shap.kmeans, and the estimates carry
           sampling noise that should be checked by repeating the calculation.'''),
        H('Classification and communication'),
        P('''For a classifier, TreeExplainer explains the model's raw output, which for XGBoost and most gradient-boosted
           classifiers is the log-odds, not the probability. A SHAP value of +0.5 means the feature raised the log-odds by
           0.5, and the effect on probability depends on where the prediction started. Explanations for non-specialists
           are clearer in probability units, which KernelSHAP or the model_output option of TreeExplainer can provide, or
           expressed as a ranked list of reasons rather than numbers.'''),
        P('''Regulations in several countries require that people refused credit receive the principal reasons, and SHAP
           values are widely used to produce them. A useful explanation lists a few reasons in plain words, states that
           they describe the model's assessment rather than a judgement of the person, and, where possible, says what would
           change the outcome. That last element is a counterfactual explanation, a different method that searches for the
           smallest change to the input that would flip the decision, and it must avoid suggesting changes that are
           impossible or that would game the model without changing the underlying risk.'''),
        H('Limits'),
        LIST(
            'SHAP values explain the model\'s output, not the outcome in the world; they are not causal effects.',
            'They depend on the background or reference; always say what the explanation is relative to.',
            'With correlated features, the division of credit is partly arbitrary; group features when it matters.',
            'KernelSHAP estimates are noisy and slow for many features; TreeSHAP is exact only for tree models.',
            'An explanation of a poor or leaky model faithfully explains its errors.',
        ),
        P('''Other local methods exist. LIME fits a simple model to the black box's predictions in a neighbourhood of the
           case, which is flexible but sensitive to how the neighbourhood is defined. Anchors find rules that locally
           guarantee a prediction. For models that are interpretable by design, such as a logistic regression with a few
           features or a shallow tree, the model itself is the explanation, and for high-stakes decisions such models
           deserve serious consideration before reaching for a black box and an explainer.'''),
        H('Common mistakes'),
        LIST(
            'Reading a SHAP value as the effect of changing the feature in the real world.',
            'Reporting SHAP values without the base value and the background they are relative to.',
            'Interpreting log-odds SHAP values from a classifier as changes in probability.',
            'Splitting credit between correlated features and presenting each share as meaningful.',
            'Explaining individual predictions without first checking that the model is accurate.',
        ),
        EX('ex1', 'Shapley values for two features',
           'Enumerate the coalitions of a two-feature model.',
           '''For the model f(x1, x2) = x1 + x1 * x2, the input (2, 3) and a reference point of (0, 0), compute the four
              coalition values v(empty), v({1}), v({2}) and v({1, 2}), then the two Shapley values, each the average of the
              feature's marginal contributions over the two possible joining orders. Print the two values as a list.''',
           solution='''
            def f(x1, x2):
                return x1 + x1 * x2

            v_empty, v_1, v_2, v_12 = f(0, 0), f(2, 0), f(0, 3), f(2, 3)
            phi_1 = ((v_1 - v_empty) + (v_12 - v_2)) / 2
            phi_2 = ((v_2 - v_empty) + (v_12 - v_1)) / 2
            print([phi_1, phi_2])
            ''',
           expected='''
            [5.0, 3.0]
            ''',
           hint='A feature missing from a coalition takes its reference value, 0.',
           hints=['v({1}) = f(2, 0) = 2 and v({1, 2}) = f(2, 3) = 8.'],
           checks=['(v_12 - v_2)', '(v_12 - v_1)'],
           starter='''
            def f(x1, x2):
                return x1 + x1 * x2
            ''',
           explanation='''The values add up to f(2, 3) - f(0, 0) = 8. The term x1 is credited to x1 alone, and the
              interaction x1 x2, worth 6, is split equally, giving 2 + 3 = 5 and 3.'''),
        EX('ex2', 'Additivity with XGBoost',
           'Check that tree SHAP values add up to the predictions.',
           '''Fit XGBRegressor(n_estimators=50, max_depth=3, random_state=0) to scikit-learn's diabetes data (load_diabetes).
              Compute the SHAP contributions with the booster's predict method and pred_contribs=True. Print the number of
              columns of the contribution matrix, and whether the row sums equal the model's predictions to within an
              absolute tolerance of 0.01.''',
           solution='''
            import numpy as np
            import xgboost as xgb
            from sklearn.datasets import load_diabetes

            X, y = load_diabetes(return_X_y=True)
            model = xgb.XGBRegressor(n_estimators=50, max_depth=3, random_state=0).fit(X, y)
            contributions = model.get_booster().predict(xgb.DMatrix(X), pred_contribs=True)
            print(contributions.shape[1], np.allclose(contributions.sum(axis=1), model.predict(X), atol=0.01))
            ''',
           expected='''
            11 True
            ''',
           hint='The contribution matrix has one column per feature plus one for the base value.',
           hints=['Pass xgb.DMatrix(X) to model.get_booster().predict.'],
           checks=['pred_contribs=True'],
           starter='''
            import numpy as np
            import xgboost as xgb
            from sklearn.datasets import load_diabetes

            X, y = load_diabetes(return_X_y=True)
            ''',
           explanation='''The diabetes data has ten features, so there are eleven columns, the last being the base value. The
              sums match the predictions: efficiency holds for every row.'''),
        SUMMARY(
            'Shapley values share a prediction among features by averaging marginal contributions over all coalitions.',
            'They are the unique division with efficiency, symmetry, dummy and additivity.',
            'TreeSHAP computes them exactly for tree ensembles; check that base value plus SHAP values equals the prediction.',
            'Mean absolute SHAP values rank features; dependence plots and interaction values reveal shapes and interactions.',
            'SHAP explains the model relative to a background; it is not a causal effect.',
        ),
    ])

L9 = lesson(
    'aml-l9', 'Fairness and Responsible Use', 'aml-m3',
    objectives=[
        'Measure a model\'s behaviour by group: approval rates, error rates and calibration',
        'Explain why removing a protected attribute does not remove its influence, and how measurement bias arises',
        'State the main group fairness criteria and why they conflict when base rates differ',
        'Document a model with a model card and place fairness work within a risk-management process',
    ],
    prerequisites=[
        'Lessons 7 and 8 of this course',
        'Classification in Depth: calibration and thresholds',
    ],
    references=[
        ('fairlearn-assess', 'Assessment: MetricFrame and fairness metrics'),
        ('model-cards', 'Mitchell et al. (2019), Model Cards for Model Reporting'),
        ('datasheets', 'Gebru et al., Datasheets for Datasets'),
        ('nist-ai-rmf', 'AI Risk Management Framework: Govern, Map, Measure, Manage'),
    ],
    blocks=[
        P('''Models increasingly help decide who receives a loan, which patients are followed up, which households receive
           aid and which job applicants are interviewed. A model can be accurate on average and still work worse for one
           group of people than another, or reproduce disadvantages present in the data it learned from. This lesson
           shows how to measure such differences, why they arise, why the common fixes are less simple than they appear,
           and how to document a model so that the people deploying it, and the people affected by it, can judge whether
           it should be used.'''),
        P('''The example is a microfinance lender. Microfinance in West Africa serves many women entrepreneurs, much of whose
           income comes from informal trade rather than declared salaries. In the synthetic data, default risk depends on
           total income, formal plus informal, along with the loan size, years in business, savings-group membership and
           past late payments. The lender observes only the formal salary. The mechanism is invented for teaching, but the
           pattern, a feature that measures one group's situation less well than another's, is common in real data.'''),
        H('A model that is calibrated overall'),
        CODE('python', APPLICANTS + '''
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import FunctionTransformer, StandardScaler

    applicants = make_applicants(10000, 850)
    train, test = train_test_split(applicants, test_size=0.4, random_state=0, stratify=applicants.default)

    def logs(frame):
        frame = frame.copy()
        for column in ["formal_income", "mobile_money", "loan"]:
            if column in frame:
                frame[column] = np.log(frame[column])
        return frame

    def fit(columns):
        return make_pipeline(FunctionTransformer(logs), StandardScaler(), LogisticRegression()).fit(
            train[columns], train.default)

    def report(t):
        rows = {}
        for g, sub in t.groupby("woman"):
            repay, dflt = sub[sub.default == 0], sub[sub.default == 1]
            rows["women" if g else "men"] = dict(
                n=len(sub), default_rate=sub.default.mean(), mean_risk=sub.risk.mean(), approval=sub.approved.mean(),
                approved_if_repays=repay.approved.mean(), approved_if_defaults=dflt.approved.mean(),
                default_among_approved=sub[sub.approved == 1].default.mean())
        return pd.DataFrame(rows).T.round(3)

    A = ["formal_income", "business_years", "savings_group", "prior_late", "loan"]
    model_a = fit(A)
    risk_a = model_a.predict_proba(test[A])[:, 1]
    print(f"AUC {roc_auc_score(test.default, risk_a):.3f}; mean predicted risk {risk_a.mean():.3f}, "
          f"observed default rate {test.default.mean():.3f}")
    print(report(test.assign(risk=risk_a, approved=(risk_a < 0.3).astype(int))).to_string())
''', result='''
AUC 0.703; mean predicted risk 0.284, observed default rate 0.285
            n  default_rate  mean_risk  approval  approved_if_repays  approved_if_defaults  default_among_approved
men    1794.0         0.308      0.277     0.608               0.697                 0.406                   0.206
women  2206.0         0.267      0.290     0.578               0.658                 0.356                   0.165
''', run=True, chain=True),
        P('''The model, which approves applicants with predicted risk below 30%, looks well calibrated: it predicts an
           average risk of 0.284 against an observed default rate of 0.285. Split by group, the picture changes. Women
           default less often than men, 26.7% against 30.8%, yet the model predicts them to be riskier, 0.290 against
           0.277. It overestimates women's risk and underestimates men's. As a result, women are approved less often, 57.8%
           against 60.8%, and, more tellingly, women who would repay are approved less often than men who would repay,
           65.8% against 69.7%. Calibration overall says nothing about calibration within groups.'''),
        P('''The cause is measurement. Formal salary captures most of men's income in this data and only part of women's,
           because more of women's income is informal. The model learns one relationship between salary and risk, which is
           accurate on average and wrong for each group in opposite directions. No one designed the model to treat women
           differently, and the sex of the applicant is not among its features.'''),
        H('Removing the attribute is not enough'),
        P('''A common response to concerns about discrimination is to exclude the protected attribute from the model,
           sometimes called fairness through unawareness. It rarely works, because other features act as proxies. In this
           data, savings-group membership, formal income and mobile-money activity differ systematically between women and
           men, and together they reveal sex quite accurately.'''),
        CODE('python', '''
            from sklearn.model_selection import cross_val_score

            B = A + ["mobile_money"]
            proxy = make_pipeline(FunctionTransformer(logs), StandardScaler(), LogisticRegression())
            print(f"AUC for predicting sex from the lender's features: "
                  f"{cross_val_score(proxy, applicants[B], applicants.woman, cv=5, scoring='roc_auc').mean():.3f}")
            model_b = fit(B)
            risk_b = model_b.predict_proba(test[B])[:, 1]
            print(f"with mobile-money inflows: AUC {roc_auc_score(test.default, risk_b):.3f}")
            print(report(test.assign(risk=risk_b, approved=(risk_b < 0.3).astype(int))).to_string())
            ''', result='''
            AUC for predicting sex from the lender's features: 0.885
            with mobile-money inflows: AUC 0.712
                        n  default_rate  mean_risk  approval  approved_if_repays  approved_if_defaults  default_among_approved
            men    1794.0         0.308      0.310     0.522               0.614                 0.313                   0.185
            women  2206.0         0.267      0.268     0.631               0.713                 0.407                   0.172
            ''', run=True, chain=True),
        P('''The features predict sex with an AUC of 0.885, so a model that never sees the attribute can still treat the
           groups very differently. Excluding the attribute is often legally required, and that requirement makes measuring
           outcomes by group more important, not less: the lender must collect or estimate group membership for auditing,
           under appropriate safeguards, even though it does not use it for decisions.'''),
        P('''The second model adds monthly mobile-money inflows, which in this data track informal income. Accuracy improves,
           AUC 0.703 to 0.712, and the miscalibration disappears: predicted risk now matches the observed rate within each
           group, 0.310 against 0.308 for men and 0.268 against 0.267 for women. Women, who are genuinely less risky in
           this data, are now approved more often than men, 63.1% against 52.2%, and women who would repay are approved at
           71.3%. Better measurement fixed a problem that no adjustment to the model's output could have fixed as well. Using
           mobile-money data raises its own questions of consent and privacy, which a responsible lender must answer, but the
           general lesson holds: look first at whether the data measure every group's situation equally well.'''),
        H('Fairness criteria, and why they conflict'),
        P('''Several formal criteria describe what it might mean for a decision to be fair across groups. Each is a
           reasonable requirement, and they cannot in general be satisfied together.'''),
        TABLE(['Criterion', 'Requirement', 'In this example'], [
            ['Demographic parity', 'equal approval rates across groups', 'approval rate the same for women and men'],
            ['Equal opportunity', 'equal true positive rates', 'equal approval rates among applicants who would repay'],
            ['Equalised odds', 'equal true and false positive rates', 'also equal approval rates among those who would default'],
            ['Calibration within groups', 'a predicted risk means the same in every group', 'of applicants scored 20%, about 20% default, in each group'],
        ]),
        F(r'P(\hat{Y} = 1 \mid A = a) = P(\hat{Y} = 1 \mid A = b), \qquad P(\hat{Y} = 1 \mid Y = y, A = a) = P(\hat{Y} = 1 \mid Y = y, A = b)',
          (r'\hat{Y}', 'the decision, here 1 for approval'),
          (r'Y', 'the true outcome, here 1 for repaying'),
          (r'A', 'group membership; the left equation is demographic parity, the right equalised odds')),
        P('''When the groups' base rates differ, as here, a score that is calibrated within each group and used with a single
           threshold will produce different approval rates and different error rates, as model B does. Conversely,
           equalising error rates requires treating the same predicted risk differently in different groups, which breaks
           calibration. Kleinberg, Mullainathan and Raghavan, and separately Chouldechova, proved in 2016 and 2017 that,
           except in degenerate cases, calibration and equal error rates cannot hold together when base rates differ. A
           fairness assessment therefore involves choosing which criterion matters for the decision, and that choice is
           an ethical, legal and business judgement, not a technical one.'''),
        H('Measuring with Fairlearn'),
        P('''The Fairlearn library computes any metric by group and summarises the differences. MetricFrame takes the true
           labels, the decisions and the sensitive feature, and reports each metric for each group. Here the positive
           class is repayment and the decision is approval, so the true positive rate is the approval rate among those who
           would repay.'''),
        CODE('python', '''
            from fairlearn.metrics import (MetricFrame, demographic_parity_difference, equalized_odds_difference,
                                           false_positive_rate, selection_rate, true_positive_rate)

            for label, risk in [("model A, formal income only", risk_a), ("model B, with mobile money", risk_b)]:
                repays, approved = 1 - test.default, (risk < 0.3).astype(int)
                frame = MetricFrame(metrics={"approval": selection_rate, "approved if repays": true_positive_rate,
                                             "approved if defaults": false_positive_rate},
                                    y_true=repays, y_pred=approved, sensitive_features=test.woman.map({0: "men", 1: "women"}))
                print(label)
                print(frame.by_group.round(3).to_string())
                print(f"demographic parity difference "
                      f"{demographic_parity_difference(repays, approved, sensitive_features=test.woman):.3f}, "
                      f"equalized odds difference {equalized_odds_difference(repays, approved, sensitive_features=test.woman):.3f}")
            ''', result='''
            model A, formal income only
                   approval  approved if repays  approved if defaults
            woman
            men       0.608               0.697                 0.406
            women     0.578               0.658                 0.356
            demographic parity difference 0.030, equalized odds difference 0.050
            model B, with mobile money
                   approval  approved if repays  approved if defaults
            woman
            men       0.522               0.614                 0.313
            women     0.631               0.713                 0.407
            demographic parity difference 0.109, equalized odds difference 0.099
            ''', run=True, chain=True),
        P('''By the summary metrics, model B looks less fair than model A: the demographic parity difference rises from 0.030
           to 0.109 and the equalised odds difference from 0.050 to 0.099. Yet model B is the more accurate model, it is
           calibrated for both groups, and its larger differences reflect a real difference in risk that model A was
           hiding by treating women as riskier than they are. This is why fairness cannot be reduced to minimising one
           number. The metrics are indispensable for seeing what a model does; deciding what is acceptable requires asking
           which errors harm whom, and how much.'''),
        P('''Group metrics are estimates and carry uncertainty. With about 2,000 applicants per group, an approval rate is
           known to within about two percentage points; for smaller groups, such as women in one region or applicants over
           sixty, the intervals are much wider and apparent differences may be noise. Report the number in each group with
           its metrics, compute intervals by bootstrapping when decisions depend on them, and examine intersections of
           attributes, since a model can treat women and rural applicants acceptably when each is considered alone and
           still fail rural women.'''),
        H('Adjusting decisions'),
        P('''When a model's errors fall unequally and better data are not available, decisions can be adjusted, for example
           with different thresholds for different groups, or with post-processing methods such as Fairlearn's
           ThresholdOptimizer, which chooses group-specific thresholds to satisfy a chosen criterion at the least cost in
           accuracy. In model A, raising the threshold for women from 0.30 to 0.35 would lift their approval rate among
           those who would repay above men's, at the cost of more defaults among approved women. Such adjustments are
           powerful and contested: using group membership in the decision itself is unlawful in some settings, and the
           trade-offs must be made openly, with the people accountable for the decision, rather than buried in code.'''),
        H('Beyond the metrics'),
        LIST(
            'Selective labels: outcomes are observed only for approved applicants, so the data say little about the people who were refused.',
            'Feedback loops: a model that refuses a group generates no new data on that group, which can entrench its errors.',
            'Label bias: if the recorded outcome is itself shaped by past decisions, such as stricter collection in some areas, the model learns that bias.',
            'Contestability: people affected by a decision should be able to understand it, correct wrong data and appeal.',
            'Human oversight: the people using a model must know its limits and have the authority to override it.',
        ),
        H('Documenting a model'),
        P('''Model cards, proposed by Mitchell and colleagues in 2019, are short documents that travel with a model and record
           what a reviewer or user needs to know. Datasheets for datasets, proposed by Gebru and colleagues, do the same for
           data: who collected it, how, for what purpose, and with what gaps. A model card for model B might contain the
           following.'''),
        TABLE(['Section', 'Content for the microloan model'], [
            ['Model details', 'logistic regression on six features; version, date, owner and contact'],
            ['Intended use', 'support, not replace, loan officers for loans of 5,000 to 60,000 MRU; not for other products'],
            ['Factors', 'performance reported by sex and region; other groups not yet assessed'],
            ['Metrics', 'AUC, calibration by group, approval and error rates by group at the 0.30 threshold'],
            ['Evaluation data', 'held-out 40% of applicants; outcomes only for approved loans (selective labels)'],
            ['Ethical considerations', 'use of mobile-money data requires consent; proxy risk; women\'s informal income under-measured without it'],
            ['Caveats and recommendations', 'recalibrate quarterly; monitor group metrics monthly; officers may override with a recorded reason'],
        ]),
        P('''The NIST AI Risk Management Framework places this work in an organisational process with four functions: Govern,
           setting policies, roles and accountability; Map, understanding the context, the people affected and the possible
           harms; Measure, assessing risks with metrics such as those in this lesson; and Manage, acting on the risks and
           monitoring them over time. Fairness is not a box ticked once at launch. It is part of the monitoring that Models
           That Survive Contact and the MLOps course describe, with group metrics tracked alongside accuracy and drift.'''),
        P('''Finally, the most important fairness question is often whether a model should be built at all. A decision with
           serious consequences for people, based on data that measure some groups poorly, with no means for people to
           contest it, may be better made another way. Asking that question early, with the people who will be affected, is
           part of the craft.'''),
        H('Common mistakes'),
        LIST(
            'Checking calibration and accuracy only overall, never by group.',
            'Assuming that excluding a protected attribute makes a model fair.',
            'Optimising one fairness metric without asking which errors harm whom.',
            'Treating outcomes recorded only for approved cases as if they described everyone.',
            'Deploying a model without documentation of its intended use, limits and group performance.',
        ),
        EX('ex1', 'Calibration by group',
           'Compare mean predicted risk with the observed rate in each group.',
           '''For the small table in the starter, compute for each group the mean predicted risk and the observed default
              rate, and print one line per group with the group name and both values rounded to three decimals.''',
           solution='''
            import pandas as pd

            data = pd.DataFrame({"group": ["a", "a", "a", "a", "b", "b", "b", "b"],
                                 "risk": [0.2, 0.2, 0.4, 0.4, 0.3, 0.3, 0.3, 0.3],
                                 "default": [0, 0, 1, 0, 1, 0, 1, 0]})
            for name, sub in data.groupby("group"):
                print(name, round(sub.risk.mean(), 3), round(sub.default.mean(), 3))
            ''',
           expected='''
            a 0.3 0.25
            b 0.3 0.5
            ''',
           hint='Group the rows and compare two means within each group.',
           hints=['data.groupby("group") yields each group name with its rows.'],
           checks=['groupby("group")', 'sub.default.mean()'],
           starter='''
            import pandas as pd

            data = pd.DataFrame({"group": ["a", "a", "a", "a", "b", "b", "b", "b"],
                                 "risk": [0.2, 0.2, 0.4, 0.4, 0.3, 0.3, 0.3, 0.3],
                                 "default": [0, 0, 1, 0, 1, 0, 1, 0]})
            ''',
           explanation='''Both groups receive the same average risk, 0.3, but group a defaults at 25% and group b at 50%:
              the model overestimates group a's risk and underestimates group b's. A single overall comparison, 0.3 predicted
              against 0.375 observed, would hide that the errors run in opposite directions.'''),
        EX('ex2', 'Group metrics and their differences',
           'Compute approval and error rates by group, then the Fairlearn summaries.',
           '''In the starter, repays is the true outcome (1 = repays), approved is the decision and group the sensitive
              feature. For each group print the approval rate, the approval rate among those who repay and the approval
              rate among those who do not, rounded to three decimals. Then print the demographic parity difference and the
              equalized odds difference from fairlearn.metrics, rounded to three decimals.''',
           solution='''
            import pandas as pd
            from fairlearn.metrics import demographic_parity_difference, equalized_odds_difference

            data = pd.DataFrame({"repays": [1, 1, 0, 1, 0, 1, 1, 0, 1, 1],
                                 "approved": [1, 0, 0, 1, 1, 1, 1, 0, 0, 1],
                                 "group": ["a"] * 5 + ["b"] * 5})
            for name, g in data.groupby("group"):
                print(name, round(g.approved.mean(), 3), round(g.approved[g.repays == 1].mean(), 3),
                      round(g.approved[g.repays == 0].mean(), 3))
            dpd = demographic_parity_difference(data.repays, data.approved, sensitive_features=data.group)
            eod = equalized_odds_difference(data.repays, data.approved, sensitive_features=data.group)
            print(round(dpd, 3), round(eod, 3))
            ''',
           expected='''
            a 0.6 0.667 0.5
            b 0.6 0.75 0.0
            0.0 0.5
            ''',
           hint='The approval rate among those who repay is the true positive rate; among those who do not, the false positive rate.',
           hints=['The equalized odds difference is the larger of the true positive rate gap and the false positive rate gap.'],
           checks=['demographic_parity_difference(', 'equalized_odds_difference('],
           starter='''
            import pandas as pd
            from fairlearn.metrics import demographic_parity_difference, equalized_odds_difference

            data = pd.DataFrame({"repays": [1, 1, 0, 1, 0, 1, 1, 0, 1, 1],
                                 "approved": [1, 0, 0, 1, 1, 1, 1, 0, 0, 1],
                                 "group": ["a"] * 5 + ["b"] * 5})
            ''',
           explanation='''Both groups are approved at 60%, so demographic parity holds exactly, yet group a's applicants who
              will not repay are approved half the time and group b's never: the false positive gap of 0.5 dominates the
              equalized odds difference. One criterion can be satisfied while another is badly violated.'''),
        SUMMARY(
            'Measure accuracy, calibration, approval and error rates by group; overall figures hide group differences.',
            'Excluding a protected attribute does not remove its influence when other features act as proxies.',
            'Poor measurement of one group\'s situation is a common cause of unfair errors; better data can fix it.',
            'Demographic parity, equalised odds and calibration conflict when base rates differ; choosing among them is a judgement.',
            'Document models with model cards and manage fairness as an ongoing risk, as the NIST AI RMF describes.',
        ),
    ])

LESSONS = [L7, L8, L9]

QUIZ = quiz('aml-m3-quiz', 'Module 3 quiz: Explaining models and checking fairness', 'aml-m3', difficulty='Advanced', minutes=12, questions=[
    Q('scenario', 'Rainfall and a satellite greenness index are highly correlated. Permutation importance gives greenness zero, but drop-column importance of rainfall is small. What is the best interpretation?',
      ['Rainfall is unimportant', 'The model relies on rainfall, but greenness carries most of the same information and could replace it', 'Greenness causes yield', 'The model is overfitting'], 1,
      '''Permutation measures reliance; drop-column measures unique information.''',
      ('sklearn-permutation', 'Misleading values on strongly correlated features')),
    Q('mcq', 'What does an individual conditional expectation curve show that a partial dependence curve does not?',
      ['The average effect of a feature', 'How each row\'s prediction changes with the feature, revealing interactions', 'The importance ranking', 'The causal effect'], 1,
      '''The partial dependence curve is the average of the ICE curves.''',
      ('sklearn-pdp', 'Individual conditional expectation plots')),
    Q('math', 'With a reference of zero, what are the Shapley values of f(x1, x2) = x1 * x2 at (2, 3)?',
      ['3 and 3', '2 and 3', '6 and 0', '0 and 6'], 0,
      '''The whole output, 6, comes from the interaction, which symmetry splits equally.''',
      ('shap-paper', 'Section 2, Shapley values')),
    Q('true-false', 'True or false: for a single prediction, the SHAP base value plus the SHAP values of all features equals the model\'s output.',
      ['True', 'False'], 0,
      '''This is the efficiency property.''',
      ('shap-docs', 'Introduction to explainable AI with Shapley values')),
    Q('scenario', 'A gradient-boosted classifier gives a feature a SHAP value of +0.8 for one applicant. What does it mean?',
      ['The probability rose by 0.8', 'The feature raised the model\'s log-odds output by 0.8 relative to the base value', 'The feature is the most important', 'Changing the feature would change the outcome by 0.8'], 1,
      '''For most boosted classifiers TreeExplainer explains the raw margin, the log-odds.''',
      ('shap-docs', 'TreeExplainer')),
    Q('scenario', 'A credit model is calibrated overall but over-predicts risk for one group and under-predicts for another. What is a likely cause?',
      ['Too few trees', 'A feature measures one group\'s situation less well than the other\'s', 'The threshold is too high', 'The AUC is too low'], 1,
      '''Measurement bias makes one relationship wrong for each group in opposite directions.''',
      ('fairlearn-assess', 'Assessment')),
    Q('mcq', 'Why does removing the protected attribute from a model rarely make it fair?',
      ['It reduces accuracy', 'Other features act as proxies and still carry the information', 'It is illegal', 'Models need every feature'], 1,
      '''Check outcomes by group regardless of which features are used.''',
      ('fairlearn-assess', 'Assessment')),
    Q('find-the-bug', 'This code is meant to compare ICE-based fertiliser effects for dry and wet fields on a gradient-boosted model. Why do the two results come out identical?',
      ['The grid is too coarse', 'The recursion method only uses the rows to build the grid, so the subsets make no difference', 'kind should be individual', 'The model is linear'], 1,
      '''Use method="brute" to average over the rows passed in.''',
      ('sklearn-pdp', 'Partial dependence computation methods'),
      code='''
        for subset in [dry_fields, wet_fields]:
            pd_ = partial_dependence(model, subset, ["fert_kg"], kind="average", method="recursion")
            print(pd_["average"][0][-1] - pd_["average"][0][0])
        '''),
    Q('multiple-answer', '''Which statements are true? (1) When base rates differ, calibration within groups and equal error
       rates cannot in general both hold. (2) Demographic parity requires equal approval rates. (3) A model card records intended
       use, metrics by group and caveats. (4) Fairness can be fully assessed by one summary number.''',
      ['1, 2 and 3', '1 and 4', '2 and 4', 'All four'], 0,
      '''Choosing which criterion matters is a judgement about which errors harm whom.''',
      ('model-cards', 'Model card sections')),
    Q('code-output', 'What does this print?',
      ['0.5', '0.0', '0.25', '1.0'], 0,
      '''Group a is approved at 1/2 and group b at 2/2, so the difference in approval rates is 0.5.''',
      ('fairlearn-assess', 'demographic_parity_difference'),
      code='''
        import pandas as pd
        d = pd.DataFrame({"approved": [1, 0, 1, 1], "group": ["a", "a", "b", "b"]})
        rates = d.groupby("group").approved.mean()
        print(rates.max() - rates.min())
        '''),
])

FINAL = quiz('aml-final', 'Final quiz: Applied ML', 'aml-m3', difficulty='Advanced', minutes=25, questions=[
    Q('mcq', 'Which forecasting baseline repeats the value from the same season last year?',
      ['Naive', 'Seasonal naive', 'Drift', 'Mean'], 1,
      '''Every forecasting model should be compared with the strongest such baseline.''',
      ('fpp3', 'Section 5.2, Some simple forecasting methods')),
    Q('scenario', 'STL of a monthly series gives a strength of seasonality of 0.98 and remainder standard deviation of 0.3 units. What does this say?',
      ['Seasonality is weak', 'Trend and season explain almost all the variation; little is left as noise', 'The series is stationary', 'The model is overfitting'], 1,
      '''Strength near 1 means the remainder is small relative to the seasonal component.''',
      ('fpp3', 'Section 4.2, STL features')),
    Q('true-false', 'True or false: shuffled k-fold cross-validation gives honest error estimates for a forecasting model with lag features.',
      ['True', 'False'], 1,
      '''Shuffling lets the model train on days just after the ones it is tested on.''',
      ('sklearn-tscv', 'TimeSeriesSplit')),
    Q('mcq', 'Why can a gradient-boosted model not forecast the continuation of an upward trend from calendar features alone?',
      ['It needs more trees', 'A tree predicts averages of training targets, so it cannot predict beyond their range', 'Calendar features are categorical', 'Boosting requires stationarity'], 1,
      '''Use lags, differences, detrending or structural features.''',
      ('sklearn-hgb', 'HistGradientBoostingRegressor')),
    Q('math', 'The naive forecast\'s one-step residual standard deviation is 2. What is its standard deviation 9 steps ahead, assuming independent errors?',
      ['6', '18', '2', '4.5'], 0,
      '''It grows with the square root of the horizon: 2 x 3 = 6.''',
      ('fpp3', 'Section 5.5, Distributional forecasts and prediction intervals')),
    Q('scenario', 'A split-conformal 80% interval covers only 70% of outcomes in the hot season, though it covered 80% in validation. What is the most likely reason?',
      ['The method is invalid', 'Errors are larger in the hot season than in the calibration period', 'The interval is too wide', 'The model has too few features'], 1,
      '''Calibrate and check coverage by season when error size varies through the year.''',
      ('sklearn-hgb', 'Quantile loss')),
    Q('math', 'Ten models have error variance 4 and pairwise correlation 0.5. What is the variance of their average error?',
      ['2.2', '0.4', '2.0', '4.0'], 0,
      '''0.5 x 4 + (1 - 0.5) x 4 / 10 = 2 + 0.2 = 2.2.''',
      ('esl', 'Section 15.2, Definition of random forests')),
    Q('scenario', 'A simple average of five models is worse than the best of them. What is the most likely reason?',
      ['Averaging never helps', 'Weak members pull the average away from the strong ones', 'The models were too diverse', 'The test set is too small'], 1,
      '''Select strong, diverse members, or learn weights by stacking on out-of-fold predictions.''',
      ('sklearn-ensemble', 'Voting regressor')),
    Q('mcq', 'What must a stacking meta-learner be trained on?',
      ['In-sample predictions of the first-level models', 'Out-of-fold predictions of the first-level models', 'The test-set predictions', 'The raw features only'], 1,
      '''In-sample predictions reward the models that overfit most.''',
      ('sklearn-ensemble', 'Stacked generalization')),
    Q('scenario', 'Repeated 10-fold cross-validation shows model A beating model B with a naive paired t-test p-value of 0.01, and a corrected resampled t-test p-value of 0.30. What should you conclude?',
      ['A is better', 'The evidence for a difference is weak; the naive test ignored the overlap between training sets', 'B is better', 'Run more repeats until significant'], 1,
      '''More repeats shrink the naive standard error without adding independent evidence.''',
      ('sklearn-grid-stats', 'Statistical comparison of models using grid search')),
    Q('true-false', 'True or false: the best cross-validated score from a search over hundreds of settings is an unbiased estimate of the chosen model\'s performance.',
      ['True', 'False'], 1,
      '''Use nested cross-validation for an honest estimate.''',
      ('sklearn-nested-cv', 'Nested versus non-nested cross-validation')),
    Q('scenario', 'Partial dependence on fertiliser is gently positive, but ICE curves for dry fields slope down and for wet fields slope steeply up. What should advice based on the model say?',
      ['Apply the average optimal amount everywhere', 'The effect depends on rainfall; recommendations should differ for dry and wet fields', 'Fertiliser has no effect', 'The model is broken'], 1,
      '''Averages can describe no individual case well when features interact.''',
      ('sklearn-pdp', 'Individual conditional expectation plots')),
    Q('mcq', 'What does TreeExplainer use as the reference when called with only a model?',
      ['A vector of zeros', 'The training data distribution recorded in the trees (path-dependent algorithm)', 'The test set', 'A uniform distribution'], 1,
      '''Passing a background data set switches to the interventional algorithm.''',
      ('shap-docs', 'TreeExplainer')),
    Q('scenario', 'A lender\'s model never uses applicants\' sex, but its features predict sex with an AUC of 0.88. What follows?',
      ['The model is fair by construction', 'The model can still treat groups differently; outcomes must be measured by group', 'Sex should be added as a feature', 'The AUC is irrelevant'], 1,
      '''Proxies carry the information the excluded attribute held.''',
      ('fairlearn-assess', 'Assessment')),
    Q('multiple-answer', '''Which belong in a model card? (1) Intended use and out-of-scope uses. (2) Metrics broken down by
       relevant groups. (3) The evaluation data and its limitations. (4) The model's training loss at every epoch.''',
      ['1, 2 and 3', '1 and 4', '2 and 4', 'All four'], 0,
      '''A model card serves reviewers and users, not training diagnostics.''',
      ('model-cards', 'Model card sections')),
    Q('code-output', 'What does this print?',
      ['[5.0, 3.0]', '[4.0, 4.0]', '[8.0, 0.0]', '[2.0, 6.0]'], 0,
      '''v({1}) = 2, v({2}) = 0 and v({1, 2}) = 8, so x1 gets (2 + 8) / 2 = 5 and x2 gets (0 + 6) / 2 = 3.''',
      ('shap-paper', 'Section 2, Shapley values'),
      code='''
        f = lambda a, b: a + a * b
        v0, v1, v2, v12 = f(0, 0), f(2, 0), f(0, 3), f(2, 3)
        print([((v1 - v0) + (v12 - v2)) / 2, ((v2 - v0) + (v12 - v1)) / 2])
        '''),
])
