"""Applied ML, module 1: time-series fundamentals, forecasting with honest baselines, and machine learning for forecasting."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('aml-m1', 'Time Series and Forecasting')

DEMAND = '''
    import numpy as np
    import pandas as pd

    def make_demand(seed):
        """Synthetic daily electricity demand for a city grid, 2022-2024. Generated for teaching."""
        rng = np.random.default_rng(seed)
        days = pd.date_range("2022-01-01", "2024-12-31", freq="D")
        t = np.arange(len(days))
        temp = 29 + 6 * np.sin(2 * np.pi * (days.dayofyear.values - 100) / 365.25) + rng.normal(0, 1.8, len(days))
        cooling = 2.8 * np.maximum(temp - 30, 0)                     # air conditioning above 30 degrees
        weekly = np.array([0, 0, 0, 0, -6, -9, -2])[days.dayofweek.values]
        shocks = rng.normal(0, 2.5, len(days))
        noise = np.zeros(len(days))
        for i in range(len(days)):                                   # persistent day-to-day deviations
            noise[i] = (0.6 * noise[i - 1] if i else 0) + shocks[i]
        demand = 120 + 0.02 * t + cooling + weekly + noise
        return pd.DataFrame({"demand_mw": demand.round(1), "temp_c": temp.round(1)}, index=days)
'''

L1 = lesson(
    'aml-l1', 'Time Series Fundamentals', 'aml-m1',
    objectives=[
        'Explain what makes time-ordered data different and why rows cannot be shuffled',
        'Decompose a series into trend, seasonal and remainder components with STL, and measure their strength',
        'Read autocorrelation functions and use differencing to remove trend and seasonality',
        'Test for stationarity with the augmented Dickey-Fuller test and interpret the result with care',
    ],
    prerequisites=[
        'Statistical Inference: hypothesis tests and p-values',
        'Data Analysis and Visualization: pandas indexing and resampling',
        'Models That Survive Contact: splitting data that has time in it',
    ],
    references=[
        ('fpp3', 'Chapters 2 and 3, Time series graphics and decomposition'),
        ('statsmodels-tsa', 'STL, acf and adfuller'),
        ('pandas-timeseries', 'Time series / date functionality'),
        ('nist-eda', '6.4 Introduction to time series analysis'),
    ],
    blocks=[
        P('''Most of the data in this curriculum so far could be shuffled without losing anything: the order of rows in a
           table of houses or loan applicants carries no information. Time series are different. Electricity demand
           today depends on demand yesterday; this month's rainfall is related to the same month last year; a sensor's
           next reading is close to its last. That dependence is both the opportunity, because the past helps predict the
           future, and the difficulty, because the usual assumption of independent rows fails, which changes how models
           are built, evaluated and trusted. This module covers the fundamentals, classical forecasting with honest
           baselines, and machine learning for forecasting. Models That Survive Contact already showed how to split
           time-ordered data; this module builds on that.'''),
        P('''The running example in this lesson is one of the most famous datasets in science: atmospheric carbon dioxide
           measured at Mauna Loa Observatory in Hawaii, begun by Charles David Keeling in 1958. The version used here, weekly
           flask measurements from 1958 to 2001 published by Keeling and Whorf and distributed with the statsmodels
           library, is in the public domain. It contains two patterns that every forecaster meets: a long upward trend,
           driven by fossil fuel emissions, and a yearly cycle, driven by the growth and decay of vegetation in the
           Northern Hemisphere.'''),
        H('Loading and regularising the series'),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from statsmodels.datasets import co2

            weekly = co2.load_pandas().data.co2
            print(f"{len(weekly)} weekly readings from {weekly.index.min():%Y-%m-%d} to {weekly.index.max():%Y-%m-%d}, "
                  f"{weekly.isna().sum()} missing")
            monthly = weekly.resample("MS").mean().ffill()
            print(f"{len(monthly)} monthly values, {monthly.isna().sum()} missing after filling")
            print(monthly.head(3).round(2).to_string())
            ''', result='''
            2284 weekly readings from 1958-03-29 to 2001-12-29, 59 missing
            526 monthly values, 0 missing after filling
            1958-03-01    316.10
            1958-04-01    317.20
            1958-05-01    317.43
            Freq: MS
            ''', run=True, chain=True),
        P('''A time series needs a regular index. The weekly readings have 59 gaps, so they are averaged into calendar months
           with resample("MS"), which labels each month by its start, and any month with no readings at all is filled
           with the previous month's value. Forward filling is a choice with consequences: it is reasonable for a few
           isolated gaps in a slowly changing series and wrong for long gaps or fast-changing ones, where interpolation or
           an explicit missing-value model is better. Whatever the choice, record it. The result is 526 monthly values in
           parts per million, ppm.'''),
        H('Trend, season and remainder'),
        P('''A useful way to think about a series is as the sum of three parts: a trend, the slow long-term movement; a
           seasonal component, a pattern that repeats with a fixed period such as a year or a week; and a remainder,
           everything else. When the seasonal swings grow in proportion to the level, as with sales that double along with
           their seasonal peaks, a multiplicative form fits better, and taking logarithms turns it into an additive one.'''),
        F(r'y_t = T_t + S_t + R_t \qquad \text{or} \qquad y_t = T_t \times S_t \times R_t',
          (r'y_t', 'the observed value at time t'),
          (r'T_t, S_t, R_t', 'the trend, seasonal and remainder components')),
        P('''STL, seasonal and trend decomposition using LOESS, estimates the components with repeated local smoothing. It
           handles any period, lets the seasonal pattern change slowly over time, and with robust=True it down-weights
           unusual observations so that they end up in the remainder rather than distorting the trend. The strength of
           each component can be summarised by how much of the variation the remainder leaves unexplained, a measure
           proposed by Hyndman and Athanasopoulos.'''),
        F(r'F_T = \max\Big(0,\ 1 - \frac{\operatorname{Var}(R_t)}{\operatorname{Var}(T_t + R_t)}\Big), \qquad F_S = \max\Big(0,\ 1 - \frac{\operatorname{Var}(R_t)}{\operatorname{Var}(S_t + R_t)}\Big)',
          (r'F_T, F_S', 'strength of trend and of seasonality, from 0 (none) to 1 (very strong)')),
        CODE('python', '''
            import matplotlib.pyplot as plt
            from statsmodels.tsa.seasonal import STL

            stl = STL(monthly, period=12, robust=True).fit()
            by_month = stl.seasonal.groupby(stl.seasonal.index.month).mean()
            print("average seasonal effect by month, ppm:", by_month.round(1).tolist())
            print(f"seasonal swing {by_month.max() - by_month.min():.2f} ppm; remainder sd {stl.resid.std():.3f} ppm")
            var_r = stl.resid.var()
            print(f"strength of trend {1 - var_r / (stl.trend + stl.resid).var():.3f}, "
                  f"of seasonality {1 - var_r / (stl.seasonal + stl.resid).var():.3f}")
            fig, axes = plt.subplots(4, 1, figsize=(9, 7.5), sharex=True)
            parts = [monthly, stl.trend, stl.seasonal, stl.resid]
            for ax, series, name in zip(axes, parts, ["observed", "trend", "seasonal", "remainder"]):
                ax.plot(series.index, series.to_numpy(), color="#0072B2", linewidth=1.2)
                ax.set_ylabel(name)
            axes[3].axhline(0, color="#9CA3AF", linewidth=1)
            fig.tight_layout()
            ''', result='''
            average seasonal effect by month, ppm: [-0.0, 0.6, 1.4, 2.5, 2.9, 2.3, 0.7, -1.3, -3.0, -3.1, -2.0, -0.9]
            seasonal swing 6.01 ppm; remainder sd 0.276 ppm
            strength of trend 1.000, of seasonality 0.982
            ''', run=True, chain=True, figure='aml-stl'),
        FIG('aml-stl', 'Four stacked line charts sharing a time axis from 1958 to 2002. Observed: a rising line from about 315 to 371 ppm with a regular yearly wiggle. Trend: a smooth upward curve, slightly steeper in later decades. Seasonal: a regular wave of about plus or minus 3 ppm each year. Remainder: small irregular fluctuations around zero, mostly within half a ppm.',
            '''STL decomposition of monthly atmospheric CO2 at Mauna Loa, 1958 to 2001 (Keeling and Whorf, public domain).
               The trend dominates, the yearly cycle is regular, and what remains is small.'''),
        P('''The decomposition separates the two stories cleanly. The seasonal component peaks in May, about 2.9 ppm above
           the trend, and bottoms out in September and October, about 3 ppm below: northern forests and crops absorb carbon
           dioxide during the growing season and release it in autumn and winter. The full swing is about 6 ppm. The
           remainder has a standard deviation of only 0.28 ppm, so almost everything is explained by trend and season, and
           both strengths are close to 1. Most real series are far noisier; a strength of seasonality of 0.3, say, means a
           seasonal pattern exists but is easily obscured from one year to the next.'''),
        H('Is the growth accelerating?'),
        CODE('python', '''
            annual = monthly["1959":"2001"].resample("YS").mean()
            growth = annual.diff().dropna()
            by_decade = growth.groupby((growth.index.year // 10) * 10).mean().round(2)
            print("average yearly increase, ppm per year, by decade:", by_decade.to_dict())
            ''', result='''
            average yearly increase, ppm per year, by decade: {1960: 0.86, 1970: 1.23, 1980: 1.61, 1990: 1.54, 2000: 1.31}
            ''', run=True, chain=True),
        P('''Averaging each complete year removes the seasonal cycle, and the year-to-year differences show the trend's slope.
           The increase grew from under 0.9 ppm a year in the 1960s to around 1.5 to 1.6 in the 1980s and 1990s; the 2000
           value rests on only two years and should not be read as a slowdown. Questions like this, about the shape of
           the trend rather than its existence, are where decomposition and simple aggregation pay off before any model is
           fitted.'''),
        H('Autocorrelation'),
        P('''The autocorrelation at lag k is the correlation between the series and itself shifted by k steps. Plotted for
           many lags, it is the autocorrelation function, ACF, and it is the main diagnostic of time-series structure. A
           trend makes the ACF decay slowly from near 1, because any value is close to values nearby in time. Seasonality
           makes it peak at multiples of the period. Once trend and season are removed, the ACF of what remains shows the
           short-term memory that forecasting models exploit.'''),
        F(r'r_k = \frac{\sum_{t=k+1}^{n} (y_t - \bar{y})(y_{t-k} - \bar{y})}{\sum_{t=1}^{n} (y_t - \bar{y})^2}',
          (r'r_k', 'the sample autocorrelation at lag k'),
          (r'\bar{y}', 'the mean of the whole series')),
        CODE('python', '''
            from statsmodels.tsa.stattools import acf

            versions = [("level", monthly), ("first difference", monthly.diff().dropna()),
                        ("first and seasonal difference", monthly.diff(12).diff().dropna())]
            for name, series in versions:
                r = acf(series, nlags=24)
                print(f"{name:<30} lag 1 {r[1]:6.3f}  lag 6 {r[6]:6.3f}  lag 12 {r[12]:6.3f}  lag 24 {r[24]:6.3f}")
            ''', result='''
            level                          lag 1  0.993  lag 6  0.945  lag 12  0.936  lag 24  0.870
            first difference               lag 1  0.694  lag 6 -0.509  lag 12  0.913  lag 24  0.888
            first and seasonal difference  lag 1 -0.288  lag 6 -0.016  lag 12 -0.413  lag 24 -0.098
            ''', run=True, chain=True),
        P('''On the raw level, every autocorrelation is close to 1: the trend dominates. Differencing once, y_t - y_(t-1),
           removes the trend, and the seasonal structure appears: strongly positive at 12 and 24 months, strongly negative
           at 6, when the cycle is at its opposite phase. Adding a seasonal difference, y_t - y_(t-12), removes the season
           too, and what remains is weak: a negative correlation at lag 1 and at lag 12, the signature that the seasonal
           ARIMA model of lesson 2 is designed to capture.'''),
        H('Stationarity'),
        P('''A series is stationary, loosely, when its statistical properties, its mean, variance and autocorrelations, do not
           change over time. Many classical models assume it, and differencing is the standard way to get there. The
           augmented Dickey-Fuller test examines the null hypothesis that a series has a unit root, the kind of
           non-stationarity that differencing removes; a small p-value is evidence against that null.'''),
        CODE('python', '''
            from statsmodels.tsa.stattools import adfuller

            versions.insert(2, ("seasonal difference", monthly.diff(12).dropna()))
            for name, series in versions:
                statistic, p_value = adfuller(series, autolag="AIC")[:2]
                print(f"{name:<30} ADF statistic {statistic:6.2f}, p-value {p_value:.4f}")
            ''', result='''
            level                          ADF statistic   2.28, p-value 0.9989
            first difference               ADF statistic  -4.92, p-value 0.0000
            seasonal difference            ADF statistic  -4.16, p-value 0.0008
            first and seasonal difference  ADF statistic  -8.73, p-value 0.0000
            ''', run=True, chain=True),
        P('''The level is clearly non-stationary, with a p-value of 0.999. Every differenced version rejects the unit-root
           null. The test needs careful reading: it says nothing about seasonality, which the first difference still
           contains as the ACF showed; it has low power on short series, so failing to reject is weak evidence; and a
           strongly trending series with a deterministic trend can confuse it. Use it as one input alongside plots of the
           series and its ACF, never as the only check. The KPSS test, which reverses the hypotheses, is a useful companion
           when the answer matters.'''),
        H('Stocks, flows and the right aggregation'),
        P('''Before resampling, decide what kind of quantity the series measures. A stock or level, such as a CO2
           concentration, a reservoir level or an account balance, is a state at a moment, and the right monthly summary is
           an average or the value at the end of the month. A flow, such as rainfall, sales or electricity consumed,
           accumulates over an interval, and the right summary is a sum. Averaging daily rainfall into a monthly mean, or
           summing daily temperatures, produces numbers with no physical meaning. Flows also carry a calendar effect:
           February has fewer days than March, so monthly totals differ for reasons that have nothing to do with demand.
           Dividing by the number of days, or of trading days, removes that variation before any model sees it.'''),
        TABLE(['Quantity', 'Kind', 'Monthly summary'], [
            ['CO2 concentration, temperature, reservoir level', 'stock or state', 'mean, or last value'],
            ['Rainfall, sales, kWh consumed, transactions', 'flow', 'sum, or sum per day'],
            ['Prices and exchange rates', 'stock', 'mean or end-of-month value, stated explicitly'],
        ]),
        H('Transformations that stabilise variance'),
        P('''When the size of seasonal swings or of random fluctuations grows with the level of the series, as it usually
           does for sales, passenger numbers and other quantities that grow over time, a logarithm makes the variation
           roughly constant and turns multiplicative structure into additive structure. The Box-Cox family generalises
           this with a parameter lambda: lambda = 1 leaves the shape unchanged, lambda = 0 is the logarithm, and values in
           between are intermediate.'''),
        F(r'w_t = \begin{cases} \log(y_t) & \lambda = 0 \\ (y_t^{\lambda} - 1)/\lambda & \lambda \neq 0 \end{cases}',
          (r'w_t', 'the transformed series'),
          (r'\lambda', 'the transformation parameter, chosen so that the variation is similar across the series')),
        P('''A forecast made on the log scale and transformed back with the exponential estimates the median, not the mean,
           of the original quantity. For planning, where totals matter, a bias adjustment is needed; for a skewed series
           the gap between median and mean can be several per cent. The CO2 series has a seasonal swing of about the same
           size throughout, so it needs no transformation.'''),
        H('Moving holidays and cycles'),
        P('''Some calendar effects do not repeat at a fixed period. Ramadan, Eid al-Fitr and Tabaski (Eid al-Adha) follow
           the lunar Islamic calendar and arrive about eleven days earlier each Gregorian year, so in Mauritania and across
           the Sahel their effects on electricity use, retail sales, transport and mobile-money traffic drift through the
           months over a cycle of about 33 years. A monthly seasonal component cannot capture them; they need explicit
           indicator features for the days concerned, and often for the days before and after.'''),
        P('''Cycles also differ from seasons. A seasonal pattern has a fixed, known period. A cycle, such as a business cycle
           or the El Nino-Southern Oscillation, which shifts rainfall across West Africa, rises and falls over periods that
           are irregular and usually longer than a year. STL with a period of 12 puts cycles into the trend, which is why a
           decomposition's trend should be read as everything slow, not as a straight line that will continue.'''),
        H('Working with time in pandas'),
        TABLE(['Operation', 'pandas', 'Use'], [
            ['Regularise the frequency', 'series.resample("MS").mean()', 'turn irregular or weekly data into months'],
            ['Lag a series', 'series.shift(k)', 'the value k steps earlier, for features and differences'],
            ['Difference', 'series.diff(k)', 'change over k steps; k = 12 for monthly seasonal differences'],
            ['Rolling statistics', 'series.rolling(7).mean()', 'smooth noise; shift first if used as a feature'],
            ['Calendar parts', 'index.month, index.dayofweek', 'seasonal features for models'],
            ['Select a period', 'series["1990":"1995"]', 'slice by dates, inclusive at both ends'],
        ]),
        P('''Two habits prevent many bugs. Keep timestamps in a DatetimeIndex with an explicit frequency, so that shifts move
           by calendar steps, and check for gaps before shifting, since a lag of one row is only a lag of one day if no
           days are missing. And when computing a rolling statistic as a feature, shift it first, so that the value for
           today uses only data up to yesterday; series.rolling(7).mean() includes today and leaks the answer.'''),
        H('Common mistakes'),
        LIST(
            'Shuffling time-ordered rows, in a split or in cross-validation.',
            'Fitting a model to a trending series and mistaking the trend for predictive skill.',
            'Filling long gaps forward without recording or questioning it.',
            'Reading a non-significant Dickey-Fuller test as proof of non-stationarity.',
            'Computing rolling features that include the current value.',
        ),
        EX('ex1', 'Lag-1 autocorrelation by hand',
           'Apply the autocorrelation formula and check it with statsmodels.',
           '''For the series [3, 5, 4, 6, 5, 7, 6, 8], compute the lag-1 autocorrelation with the formula from this lesson:
              the sum of products of deviations from the overall mean one step apart, divided by the sum of squared
              deviations. Print it and statsmodels' acf at lag 1, both rounded to three decimals.''',
           solution='''
            import numpy as np
            from statsmodels.tsa.stattools import acf

            y = np.array([3, 5, 4, 6, 5, 7, 6, 8], dtype=float)
            d = y - y.mean()
            r1 = np.sum(d[1:] * d[:-1]) / np.sum(d ** 2)
            print(round(r1, 3), round(acf(y, nlags=1)[1], 3))
            ''',
           expected='''
            0.125 0.125
            ''',
           hint='The deviations are taken from the mean of the whole series.',
           hints=['d[1:] * d[:-1] multiplies each deviation by the one before it.'],
           checks=['d[1:] * d[:-1]', 'acf('],
           starter='''
            import numpy as np
            from statsmodels.tsa.stattools import acf

            y = np.array([3, 5, 4, 6, 5, 7, 6, 8], dtype=float)
            ''',
           explanation='''The rising trend pushes the autocorrelation up while the zig-zag pushes it down, leaving a small
              positive value. On a series this short the estimate is very uncertain.'''),
        EX('ex2', 'Classical decomposition',
           'Compare a moving-average decomposition with STL.',
           '''Decompose the monthly CO2 series with statsmodels' seasonal_decompose(monthly, model="additive", period=12),
              which estimates the trend with a centred moving average. Print its seasonal effect for May and for October,
              rounded to two decimals.''',
           solution='''
            from statsmodels.datasets import co2
            from statsmodels.tsa.seasonal import seasonal_decompose

            monthly = co2.load_pandas().data.co2.resample("MS").mean().ffill()
            seasonal = seasonal_decompose(monthly, model="additive", period=12).seasonal
            print(round(seasonal[seasonal.index.month == 5].iloc[0], 2), round(seasonal[seasonal.index.month == 10].iloc[0], 2))
            ''',
           expected='''
            2.93 -3.14
            ''',
           hint='Classical decomposition uses the same seasonal effect every year, so any May will do.',
           hints=['Select rows with seasonal.index.month == 5.'],
           checks=['seasonal_decompose(monthly, model="additive", period=12)'],
           starter='''
            from statsmodels.datasets import co2
            from statsmodels.tsa.seasonal import seasonal_decompose

            monthly = co2.load_pandas().data.co2.resample("MS").mean().ffill()
            ''',
           explanation='''The classical method gives nearly the same seasonal effects as STL. Its weaknesses are that it loses six
              months of trend at each end and forces the seasonal pattern to be identical every year.'''),
        SUMMARY(
            'Time series carry information in their order; rows cannot be shuffled.',
            'STL separates trend, seasonal and remainder components; their strengths summarise the structure.',
            'The ACF shows trend as slow decay and seasonality as peaks at the period; differencing removes both.',
            'The augmented Dickey-Fuller test checks for a unit root; read it alongside plots, not alone.',
            'Use a regular DatetimeIndex, check for gaps, and shift rolling features so they use only the past.',
        ),
    ])

L2 = lesson(
    'aml-l2', 'Forecasting and Honest Baselines', 'aml-m1',
    objectives=[
        'Produce mean, naive, seasonal naive and drift forecasts, and explain why every model must beat them',
        'Score forecasts with MAE and the mean absolute scaled error',
        'Fit Holt-Winters exponential smoothing and a seasonal ARIMA model, and read their parameters and residual checks',
        'Compare forecasting methods over many origins with prediction intervals, not on a single test window',
    ],
    prerequisites=['Lesson 1 of this course'],
    references=[
        ('fpp3', 'Chapters 5, 8 and 9: the forecaster\'s toolbox, exponential smoothing and ARIMA'),
        ('statsmodels-tsa', 'ExponentialSmoothing and SARIMAX'),
        ('sklearn-tscv', 'TimeSeriesSplit'),
        ('nist-eda', '6.4.3 What is exponential smoothing?'),
    ],
    blocks=[
        P('''A forecast is a statement about an unknown future value made from information available at a forecast origin.
           It has a horizon, how far ahead it looks, and it should come with a measure of uncertainty. This lesson takes
           the CO2 series from lesson 1, holds out the last six years, and forecasts them with methods of increasing
           sophistication: simple baselines, exponential smoothing and seasonal ARIMA. The lesson's real subject is
           evaluation. The ranking of methods on one test window turns out to differ from their ranking over many
           forecast origins, and a forecaster who trusts a single window would choose wrongly.'''),
        H('Baselines first'),
        P('''Four baselines cost nothing and set the bar. The mean forecast predicts the average of the history. The naive
           forecast repeats the last value. The seasonal naive forecast repeats the value from the same season last year.
           The drift forecast extends the line from the first to the last observation. A fifth, specific to series with
           both trend and season, adds last year's growth to the seasonal naive forecast. Any model that cannot beat the
           best of these on held-out data is not worth its complexity.'''),
        F(r'\hat{y}_{T+h} = y_T, \qquad \hat{y}_{T+h} = y_{T+h-m(k+1)}, \qquad \hat{y}_{T+h} = y_T + h\,\frac{y_T - y_1}{T - 1}',
          (r'T, h', 'the forecast origin and the horizon'),
          (r'm', 'the seasonal period, 12 for monthly data'),
          (r'k', 'the number of complete seasons in h - 1, so that the seasonal naive forecast repeats last year')),
        P('''Errors need a scale. The mean absolute error, MAE, is in the units of the data, which is easy to explain but
           cannot be compared across series. The mean absolute scaled error, MASE, divides the MAE by the in-sample MAE of
           the seasonal naive method on the training data. A MASE below 1 means the forecasts are better, on average, than
           what the seasonal naive method achieved one season ahead on the training data.'''),
        F(r'\mathrm{MASE} = \frac{\frac{1}{h}\sum_{j=1}^{h} \lvert y_{T+j} - \hat{y}_{T+j} \rvert}{\frac{1}{T-m}\sum_{t=m+1}^{T} \lvert y_t - y_{t-m} \rvert}',
          (r'\hat{y}_{T+j}', 'the forecast j steps ahead'),
          (r'y_t - y_{t-m}', 'the seasonal naive error on the training data')),
        CODE('python', '''
            import numpy as np
            import pandas as pd
            from statsmodels.datasets import co2

            monthly = co2.load_pandas().data.co2.resample("MS").mean().ffill()
            train, test = monthly[:"1995-12"], monthly["1996-01":]
            h = len(test)
            last_year = train.iloc[-12:].to_numpy()
            growth = train.iloc[-1] - train.iloc[-13]
            forecasts = {
                "mean": np.repeat(train.mean(), h),
                "naive": np.repeat(train.iloc[-1], h),
                "seasonal naive": np.resize(last_year, h),
                "drift": train.iloc[-1] + (train.iloc[-1] - train.iloc[0]) / (len(train) - 1) * np.arange(1, h + 1),
                "seasonal naive + growth": np.resize(last_year, h) + growth * (np.arange(h) // 12 + 1),
            }
            values = train.to_numpy()
            scale = np.mean(np.abs(values[12:] - values[:-12]))

            def report(name, forecast):
                mae = np.mean(np.abs(test.to_numpy() - forecast))
                print(f"{name:<24} MAE {mae:6.3f}  MASE {mae / scale:6.3f}")

            print(f"{len(train)} training months, {h} test months")
            for name, forecast in forecasts.items():
                report(name, forecast)
            ''', result='''
            454 training months, 72 test months
            mean                     MAE 31.603  MASE 25.335
            naive                    MAE  6.272  MASE  5.028
            seasonal naive           MAE  6.059  MASE  4.857
            drift                    MAE  2.918  MASE  2.339
            seasonal naive + growth  MAE  0.521  MASE  0.418
            ''', run=True, chain=True),
        P('''The mean forecast is useless on a trending series, 31.6 ppm off on average. The naive and seasonal naive forecasts
           freeze the level of 1995 and miss six years of growth. Drift captures the trend but ignores the season. The
           seasonal naive forecast with last year's growth added captures both, and its MAE is only 0.52 ppm over six
           years, a MASE of 0.42. That is a remarkably strong baseline, and the models that follow have to beat it.'''),
        H('Exponential smoothing'),
        P('''Exponential smoothing forecasts with weighted averages of past observations, the weights decaying geometrically
           into the past. In its simplest form, the level is updated each period as a blend of the new observation and the
           previous level. Holt's method adds a trend that is smoothed the same way, and the Holt-Winters method adds a
           seasonal component, each with its own smoothing parameter between 0 and 1: values near 1 react quickly to recent
           data, values near 0 change slowly.'''),
        F(r'\ell_t = \alpha (y_t - s_{t-m}) + (1 - \alpha)(\ell_{t-1} + b_{t-1}), \quad b_t = \beta (\ell_t - \ell_{t-1}) + (1 - \beta) b_{t-1}, \quad s_t = \gamma (y_t - \ell_t) + (1 - \gamma) s_{t-m}',
          (r'\ell_t, b_t, s_t', 'the level, trend and seasonal components at time t'),
          (r'\alpha, \beta, \gamma', 'smoothing parameters for level, trend and season')),
        H('Seasonal ARIMA'),
        P('''ARIMA models describe a differenced series in terms of its own past values, the autoregressive part, and past
           forecast errors, the moving-average part. The notation ARIMA(p, d, q)(P, D, Q)m gives the autoregressive order,
           the number of differences and the moving-average order, for the ordinary and the seasonal parts. The model
           ARIMA(0,1,1)(0,1,1)12 is known as the airline model, after the airline passenger series on which Box and Jenkins
           made it famous: take one ordinary and one seasonal difference, as lesson 1 did, and model what remains with one
           ordinary and one seasonal moving-average term. The ACF of the doubly differenced CO2 series, negative at lags 1
           and 12 and small elsewhere, is exactly the pattern it describes.'''),
        CODE('python', '''
            import warnings
            from statsmodels.tsa.holtwinters import ExponentialSmoothing
            from statsmodels.tsa.statespace.sarimax import SARIMAX

            warnings.filterwarnings("ignore")
            hw = ExponentialSmoothing(train, trend="add", seasonal="add", seasonal_periods=12).fit()
            print("Holt-Winters smoothing:",
                  {k: round(float(hw.params[k]), 3) for k in ["smoothing_level", "smoothing_trend", "smoothing_seasonal"]})
            sarima = SARIMAX(train, order=(0, 1, 1), seasonal_order=(0, 1, 1, 12)).fit(disp=False)
            print("SARIMA coefficients:", sarima.params.round(3).to_dict())
            forecasts["Holt-Winters"] = hw.forecast(h).to_numpy()
            result = sarima.get_forecast(h)
            forecasts["SARIMA"] = result.predicted_mean.to_numpy()
            for name in ["Holt-Winters", "SARIMA"]:
                report(name, forecasts[name])
            ''', result='''
            Holt-Winters smoothing: {'smoothing_level': 0.529, 'smoothing_trend': 0.009, 'smoothing_seasonal': 0.139}
            SARIMA coefficients: {'ma.L1': -0.389, 'ma.S.L12': -0.844, 'sigma2': 0.108}
            Holt-Winters             MAE  1.036  MASE  0.831
            SARIMA                   MAE  0.833  MASE  0.668
            ''', run=True, chain=True),
        P('''Holt-Winters chooses a level that reacts moderately to new data, 0.53, a trend that barely changes, 0.009, and a
           seasonal pattern that adapts slowly, 0.14. The SARIMA model's two moving-average coefficients are both negative,
           as the ACF suggested. Both models beat every simple baseline except one: over this six-year window, the seasonal
           naive forecast with last year's growth, MAE 0.52, beats SARIMA, 0.83, and Holt-Winters, 1.04.'''),
        H('Intervals and residual checks'),
        CODE('python', '''
            import matplotlib.pyplot as plt
            from statsmodels.stats.diagnostic import acorr_ljungbox

            band = result.conf_int(alpha=0.05)
            inside = (test >= band.iloc[:, 0]) & (test <= band.iloc[:, 1])
            print(f"95% interval covers {inside.mean():.0%} of test months; width {band.iloc[0, 1] - band.iloc[0, 0]:.2f} ppm "
                  f"one month ahead, {band.iloc[-1, 1] - band.iloc[-1, 0]:.2f} ppm six years ahead")
            print(acorr_ljungbox(sarima.resid[13:], lags=[12, 24]).round(3).to_string())
            fig, ax = plt.subplots(figsize=(9, 4.2))
            recent = train["1990":]
            ax.plot(recent.index, recent.to_numpy(), color="#1F2937", linewidth=1.2, label="training data")
            ax.plot(test.index, test.to_numpy(), color="#9CA3AF", linewidth=2, label="actual")
            ax.fill_between(test.index, band.iloc[:, 0], band.iloc[:, 1], color="#0072B2", alpha=0.15, label="SARIMA 95% interval")
            ax.plot(test.index, forecasts["SARIMA"], color="#0072B2", linewidth=2, label="SARIMA")
            ax.plot(test.index, forecasts["seasonal naive + growth"], color="#D55E00", linestyle="--", linewidth=2,
                    label="seasonal naive + growth")
            ax.set_ylabel("CO2, ppm")
            ax.legend(loc="upper left")
            ''', result='''
            95% interval covers 100% of test months; width 1.29 ppm one month ahead, 9.55 ppm six years ahead
                lb_stat  lb_pvalue
            12   22.868      0.029
            24   40.144      0.021
            ''', run=True, chain=True, figure='aml-forecasts'),
        FIG('aml-forecasts', 'A line chart from 1990 to 2002 of CO2 in ppm. A dark line shows the training data up to 1995, then a grey line the actual values from 1996 to 2001, rising with a yearly wiggle from about 360 to 371. A blue SARIMA forecast and an orange dashed seasonal naive plus growth forecast both follow the actual values closely, the orange one slightly closer. A light blue band around the SARIMA forecast widens steadily from narrow in 1996 to about 10 ppm wide by 2001.',
            '''Six-year forecasts of CO2 from the end of 1995. Both forecasts track the actual values closely; the SARIMA
               interval widens with the horizon, because uncertainty about the trend accumulates.'''),
        P('''The SARIMA interval is 1.3 ppm wide one month ahead and 9.6 ppm six years ahead: uncertainty about the trend
           compounds with the horizon, and a forecast without that widening band would overstate its precision. Every test
           month falls inside it, which over one six-year path is reassuring but not proof of calibration, since the months
           of one path are strongly correlated. The Ljung-Box test asks whether the residuals still contain
           autocorrelation; p-values of 0.03 and 0.02 say some structure remains, a hint that a richer model might do
           slightly better, though with 450 observations the test detects even small departures.'''),
        H('One window is not enough'),
        P('''A single test window is one sample of forecasting conditions. Rolling-origin evaluation, also called time-series
           cross-validation, repeats the exercise from many origins: fit on the data up to each origin, forecast the next
           twelve months, record the error, and move the origin forward a year. The models are refitted each time, exactly
           as they would be in use.'''),
        CODE('python', '''
            results = {"seasonal naive + growth": [], "Holt-Winters": [], "SARIMA": []}
            for origin in pd.date_range("1985-12-01", "1994-12-01", freq="12MS"):
                history = monthly[:origin]
                actual = monthly[origin + pd.offsets.MonthBegin(1): origin + pd.offsets.MonthBegin(12)].to_numpy()
                candidates = {
                    "seasonal naive + growth": history.iloc[-12:].to_numpy() + (history.iloc[-1] - history.iloc[-13]),
                    "Holt-Winters": ExponentialSmoothing(history, trend="add", seasonal="add",
                                                         seasonal_periods=12).fit().forecast(12).to_numpy(),
                    "SARIMA": SARIMAX(history, order=(0, 1, 1),
                                      seasonal_order=(0, 1, 1, 12)).fit(disp=False).forecast(12).to_numpy(),
                }
                for name, forecast in candidates.items():
                    results[name].append(np.mean(np.abs(actual - forecast)))
            for name, errors in results.items():
                print(f"{name:<24} mean 12-month MAE over {len(errors)} origins {np.mean(errors):.3f}, worst {np.max(errors):.2f}")
            ''', result='''
            seasonal naive + growth  mean 12-month MAE over 10 origins 0.457, worst 1.01
            Holt-Winters             mean 12-month MAE over 10 origins 0.478, worst 0.94
            SARIMA                   mean 12-month MAE over 10 origins 0.392, worst 0.72
            ''', run=True, chain=True),
        P('''Over ten origins and a one-year horizon, the ranking changes: SARIMA has the lowest average error, 0.39 ppm, and the
           best worst case; the strong baseline is second; Holt-Winters third. The six-year window favoured the baseline
           because over long horizons the main risk is the trend, and simply repeating last year's growth happened to suit
           1996 to 2001. Over one-year horizons from many starting points, SARIMA's adaptive structure pays off. Two lessons
           follow. Evaluate at the horizon you will actually use, and evaluate over many origins, so that one lucky or
           unlucky period does not decide the choice. Models That Survive Contact showed how to set up the splits; here
           they changed the conclusion.'''),
        H('How uncertainty grows'),
        P('''For the simple baselines, the growth of uncertainty with the horizon can be written down. If one-step errors
           have standard deviation sigma and are independent, the naive forecast h steps ahead is the last value plus h
           accumulated errors, so its standard deviation grows with the square root of h. The seasonal naive forecast's
           uncertainty grows in steps, once for each complete season ahead. Approximate 95% intervals add and subtract
           1.96 of these standard deviations.'''),
        F(r'\hat{\sigma}_h = \hat{\sigma}\sqrt{h} \ \text{(naive)}, \qquad \hat{\sigma}_h = \hat{\sigma}\sqrt{k + 1} \ \text{(seasonal naive)}',
          (r'\hat{\sigma}', 'the standard deviation of the one-step residuals'),
          (r'k', 'the number of complete seasons before horizon h, the integer part of (h - 1)/m')),
        P('''These formulas assume the residuals are uncorrelated and roughly normal, which a residual plot and the
           Ljung-Box test can check. When the assumptions fail, intervals can be built by bootstrapping residuals or, as
           lesson 3 shows, from real forecast errors on a held-out period. Whatever the method, report the width with the
           forecast, and check the realised coverage as new data arrives.'''),
        H('Choosing an error measure'),
        TABLE(['Measure', 'Definition', 'Strengths and weaknesses'], [
            ['MAE', 'mean absolute error', 'in data units and robust; minimised by forecasting the median'],
            ['RMSE', 'root mean squared error', 'in data units, penalises large errors; minimised by forecasting the mean'],
            ['MAPE', 'mean absolute percentage error', 'unit-free, but undefined at zero, explodes near zero and treats over- and under-forecasts unequally'],
            ['MASE', 'MAE divided by the in-sample seasonal naive MAE', 'unit-free, defined with zeros, comparable across series'],
            ['Pinball loss', 'asymmetric absolute error at a chosen quantile', 'evaluates quantile and interval forecasts'],
        ]),
        P('''Choose the measure from the decision the forecast supports. Stock levels and staffing usually care about
           absolute units, and a percentage measure is meaningless for intermittent series such as spare-part demand, where
           most months are zero. Report at least one scale-free measure when comparing across series, and never compare
           MAPE values between series with very different levels.'''),
        H('Many series, and forecasts that must add up'),
        P('''Real forecasting problems rarely involve one series. A utility forecasts demand for every substation, and the
           substations must add up to regions and the regions to the national grid. Forecasting each series independently
           gives numbers that do not add up, which planners notice at once. Reconciliation methods fix this: bottom-up
           forecasting sums the lowest level, top-down splits the total by historical proportions, and optimal
           reconciliation adjusts all levels together. With many related series, a single global model, covered in lesson
           3, can also learn the patterns they share.'''),
        P('''Keep forecasts separate from targets and plans. A forecast is the best estimate of what will happen; a target is
           what an organisation would like to happen; a plan is what it will do about the difference. When a sales forecast
           is quietly raised to meet a target, it stops being a forecast and the evaluation methods of this lesson stop
           meaning anything. If experts adjust a statistical forecast, record each adjustment and evaluate it separately,
           so that the organisation learns whether the adjustments help.'''),
        H('Refit or update?'),
        P('''In the rolling evaluation above, each model was refitted from scratch at every origin. A system in use has
           three options. It can refit everything, including the model's structure, on a schedule; it can re-estimate
           only the parameters with the structure fixed; or it can keep the parameters and update only the state, the
           latest level, trend and seasonal values, as each new observation arrives, which exponential smoothing and other
           state-space models do naturally. Updating the state is cheap and keeps forecasts current between refits; full
           refits catch structural change but can make forecasts jump from one week to the next. Whichever is chosen, the
           backtest should follow the same procedure, so that the system evaluated is the system that will run.'''),
        H('Choosing a method'),
        TABLE(['Situation', 'Reasonable first choices'], [
            ['Short series, clear season, little else', 'seasonal naive, Holt-Winters'],
            ['Trend and season, a few hundred observations', 'Holt-Winters, seasonal ARIMA'],
            ['Many related series', 'global machine-learning models, lesson 3'],
            ['Strong drivers known in advance (temperature, prices, holidays)', 'regression with time-series errors, or ML with those features'],
            ['Multiple seasonal periods (daily and weekly)', 'STL-based or regression approaches with calendar features'],
        ]),
        P('''Automatic tools can select ARIMA orders or exponential smoothing forms by information criteria such as AIC, and
           they are useful starting points. What no tool can supply is the judgement about horizon, evaluation design and
           whether a forecast's assumptions, a continuing trend for example, will hold. Emission policies, economic shocks or
           a change in measurement method can all break a trend, and a forecast of CO2 to 2050 is a scenario exercise, not
           an extrapolation problem.'''),
        H('Common mistakes'),
        LIST(
            'Comparing a sophisticated model only with the mean forecast, instead of the strongest simple baseline.',
            'Choosing a method on a single test window.',
            'Reporting point forecasts without intervals, or intervals that do not widen with the horizon.',
            'Evaluating at a horizon different from the one the forecast will be used for.',
            'Ignoring residual autocorrelation, which signals structure the model has missed.',
        ),
        EX('ex1', 'MAE and MASE by hand',
           'Scale a forecast error by the naive in-sample error.',
           '''A non-seasonal series has training values [20, 22, 21, 24, 23, 25]. The test values are [26, 24] and the forecasts
              are [25, 25]. Compute the MAE, and the MASE using the mean absolute one-step change of the training data as the
              scale (the non-seasonal version, m = 1). Print both rounded to three decimals.''',
           solution='''
            import numpy as np

            train = np.array([20, 22, 21, 24, 23, 25], dtype=float)
            test = np.array([26, 24], dtype=float)
            forecast = np.array([25, 25], dtype=float)
            mae = np.mean(np.abs(test - forecast))
            scale = np.mean(np.abs(np.diff(train)))
            print(round(mae, 3), round(mae / scale, 3))
            ''',
           expected='''
            1.0 0.556
            ''',
           hint='np.diff(train) gives the one-step changes.',
           hints=['The absolute changes are 2, 1, 3, 1 and 2, so the scale is 1.8.'],
           checks=['np.diff(train)', 'mae / scale'],
           starter='''
            import numpy as np

            train = np.array([20, 22, 21, 24, 23, 25], dtype=float)
            test = np.array([26, 24], dtype=float)
            forecast = np.array([25, 25], dtype=float)
            ''',
           explanation='''A MASE of 0.556 means the forecast errors are about half the size of a typical one-step change in the
              training data, so the forecast does better than a naive one-step forecast did in the past.'''),
        EX('ex2', 'A seasonal naive forecast',
           'Repeat the last season forward.',
           '''A quarterly series has values [5, 9, 7, 3, 6, 10, 8, 4]. Produce the seasonal naive forecast for the next six
              quarters, with period 4, and print it as a list.''',
           solution='''
            import numpy as np

            y = np.array([5, 9, 7, 3, 6, 10, 8, 4])
            print(np.resize(y[-4:], 6).tolist())
            ''',
           expected='''
            [6, 10, 8, 4, 6, 10]
            ''',
           hint='Take the last full season and repeat it until six values are filled.',
           hints=['np.resize repeats an array cyclically to the requested length.'],
           checks=['y[-4:]'],
           starter='''
            import numpy as np

            y = np.array([5, 9, 7, 3, 6, 10, 8, 4])
            ''',
           explanation='''The seasonal naive forecast assumes next year looks exactly like last year. It ignores the upward step
              between the two years, which the growth-adjusted version in this lesson adds.'''),
        SUMMARY(
            'Every forecasting model must beat the strongest simple baseline, which can be very strong.',
            'MASE scales errors by the seasonal naive error, making them comparable across series.',
            'Holt-Winters smooths level, trend and season; seasonal ARIMA models a differenced series with lags of its errors.',
            'Prediction intervals should widen with the horizon; check residuals for remaining autocorrelation.',
            'Compare methods over many origins at the horizon you need; a single window can reverse the ranking.',
        ),
    ])

L3 = lesson(
    'aml-l3', 'Machine Learning for Forecasting', 'aml-m1',
    objectives=[
        'Turn a time series into a supervised learning table with lag, rolling and calendar features, without leakage',
        'Show why shuffled cross-validation overstates forecasting accuracy',
        'Recognise that tree models cannot extrapolate a trend, and design features or targets that work around it',
        'Distinguish one-step, recursive and direct forecasts, and check that prediction intervals achieve their coverage',
    ],
    prerequisites=[
        'Lessons 1 and 2 of this course',
        'Classification in Depth: gradient boosting',
        'Models That Survive Contact: splitting data that has time in it',
    ],
    references=[
        ('fpp3', 'Chapter 7, Time series regression models; Chapter 5.8, Evaluating point forecast accuracy'),
        ('sklearn-tscv', 'TimeSeriesSplit'),
        ('sklearn-hgb', 'HistGradientBoostingRegressor, quantile loss'),
        ('pandas-timeseries', 'shift and rolling windows'),
    ],
    blocks=[
        P('''Classical models such as SARIMA describe one series with a handful of parameters. Machine-learning models take a
           different route: turn the series into a table, one row per time step, with features built from the past and from
           known drivers, and fit any regression model to it. This makes it easy to use many drivers, such as temperature,
           prices and holidays, to model many related series with one model, and to capture non-linear effects. It also
           introduces new ways to fail. This lesson works through them on three years of synthetic daily electricity
           demand for a city grid, in the hot climate of the Sahel, where demand rises steeply when temperatures pass 30
           degrees and air conditioning switches on.'''),
        CODE('python', DEMAND + '''
    demand = make_demand(700)
    print(demand.describe().loc[["mean", "std", "min", "max"]].round(1).to_string())
''', result='''
      demand_mw  temp_c
mean      132.6    29.0
std        10.1     4.6
min       103.3    17.3
max       166.3    39.3
''', run=True, chain=True),
        P('''The generator builds in four effects: a slow upward trend of 0.02 MW a day from growing connections, 2.8 MW for
           every degree above 30, a weekly cycle with two quieter days, and deviations that persist from one day to the next.
           Knowing the true structure lets us check what each method learns. Real demand data would add holidays, outages
           and tariff changes, but the lessons carry over.'''),
        H('From series to table'),
        P('''Each row describes one day: the target is that day's demand, and the features must be things known before the
           day begins. Lagged demand, demand.shift(1) for yesterday and demand.shift(7) for the same day last week, is
           available. Calendar features are always available. Temperature is a subtle case: the actual temperature is known
           only afterwards, so a model used for real forecasting must be fed a temperature forecast, and must be evaluated
           with one. This lesson trains on actual temperatures, as is common, and then measures what forecast errors cost.'''),
        CODE('python', '''
            from sklearn.metrics import mean_absolute_error

            table = demand.assign(lag1=demand.demand_mw.shift(1), lag7=demand.demand_mw.shift(7),
                                  dow=demand.index.dayofweek, doy=demand.index.dayofyear,
                                  day_index=np.arange(len(demand)), cooling=np.maximum(demand.temp_c - 30, 0)).dropna()
            train, test = table[:"2024-06-30"], table["2024-07-01":]
            print(f"{len(train)} training days, {len(test)} test days")
            print(f"naive (yesterday) MAE {mean_absolute_error(test.demand_mw, test.lag1):.2f}, "
                  f"seasonal naive (a week ago) MAE {mean_absolute_error(test.demand_mw, test.lag7):.2f}")
            ''', result='''
            905 training days, 184 test days
            naive (yesterday) MAE 5.26, seasonal naive (a week ago) MAE 5.52
            ''', run=True, chain=True),
        P('''The first seven days are dropped because their lags are missing. The test set is the second half of 2024, the
           hot season, and the baselines miss by about 5.3 to 5.5 MW a day.'''),
        H('Cross-validation must respect time'),
        CODE('python', '''
            from sklearn.ensemble import HistGradientBoostingRegressor
            from sklearn.model_selection import KFold, TimeSeriesSplit, cross_val_score

            lagged = ["lag1", "lag7", "dow", "temp_c"]
            boost = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, random_state=0)
            for name, cv in [("shuffled 5-fold", KFold(5, shuffle=True, random_state=0)),
                             ("time-ordered, 5 x 60 days", TimeSeriesSplit(5, test_size=60))]:
                errors = -cross_val_score(boost, train[lagged], train.demand_mw, cv=cv, scoring="neg_mean_absolute_error")
                print(f"{name:<26} cross-validated MAE {errors.mean():.2f}")
            boost.fit(train[lagged], train.demand_mw)
            print(f"{'actual test period':<26} MAE {mean_absolute_error(test.demand_mw, boost.predict(test[lagged])):.2f}")
            ''', result='''
            shuffled 5-fold            cross-validated MAE 3.32
            time-ordered, 5 x 60 days  cross-validated MAE 3.95
            actual test period         MAE 4.54
            ''', run=True, chain=True),
        P('''Shuffled cross-validation scores 3.32, time-ordered cross-validation 3.95, and the real future 4.54. Shuffling lets
           the model train on days just after each validation day, whose lagged values contain the answer, so it is
           optimistic. Time-ordered folds are more honest but still optimistic here, because the test period is the hottest
           and highest-demand part of the data. Both points matter: never shuffle time series, and expect a genuinely new
           period to be harder than validation suggests.'''),
        H('Trees cannot extrapolate'),
        CODE('python', '''
            import matplotlib.pyplot as plt
            from sklearn.linear_model import LinearRegression

            calendar = ["dow", "doy", "temp_c"]
            tree_model = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, random_state=0)
            tree_pred = tree_model.fit(train[calendar], train.demand_mw).predict(test[calendar])
            print(f"boosting on calendar and temperature: MAE {mean_absolute_error(test.demand_mw, tree_pred):.2f}, "
                  f"mean prediction {tree_pred.mean():.1f}, highest {tree_pred.max():.1f}")
            print(f"actual test mean {test.demand_mw.mean():.1f}; highest training value {train.demand_mw.max():.1f}")

            def design(frame):
                return pd.concat([frame[["day_index", "cooling"]], pd.get_dummies(frame.dow, prefix="dow", dtype=float)], axis=1)

            linear = LinearRegression().fit(design(train), train.demand_mw)
            linear_pred = linear.predict(design(test))
            print(f"linear on trend, cooling degrees and weekday: MAE {mean_absolute_error(test.demand_mw, linear_pred):.2f}, "
                  f"trend {linear.coef_[0]:.3f} MW per day, {linear.coef_[1]:.3f} MW per degree above 30")
            fig, ax = plt.subplots(figsize=(9, 4))
            ax.plot(test.index, test.demand_mw, color="#9CA3AF", linewidth=1.5, label="actual")
            ax.plot(test.index, tree_pred, color="#D55E00", linewidth=1.5, label="gradient boosting")
            ax.plot(test.index, linear_pred, color="#0072B2", linewidth=1.5, label="linear model")
            ax.axhline(train.demand_mw.max(), color="#1F2937", linestyle=":", linewidth=1, label="highest training value")
            ax.set_ylabel("demand, MW")
            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=4, frameon=False)
            ''', result='''
            boosting on calendar and temperature: MAE 11.19, mean prediction 131.9, highest 148.9
            actual test mean 143.1; highest training value 156.6
            linear on trend, cooling degrees and weekday: MAE 2.85, trend 0.020 MW per day, 2.829 MW per degree above 30
            ''', run=True, chain=True, figure='aml-extrapolation'),
        FIG('aml-extrapolation', 'A line chart of daily demand from July to December 2024. The grey actual line rises to peaks above 160 MW in late summer and falls towards 130 by December. The blue linear model line follows it closely. The orange gradient boosting line runs consistently lower, around 10 MW below during the hot months, and never rises above the dotted line marking the highest training value.',
            '''Test-period predictions from a gradient-boosted model and a linear model, using calendar and temperature only.
               The boosted trees cannot predict values outside the range of their training targets, so they miss the growth
               in demand; the linear model, whose features match how demand is generated, extrapolates the trend.'''),
        P('''Gradient boosting with calendar and temperature misses by 11.2 MW, twice as badly as the naive baseline. Its
           predictions average 131.9 MW when demand averaged 143.1. A tree predicts the average of training targets in a
           leaf, so it can never predict beyond what it has seen, and it has no way to continue a trend: the 2024 hot season
           is simply higher than earlier ones. The linear model, with a time index, cooling degrees above 30 and weekday
           indicators, recovers the generating coefficients almost exactly, 0.020 MW a day and 2.83 MW a degree, and misses
           by only 2.85 MW. The lesson is not that linear models are better; it is that features should express the
           structure of the problem, and that tree models need help with trends.'''),
        P('''Three remedies are common when trees are wanted for their flexibility. Model the change rather than the level,
           for example the difference from the same day last week, so that the trend is carried by the lag. Detrend first
           with a simple model and let the trees model the residuals. Or include lags, which carry the current level into
           the features, as the lagged model above did. Each moves the burden of extrapolation to something that can bear
           it.'''),
        H('Horizons and drivers'),
        CODE('python', '''
            rng = np.random.default_rng(710)
            forecast_temps = test.temp_c + rng.normal(0, 2, len(test))          # a forecast with 2 degree errors
            with_forecasts = test.assign(cooling=np.maximum(forecast_temps - 30, 0))
            print(f"linear model fed forecast temperatures: MAE "
                  f"{mean_absolute_error(test.demand_mw, linear.predict(design(with_forecasts))):.2f}")

            def design_lag(frame):
                return pd.concat([design(frame), frame[["lag1"]]], axis=1)

            one_step = LinearRegression().fit(design_lag(train), train.demand_mw)
            print(f"linear model plus yesterday's demand, one day ahead: MAE "
                  f"{mean_absolute_error(test.demand_mw, one_step.predict(design_lag(test))):.2f}")
            ''', result='''
            linear model fed forecast temperatures: MAE 4.25
            linear model plus yesterday's demand, one day ahead: MAE 2.67
            ''', run=True, chain=True),
        P('''With realistic temperature forecasts, errors of about 2 degrees, the linear model's MAE rises from 2.85 to 4.25 MW:
           still better than both baselines, but the earlier figure was an overstatement of what could be achieved in
           practice. Adding yesterday's demand improves one-day-ahead forecasts to 2.67, because it captures the
           persistent deviations, but that feature is only available one day ahead.'''),
        P('''This is the general problem of multi-step forecasting. To forecast a week ahead, there are two strategies. The
           recursive strategy uses a one-step model repeatedly, feeding each prediction back in as yesterday's value for the
           next step; it is simple, but errors compound along the way. The direct strategy trains a separate model for each
           horizon, using only features available that far ahead, such as the value from a week earlier for a seven-day
           forecast; it avoids compounding but needs more models. Whichever is used, evaluate each horizon separately, since
           a model that is excellent one day ahead may be no better than seasonal naive a week ahead.'''),
        H('Recursive and direct forecasts in practice'),
        CODE('python', '''
            def design_with(frame, lag_column):
                return pd.concat([design(frame), frame[[lag_column]].rename(columns={lag_column: "lag"})], axis=1)

            recursive_model = LinearRegression().fit(design_with(train, "lag1"), train.demand_mw)
            direct_model = LinearRegression().fit(design_with(train, "lag7"), train.demand_mw)
            rows_lag1, rows_lag7 = design_with(table, "lag1"), design_with(table, "lag7")
            recursive, direct, actual, last_value = [], [], [], []
            for day in test.index[:-7]:
                origin = table.index.get_loc(day) - 1          # the last day whose demand is known
                value = table.demand_mw.iloc[origin]
                for step in range(1, 8):                        # feed each prediction back in as yesterday
                    row = rows_lag1.iloc[[origin + step]].copy()
                    row["lag"] = value
                    value = recursive_model.predict(row)[0]
                recursive.append(value)
                direct.append(direct_model.predict(rows_lag7.iloc[[origin + 7]])[0])
                actual.append(table.demand_mw.iloc[origin + 7])
                last_value.append(table.demand_mw.iloc[origin])
            print(f"{len(actual)} week-ahead forecasts: recursive MAE {mean_absolute_error(actual, recursive):.2f}, "
                  f"direct MAE {mean_absolute_error(actual, direct):.2f}, "
                  f"last value repeated {mean_absolute_error(actual, last_value):.2f}")
            print(f"weight on the lag: {recursive_model.coef_[-1]:.3f} for yesterday, "
                  f"{direct_model.coef_[-1]:.3f} for a week earlier")
            ''', result='''
            177 week-ahead forecasts: recursive MAE 3.09, direct MAE 2.87, last value repeated 5.62
            weight on the lag: 0.233 for yesterday, 0.024 for a week earlier
            ''', run=True, chain=True),
        P('''Over 177 forecast origins in the test period, the direct model is slightly better a week ahead, 2.87 against
           3.09 MW, and both are far better than repeating the last known value. The coefficients explain why. The
           recursive model leans on yesterday's demand with a weight of 0.23, and when yesterday is itself a prediction,
           its error flows into the next step. The direct model learns that demand a week earlier carries almost no
           information beyond calendar and temperature, a weight of 0.024, which is what the generator implies:
           day-to-day deviations persist with a factor of 0.6, and 0.6 to the seventh power is 0.028. Both forecasts used
           actual temperatures for the coming week; with temperature forecasts, their errors would also grow with the
           horizon.'''),
        TIP('''Modelling a change instead of a level often helps tree models: predict the difference from the same day last
           week, then add it back. The trend is carried by the lag, and the trees only learn how this week differs from
           the last.'''),
        H('Intervals must earn their coverage'),
        CODE('python', '''
            low = HistGradientBoostingRegressor(loss="quantile", quantile=0.1, max_iter=300, learning_rate=0.05, random_state=0)
            high = HistGradientBoostingRegressor(loss="quantile", quantile=0.9, max_iter=300, learning_rate=0.05, random_state=0)
            lower = low.fit(train[lagged], train.demand_mw).predict(test[lagged])
            upper = high.fit(train[lagged], train.demand_mw).predict(test[lagged])
            covered = np.mean((test.demand_mw >= lower) & (test.demand_mw <= upper))
            print(f"boosted 10%-90% quantiles: coverage {covered:.3f} (nominal 0.8), mean width {np.mean(upper - lower):.2f} MW")

            fit_part, calibration = train[:"2023-12-31"], train["2024-01-01":]
            model = LinearRegression().fit(design(fit_part), fit_part.demand_mw)
            half_width = np.quantile(np.abs(calibration.demand_mw - model.predict(design(calibration))), 0.8)
            centre = model.predict(design(test))
            print(f"linear model with split-conformal interval: coverage "
                  f"{np.mean(np.abs(test.demand_mw - centre) <= half_width):.3f}, half-width {half_width:.2f} MW")
            ''', result='''
            boosted 10%-90% quantiles: coverage 0.397 (nominal 0.8), mean width 6.71 MW
            linear model with split-conformal interval: coverage 0.761, half-width 4.37 MW
            ''', run=True, chain=True),
        P('''Quantile regression asks the model to predict the 10th and 90th percentiles directly, which should contain 80% of
           outcomes. The boosted quantiles contain only 40%: the same extrapolation failure shifts the whole interval too
           low. The split-conformal approach takes a model fitted on 2022 and 2023, measures its absolute errors on the first
           half of 2024, and uses their 80th percentile as the interval half-width. Its coverage, 0.761, is close to the
           target, and the shortfall has a clear cause: errors in the hot season are larger than in the cooler months used
           for calibration. Intervals are claims about the future, and like point forecasts they must be checked on held-out
           periods, ideally separately for each season.'''),
        H('Features worth building'),
        TABLE(['Feature', 'Example', 'Watch out for'], [
            ['Lags', 'demand 1, 7 and 364 days earlier', 'a direct model can only use lags at least as long as its horizon'],
            ['Rolling statistics of lags', 'mean of the 7 days ending yesterday', 'shift before rolling'],
            ['Calendar', 'day of week, month, day of year', 'linear models need indicators or Fourier terms'],
            ['Holidays and events', 'Tabaski, Eid al-Fitr, Independence Day on 28 November', 'moving dates need a holiday table, not a fixed day number'],
            ['Drivers', 'temperature, price, rainfall', 'must be known, or forecast, at prediction time'],
            ['Series identity', 'substation or shop code', 'for global models across many series'],
        ]),
        P('''Long seasonal patterns, such as an annual cycle in daily data, are awkward as 365 indicator variables. Fourier
           terms describe them with a few smooth waves instead: a sine and a cosine at the yearly frequency and at a handful
           of its multiples. The number of pairs, K, controls how detailed the seasonal shape can be, and is chosen by
           validation.'''),
        F(r'\sin\Big(\frac{2\pi k t}{P}\Big),\ \cos\Big(\frac{2\pi k t}{P}\Big), \quad k = 1, \dots, K',
          (r'P', 'the seasonal period, 365.25 for a yearly cycle in daily data'),
          (r'K', 'the number of sine and cosine pairs')),
        H('One model for many series'),
        P('''When a utility has two hundred substations, a separate model for each is fragile: many series are short, noisy
           or recently connected. A global model is trained on all of them at once, with the series identity and
           series-level characteristics as features, and with each series scaled, for example divided by its own recent
           average, so that large and small substations share patterns. Global gradient-boosted models of this kind
           dominated the M5 competition on Walmart sales in 2020, whereas on the 100,000 largely unrelated series of the
           earlier M4 competition, pure machine-learning methods did poorly and the winner combined exponential smoothing
           with a neural network. The contrast is the point: machine learning earns its keep with many related series and
           informative drivers, and classical models remain hard to beat on a single well-behaved series such as CO2.'''),
        P('''Global models also help with new series. A substation connected last month has too little history for a model
           of its own, but a global model can forecast it from its characteristics, such as the number and type of
           customers, and from the patterns learned on similar substations, refining the forecast as its own history
           accumulates. Hierarchical reconciliation, described in lesson 2, can then make sure that the substation
           forecasts add up to the regional ones.'''),
        H('Backtesting the whole pipeline'),
        P('''The evaluations in this lesson fit once and predict a six-month test period. A deployed forecaster is refitted
           on a schedule, perhaps weekly, and each refit sees a little more data. A faithful backtest replays that schedule:
           for each past origin, rebuild the features from data available then, refit if a refit was due, forecast the
           horizons in use, and store every forecast with its origin, horizon and model version. The stored forecasts form
           a table from which any accuracy measure can be computed by horizon, by season or by series, and the same table,
           filled by the live system, becomes the monitoring record after deployment. Building it once, carefully, is
           usually worth more than any amount of model tuning.'''),
        H('Before a forecast goes into use'),
        LIST(
            'Compare against the strongest simple baseline at every horizon that will be used.',
            'Evaluate over many origins, with drivers as they will be known at forecast time.',
            'Check interval coverage on a held-out period, by season if errors vary through the year.',
            'Document the data cut-off, the refit schedule and what happens when a driver forecast is missing.',
            'Monitor errors after deployment; Models That Survive Contact covers drift and incidents.',
        ),
        H('Common mistakes'),
        LIST(
            'Building rolling features that include the current value, or lags from the future.',
            'Training and evaluating with actual values of drivers that will only be known as forecasts.',
            'Using tree models on trending series without lags, differencing or detrending.',
            'Shuffling rows in cross-validation.',
            'Reporting quantile or conformal intervals without checking their coverage on a later period.',
        ),
        EX('ex1', 'Leak-free features',
           'Build lag and rolling features that use only the past.',
           '''For the daily series in the starter, add a column lag1 with the previous day's value, and a column mean3 with the
              mean of the three days before the current day (shift first, then roll). Print the row for 2024-01-05 as a
              dictionary.''',
           solution='''
            import pandas as pd

            s = pd.Series([10.0, 12.0, 11.0, 15.0, 14.0, 13.0], index=pd.date_range("2024-01-01", periods=6, freq="D"))
            table = pd.DataFrame({"value": s, "lag1": s.shift(1), "mean3": s.shift(1).rolling(3).mean()})
            print(table.loc["2024-01-05"].to_dict())
            ''',
           expected='''
            {'value': 14.0, 'lag1': 15.0, 'mean3': 12.666666666666666}
            ''',
           hint='shift(1) moves every value one day later, so each row sees only earlier days.',
           hints=['The three days before 5 January are 2, 3 and 4 January: 12, 11 and 15.'],
           checks=['s.shift(1).rolling(3).mean()'],
           starter='''
            import pandas as pd

            s = pd.Series([10.0, 12.0, 11.0, 15.0, 14.0, 13.0], index=pd.date_range("2024-01-01", periods=6, freq="D"))
            ''',
           explanation='''Without the shift, mean3 for 5 January would average 11, 15 and 14 and include the value being
              predicted, a leak that makes any model look better than it can be.'''),
        EX('ex2', 'How TimeSeriesSplit splits',
           'Inspect the folds of a time-ordered split.',
           '''For ten time steps, print the training indices' last position and the test indices of each fold of
              TimeSeriesSplit(n_splits=3, test_size=2), one fold per line, as two lists.''',
           solution='''
            import numpy as np
            from sklearn.model_selection import TimeSeriesSplit

            for train_idx, test_idx in TimeSeriesSplit(n_splits=3, test_size=2).split(np.arange(10)):
                print([int(train_idx[-1])], test_idx.tolist())
            ''',
           expected='''
            [3] [4, 5]
            [5] [6, 7]
            [7] [8, 9]
            ''',
           hint='Each fold trains on everything before its test block.',
           hints=['The last fold tests on the final two steps.'],
           checks=['TimeSeriesSplit(n_splits=3, test_size=2)'],
           starter='''
            import numpy as np
            from sklearn.model_selection import TimeSeriesSplit
            ''',
           explanation='''The training window grows and always ends just before the test block, so no fold ever trains on the
              future. The gap parameter can leave extra days between them when features use long lags.'''),
        SUMMARY(
            'Machine-learning forecasting turns a series into a table of lag, rolling, calendar and driver features.',
            'Shuffled cross-validation is optimistic; use time-ordered folds and expect new periods to be harder.',
            'Trees cannot predict beyond their training range; use lags, differences, detrending or structural features.',
            'Evaluate with drivers as they will be known at forecast time, and each horizon separately.',
            'Check interval coverage on held-out periods; quantile and conformal intervals can fall short.',
        ),
    ])

LESSONS = [L1, L2, L3]

QUIZ = quiz('aml-m1-quiz', 'Module 1 quiz: Time series and forecasting', 'aml-m1', difficulty='Advanced', minutes=12, questions=[
    Q('mcq', 'What pattern in the autocorrelation function suggests strong monthly seasonality with period 12?',
      ['A single spike at lag 1', 'Peaks at lags 12, 24 and 36', 'All autocorrelations near zero', 'Negative values at every lag'], 1,
      '''Seasonality makes values a full period apart similar.''',
      ('fpp3', 'Section 2.8, Autocorrelation')),
    Q('scenario', 'A gradient-boosted model forecasts a growing city\'s electricity demand and is consistently too low in the newest period. What is the most likely cause?',
      ['Too many trees', 'Trees cannot predict values beyond their training range, so they cannot follow the trend', 'The learning rate is too low', 'Temperature is irrelevant'], 1,
      '''Use lags, differences, detrending or structural features.''',
      ('sklearn-hgb', 'HistGradientBoostingRegressor')),
    Q('math', 'Forecast MAE is 0.6 and the in-sample seasonal naive MAE is 1.2. What is the MASE?',
      ['0.5', '2.0', '0.6', '1.8'], 0,
      '''0.6 / 1.2 = 0.5, half the typical seasonal naive error.''',
      ('fpp3', 'Section 5.8')),
    Q('true-false', 'True or false: a p-value of 0.4 from the augmented Dickey-Fuller test proves that a series is non-stationary.',
      ['True', 'False'], 1,
      '''Failing to reject is weak evidence, especially on short series.''',
      ('statsmodels-tsa', 'adfuller')),
    Q('find-the-bug', 'This feature is meant to describe the week before each day. What is wrong?',
      ['Nothing', 'The rolling mean includes the current day, leaking the target', 'rolling needs a frequency', 'The window should be 30'], 1,
      '''Shift first: s.shift(1).rolling(7).mean().''',
      ('pandas-timeseries', 'Rolling windows'),
      code='''
        df["mean7"] = df["demand"].rolling(7).mean()
        '''),
    Q('scenario', 'Method A wins on one six-year test window; method B wins on average over ten rolling origins at the one-year horizon you need. Which evidence should guide the choice?',
      ['The single window', 'The rolling-origin evaluation at the needed horizon', 'Neither', 'Whichever is simpler'], 1,
      '''Many origins at the right horizon are more representative than one window.''',
      ('fpp3', 'Section 5.10, Time series cross-validation')),
    Q('mcq', 'In ARIMA(0,1,1)(0,1,1)12, what does the second 1 in each bracket mean?',
      ['An autoregressive term', 'One difference, ordinary and seasonal', 'A moving-average term', 'A trend'], 1,
      '''The middle number is the order of differencing.''',
      ('fpp3', 'Chapter 9, ARIMA models')),
    Q('code-output', 'What does this print?',
      ['[5, 6, 7]', '[6, 7, 8]', '[4, 5, 6]', '[nan, 5, 6]'], 0,
      '''shift(1) moves each value one step later, so positions 1 to 3 hold the values 5, 6 and 7.''',
      ('pandas-timeseries', 'shift'),
      code='''
        import pandas as pd
        s = pd.Series([5, 6, 7, 8])
        print(s.shift(1).iloc[1:].astype(int).tolist())
        '''),
    Q('scenario', 'A demand model was evaluated using the actual temperature of each day. In use it will receive temperature forecasts. What should you expect?',
      ['The same accuracy', 'Worse accuracy, which should be measured by evaluating with forecast temperatures', 'Better accuracy', 'No change because temperature is exogenous'], 1,
      '''Evaluate with drivers as they will be known at forecast time.''',
      ('fpp3', 'Section 7.6, Forecasting with regression')),
    Q('multiple-answer', '''Which statements are true? (1) Prediction intervals should widen with the forecast horizon.
       (2) Shuffled cross-validation is optimistic for time series with lag features. (3) The recursive strategy can compound
       errors across steps. (4) A forecasting model need not beat seasonal naive if it is more sophisticated.''',
      ['1, 2 and 3', '1 and 4', '2 and 4', 'All four'], 0,
      '''Sophistication without beating the baseline is wasted effort.''',
      ('fpp3', 'Section 5.2, Some simple forecasting methods')),
])
