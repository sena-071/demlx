"""Models That Survive Contact, module 2: Evaluating honestly.

Rewrites mp-l3 and mp-l4 with the same ids and module id (mp-m2).
"""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('mp-m2', 'Evaluating Honestly')

L3 = lesson(
    'mp-l3', 'Splitting Data That Has Time in It', 'mp-m2',
    objectives=[
        'Explain why a random split of time-ordered data measures interpolation instead of forecasting',
        'Validate with TimeSeriesSplit, a gap and a final backtest on the most recent period',
        'Build lag and rolling features that use only the past, and match the smallest lag to the forecast horizon',
        'Join slowly changing data point-in-time, so every feature has the value it had when the prediction was made',
    ],
    prerequisites=[
        'Module 1 of this course: the four kinds of leakage',
        'Training Your First Model, lesson 8: cross-validation and TimeSeriesSplit',
        'pandas: shift, rolling and merge',
    ],
    references=[
        ('sklearn-tscv', 'TimeSeriesSplit: gap, test_size and max_train_size'),
        ('fpp3', 'Chapter 5.10, Time series cross-validation, and 5.2, Some simple forecasting methods'),
        ('pandas-timeseries', 'Time series / date functionality'),
        ('pandas-merging', 'merge_asof'),
        ('sklearn-pitfalls', '11.2 Data leakage'),
    ],
    blocks=[
        P('''Most data that matters in production has a timestamp: sales, payments, sensor readings, sign-ups,
           loan applications. A model trained on it will always be used on rows from after its training data. An
           honest evaluation has to reproduce that: train on the past, test on the future, and never let a feature
           carry information from after the moment of prediction. This lesson shows how much a random split can
           mislead on such data, and the three tools that fix it: time-ordered splits, past-only features, and
           point-in-time joins.'''),
        H('Interpolation is not forecasting'),
        P('''Rows that are close in time are alike. Demand drifts with weather, promotions, competitors and moods that
           no feature records. A random split scatters test days among training days, so for every test day the
           model has seen the day before and the day after. It can fill in the gap, which is interpolation. In
           production it will have to predict tomorrow from yesterday, which is extrapolation, and much harder.'''),
        P('''The synthetic shop below sells for three years with a trend, a weekly pattern, a yearly season, noise,
           and a slowly wandering level of demand (a random walk) that no feature can see. The model only gets the
           day of the week, the day of the year and a time index.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from sklearn.ensemble import HistGradientBoostingRegressor
            from sklearn.model_selection import KFold, TimeSeriesSplit, cross_val_score

            rng = np.random.default_rng(12)
            days = pd.date_range("2023-01-01", "2025-12-31", freq="D")
            n = len(days)
            t = np.arange(n)
            weekly = np.array([0.9, 0.95, 1.0, 1.05, 1.25, 1.4, 0.8])[days.dayofweek]
            season = 1 + 0.15 * np.sin(2 * np.pi * (days.dayofyear - 80) / 365.25)
            noise = rng.normal(0, 8, n)
            regime = np.cumsum(rng.normal(0, 1.2, n))      # slow shifts in demand that no feature records
            sales = ((100 + 0.04 * t) * weekly * season + regime + noise).round()

            df = pd.DataFrame({"date": days, "sales": sales})
            df["dow"] = df.date.dt.dayofweek
            df["doy"] = df.date.dt.dayofyear
            df["lag_1"] = df.sales.shift(1)
            df["lag_7"] = df.sales.shift(7)
            df["mean_7_past"] = df.sales.shift(1).rolling(7).mean()
            df["mean_7_centred"] = df.sales.rolling(7, center=True).mean()
            df = df.dropna().reset_index(drop=True)
            df["t"] = np.arange(len(df))
            print(f"{len(df)} days from {df.date.min().date()} to {df.date.max().date()}")

            model = HistGradientBoostingRegressor(random_state=0)
            splitters = {"shuffled KFold": KFold(5, shuffle=True, random_state=0),
                         "TimeSeriesSplit": TimeSeriesSplit(5)}
            for name, cv in splitters.items():
                mae = -cross_val_score(model, df[["dow", "doy", "t"]], df.sales, cv=cv,
                                       scoring="neg_mean_absolute_error").mean()
                print(f"{name:<17}MAE {mae:.1f}")
            ''', result='''
            1086 days from 2023-01-08 to 2025-12-28
            shuffled KFold   MAE 7.2
            TimeSeriesSplit  MAE 16.6
            ''', run=True, chain=True),
        P('''The same model and features give a mean absolute error of 7.2 units under a shuffled split and 16.6
           when every test fold comes after its training data. The shuffled number is not a slightly optimistic
           version of the truth; it answers a different question. Given the days around a missing day, how well can
           you fill it in? The time index makes it easy: the model finds the neighbouring days and copies their
           level. For forecasting, that question is useless.'''),
        H('How TimeSeriesSplit works'),
        P('''TimeSeriesSplit cuts ordered rows into consecutive test blocks. Each split trains on everything before its
           test block, so the training window expands as the splits move forward. Three parameters shape it:
           test_size fixes the length of each test block, gap leaves out rows between training and test, and
           max_train_size caps the training window so it slides instead of growing. The rows must be sorted by time
           before you split; TimeSeriesSplit uses their positions, not a date column.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt
            from matplotlib.patches import Patch

            splitter = TimeSeriesSplit(n_splits=4, test_size=6, gap=2)
            fig, ax = plt.subplots(figsize=(7, 2.6))
            for i, (train_idx, test_idx) in enumerate(splitter.split(np.arange(40))):
                print(f"split {i + 1}: train {train_idx.min()}-{train_idx.max()}, "
                      f"gap {train_idx.max() + 1}-{test_idx.min() - 1}, test {test_idx.min()}-{test_idx.max()}")
                ax.broken_barh([(train_idx.min(), len(train_idx))], (i - 0.35, 0.7), color="#0072B2")
                ax.broken_barh([(train_idx.max() + 1, 2)], (i - 0.35, 0.7), color="#D1D5DB")
                ax.broken_barh([(test_idx.min(), len(test_idx))], (i - 0.35, 0.7), color="#D55E00")
            ax.set_yticks(range(4), [f"split {i + 1}" for i in range(4)])
            ax.invert_yaxis()
            ax.set_axisbelow(True)
            ax.set_xlabel("day (row position after sorting by time)")
            ax.grid(axis="y", visible=False)
            ax.legend(handles=[Patch(color="#0072B2", label="train"), Patch(color="#D1D5DB", label="gap"),
                               Patch(color="#D55E00", label="test")], loc="lower left", bbox_to_anchor=(0, 1.0),
                      ncol=3, frameon=False)
            ''', result='''
            split 1: train 0-13, gap 14-15, test 16-21
            split 2: train 0-19, gap 20-21, test 22-27
            split 3: train 0-25, gap 26-27, test 28-33
            split 4: train 0-31, gap 32-33, test 34-39
            ''', run=True, chain=True, figure='mp-ts-splits'),
        FIG('mp-ts-splits', 'Four horizontal bars, one per split. Each starts with a blue training block from day 0 that grows longer from split to split, then a short grey gap of two days, then an orange test block of six days. The test blocks follow each other without overlap up to day 39.',
            '''TimeSeriesSplit with four splits, test blocks of six days and a gap of two. Training always ends before
               testing begins, and each split adds the previous test block to the training data.'''),
        H('Expanding or sliding window?'),
        P('''By default each split trains on all earlier rows, an expanding window. That is right when the
           relationship between features and target is stable, because more data means lower variance. When the
           world changes, old rows can describe a market that no longer exists, and a sliding window of recent
           history may predict better. max_train_size=365 keeps only the latest year in every split. Treat the
           window length as a hyperparameter: compare a few lengths under the same TimeSeriesSplit and keep the one
           with the lowest error. Whichever you choose, the deployed model must be retrained on the same window, or
           the evaluation describes a different model from the one that runs.'''),
        H('Features that look into the future'),
        P('''A time-ordered split is necessary but not sufficient. A feature can leak the future on its own. The
           classic example is a rolling mean computed with center=True, or with a window that includes the current
           row: the value for Monday then uses Monday's own sales and the days after it. Both are common defaults in
           tutorials about smoothing, which is a different task from forecasting.'''),
        F(r'\bar{y}^{(k)}_t = \frac{1}{k}\sum_{j=1}^{k} y_{t-j}',
          (r'\bar{y}^{(k)}_t', 'the past-only rolling mean used as a feature for day t'),
          ('k', 'the window length, here 7 days'),
          (r'y_{t-j}', 'sales j days before day t; the sum starts at j = 1, so day t itself is excluded')),
        P('''In pandas, the past-only version is shift(1) followed by rolling(k): shift moves every value one row
           down, so the window for day t ends on day t - 1. The data above holds both versions. Compare them under
           both splitters, with the same lags in each feature set.'''),
        CODE('python', '''
            past_only = ["dow", "doy", "lag_1", "lag_7", "mean_7_past"]
            centred = ["dow", "doy", "lag_1", "lag_7", "mean_7_centred"]
            for name, cv in splitters.items():
                for label, cols in [("past-only", past_only), ("centred", centred)]:
                    mae = -cross_val_score(model, df[cols], df.sales, cv=cv,
                                           scoring="neg_mean_absolute_error").mean()
                    print(f"{name:<17}{label:<10}MAE {mae:.1f}")
            ''', result='''
            shuffled KFold   past-only MAE 8.5
            shuffled KFold   centred   MAE 7.4
            TimeSeriesSplit  past-only MAE 9.6
            TimeSeriesSplit  centred   MAE 8.0
            ''', run=True, chain=True),
        P('''Under TimeSeriesSplit the centred feature still wins, 8.0 against 9.6, because the leak lives inside the
           feature: a correct split cannot remove it. The honest model has an error of 9.6 units a day. Notice also
           that the shuffled split flatters even the honest feature set (8.5), because nearby days still sit in the
           training folds. Both mistakes push in the same direction, and together they would have you promise an
           error of 7.4 for a model that delivers 9.6.'''),
        H('Match the lags to the horizon'),
        P('''lag_1 is yesterday's sales. That is a legitimate feature only if, when the forecast is made, yesterday's
           sales are known. For a forecast made each evening for the next day, they are. For a forecast made on
           Monday for the whole of next week, the value of lag_1 for next Sunday is Saturday's sales, which do not
           exist yet. The rule is simple: for a forecast h steps ahead, the smallest usable lag is h. Many teams
           build one model per horizon, or compute every feature from the data available at the forecast origin
           and pass the horizon as a feature.'''),
        H('A backtest and a baseline'),
        P('''Cross-validation helps you choose a model. The number you report should come from a backtest that
           mimics deployment: train on everything before a cut-off date, predict the period after it, and compare
           with a baseline that a sceptical manager could compute in a spreadsheet. For daily retail data, the
           seasonal naive forecast, "the same as the same day last week", is the baseline to beat.'''),
        CODE('python', '''
            train = df[df.date < "2025-07-01"]
            test = df[df.date >= "2025-07-01"]
            fitted = HistGradientBoostingRegressor(random_state=0).fit(train[past_only], train.sales)
            mae_model = np.mean(np.abs(test.sales - fitted.predict(test[past_only])))
            mae_naive = np.mean(np.abs(test.sales - test.lag_7))
            print(f"train {len(train)} days, test {len(test)} days")
            print(f"model MAE {mae_model:.1f}, seasonal naive MAE {mae_naive:.1f}")
            ''', result='''
            train 905 days, test 181 days
            model MAE 9.3, seasonal naive MAE 10.3
            ''', run=True, chain=True),
        P('''The model beats the baseline by one unit a day, about 10% of the naive error. That is a modest, honest
           result, and the baseline gives it meaning: without it, nobody could tell whether an error of 9.3 is good.
           In real projects, the baseline wins more often than people expect, and a model that does not beat it
           should not ship. If it wins only in some months, report that too; a single averaged number can hide a
           model that fails every December.'''),
        P('''One cut-off date gives one estimate, and a single half-year can be unusual. A rolling-origin
           evaluation repeats the backtest from several origins, for example the first day of each of the last six
           months, retraining each time on everything before the origin and forecasting the month after it. The
           spread of the six errors shows how stable the model is, and a month where it loses to the baseline is a
           question to answer before release, not after.'''),
        H('Labels defined over a window, and why the gap exists'),
        P('''Many targets are defined over a future window: total sales over the next three days, churn within 60
           days, default within 12 months. The label for day t then uses data up to day t + h. If a training row
           sits within h days of the start of the test block, its label overlaps the test period, and the model is
           partly trained on test-period outcomes. The gap parameter removes exactly those rows.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd

            s = pd.DataFrame({"day": np.arange(12), "sales": [5, 7, 6, 9, 8, 10, 12, 11, 13, 12, 14, 15]})
            H = 3
            s["next_3_total"] = sum(s["sales"].shift(-k) for k in range(1, H + 1))
            print(f"label: total sales over the next {H} days")
            print(s.to_string(index=False))
            ''', result='''
            label: total sales over the next 3 days
             day  sales  next_3_total
               0      5          22.0
               1      7          23.0
               2      6          27.0
               3      9          30.0
               4      8          33.0
               5     10          36.0
               6     12          36.0
               7     11          39.0
               8     13          41.0
               9     12           NaN
              10     14           NaN
              11     15           NaN
            ''', run=True),
        P('''The label of day 6 adds the sales of days 7, 8 and 9. If the test block starts on day 9, the training
           label of day 6 already contains a test-period value, and so do the labels of days 7 and 8. With a horizon
           of h, set gap to at least h so that no training label reaches into the test block. The last h rows of the
           whole dataset have no label yet; they are not missing data to impute, they are the future.'''),
        H('Point-in-time joins'),
        P('''Features often come from other tables that change over time: a credit bureau score refreshed monthly, a
           customer's plan, a product's price. Joining on the customer id alone attaches the latest value, which for
           historical rows is a value from their future. pandas.merge_asof joins each row to the most recent record
           at or before its own timestamp, which is the value a live system would have seen.'''),
        CODE('python', '''
            import pandas as pd

            scores = pd.DataFrame({
                "customer": ["A", "A", "A", "B", "B"],
                "as_of": pd.to_datetime(["2025-01-05", "2025-03-01", "2025-06-10", "2025-02-01", "2025-05-20"]),
                "bureau_score": [640, 610, 520, 700, 705],
            })
            apps = pd.DataFrame({
                "customer": ["A", "B", "A"],
                "applied": pd.to_datetime(["2025-03-15", "2025-03-01", "2025-07-01"]),
            })
            latest = scores.sort_values("as_of").groupby("customer").tail(1)[["customer", "bureau_score"]]
            print(apps.merge(latest, on="customer").to_string(index=False))
            print()
            point_in_time = pd.merge_asof(apps.sort_values("applied"), scores.sort_values("as_of"),
                                          left_on="applied", right_on="as_of", by="customer",
                                          direction="backward")
            print(point_in_time.to_string(index=False))
            ''', result='''
            customer    applied  bureau_score
                   A 2025-03-15           520
                   B 2025-03-01           705
                   A 2025-07-01           520

            customer    applied      as_of  bureau_score
                   B 2025-03-01 2025-02-01           700
                   A 2025-03-15 2025-03-01           610
                   A 2025-07-01 2025-06-10           520
            ''', run=True),
        P('''Customer A's March application gets a score of 520 from the naive join, a score computed in June after
           their finances had worsened. If A later defaulted, the model learns that 520 predicts default, using
           information that did not exist when the application was decided. merge_asof gives 610, the score on
           file in March. Both tables must be sorted by their time columns, and direction="backward" means "the
           latest record at or before". Feature stores exist largely to make this join automatic and correct at
           scale.'''),
        H('Many entities over time'),
        P('''Customer and patient data mixes two structures: many entities, each observed many times. A time-based
           split puts each customer's early rows in training and later rows in test, which matches deployment for
           existing customers. It does not tell you how the model does for customers it has never seen. If new
           customers matter, as they do for sign-up fraud or first-time borrowers, report the test error twice: for
           customers present in the training period and for those who first appear in the test period. A large
           difference is common and is exactly the kind of fact a decision maker needs. A grouped split alone, such
           as GroupKFold, keeps customers apart but mixes periods, so it reintroduces the interpolation problem.'''),
        WARN('''Watch for late-arriving data too. A transaction table may receive corrections for weeks. A row
                "as of" 1 March in today's warehouse can differ from what the table held on 1 March. If the source
                keeps an ingestion timestamp, filter on it rather than on the event date.'''),
        H('Common mistakes'),
        LIST(
            'Shuffling time-ordered rows into folds, or passing unsorted rows to TimeSeriesSplit.',
            'Rolling means with center=True, or without shift(1), used as forecasting features.',
            'Using lag_1 for a forecast several days ahead, when yesterday will not be known yet.',
            'Labels defined over a future window with no gap between training and test.',
            'Joining slowly changing tables on the id alone instead of point-in-time.',
            'Reporting a cross-validation score without a backtest on the most recent period and a naive baseline.',
        ),
        EX('ex1', 'Lag and past-only rolling features',
           'Build features that a live system could compute.',
           '''Given the DataFrame s with columns day and orders, add lag_1 (the previous day's orders) and
              mean_3_past (the mean of the three previous days, excluding the current day), rounded to two decimals.
              Print s with to_string(index=False).''',
           solution='''
            import pandas as pd

            s = pd.DataFrame({"day": pd.date_range("2026-03-01", periods=8, freq="D"),
                              "orders": [12, 15, 11, 18, 21, 9, 14, 16]})
            s["lag_1"] = s["orders"].shift(1)
            s["mean_3_past"] = s["orders"].shift(1).rolling(3).mean().round(2)
            print(s.to_string(index=False))
            ''',
           expected='''
                   day  orders  lag_1  mean_3_past
            2026-03-01      12    NaN          NaN
            2026-03-02      15   12.0          NaN
            2026-03-03      11   15.0          NaN
            2026-03-04      18   11.0        12.67
            2026-03-05      21   18.0        14.67
            2026-03-06       9   21.0        16.67
            2026-03-07      14    9.0        16.00
            2026-03-08      16   14.0        14.67
            ''',
           hint='shift(1) moves each value down one row, so row t holds the value of row t - 1.',
           hints=['Apply rolling(3).mean() after shift(1), not before, so the window ends on the previous day.'],
           checks=['shift(1)', 'rolling(3).mean()', 'to_string(index=False)'],
           starter='''
            import pandas as pd

            s = pd.DataFrame({"day": pd.date_range("2026-03-01", periods=8, freq="D"),
                              "orders": [12, 15, 11, 18, 21, 9, 14, 16]})
            ''',
           explanation='''The first three rows have no complete three-day history, so mean_3_past is missing there,
              as it would be in production on the first days of a new shop. The value for 4 March, 12.67, is the
              mean of 12, 15 and 11, the three days before it; 4 March's own 18 is not included.'''),
        EX('ex2', 'Time splits with a gap',
           'Configure TimeSeriesSplit for a label with a three-day horizon.',
           '''A label is defined over the next three days, so training and test must be separated by a gap of 3.
              Split 24 ordered rows with TimeSeriesSplit(n_splits=3, test_size=4, gap=3) and print each split as
              "split i: train a-b, test c-d", counting splits from 0.''',
           solution='''
            import numpy as np
            from sklearn.model_selection import TimeSeriesSplit

            for i, (tr, te) in enumerate(TimeSeriesSplit(n_splits=3, test_size=4, gap=3).split(np.arange(24))):
                print(f"split {i}: train {tr.min()}-{tr.max()}, test {te.min()}-{te.max()}")
            ''',
           expected='''
            split 0: train 0-8, test 12-15
            split 1: train 0-12, test 16-19
            split 2: train 0-16, test 20-23
            ''',
           hint='split() needs something with 24 rows; np.arange(24) is enough.',
           hints=['Each split yields two index arrays; their min() and max() give the ranges.'],
           checks=['TimeSeriesSplit(n_splits=3, test_size=4, gap=3)', 'enumerate(', '.split(np.arange(24))'],
           starter='''
            import numpy as np
            from sklearn.model_selection import TimeSeriesSplit
            ''',
           explanation='''Rows 9 to 11 are skipped before the first test block, 13 to 15 before the second and so
              on. Their three-day labels would include test-period values, so leaving them out keeps the test
              outcomes out of training.'''),
        SUMMARY(
            'A random split of time-ordered data measures interpolation; production needs extrapolation, which is harder.',
            'TimeSeriesSplit trains on the past and tests on the next block; gap protects labels defined over a future window.',
            'Rolling features must use shift(1) and exclude the current row, and the smallest lag must match the horizon.',
            'Report a backtest on the most recent period against a seasonal naive baseline.',
            'Join changing tables point-in-time with merge_asof, so each row sees only what was known at its timestamp.',
        ),
    ])

L4 = lesson(
    'mp-l4', 'Choosing a Threshold on Purpose', 'mp-m2',
    objectives=[
        'Derive the cost-minimising threshold from the costs of false positives and false negatives',
        'Choose a threshold empirically from out-of-fold predictions, and with TunedThresholdClassifierCV',
        'Set decisions by review capacity or by several bands when a single threshold does not fit the process',
        'Recognise when a threshold must be revisited: changed costs, changed prevalence, or a recalibrated model',
    ],
    prerequisites=[
        'Lesson 2 of this course: precision, recall, average precision and calibration for rare events',
        'Training Your First Model, lesson 6: predict_proba and thresholds',
    ],
    references=[
        ('sklearn-threshold', '3.3 Tuning the decision threshold for class prediction'),
        ('sklearn-calibration', '1.16 Probability calibration'),
        ('sklearn-metrics', 'Confusion matrix and custom scorers with make_scorer'),
        ('esl', 'Section 2.4, Statistical decision theory'),
        ('google-mlcc', 'Thresholding and the confusion matrix'),
    ],
    blocks=[
        P('''A classifier that outputs probabilities does not make decisions. Something has to turn a probability into
           an action: block the payment or let it through, call the customer or not, send the part for inspection or
           ship it. In scikit-learn that something is predict, which uses a threshold of 0.5. That default is right
           only when the two kinds of mistake cost the same and the probabilities are calibrated. In most real
           problems neither holds. This lesson shows how to choose a threshold from the business consequences of
           each mistake, how to do it without touching the test set, and when the answer changes.'''),
        H('The cost-minimising rule'),
        P('''Suppose a missed fraud costs 200 (the average loss) and an investigation of a legitimate payment costs 5
           (an analyst's time and a delayed customer). For a payment with fraud probability p, flagging it costs 5
           if it turns out to be legitimate, which happens with probability 1 - p. Not flagging costs 200 if it is
           fraud, with probability p. Flag whenever the expected cost of not flagging is larger.'''),
        F(r'p \cdot C_{FN} > (1 - p)\cdot C_{FP} \iff p > t^{*} = \frac{C_{FP}}{C_{FP} + C_{FN}}',
          ('p', 'the predicted probability that the case is positive'),
          (r'C_{FN}', 'the cost of a false negative: a positive case that is not flagged'),
          (r'C_{FP}', 'the cost of a false positive: a negative case that is flagged'),
          (r't^{*}', 'the threshold that minimises expected cost, if p is calibrated')),
        P('''With costs of 5 and 200, t* = 5 / 205 = 0.024. A payment with a 3% chance of fraud should be investigated,
           because 3% of 200 is 6, more than the 5 an investigation costs. The rule assumes costs measured relative to
           the correct decision; if correct decisions also have values, use the differences between the right and
           wrong action for each class. Two conditions make it valid: the probabilities must be calibrated, and the
           costs must be per case and roughly constant. When either fails, choose the threshold empirically.'''),
        H('Choosing the threshold from data'),
        P('''The empirical method evaluates the total cost at many thresholds on predictions the model did not train
           on, and keeps the cheapest. Use out-of-fold predictions from the training data, never the test set, or the
           chosen threshold is tuned to the test set and the reported cost is optimistic. The data is the rare-event
           payments set from lesson 2.'''),
        F(r'\mathrm{Cost}(t) = C_{FN}\cdot \mathrm{FN}(t) + C_{FP}\cdot \mathrm{FP}(t)',
          (r'\mathrm{FN}(t), \mathrm{FP}(t)', 'the numbers of false negatives and false positives when flagging every case with p at least t')),
        CODE('python', '''
            import numpy as np
            from sklearn.datasets import make_classification
            from sklearn.ensemble import HistGradientBoostingClassifier
            from sklearn.metrics import confusion_matrix
            from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split

            X, y = make_classification(n_samples=20000, n_features=12, n_informative=6, weights=[0.98],
                                       flip_y=0.005, class_sep=1.0, random_state=7)
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)
            C_FN, C_FP = 200, 5

            def cost(y_true, y_pred):
                tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
                return C_FN * fn + C_FP * fp

            model = HistGradientBoostingClassifier(random_state=0)
            cv = StratifiedKFold(5, shuffle=True, random_state=0)
            oof = cross_val_predict(model, X_train, y_train, cv=cv, method="predict_proba")[:, 1]
            thresholds = np.linspace(0.005, 0.5, 100)
            costs = np.array([cost(y_train, (oof >= t).astype(int)) for t in thresholds])
            best = thresholds[costs.argmin()]
            print(f"training cost at 0.5: {cost(y_train, (oof >= 0.5).astype(int))}")
            print(f"best threshold {best:.3f}, training cost {costs.min()}")
            print(f"rule C_FP / (C_FP + C_FN) = {C_FP / (C_FP + C_FN):.4f}")
            ''', result='''
            training cost at 0.5: 45435
            best threshold 0.025, training cost 23425
            rule C_FP / (C_FP + C_FN) = 0.0244
            ''', run=True, chain=True),
        P('''The search lands on 0.025, almost exactly the 0.0244 the rule predicts, because gradient boosting trained
           on the natural class balance produced well-calibrated probabilities (lesson 2 checked this). Moving the
           threshold from 0.5 to 0.025 halves the out-of-fold cost. The curve below shows the whole picture.'''),
        CODE('python', '''
            import matplotlib.pyplot as plt

            fig, ax = plt.subplots()
            ax.plot(thresholds, costs / 1000)
            ax.axvline(best, color="#D55E00", linestyle="--", linewidth=1.5)
            ax.text(best * 1.1, costs.max() / 1000 * 0.95, f"lowest cost at {best:.3f}", color="#4B5563")
            ax.set_xscale("log")
            ax.set_xticks([0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5], ["0.005", "0.01", "0.02", "0.05", "0.1", "0.2", "0.5"])
            ax.minorticks_off()
            ax.set_xlabel("threshold (log scale)")
            ax.set_ylabel("total cost on training folds (thousands)")
            ''', result='', run=True, chain=True, figure='mp-cost-curve'),
        FIG('mp-cost-curve', 'A U-shaped curve of total cost against threshold on a log scale. Cost is high at thresholds near 0.005, falls to a minimum of about 23 thousand near 0.025, marked by a dashed vertical line, and rises steadily to about 45 thousand at 0.5.',
            '''Total cost of the out-of-fold decisions at each threshold. Very low thresholds drown the analysts in
               false alarms; high ones miss frauds that cost forty times more. The bottom of the curve is flat: any
               threshold between about 0.01 and 0.04 costs within about 5% of the minimum.'''),
        H('Checking the choice on the test set'),
        P('''With the threshold fixed from training data, the test set gives an honest estimate of what the decision
           rule will cost.'''),
        CODE('python', '''
            fitted = model.fit(X_train, y_train)
            p_test = fitted.predict_proba(X_test)[:, 1]
            for t in [0.5, best]:
                tn, fp, fn, tp = confusion_matrix(y_test, (p_test >= t).astype(int)).ravel()
                print(f"threshold {t:.3f}: caught {tp} of {tp + fn}, false alarms {fp}, cost {C_FN * fn + C_FP * fp}")
            ''', result='''
            threshold 0.500: caught 47 of 136, false alarms 6, cost 17830
            threshold 0.025: caught 99 of 136, false alarms 397, cost 9385
            ''', run=True, chain=True),
        P('''At 0.5 the model looks precise, with only six false alarms, and misses 89 frauds. At 0.025 it catches 99 of
           136 frauds and raises 397 false alarms, and the total cost falls by almost half. Whether 397 investigations
           are possible is a separate question, which the capacity section below takes up. Notice that nothing about
           the model changed. Only the decision rule did, and it was worth more than most model improvements would
           be.'''),
        H('Where the costs come from, and what if they are wrong'),
        P('''Costs rarely arrive as clean numbers. The cost of a missed fraud is the average loss, minus what is
           recovered, plus chargeback fees. The cost of a false alarm includes an analyst's time and the chance that an
           annoyed customer leaves. Agree the figures with the people who own them, finance and operations, and
           write them down with the model. Then test how much the decision depends on them. Here the true cost of a
           missed fraud is 200; what happens if the team had assumed something else?'''),
        CODE('python', '''
            for assumed in [50, 100, 200, 400, 800]:
                t = C_FP / (C_FP + assumed)
                tn, fp, fn, tp = confusion_matrix(y_test, (p_test >= t).astype(int)).ravel()
                print(f"assumed C_FN {assumed:>3}: threshold {t:.3f}, alerts {tp + fp:>4}, true cost {C_FN * fn + C_FP * fp}")
            ''', result='''
            assumed C_FN  50: threshold 0.091, alerts  159, true cost 12415
            assumed C_FN 100: threshold 0.048, alerts  263, true cost 10270
            assumed C_FN 200: threshold 0.024, alerts  515, true cost 9480
            assumed C_FN 400: threshold 0.012, alerts 1217, true cost 10325
            assumed C_FN 800: threshold 0.006, alerts 2630, true cost 14725
            ''', run=True, chain=True),
        P('''Getting the cost wrong by a factor of two in either direction raises the real cost by about 8 to 9%.
           Getting it wrong by a factor of four raises it by 31 to 55%, and the number of alerts swings between 159
           and 2,630. So the costs do not need to be exact, but their order of magnitude matters a great deal. A table
           like this one is also the clearest way to show stakeholders what their choice of numbers implies for the
           review team.'''),
        H('Benefits as well as costs'),
        P('''Some decisions have a payoff rather than a loss. A telecom offers a discount to customers likely to
           leave. Contacting a customer costs 2. A customer who would have left and receives the offer stays with
           probability 0.3, and a retained customer is worth 50. Contacting a customer with churn probability p is
           worth p × 0.3 × 50 - 2 on average, which is positive when p is above 2 / 15, about 0.13.'''),
        F(r'p \cdot r \cdot V > C \iff p > \frac{C}{r\,V}',
          ('C', 'the cost of acting on one case, such as contacting a customer'),
          ('r', 'the probability that acting changes the outcome for a true positive'),
          ('V', 'the value of a changed outcome, such as a retained customer')),
        P('''The factor r is easy to forget, and it matters most. A churn model predicts who will leave, not who can
           be persuaded to stay; some customers will leave whatever you offer. Estimating r needs an experiment, for
           example offering the discount to a random half of the high-risk customers. Uplift modelling goes one step
           further and predicts the effect of the action for each customer directly.'''),
        H('TunedThresholdClassifierCV'),
        P('''scikit-learn wraps this procedure in TunedThresholdClassifierCV. It cross-validates the threshold on the
           training data with any scorer, then refits the model on all of it; predict uses the tuned threshold.
           A cost is something to minimise, so the scorer is built with greater_is_better=False.'''),
        CODE('python', '''
            from sklearn.metrics import make_scorer
            from sklearn.model_selection import TunedThresholdClassifierCV

            scorer = make_scorer(cost, greater_is_better=False)
            tuned = TunedThresholdClassifierCV(HistGradientBoostingClassifier(random_state=0),
                                               scoring=scorer, cv=cv).fit(X_train, y_train)
            tn, fp, fn, tp = confusion_matrix(y_test, tuned.predict(X_test)).ravel()
            print(f"tuned threshold {tuned.best_threshold_:.3f}")
            print(f"test: caught {tp} of {tp + fn}, false alarms {fp}, cost {C_FN * fn + C_FP * fp}")
            ''', result='''
            tuned threshold 0.020
            test: caught 100 of 136, false alarms 553, cost 9965
            ''', run=True, chain=True),
        P('''It chooses 0.020 and a test cost of 9,965, slightly worse than the 9,385 of the manual search. Neither
           method is wrong: they search different grids of thresholds and average the folds differently, and the
           bottom of the cost curve is flat. A difference of 6% between two thresholds chosen on the same training
           data is within the noise of a test set with 136 frauds. The lesson is not which tool won, but that both
           are around 0.02 to 0.025 and far from 0.5.'''),
        H('When the constraint is capacity'),
        P('''Sometimes costs are not the binding constraint: the fraud team can review 60 payments a day, full stop.
           The decision then becomes "review the 60 highest-scoring payments", and the threshold is whatever score the
           60th payment has. In lesson 2, precision among the top 1% of test payments was 0.850. If the cost-based
           rule asks for 400 reviews a day and the team can do 60, report both numbers to the decision makers: the
           gap is the value of hiring, or of automating the most obvious cases.'''),
        H('More than two actions'),
        P('''Many processes have more than two outcomes. A lender might approve automatically, send to a human
           underwriter, or decline. Two thresholds create three bands, and each band is chosen with the same logic:
           the review band sits where a human's judgement is worth its cost.'''),
        CODE('python', '''
            import numpy as np
            import pandas as pd

            rng = np.random.default_rng(5)
            p_default = np.round(rng.beta(1.3, 9, 10), 3)
            decision = np.select([p_default >= 0.30, p_default >= 0.08], ["decline", "review"], default="approve")
            print(pd.DataFrame({"p_default": p_default, "decision": decision}).to_string(index=False))
            print(pd.Series(decision).value_counts().to_string())
            ''', result='''
             p_default decision
                 0.045  approve
                 0.265   review
                 0.170   review
                 0.123   review
                 0.065  approve
                 0.084   review
                 0.051  approve
                 0.135   review
                 0.025  approve
                 0.396  decline
            review     5
            approve    4
            decline    1
            ''', run=True),
        P('''np.select tests the conditions in order, so a probability of 0.396 matches the first condition and is
           declined before the second is checked. Fix the order of the conditions from the strictest to the most
           lenient. In a real system the band edges come from costs, from the underwriters' capacity and from the
           law: in many countries a declined applicant is entitled to reasons, which is a reason to keep the
           automatic decline band narrow. Measure each band separately after release: the share of cases it
           receives, and its error rate once outcomes arrive.'''),
        H('One threshold, several groups'),
        P('''A single threshold applied to everyone can produce very different error rates for different groups,
           for example by region or age, when the model's scores are distributed differently in each. Check
           precision and recall by group at the chosen threshold before release. Setting a different threshold for
           each group can equalise some error rates, but it treats people differently on purpose, which may be
           unlawful where the groups are protected characteristics. The course Applied ML covers fairness metrics
           and these trade-offs; for now, the habit to build is to look at errors by group whenever a threshold
           decides something about people.'''),
        H('When to revisit a threshold'),
        TABLE(['Change', 'Effect on the best threshold'], [
            ['The cost of a missed positive rises', 'The threshold falls: flag more cases'],
            ['Investigations become cheaper, for example after automation', 'The threshold falls'],
            ['The model is retrained or recalibrated', 'The probabilities change meaning; re-derive or re-tune the threshold'],
            ['Prevalence changes, for example a fraud wave', 'With calibrated probabilities, t* stays the same but the number of alerts changes; if the model is not recalibrated, its probabilities are now off and t* must be re-tuned'],
            ['Capacity changes', 'A capacity-based threshold must be recomputed at the new number of reviews'],
        ]),
        TIP('''Store the threshold with the model version, not in application code. When the model is replaced, the
               threshold is replaced with it, and the record of which threshold produced which decisions survives
               for audits. Log the probability with every decision as well, so that a new threshold can be
               evaluated on past traffic before it goes live.'''),
        H('Common mistakes'),
        LIST(
            'Using predict, and so 0.5, for a problem with asymmetric costs.',
            'Choosing the threshold on the test set and then reporting the test cost.',
            'Applying the formula t* = C_FP / (C_FP + C_FN) to probabilities from a reweighted or uncalibrated model.',
            'Treating a small difference in cost between nearby thresholds as meaningful.',
            'Keeping the old threshold after retraining, recalibrating or changing the costs.',
        ),
        EX('ex1', 'Thresholds from costs',
           'Apply the cost-minimising rule to three cost settings.',
           '''For each pair (C_FN, C_FP) in [(200, 5), (50, 10), (10, 10)], compute the threshold
              C_FP / (C_FP + C_FN) and print a line in the format "C_FN=200  C_FP=5   threshold 0.024", with
              C_FN left-aligned in 4 characters and C_FP in 3.''',
           solution='''
            for c_fn, c_fp in [(200, 5), (50, 10), (10, 10)]:
                print(f"C_FN={c_fn:<4} C_FP={c_fp:<3} threshold {c_fp / (c_fp + c_fn):.3f}")
            ''',
           expected='''
            C_FN=200  C_FP=5   threshold 0.024
            C_FN=50   C_FP=10  threshold 0.167
            C_FN=10   C_FP=10  threshold 0.500
            ''',
           hint='The threshold is the false-positive cost divided by the sum of both costs.',
           hints=['f"{value:<4}" left-aligns a value in a field four characters wide.'],
           checks=['c_fp / (c_fp + c_fn)', 'for c_fn, c_fp in'],
           starter='''
            for c_fn, c_fp in [(200, 5), (50, 10), (10, 10)]:
                ...
            ''',
           explanation='''Only when both mistakes cost the same does the threshold come out at 0.5. When a miss costs
              five times as much as a false alarm, the threshold drops to 1/6; at forty times, to about 0.024.'''),
        EX('ex2', 'Find the cheapest threshold',
           'Search a grid of thresholds for the lowest total cost.',
           '''y_val and proba are given. A false negative costs 100 and a false positive costs 4. For thresholds
              0.05, 0.10, ..., 0.95 (np.round(np.arange(0.05, 0.96, 0.05), 2)), flag cases with proba >= t, count
              false negatives and false positives, and keep the threshold with the lowest cost (the first one, if
              there is a tie). Print "best threshold 0.30, cost 428" in that format, then "cost at 0.50:" and the
              cost at 0.5.''',
           solution='''
            import numpy as np

            rng = np.random.default_rng(4)
            y_val = (rng.random(2000) < 0.05).astype(int)
            proba = np.clip(np.where(y_val == 1, rng.beta(4, 3, 2000), rng.beta(1.2, 12, 2000)), 0, 1)

            best_t, best_cost = None, None
            for t in np.round(np.arange(0.05, 0.96, 0.05), 2):
                pred = proba >= t
                fn = int(((~pred) & (y_val == 1)).sum())
                fp = int((pred & (y_val == 0)).sum())
                c = 100 * fn + 4 * fp
                if best_cost is None or c < best_cost:
                    best_t, best_cost = t, c
            print(f"best threshold {best_t:.2f}, cost {best_cost}")
            pred = proba >= 0.5
            print("cost at 0.50:", 100 * int(((~pred) & (y_val == 1)).sum()) + 4 * int((pred & (y_val == 0)).sum()))
            ''',
           expected='''
            best threshold 0.30, cost 428
            cost at 0.50: 3508
            ''',
           hint='A false negative is a positive case that is not flagged: (~pred) & (y_val == 1).',
           hints=['Keep the best threshold and cost in two variables and update them only when the new cost is strictly lower.'],
           checks=['100 * fn + 4 * fp', '(~pred) & (y_val == 1)', 'c < best_cost'],
           starter='''
            import numpy as np

            rng = np.random.default_rng(4)
            y_val = (rng.random(2000) < 0.05).astype(int)
            proba = np.clip(np.where(y_val == 1, rng.beta(4, 3, 2000), rng.beta(1.2, 12, 2000)), 0, 1)
            ''',
           explanation='''Moving the threshold from 0.5 to 0.3 cuts the cost from 3,508 to 428, because at 0.5 many
              positives score just below the line and each miss costs 25 false alarms. In a real project, y_val and
              proba would be out-of-fold predictions, and the chosen threshold would then be checked once on the
              test set.'''),
        SUMMARY(
            'The default threshold of 0.5 is only right for equal costs and calibrated probabilities.',
            'With calibrated probabilities, the cost-minimising threshold is C_FP / (C_FP + C_FN).',
            'Choose thresholds on out-of-fold predictions, by hand or with TunedThresholdClassifierCV, and check them once on the test set.',
            'Capacity limits and multi-band processes are thresholds too, chosen from the same costs and constraints.',
            'Revisit the threshold whenever the costs, the model, its calibration or the capacity change.',
        ),
    ])

LESSONS = [L3, L4]

QUIZ = quiz('mp-m2-quiz', 'Module 2 quiz: Evaluating honestly', 'mp-m2', difficulty='Advanced', minutes=14, questions=[
    Q('scenario', '''A demand model scores MAE 7 with shuffled 5-fold cross-validation and MAE 16 with TimeSeriesSplit.
       The features include a time index. Which number should guide the deployment decision, and why?''',
      ['MAE 7, because shuffled folds use more training data', 'MAE 16, because only time-ordered folds test prediction of the future, which is the production task',
       'Their average, 11.5', 'Neither; MAE is the wrong metric for demand'],
      1, '''The shuffled split lets the model interpolate between neighbouring days. Production asks it to
       extrapolate, which TimeSeriesSplit reproduces.''',
      ('fpp3', '5.10 Time series cross-validation')),
    Q('find-the-bug', 'This feature is meant for a next-day sales forecast. What is wrong?',
      ['rolling cannot be used on sales', 'The window includes the current day and the days after it, so the feature contains the value being predicted',
       'The window is too short', 'It should use mean_7 = df.sales.mean()'],
      1, '''center=True places the window around day t, so it includes day t and three future days. Use
       df.sales.shift(1).rolling(7).mean() instead.''',
      ('pandas-timeseries', 'Rolling windows'),
      code='''
        df["mean_7"] = df.sales.rolling(7, center=True).mean()
        '''),
    Q('mcq', 'A model forecasts sales 7 days ahead. What is the smallest lag of sales it can legitimately use as a feature?',
      ['lag 1', 'lag 7', 'lag 14', 'any lag, as long as TimeSeriesSplit is used'], 1,
      '''For a forecast h steps ahead, values more recent than h steps before the target are not yet known at the
       forecast origin.''',
      ('fpp3', 'Chapter 5, The forecaster\'s toolbox')),
    Q('code-output', 'What does this print?',
      ['split 0: train 0-6, test 7-9', 'split 0: train 0-4, test 7-9', 'split 0: train 0-9, test 10-12', 'split 0: train 0-6, test 9-11'],
      1, '''The two test blocks are the last 2 × 3 rows: 7-9 and 10-12. The first split tests on 7-9, and gap=2
       removes rows 5 and 6 from its training set, leaving 0-4.''',
      ('sklearn-tscv', 'TimeSeriesSplit gap parameter'),
      code='''
        from sklearn.model_selection import TimeSeriesSplit
        import numpy as np
        tr, te = next(TimeSeriesSplit(n_splits=2, test_size=3, gap=2).split(np.arange(13)))
        print(f"split 0: train {tr.min()}-{tr.max()}, test {te.min()}-{te.max()}")
        '''),
    Q('scenario', '''Customer credit scores are refreshed monthly in a separate table. Engineers join it to historical
       loan applications on customer_id, taking each customer's most recent score. What is the problem?''',
      ['Monthly refreshes are too infrequent', 'Older applications receive scores computed after the application date, which leaks the future; use a point-in-time join such as merge_asof',
       'Joins on customer_id are slower than merge_asof', 'There is no problem if TimeSeriesSplit is used'],
      1, '''The latest score may reflect events after the application, including the default being predicted. A
       backward as-of join attaches the score on file at the application date.''',
      ('pandas-merging', 'merge_asof')),
    Q('math', 'A false negative costs 90 and a false positive costs 10. With calibrated probabilities, what threshold minimises expected cost?',
      ['0.10', '0.90', '0.50', '0.11'], 0,
      '''t* = C_FP / (C_FP + C_FN) = 10 / (10 + 90) = 0.10. Flag any case with at least a 10% probability of being
       positive.''',
      ('esl', 'Section 2.4, Statistical decision theory')),
    Q('mcq', 'Why should the decision threshold be chosen on out-of-fold predictions rather than on the test set?',
      ['Test sets have no positives', 'Choosing it on the test set tunes the threshold to those rows, so the reported test cost becomes optimistic',
       'Out-of-fold predictions are always better calibrated', 'The test set is only for ROC curves'],
      1, '''A threshold is a hyperparameter. Any choice made by looking at the test set uses up its independence.''',
      ('sklearn-threshold', '3.3 Tuning the decision threshold')),
    Q('multiple-answer', '''Which changes require revisiting a deployed threshold? (1) The model is retrained and
       recalibrated. (2) The cost of a missed fraud doubles. (3) The review team doubles in size, with a capacity-based
       threshold. (4) The dashboard is moved to a new server.''',
      ['1, 2 and 3', '1 and 4 only', '2 only', 'All four'], 0,
      '''New probabilities, new costs and new capacity all move the best threshold. Hosting the dashboard elsewhere
       changes nothing about the decision.''',
      ('sklearn-threshold', 'Post-tuning the decision threshold')),
    Q('true-false', '''True or false: TunedThresholdClassifierCV and a manual search over out-of-fold costs can choose
       slightly different thresholds on the same data, and that difference may be within noise.''',
      ['True', 'False'], 0,
      '''They use different threshold grids and aggregate folds differently. Near a flat minimum of the cost
       curve, small differences in threshold, and in test cost, are expected.''',
      ('sklearn-threshold', 'TunedThresholdClassifierCV')),
    Q('scenario', '''A team trained a fraud model with class_weight="balanced", then set its threshold with
       t* = C_FP / (C_FP + C_FN) = 0.02. Alerts flood the analysts. What is the most likely cause?''',
      ['The costs are wrong', 'The weighted model\'s probabilities are inflated, so the formula, which assumes calibrated probabilities, flags far too many cases',
       'TimeSeriesSplit was not used', 'The threshold should be 0.98'],
      1, '''Class weights push probabilities upwards. Either tune the threshold empirically on out-of-fold costs or
       calibrate the probabilities before applying the formula.''',
      ('sklearn-calibration', '1.16 Probability calibration')),
])
