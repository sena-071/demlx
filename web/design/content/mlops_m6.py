from dsl import *
from textwrap import dedent

M = ('mo-m6', 'Monitoring and Maintenance')

_PSI = '''
    import numpy as np

    def psi(expected, actual, bins=10):
        """Population stability index of `actual` against `expected`, using quantile bins of `expected`."""
        edges = np.quantile(expected, np.linspace(0, 1, bins + 1))
        edges[0], edges[-1] = -np.inf, np.inf
        e = np.histogram(expected, edges)[0] / len(expected)
        a = np.histogram(actual, edges)[0] / len(actual)
        e = np.clip(e, 1e-6, None)       # avoid log(0) for empty bins
        a = np.clip(a, 1e-6, None)
        return float(np.sum((a - e) * np.log(a / e)))
'''

L13 = lesson(
    'mo-l13', 'What to monitor, and how to log it', 'mo-m6',
    objectives=[
        'List the four layers of monitoring for an ML system: service health, data, predictions and outcomes',
        'Explain why model quality is often unknown for weeks, and what to watch in the meantime',
        'Write structured JSON log lines for predictions with the standard logging module',
        'Design alerts that are actionable, with thresholds, owners and runbooks',
        'Recognise what monitoring cannot tell you, and avoid collecting data you should not keep',
    ],
    prerequisites=[
        'Module 4 and Module 5 of this course',
        'Models in Production: the lesson on drift',
    ],
    references=[
        ('google-rules-ml', 'Rule #10: Watch for silent failures; Rule #8: Know the freshness requirements'),
        ('ml-test-score', 'Monitoring tests for ML systems'),
        ('py-logging', 'Logging HOWTO: handlers, formatters and the extra argument'),
        ('hidden-debt', 'Monitoring and testing; feedback loops'),
    ],
    blocks=[
        P('''A model in production can fail in ways that raise no error. The service answers every request with a
        number, the dashboards stay green, and the numbers are quietly wrong because the world changed, a data source
        broke or a feature started arriving in a different unit. Google's Rules of Machine Learning call these silent
        failures and warn that they are more common in ML systems than in other software. Monitoring is how you make
        them loud. This lesson decides what to watch and how to record it; the next one turns those records into drift
        measurements and retraining decisions.'''),

        H('Four layers of monitoring'),
        P('''It helps to think of monitoring in layers, from the most immediate to the most meaningful. The lower
        layers can be measured the moment a request arrives; the top layer often has to wait for reality to happen.
        Every production model needs something in each layer.'''),
        TABLE(['Layer', 'Questions it answers', 'Example signals', 'Available'], [
            ['Service health', 'Is the service up and fast?', 'Request rate, error rate, latency percentiles, memory', 'Immediately'],
            ['Input data', 'Does the input look like the training data?', 'Missing-value rates, ranges, category shares, feature distributions', 'Immediately'],
            ['Predictions', 'Is the model behaving as it used to?', 'Distribution of predictions, share of each class, share of high-risk scores', 'Immediately'],
            ['Outcomes', 'Is the model still right?', 'Error, accuracy or business metric once true labels arrive', 'Delayed: hours to months'],
        ]),
        P('''Service health is ordinary software monitoring, and any platform that runs your container provides most
        of it. Watch latency as percentiles, the 95th or 99th, not only the average: an average can look fine while one
        request in twenty takes seconds. Alert on the error rate rather than individual errors, which are normal in
        small numbers.'''),
        P('''Input monitoring compares the features arriving now with the features the model was trained on. It is
        the earliest warning you have that the world changed or a pipeline broke, and it is available immediately. The
        Models in Production course introduced the idea; the next lesson measures it. Prediction monitoring watches the
        model's output distribution: if a churn model that used to flag 8 percent of customers suddenly flags 30
        percent, something changed, even before anyone knows whether those customers churn.'''),

        H('The waiting problem'),
        P('''The only direct measure of whether a model is right is to compare its predictions with what actually
        happened, and what actually happened often arrives late. A churn prediction is confirmed or refuted only when
        the customer stays or leaves, months later. A loan default takes years. A price estimate may never be
        confirmed if the house does not sell. During that delay, outcome monitoring tells you nothing about today's
        model.'''),
        P('''This is why the lower layers matter so much. They are proxies: a stable input distribution and a stable
        prediction distribution do not prove the model is still accurate, but large changes in either are strong
        evidence that something needs a look. When labels do arrive, join them back to the logged predictions by
        request identifier and compute the real metric per week or month, by model version. That join is only possible
        if the prediction was logged with an identifier and a version, which is why the logging section below insists
        on both.'''),
        TIP('''Where you can, create faster labels. A sample of predictions reviewed by a person each week, or an
        early signal that correlates with the final outcome, such as a first missed payment, gives you an outcome
        estimate long before the full label arrives.'''),

        H('Structured logs for predictions'),
        P('''Every monitoring layer is built from records, and the most useful record is one line per prediction.
        Write it as structured JSON rather than free text, so it can be loaded into a table and analysed without
        parsing. Python's standard logging module does this with a custom formatter; dedicated libraries exist, but
        the standard library is enough and has no dependencies.'''),
        CODE('python', '''
            import json, logging, sys

            class JsonFormatter(logging.Formatter):
                def format(self, record):
                    entry = {"level": record.levelname, "event": record.getMessage()}
                    entry.update(getattr(record, "fields", {}))
                    return json.dumps(entry, sort_keys=True)

            handler = logging.StreamHandler(sys.stdout)
            handler.setFormatter(JsonFormatter())
            log = logging.getLogger("predictions")
            log.addHandler(handler)
            log.setLevel(logging.INFO)
            log.propagate = False

            log.info("prediction", extra={"fields": {
                "request_id": "r-001", "model_version": "price-v3",
                "area_m2": 82.0, "prediction": 214.5, "latency_ms": 11,
            }})
        ''', result='''
            {"area_m2": 82.0, "event": "prediction", "latency_ms": 11, "level": "INFO", "model_version": "price-v3", "prediction": 214.5, "request_id": "r-001"}
        ''', run=True),
        P('''The extra argument attaches fields to the log record, and the formatter writes them out with the level
        and the message. Each line now carries everything needed later: which request, which model, which inputs,
        what it answered and how long it took. Writing to standard output is deliberate: container platforms collect
        standard output automatically, so the service does not need to know where logs are stored.'''),
        TABLE(['Field', 'Why it is needed'], [
            ['timestamp', 'To group by hour, day and week; most logging setups add it for you'],
            ['request_id', 'To join the prediction with its true outcome later, and to investigate a single case'],
            ['model_version', 'To compare versions and to find predictions made by a version that was rolled back'],
            ['model inputs', 'To measure input drift against the training data'],
            ['prediction', 'To measure prediction drift and, later, error'],
            ['latency_ms', 'To watch slow requests and spot inputs the model handles badly'],
        ]),
        WARN('''Log only what you need. The model's input features are needed; names, contact details, free text and
        identifiers the model does not use are not. Logs are copied to more places, read by more people and kept longer
        than the source database. Decide how long prediction logs are kept, and delete them on schedule.'''),

        H('Summaries, not only raw lines'),
        P('''Raw lines are the source of truth, but nobody reads a million of them. Monitoring works on summaries
        computed on a schedule: per hour or per day, the number of requests, the error rate, latency percentiles, the
        missing-value rate per feature, the mean and quantiles of each numeric feature, the share of each category and
        the distribution of predictions. Store those summaries in a small table and plot them over time; most problems
        are obvious on a chart that shows the last eight weeks.'''),
        CODE('python', '''
            import pandas as pd

            logs = pd.DataFrame({
                "day": ["mon", "mon", "mon", "tue", "tue", "tue"],
                "area_m2": [80, None, 95, 82, 400, None],
                "prediction": [210, 190, 240, 215, 980, 205],
            })
            daily = logs.groupby("day").agg(
                requests=("prediction", "size"),
                missing_area=("area_m2", lambda s: round(s.isna().mean(), 2)),
                median_prediction=("prediction", "median"),
            )
            print(daily)
        ''', result='''
                 requests  missing_area  median_prediction
            day
            mon         3          0.33              210.0
            tue         3          0.33              215.0
        ''', run=True),
        P('''Notice that the medians on Monday and Tuesday are almost identical even though Tuesday contains a 400
        square metre input and a 980 prediction. Medians are robust, which is good for a stable summary and bad for
        spotting outliers. A good monitoring table keeps several statistics per column, including the maximum and a
        high quantile, so that both slow shifts and sudden extremes show up.'''),

        H('Dashboards that get read'),
        P('''A dashboard is worth building only if someone looks at it on a schedule. Put the few charts that answer
        "is the model healthy?" on one screen, each with the same time range and a marked line for every model release,
        so a change that coincides with a release is obvious. Show the reference range from training next to each input
        chart, so the viewer can see at a glance whether today is inside normal variation.'''),
        P('''For a student project or a small team, a scheduled notebook or script that writes the summary table and a
        handful of matplotlib charts to an HTML report is a perfectly good dashboard, and it costs nothing. Dedicated
        monitoring tools add convenience, alerting and retention, but the questions they answer are the ones in this
        lesson, and the habit of looking matters more than the tool.'''),

        H('An incident, start to finish'),
        P('''Consider a house price service that has run smoothly for months. On a Tuesday, the daily summary shows
        the missing rate of the area feature jumping from 2 percent to 41 percent, and the median prediction falling by
        a fifth. The missing-input alert fires the next morning after a second bad day. The runbook says to check the
        upstream pipeline first.'''),
        P('''The owner finds that a listing website changed its export format, and the area column is now called
        surface. The pipeline still runs, but fills area with missing values, and the model's imputer replaces them with
        the training median, which is smaller than most real listings. Every prediction for those listings was too low.
        Because every prediction was logged with its request identifier and model version, the team can list exactly
        which predictions were affected, fix the column mapping, add a validation rule that fails the pipeline when the
        missing rate of any feature exceeds 10 percent, and rescore the affected listings.'''),
        P('''Notice what made this a two-day incident rather than a two-month one: input monitoring caught the change
        long before any sale prices would have revealed it, the alert had an owner and a runbook, and the logs made the
        damage measurable. None of it required sophisticated tooling.'''),

        H('Alerts that people act on'),
        P('''An alert interrupts a person, so every alert must be worth the interruption. Alerts that fire often for
        no reason teach people to ignore them, which is worse than having no alerts, because the one that matters is
        ignored too. Design each alert with four parts: a condition based on a summary, not a single event; a threshold
        agreed in advance; an owner who receives it; and a short runbook saying what to check first.'''),
        TABLE(['Alert', 'Condition', 'Typical first check'], [
            ['Service errors', 'Error rate above 1% for 10 minutes', 'Recent deployments; logs of failing requests'],
            ['Latency', '95th percentile above 300 ms for 15 minutes', 'Traffic volume; unusually large inputs'],
            ['Missing inputs', 'Missing rate of a feature doubles against its 4-week average', 'The upstream pipeline that produces the feature'],
            ['Input drift', 'PSI above 0.25 on an important feature, two days running', 'Whether the change is real or a pipeline bug'],
            ['Prediction shift', 'Share of positive predictions outside its normal range', 'Input drift on the top features; recent model release'],
        ]),
        P('''Require a condition to hold for a period, or on two consecutive summaries, before alerting. Single
        spikes are usually noise. Route alerts by severity: a service outage pages someone; a drifting feature creates a
        ticket for the next working day. And review the alerts every few months: delete the ones nobody acts on, and
        add one for every incident that monitoring failed to catch.'''),

        H('What monitoring cannot tell you'),
        P('''Monitoring shows that something changed. It rarely shows why, and it never shows that a model is fair or
        appropriate for its use; those questions belong to the reviews in Module 7. It also cannot see problems that do
        not change any distribution, such as a model that was subtly wrong from the beginning. Treat monitoring as one
        layer of defence alongside the tests from Module 5 and the release reviews from Module 1, not as a replacement
        for them.'''),
        P('''Be aware of feedback loops, described in the Hidden Technical Debt paper: when a model's predictions
        influence the data it is later trained or evaluated on, monitoring can be fooled. A recommender that only shows
        certain items only gets clicks on those items, and its metrics look excellent while it never learns about
        anything else. If your model changes what happens in the world, keep a small share of decisions made without
        it, or randomised, so you can still measure the truth.'''),

        H('Common mistakes'),
        LIST(
            'Monitoring only service health, so the service looks perfect while its predictions drift.',
            'Logging predictions without a request identifier or model version, which makes outcome monitoring impossible.',
            'Alerting on single events, which floods people with noise until they stop reading alerts.',
            'Logging personal data the model does not need, and keeping logs forever.',
            'Assuming stable inputs prove the model is still accurate, instead of measuring outcomes when labels arrive.',
        ),

        H('In practice'),
        P('''Start small. Add the structured prediction log to your service, write a daily job that computes the
        summary table, and plot five lines: requests, error rate, 95th percentile latency, missing rate of your most
        important feature and the mean prediction. Set two alerts, one for errors and one for missing inputs. Add drift
        measurement from the next lesson once that is running. A small monitoring setup that is watched beats a large
        one that is not.'''),

        EX(
            id='ex1', title='Alert only when a problem persists',
            description='Write the rule that turns daily summaries into an alert without firing on single spikes.',
            instructions='''Write persistent_breach(values, limit, days=2) that takes a list of daily values in
            date order and returns the index of the first day on which the value has been above limit for days
            consecutive days (the index of the last day of that run), or None if that never happens. Print the result
            for the two series in the starter code with limit 0.05.''',
            starter='''
                spiky = [0.01, 0.09, 0.02, 0.03, 0.08, 0.02]
                broken = [0.01, 0.02, 0.07, 0.08, 0.09, 0.02]

                def persistent_breach(values, limit, days=2):
                    pass
            ''',
            solution='''
                spiky = [0.01, 0.09, 0.02, 0.03, 0.08, 0.02]
                broken = [0.01, 0.02, 0.07, 0.08, 0.09, 0.02]

                def persistent_breach(values, limit, days=2):
                    run = 0
                    for i, value in enumerate(values):
                        run = run + 1 if value > limit else 0
                        if run >= days:
                            return i
                    return None

                print(persistent_breach(spiky, 0.05))
                print(persistent_breach(broken, 0.05))
                # Why: single spikes are usually noise; two bad days in a row are a pattern
                # worth waking someone for.
            ''',
            expected='''
                None
                3
            ''',
            hint='''Keep a counter of consecutive days above the limit. Reset it to 0 whenever a value is at or below
            the limit, and return the index as soon as the counter reaches days.''',
            checks=['def persistent_breach(', 'run = run + 1 if', 'return None'],
            explanation='The counter resets whenever a day is back under the limit, so isolated spikes never reach two. The broken series stays above the limit from index 2, and the alert fires on index 3, the second consecutive day. Requiring persistence trades a day of delay for far fewer false alarms.',
        ),
        SUMMARY(
            'Monitor four layers: service health, input data, predictions and outcomes.',
            'Outcomes often arrive late, so input and prediction monitoring are your early warning.',
            'Log one structured JSON line per prediction with request id, model version, inputs, prediction and latency.',
            'Compute daily summaries and alert on persistent breaches with an owner and a runbook.',
            'Monitoring shows that something changed, not why; it complements tests and reviews, and it can be fooled by feedback loops.',
        ),
    ],
)

L14 = lesson(
    'mo-l14', 'Measuring drift, retraining and replacing models safely', 'mo-m6',
    objectives=[
        'Compute the population stability index (PSI) for a feature and interpret common thresholds',
        'Run a two-sample Kolmogorov-Smirnov test with SciPy and explain why tiny p-values do not always matter',
        'Choose between scheduled, drift-triggered and performance-triggered retraining',
        'Design a retraining pipeline that cannot release a worse model',
        'Replace a production model safely, with comparison on the same data, staged release and rollback',
    ],
    prerequisites=[
        'What to monitor, and how to log it (the previous lesson)',
        'Continuous integration and delivery for ML (Module 5)',
    ],
    references=[
        ('scipy-ks2samp', 'scipy.stats.ks_2samp'),
        ('google-rules-ml', 'Rule #9: Detect problems before exporting models'),
        ('mlflow-registry', 'Aliases and model versions'),
        ('ml-test-score', 'Monitoring: data invariants hold; models are not too stale'),
    ],
    blocks=[
        P('''Knowing that the input distribution changed is useful only if you can say how much it changed and what
        to do about it. This lesson measures drift with two common tools, the population stability index and the
        Kolmogorov-Smirnov test, explains how to read them without being misled, and then closes the loop: when and
        how to retrain, and how to replace a model in production without making things worse.'''),

        H('A quick reminder about kinds of drift'),
        P('''The Models in Production course distinguished two kinds of change. Data drift, also called covariate
        shift, means the inputs changed: customers are younger, houses are larger, a sensor reads higher. Concept drift
        means the relationship between inputs and outcome changed: the same customer profile now churns more often
        because a competitor launched. Input monitoring can detect data drift immediately. Concept drift can only be
        measured with outcomes, which arrive late. Both can make a model wrong; only one of them is visible early.'''),

        H('The population stability index'),
        P('''The population stability index, PSI, compares two distributions of one feature by splitting the values
        into bins and comparing the share of rows in each bin. It is widely used in credit scoring and is simple enough
        to implement in a few lines. The bins are usually quantiles of the reference data, so each holds about the same
        share of training rows.'''),
        P('''For each bin, let e be the share of reference rows and a the share of current rows. PSI is the sum over
        bins of (a - e) multiplied by ln(a / e). Identical distributions give 0. The larger the PSI, the more the
        current distribution differs from the reference. Empty bins would make the logarithm undefined, so a tiny floor
        is applied to each share.'''),
        CODE('python', _PSI),
        CODE('python', dedent(_PSI) + dedent('''
            rng = np.random.default_rng(7)
            train = rng.normal(100, 20, 5000)       # the feature at training time
            same = rng.normal(100, 20, 2000)        # a week with the same distribution
            shifted = rng.normal(115, 20, 2000)     # a week where values moved up
            print(f"PSI same week:    {psi(train, same):.3f}")
            print(f"PSI shifted week: {psi(train, shifted):.3f}")
        '''), result='''
            PSI same week:    0.004
            PSI shifted week: 0.552
        ''', run=True),
        P('''A common rule of thumb, from credit-scoring practice rather than from any theorem, reads PSI below 0.1 as
        no meaningful change, between 0.1 and 0.25 as a moderate change worth watching, and above 0.25 as a significant
        change worth investigating. Treat these numbers as starting points: calibrate them on your own data by computing
        PSI between past weeks that you know were normal, and set thresholds above that normal variation.'''),
        TABLE(['PSI', 'Common reading', 'Typical action'], [
            ['Below 0.1', 'No meaningful change', 'None'],
            ['0.1 to 0.25', 'Moderate change', 'Watch; check whether it persists'],
            ['Above 0.25', 'Significant change', 'Investigate the cause; consider retraining'],
        ]),

        H('Choosing the reference'),
        P('''Drift is always measured against something, and the choice changes the answer. The training data is the
        natural reference for asking whether the model is seeing what it learned from. A recent stable window, such as
        the same week last year or the average of the last four weeks, is a better reference for asking whether
        something changed suddenly. Many teams track both: drift from training tells you when the model is getting
        old, drift from last month tells you when something broke.'''),
        P('''Keep the reference fixed for the life of a model version and store it with the model, either as a sample
        of training rows or as precomputed bin edges and shares. Recomputing the reference from whatever data is at hand
        makes drift numbers impossible to compare from one week to the next.'''),

        H('Categorical features'),
        P('''PSI works for categories too, with each category as its own bin: compare the share of each category in
        the reference with its share now. New categories that never appeared in training deserve their own check,
        because the model has no basis for them, and the pipeline from Module 3 may map them all to a single unknown
        value. Report the share of rows with unseen categories alongside PSI; a rising share is often the first sign
        that the world has moved on.'''),

        H('The Kolmogorov-Smirnov test'),
        P('''The two-sample Kolmogorov-Smirnov test, available as scipy.stats.ks_2samp, compares two samples of a
        numeric feature without binning. Its statistic is the largest vertical distance between the two cumulative
        distributions, between 0 and 1. Its p-value answers a narrow question: if both samples came from the same
        distribution, how surprising would a distance this large be?'''),
        CODE('python', '''
            import numpy as np
            from scipy.stats import ks_2samp

            rng = np.random.default_rng(7)
            train = rng.normal(100, 20, 5000)
            same = rng.normal(100, 20, 2000)
            shifted = rng.normal(115, 20, 2000)
            r1, r2 = ks_2samp(train, same), ks_2samp(train, shifted)
            print(f"KS same:    statistic {r1.statistic:.3f}, p-value {r1.pvalue:.3f}")
            print(f"KS shifted: statistic {r2.statistic:.3f}, p-value {r2.pvalue:.2g}")
        ''', result='''
            KS same:    statistic 0.016, p-value 0.832
            KS shifted: statistic 0.313, p-value 5.3e-124
        ''', run=True),

        H('Statistically significant is not the same as important'),
        P('''With the amount of data a production system collects, statistical tests detect differences far too
        small to matter. The p-value shrinks as the sample grows, even if the difference stays the same size. Here is
        a shift of 0.6 units on a feature whose spread is 20, which would not change any model's predictions, measured
        on 200,000 rows.'''),
        CODE('python', dedent(_PSI) + dedent('''
            from scipy.stats import ks_2samp

            rng = np.random.default_rng(7)
            train = rng.normal(100, 20, 5000)
            rng.normal(100, 20, 2000); rng.normal(115, 20, 2000)    # keep the same random stream as above
            current = rng.normal(100.6, 20, 200000)
            reference = rng.normal(100, 20, 200000)
            print(f"KS p-value: {ks_2samp(reference, current).pvalue:.2g}")
            print(f"PSI:        {psi(train, current):.3f}")
        '''), result='''
            KS p-value: 2.7e-15
            PSI:        0.004
        ''', run=True),
        P('''The KS test declares the difference overwhelmingly significant, and it is right: the distributions are
        not identical. PSI says the change is negligible, and it is also right: the change is too small to matter. For
        monitoring, the size of the change is the useful quantity. Use the KS statistic or PSI as a measure of size,
        with thresholds calibrated on normal weeks, and do not alert on p-values from large samples.'''),
        WARN('''Checking dozens of features every day multiplies false alarms. Monitor the features the model relies
        on most closely, with the strictest thresholds, and the rest with looser ones. A drift alert should name the
        feature, the size of the change and the period, so the person receiving it can judge it in seconds.'''),

        H('From drift to decision'),
        P('''Drift is a reason to look, not a reason to retrain automatically. The first question is always whether
        the change is real. A pipeline that started sending a feature in grams instead of kilograms produces enormous
        drift and must be fixed at the source; retraining on it would teach the model the bug. Check the upstream data,
        recent releases of the pipelines that feed the model and the calendar, since holidays and promotions shift
        distributions every year.'''),
        P('''If the change is real, ask whether it matters. A shift in a feature the model barely uses changes little.
        A shift in the most important feature, or a shift in the prediction distribution, deserves a closer look at the
        latest outcomes. And if outcomes show the error rising, the model needs to learn from more recent data.'''),

        H('Prediction drift and label drift'),
        P('''The same measures apply to the model's output. PSI between the training-time prediction distribution
        and this week's predictions summarises how differently the model is behaving, in one number, regardless of how
        many features it has. When outcomes arrive, the distribution of the outcome itself can be compared too: if the
        share of customers who churn doubles, the model's calibration is probably off even if its ranking is still
        good. Watching the output and the outcome keeps monitoring manageable when a model has hundreds of inputs.'''),

        H('When to retrain'),
        TABLE(['Trigger', 'How it works', 'Strength', 'Weakness'], [
            ['On a schedule', 'Retrain every week or month on the latest window', 'Simple, predictable, easy to test', 'May retrain needlessly, or too late after a sudden change'],
            ['On drift', 'Retrain when input drift crosses a threshold', 'Reacts to change without waiting for labels', 'Retrains on changes that do not matter; pipeline bugs look like drift'],
            ['On performance', 'Retrain when measured error crosses a threshold', 'Acts on what matters', 'Labels arrive late, so it reacts late'],
        ]),
        P('''Most teams start with a schedule and use drift and performance as reasons to look sooner. Whichever
        trigger you use, the retraining pipeline is the same one from Module 3, run with the same validation and the
        same evaluation gate. The trigger only decides when it runs. Automatic retraining without the gate is the
        situation Rule #9 warns about: detect problems before exporting models.'''),

        H('Which data to retrain on'),
        P('''Retraining raises a question that first training did not: how much history to use. A growing window uses
        all data collected so far, which gives the model more examples but keeps teaching it patterns that may no longer
        hold. A sliding window uses only the most recent period, say the last twelve months, which adapts faster but
        forgets rare situations that only appear once a year. Compare both offline with the time-based evaluation from
        the Models in Production course before choosing, and record the choice in the training configuration so it is
        versioned like everything else.'''),
        P('''Whichever window you choose, the evaluation data for the gate must come after the training window, never
        from inside it. Otherwise the comparison measures how well the candidate remembers, not how well it predicts.'''),

        H('Replacing a model safely'),
        P('''A retrained model is a new model and is treated like any other release. The steps below combine
        everything from the previous modules into one safe path from a new candidate to production.'''),
        LIST(
            'Validate the new training data and stop if it fails.',
            'Train the candidate and log it with its data fingerprint, configuration and metrics.',
            'Compare candidate and champion on the same recent evaluation data, with the same metric and a margin.',
            'Run directional and invariance tests on the candidate.',
            'Register the candidate; release it in shadow or as a small canary.',
            'Compare live behaviour with the champion on the same traffic over the same period.',
            'Promote by moving the alias; keep the previous version ready for an immediate rollback.',
        ),
        P('''The comparison in step three must use data neither model was trained on and that reflects the present.
        A common choice is the most recent weeks, held out from the candidate's training window. Comparing each model on
        its own test set is meaningless, because the sets differ. And the margin matters: a candidate that is better by
        a hair on one evaluation set may simply be lucky, as Module 2 showed with seeds.'''),
        CODE('python', '''
            def replace_decision(champion_mae, candidate_mae, min_gain=0.02, tests_passed=True, data_valid=True):
                if not data_valid:
                    return "stop: training data failed validation"
                if not tests_passed:
                    return "stop: behaviour tests failed"
                if candidate_mae <= champion_mae * (1 - min_gain):
                    return "release as canary"
                return "keep champion: candidate not clearly better"

            print(replace_decision(30.0, 28.9))
            print(replace_decision(30.0, 29.8))
            print(replace_decision(30.0, 25.0, data_valid=False))
        ''', result='''
            release as canary
            keep champion: candidate not clearly better
            stop: training data failed validation
        ''', run=True),

        H('Keeping models from going stale'),
        P('''Even without alarms, models age. The ML Test Score includes a monitoring check that models are not too
        stale: know how old each production model is, how fast its quality decays, and retrain before it decays too
        far. You can estimate the decay rate offline by training on an old window and evaluating on successively later
        months; the curve tells you how often retraining is worth the cost.'''),

        H('Recording every replacement'),
        P('''Each replacement deserves a short release record, as in Module 1: why it was retrained, which data window
        it used, how it compared with the champion and on what data, what the canary showed and who approved it. Over a
        year these records become the history of the model, and they answer the questions auditors, managers and future
        colleagues ask: when did the model change, why, and how did we know it was better?'''),

        H('Common mistakes'),
        LIST(
            'Alerting on KS p-values from large samples, which fire on differences too small to matter.',
            'Retraining automatically on drift caused by a pipeline bug, which teaches the model the bug.',
            'Comparing a candidate and a champion on different test sets.',
            'Replacing the model in place, with no previous version to return to.',
            'Using fixed PSI thresholds without checking how much PSI varies between normal weeks.',
        ),

        H('In practice'),
        P('''Add PSI for your three most important features to the daily summary job from the previous lesson, compute
        it for the last few normal weeks to see its usual range, and set thresholds above that. Write the
        replace_decision function for your project with the metric and margin you agreed in Module 1. Then, once, run
        the whole replacement path end to end on a retrained model, including a rollback. When drift really happens,
        you will already know every step.'''),

        EX(
            id='ex1', title='Rank features by drift',
            description='Turn a drift measure into a short, readable report.',
            instructions='''Write drift_report(reference, current, threshold=0.25) that takes two dictionaries mapping
            feature names to lists of numbers, computes psi(reference[name], current[name]) for every feature in
            reference using the psi function provided, and returns a list of (name, value) tuples, with values rounded
            to 3 decimals, for features whose PSI is above threshold, sorted from the largest PSI to the smallest. Print
            the report for the data in the starter code.''',
            setup=_PSI,
            starter='''
                import numpy as np
                # psi(expected, actual) is defined for you, as in the lesson.
                rng = np.random.default_rng(3)
                reference = {"area": rng.normal(100, 20, 3000), "rooms": rng.normal(3, 1, 3000), "age": rng.normal(20, 8, 3000)}
                current = {"area": rng.normal(100, 20, 1000), "rooms": rng.normal(4, 1, 1000), "age": rng.normal(30, 8, 1000)}

                def drift_report(reference, current, threshold=0.25):
                    pass
            ''',
            solution='''
                import numpy as np
                # psi(expected, actual) is defined for you, as in the lesson.
                rng = np.random.default_rng(3)
                reference = {"area": rng.normal(100, 20, 3000), "rooms": rng.normal(3, 1, 3000), "age": rng.normal(20, 8, 3000)}
                current = {"area": rng.normal(100, 20, 1000), "rooms": rng.normal(4, 1, 1000), "age": rng.normal(30, 8, 1000)}

                def drift_report(reference, current, threshold=0.25):
                    scores = [(name, round(psi(reference[name], current[name]), 3)) for name in reference]
                    flagged = [item for item in scores if item[1] > threshold]
                    return sorted(flagged, key=lambda item: item[1], reverse=True)

                print(drift_report(reference, current))
                # Why: a ranked list of the features that moved, with the size of the move,
                # is what a person can act on; area did not move, so it is not reported.
            ''',
            expected="[('age', 1.669), ('rooms', 1.012)]",
            hint='''Build a list of (name, round(psi(...), 3)) for every feature, keep those above the threshold, and
            sort with key=lambda item: item[1] and reverse=True.''',
            checks=['def drift_report(', 'psi(reference[name], current[name])', 'reverse=True'],
            explanation='PSI compares the shape of each feature\'s distribution with the reference. area did not move, so it stays below the 0.25 threshold and is left out; age shifted most and comes first. Sorting by severity tells the team where to look first.',
        ),
        SUMMARY(
            'PSI compares binned shares of a feature; below 0.1 is usually stable, above 0.25 usually worth investigating.',
            'The KS statistic measures the size of a difference; with large samples its p-value flags changes too small to matter.',
            'Drift is a reason to look: rule out pipeline bugs and seasonality before retraining.',
            'Retrain on a schedule, on drift or on performance, but always through validation and an evaluation gate.',
            'Replace models like any release: same-data comparison with a margin, behaviour tests, shadow or canary, then promotion with rollback ready.',
        ),
    ],
)

QUIZ = quiz('mo-m6-quiz', 'Module 6 quiz: Monitoring and maintenance', 'mo-m6', [
    Q('scenario', 'A churn model\'s true labels arrive three months after each prediction. What can tell you sooner that something is wrong?',
      ['Nothing: wait for the labels', 'Input and prediction distributions compared with training, which are available immediately', 'The model\'s training accuracy', 'The number of lines of code in the service'],
      1, 'Outcome metrics wait for labels, but input and prediction monitoring are available at once. Large changes there are an early warning, though not proof of lower accuracy.',
      ('google-rules-ml', 'Rule #10: Watch for silent failures')),
    Q('code-output', 'What does this print?',
      ['0', '1', '2', 'None'],
      2, '0.08 at index 1 and 0.07 at index 2 are both above 0.05, so the counter reaches 2 at index 2 and the function returns 2.',
      ('ml-test-score', 'Monitoring tests for ML systems'),
      code='''
          def persistent_breach(values, limit, days=2):
              run = 0
              for i, value in enumerate(values):
                  run = run + 1 if value > limit else 0
                  if run >= days:
                      return i
              return None

          print(persistent_breach([0.01, 0.08, 0.07, 0.02], 0.05))
      '''),
    Q('true-false', 'True or false: on 200,000 rows, a KS p-value of 1e-12 proves the drift is large enough to retrain the model.',
      ['True', 'False'],
      1, 'False. With large samples, tiny p-values appear for differences far too small to matter. Use the size of the change, such as PSI or the KS statistic, against calibrated thresholds.',
      ('scipy-ks2samp', 'ks_2samp: statistic and p-value')),
    Q('find-the-bug', 'A retraining job runs whenever PSI on any feature exceeds 0.25 and releases the result automatically. One week a pipeline starts sending weight in grams instead of kilograms. What goes wrong?',
      ['Nothing, the model adapts correctly', 'The job retrains on corrupted data and releases a model that has learned the bug, because there is no validation or evaluation gate', 'PSI cannot detect unit changes', 'The job runs too rarely'],
      1, 'Drift caused by a pipeline bug must be fixed at the source. Automatic retraining without data validation and a gate against the champion turns the bug into a released model.',
      ('google-rules-ml', 'Rule #9: Detect problems before exporting models'),
      code='''
          if max(psi(ref[f], cur[f]) for f in features) > 0.25:
              model = train(load_latest_data())
              registry.set_alias("champion", register(model))
      '''),
    Q('mcq', 'Which comparison is fair when deciding whether a retrained candidate should replace the champion?',
      ['Each model on its own original test set', 'Both models on the same recent held-out data, with the same metric and a minimum margin', 'The candidate\'s training error against the champion\'s test error', 'Whichever model was trained more recently wins'],
      1, 'Only the same evaluation data, metric and margin make the numbers comparable; a margin protects against a candidate that is better only by luck.',
      ('mlflow-registry', 'Model versions and aliases')),
    Q('scenario', 'Which field must every prediction log line contain so that true outcomes can later be joined to predictions?',
      ['The server\'s hostname', 'A request or record identifier', 'The full stack trace', 'The client\'s IP address'],
      1, 'Outcome monitoring joins labels to predictions by an identifier. Without it, true error can never be computed per model version.',
      ('ml-test-score', 'Monitoring tests')),
], minutes=12)

LESSONS = [L13, L14]
