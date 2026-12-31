from dsl import *

M = ('mo-m3', 'Machine Learning Pipelines')

L6 = lesson(
    'mo-l6', 'From notebook cells to pipeline steps', 'mo-m3',
    objectives=[
        'Break a training workflow into ingestion, validation, preprocessing, feature engineering, training and evaluation steps',
        'Explain why every learned preprocessing step must be fitted on training data only',
        'Build a scikit-learn Pipeline with a ColumnTransformer for numeric and categorical columns',
        'Demonstrate data leakage through feature selection and remove it with a pipeline',
        'Save and reuse the whole fitted pipeline so serving applies exactly the same transformations',
    ],
    prerequisites=[
        'Module 2 of this course',
        'Data Cleaning with Pandas: missing values and types',
        'Models That Survive Contact: the lesson on leakage',
    ],
    references=[
        ('sklearn-compose', 'Pipeline, ColumnTransformer and make_pipeline'),
        ('sklearn-pitfalls', 'Data leakage: how to avoid it; inconsistent preprocessing'),
        ('sklearn-impute', 'SimpleImputer'),
        ('hidden-debt', 'Section 5: pipeline jungles and glue code'),
    ],
    blocks=[
        P('''A notebook that trains a model is usually a long sequence of cells that each change a DataFrame a little:
        drop a column here, fill a missing value there, encode a category, scale a number, fit, score. It works once.
        Then the data is refreshed, or the model has to be retrained by someone else, or the same transformations
        have to be applied to a single request in a serving API, and the sequence turns out to be impossible to repeat
        exactly. This lesson turns that sequence into a pipeline: a set of named steps with clear inputs and outputs
        that can be run again, tested and shipped as one object.'''),
        P('''Sculley and colleagues describe what happens when this is not done as a pipeline jungle: scraping,
        joining and sampling steps added one at a time until nobody can say what the data passing through them looks
        like. The cure is not a particular tool. It is the discipline of giving every step one job and one place in
        the code.'''),

        H('The steps of a training pipeline'),
        TABLE(['Step', 'Input', 'Output', 'Fails when'], [
            ['Ingestion', 'A source: files, a database, an API', 'A raw DataFrame and a record of where it came from', 'The source is unreachable or empty'],
            ['Validation', 'The raw DataFrame', 'The same DataFrame, or a list of problems', 'Columns, types or ranges are not what the model expects'],
            ['Preprocessing', 'Validated data', 'Clean values: imputed, encoded, scaled', 'Never at prediction time, if fitted correctly'],
            ['Feature engineering', 'Clean values', 'The features the model actually uses', 'A feature cannot be computed for a new row'],
            ['Training', 'Features and labels from the training split', 'A fitted model', 'It does not converge, or takes too long'],
            ['Evaluation', 'The fitted model and held-out data', 'Metrics and a go or no-go decision', 'The model does not beat the baseline or the champion'],
        ]),
        P('''Two properties make these steps a pipeline rather than a script. Each step is a function with explicit
        inputs and outputs, so it can be tested on a tiny DataFrame without running everything else. And the steps
        run in a fixed order from a single entry point, so there is exactly one way to produce a model. You will build
        the entry point in the next lesson; this lesson concentrates on the part where most subtle bugs hide, the
        preprocessing and feature steps.'''),

        H('Fit on training data, apply everywhere'),
        P('''Many preprocessing steps learn something from the data. An imputer learns the median it fills missing
        values with. A scaler learns a mean and a standard deviation. An encoder learns the list of categories. A
        feature selector learns which columns are most associated with the label. In scikit-learn, learning happens
        in fit and applying happens in transform.'''),
        P('''The rule that keeps evaluation honest is simple to state and easy to break: everything that learns from
        data must learn only from the training data. If the scaler's mean includes the test rows, or the selector
        looked at the test labels, information from the test set has leaked into the model, and the test score
        overstates how well it will do on data it has truly never seen. The scikit-learn documentation calls this data
        leakage and lists it as one of the most common pitfalls.'''),
        P('''The danger is largest when a step uses the labels. The example below builds data where the features are
        pure random noise and the labels are coin flips, so no model can genuinely do better than about 50 percent.
        First it selects the 20 "best" features using all 200 rows and then cross-validates. Then it does the same
        selection inside a pipeline, so each fold selects features from its own training rows only.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.feature_selection import SelectKBest, f_classif
            from sklearn.linear_model import LogisticRegression
            from sklearn.model_selection import cross_val_score
            from sklearn.pipeline import make_pipeline

            rng = np.random.default_rng(0)
            X = rng.normal(size=(200, 5000))      # pure noise
            y = rng.integers(0, 2, size=200)      # labels unrelated to X

            # leaky: choose features using all rows, then cross-validate
            X_best = SelectKBest(f_classif, k=20).fit_transform(X, y)
            leaky = cross_val_score(LogisticRegression(max_iter=1000), X_best, y, cv=5).mean()

            # honest: selection happens inside each training fold
            pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression(max_iter=1000))
            honest = cross_val_score(pipe, X, y, cv=5).mean()
            print(f"leaky:  {leaky:.2f}")
            print(f"honest: {honest:.2f}")
        ''', result='''
            leaky:  0.79
            honest: 0.51
        ''', run=True),
        P('''The leaky version reports 79 percent accuracy on data that contains no signal at all. Out of 5,000 noise
        columns, some will by chance line up with the labels on these 200 rows, and selecting them using every row
        bakes that coincidence into every fold. The pipeline version reports 51 percent, which is the truth. Nothing
        about the model changed; only where fit was called.'''),
        WARN('''Leakage rarely looks this dramatic in real projects, which is what makes it dangerous. A scaler fitted
        on all rows typically inflates a score by a little, not a lot, and a little is enough to choose the wrong model
        or to promise a stakeholder accuracy you will never deliver. Treat every fit outside a pipeline as a bug until
        proven otherwise.'''),

        H('Building a pipeline for mixed data'),
        P('''Real tables mix numeric and categorical columns that need different treatment. scikit-learn's
        ColumnTransformer applies a different transformer to each group of columns and joins the results; a Pipeline
        chains steps so that the output of one becomes the input of the next. Together they express the whole of
        preprocessing as one estimator with a single fit and a single predict.'''),
        CODE('python', '''
            import pandas as pd
            from sklearn.compose import ColumnTransformer
            from sklearn.impute import SimpleImputer
            from sklearn.linear_model import LinearRegression
            from sklearn.pipeline import Pipeline
            from sklearn.preprocessing import OneHotEncoder, StandardScaler

            train = pd.DataFrame({
                "area_m2": [60, 85, None, 120, 75, 95],
                "rooms":   [2, 3, 3, 4, 2, 3],
                "district": ["tevragh", "ksar", "ksar", "tevragh", "sebkha", "ksar"],
                "price":   [210, 260, 250, 380, 190, 290],
            })
            numeric = ["area_m2", "rooms"]
            categorical = ["district"]

            prep = ColumnTransformer([
                ("num", Pipeline([("impute", SimpleImputer(strategy="median")),
                                  ("scale", StandardScaler())]), numeric),
                ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
            ])
            model = Pipeline([("prep", prep), ("reg", LinearRegression())])
            model.fit(train[numeric + categorical], train["price"])

            new = pd.DataFrame({"area_m2": [100], "rooms": [3], "district": ["arafat"]})
            print(round(float(model.predict(new)[0]), 1))
            print(model.named_steps["prep"].named_transformers_["num"].named_steps["impute"].statistics_)
        ''', result='''
            298.3
            [85.  3.]
        ''', run=True),
        P('''Read the code as a description of the data. Numeric columns have missing values filled with the
        training median and are then scaled; the learned medians, 85 square metres and 3 rooms, are stored inside the
        pipeline and printed on the last line. The district column is one-hot encoded, and handle_unknown="ignore"
        means a district the model never saw in training, arafat here, is encoded as all zeros instead of crashing the
        prediction. The rows and prices are invented for the example; treat the predicted 298.3 as a demonstration of
        the mechanics, not a valuation.'''),
        TIP('''Decide deliberately how unseen categories should behave. Ignoring them keeps the service running, but
        the model then knows nothing about that district. Log how often it happens: a growing share of unknown
        categories is an early sign that the data has moved on from the training set.'''),

        H('Feature engineering inside the pipeline'),
        P('''Features you compute yourself belong inside the pipeline too, so that training and serving cannot compute
        them differently. That is the training-serving skew from Module 1 again. scikit-learn's FunctionTransformer
        wraps an ordinary function as a pipeline step. A function that only uses the row in front of it, such as the
        ratio of area to rooms, is safe anywhere. A function that needs statistics from the data, such as "price
        relative to the district average", must learn those statistics in fit, which means writing a small transformer
        class or using an existing one, never computing the average on the full dataset beforehand.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.preprocessing import FunctionTransformer

            def area_per_room(X):
                X = np.asarray(X, dtype=float)
                return np.c_[X, X[:, 0] / X[:, 1]]   # append a new column

            step = FunctionTransformer(area_per_room)
            print(step.fit_transform([[60, 2], [120, 4]]))
        ''', result='''
            [[ 60.   2.  30.]
             [120.   4.  30.]]
        ''', run=True),

        H('One object to train, save and serve'),
        P('''The biggest practical gain of a pipeline is that the fitted preprocessing travels with the model. When
        you save the pipeline, you save the medians, the scaling statistics, the category lists and the model in one
        artefact. The serving code loads that one artefact and calls predict on raw inputs. There is no second copy of
        the preprocessing to drift out of date, and no statistics to forget, which closes the most common route to
        training-serving skew.'''),
        P('''The same object also makes evaluation honest by construction. Passing the pipeline, rather than a model,
        to cross_val_score or to a grid search means every preprocessing step is refitted inside each training fold
        automatically. You do not have to remember the rule about fitting on training data; the structure enforces
        it.'''),
        WARN('''Do not call fit_transform on the full dataset and then split. It is the most common form of leakage in
        beginner code and in tutorials. Split first, then fit the pipeline on the training part only.'''),

        H('Reading a fitted pipeline'),
        P('''A fitted pipeline is also documentation. named_steps gives you each step by name, and each fitted step
        exposes what it learned through attributes ending in an underscore: statistics_ on an imputer, mean_ and
        scale_ on a scaler, categories_ on an encoder. When a prediction looks strange, inspecting these values is often
        the quickest way to find out why, for example discovering that the encoder never saw the category the request
        contains, or that the imputer's median is far from what the domain expert expects. Printing them in the
        training log makes them part of every run's record.'''),

        H('Testing one step at a time'),
        P('''Because each step is a function or an estimator with a clear input and output, you can test it on a
        DataFrame of three rows that you write by hand. This is far faster than running the whole training, and the
        failures point straight at the step that broke. A useful test checks a property that must always hold rather
        than one exact output: the number of rows does not change, no missing values remain after imputation, an
        unknown category does not raise, the output has the columns the model expects.'''),
        P('''Two kinds of property are especially valuable for preprocessing. Invariants say what must not change,
        such as "imputation never alters a value that was present". Contracts say what the output must look like,
        such as "the preprocessed matrix has one column per numeric feature plus one per known category". Module 5
        turns checks like these into an automated test suite; for now, notice that a pipeline built from small steps
        is what makes them possible.'''),
        CODE('python', '''
            import numpy as np
            from sklearn.impute import SimpleImputer

            imputer = SimpleImputer(strategy="median").fit([[1.0], [3.0], [np.nan]])
            out = imputer.transform([[np.nan], [5.0]])
            print("no missing left:", not np.isnan(out).any())
            print("present value unchanged:", out[1, 0] == 5.0)
        ''', result='''
            no missing left: True
            present value unchanged: True
        ''', run=True),

        H('Which tool for which job'),
        P('''The word pipeline is used for several different tools, and it helps to keep them apart. A scikit-learn
        Pipeline chains transformations and a model inside one Python process and is about correctness: fit on
        training data, apply the same way everywhere. A training pipeline, the subject of the next lesson, is the
        script that loads data, validates it, trains and evaluates, and is about repeatability. An orchestrator such
        as Apache Airflow schedules and monitors many such scripts and is about operations. A team usually needs all
        three, at different scales, and none replaces the others.'''),
        P('''For the projects in this course, a scikit-learn Pipeline inside a training script, run on a schedule by
        cron or by GitHub Actions, is everything you need. Reach for heavier tools when a real constraint appears, such
        as data too large for one machine, many interdependent pipelines or several teams sharing features, not
        because a tool is fashionable.'''),

        H('Common mistakes'),
        LIST(
            'Scaling, imputing or encoding the whole dataset before the train-test split.',
            'Selecting features, or tuning thresholds, using the test set.',
            'Saving the model but not the fitted preprocessing, then rewriting the preprocessing in the serving code.',
            'Using pandas get_dummies separately on training and serving data, which produces different columns when categories differ.',
            'Engineering a feature from information that will not exist at prediction time, such as a value recorded after the outcome.',
        ),

        H('In practice'),
        P('''Take the preprocessing in any notebook you have written and ask of every line: does this learn from data?
        If it does, it belongs inside a Pipeline, fitted on training rows only. Then save the whole pipeline as the
        model artefact and check that predicting on one raw row, exactly as a serving API would receive it, gives a
        sensible answer. That one check catches missing columns, unknown categories and skew before any user does.'''),

        EX(
            id='ex1', title='Put imputation inside the model',
            description='Build a pipeline whose missing-value handling is learned from training data and reused at prediction time.',
            instructions='''Using the X and y in the starter code, build a Pipeline with two steps: a
            SimpleImputer(strategy="median") named "impute" and a LinearRegression named "reg". Fit it, then print the
            prediction for a row whose only value is missing, np.array([[np.nan]]), and for np.array([[6.0]]), each
            rounded to 2 decimal places on its own line.''',
            starter='''
                import numpy as np
                from sklearn.impute import SimpleImputer
                from sklearn.linear_model import LinearRegression
                from sklearn.pipeline import Pipeline

                X = np.array([[1.0], [2.0], [np.nan], [4.0], [5.0]])
                y = np.array([3.0, 5.0, 7.0, 9.0, 11.0])
            ''',
            solution='''
                import numpy as np
                from sklearn.impute import SimpleImputer
                from sklearn.linear_model import LinearRegression
                from sklearn.pipeline import Pipeline

                X = np.array([[1.0], [2.0], [np.nan], [4.0], [5.0]])
                y = np.array([3.0, 5.0, 7.0, 9.0, 11.0])

                model = Pipeline([("impute", SimpleImputer(strategy="median")),
                                  ("reg", LinearRegression())])
                model.fit(X, y)
                print(round(float(model.predict(np.array([[np.nan]]))[0]), 2))
                print(round(float(model.predict(np.array([[6.0]]))[0]), 2))
                # Why: the imputer learned the training median (3.0) during fit, so a missing
                # value at prediction time becomes 3.0 and the line y = 2x + 1 gives 7.0.
            ''',
            expected='''
                7.0
                13.0
            ''',
            hint='''Pipeline takes a list of (name, estimator) pairs. The median of 1, 2, 4 and 5 is 3, and the data
            lies on y = 2x + 1.''',
            checks=['Pipeline([', 'SimpleImputer(strategy="median")', 'LinearRegression()'],
            explanation='Inside the pipeline, the median is learned during fit and stored with the model, so a missing value at prediction time is filled with the training median, 3.0, and the prediction is 7.0. Imputing outside the pipeline would leave serving to repeat the step by hand and risk a different value.',
        ),
        SUMMARY(
            'A pipeline is a fixed sequence of steps with explicit inputs and outputs: ingestion, validation, preprocessing, features, training and evaluation.',
            'Every step that learns from data must learn from training rows only; doing it on all rows is data leakage.',
            'On pure noise, selecting features before cross-validation reported 79 percent accuracy; the same selection inside a pipeline reported the true 51 percent.',
            'ColumnTransformer and Pipeline express mixed preprocessing and the model as one estimator.',
            'Saving the fitted pipeline as one artefact carries the learned statistics into serving and removes a major source of skew.',
        ),
    ],
)

L7 = lesson(
    'mo-l7', 'Validated, automated training pipelines', 'mo-m3',
    objectives=[
        'Write data validation checks for schema, missing values, ranges and allowed categories',
        'Choose between failing fast and quarantining bad rows, and justify the choice',
        'Turn a training workflow into one command driven by a configuration file',
        'Write versioned artefacts so a pipeline can be rerun without overwriting earlier results',
        'Gate publication on an evaluation that compares the candidate with the current model',
    ],
    prerequisites=[
        'From notebook cells to pipeline steps (the previous lesson)',
        'Production Pipelines: quality gates at the boundary',
        'Building Data Pipelines: how a scheduled pipeline runs',
    ],
    references=[
        ('ml-test-score', 'Tests for features and data; ML infrastructure tests'),
        ('google-rules-ml', 'Rule #9: Detect problems before exporting models; Rule #10: Watch for silent failures'),
        ('sklearn-compose', 'Pipeline'),
        ('py-logging', 'Basic logging tutorial'),
    ],
    blocks=[
        P('''The previous lesson made preprocessing reliable inside the model. This lesson makes the whole training
        run reliable around it. By the end you will have a pipeline that checks its input data before trusting it,
        runs from one command with its settings in a file, writes every output to a fresh, versioned location, and
        refuses to publish a model that is not better than the one already in use. That is the "automated pipeline"
        level of maturity from Module 1, and it is enough to run in production for a long time.'''),

        H('Validate before you train'),
        P('''A model trained on broken data is a broken model that looks like a working one. Google's Rules of
        Machine Learning put it bluntly: detect problems before exporting models, and watch for silent failures. The
        place to detect data problems is at the start of the pipeline, before any learning happens, with checks that
        encode what you expect the data to look like.'''),
        TABLE(['Check', 'Example', 'What it catches'], [
            ['Schema', 'The columns area_m2, rooms, district and price exist', 'Renamed or dropped columns upstream'],
            ['Types', 'area_m2 is numeric', 'Numbers arriving as text, for example "85 m2"'],
            ['Missing values', 'price is never missing; area_m2 at most 5 percent missing', 'A broken join or an empty extract'],
            ['Ranges', '10 ≤ area_m2 ≤ 2000, price > 0', 'Unit changes, sentinel values such as -1 or 9999'],
            ['Allowed values', 'district is one of a known list', 'Typos and new codes that need a decision'],
            ['Volume', 'At least 1,000 rows, and within 30 percent of last time', 'Partial loads and duplicated loads'],
        ]),
        P('''Each check is a few lines of pandas. Writing them as one function that returns a list of human-readable
        problems, rather than raising at the first one, gives whoever is on call the full picture in one run.'''),
        CODE('python', '''
            import pandas as pd

            EXPECTED = {"area_m2", "rooms", "district", "price"}
            DISTRICTS = {"tevragh", "ksar", "sebkha", "arafat"}

            def validate(df):
                problems = []
                missing_cols = EXPECTED - set(df.columns)
                if missing_cols:
                    return [f"missing columns: {sorted(missing_cols)}"]
                if df["price"].isna().any():
                    problems.append(f"price missing in {int(df['price'].isna().sum())} rows")
                bad_area = df[(df["area_m2"] < 10) | (df["area_m2"] > 2000)]
                if len(bad_area):
                    problems.append(f"area_m2 out of range in {len(bad_area)} rows")
                unknown = set(df["district"].dropna()) - DISTRICTS
                if unknown:
                    problems.append(f"unknown districts: {sorted(unknown)}")
                return problems

            batch = pd.DataFrame({"area_m2": [80, 9999, 65], "rooms": [3, 2, 2],
                                  "district": ["ksar", "ksar", "riyad"], "price": [250, None, 200]})
            for p in validate(batch):
                print(p)
        ''', result='''
            price missing in 1 rows
            area_m2 out of range in 1 rows
            unknown districts: ['riyad']
        ''', run=True),
        P('''Where do the expected values come from? Partly from domain knowledge, such as a flat cannot have a
        negative area, and partly from the training data itself, such as the list of districts seen so far. Keep them
        in one place, in code or in a small configuration file, and review them when they change. An allowed-values
        list that is updated automatically every time something new appears is no longer a check.'''),

        H('Fail fast or quarantine?'),
        P('''When validation finds a problem, the pipeline has two honest options. Failing fast stops the run and
        alerts a person. Quarantining moves the offending rows to a separate table for review and continues with the
        rest. The right choice depends on what the problem means.'''),
        TABLE(['Situation', 'Better choice', 'Why'], [
            ['A required column is missing', 'Fail fast', 'Every row is affected; continuing would train on nothing meaningful'],
            ["Row count is half of yesterday's", 'Fail fast', 'Probably a partial load; a model trained on it would be biased'],
            ['A few rows have impossible values', 'Quarantine', 'The rest of the data is fine and the rows can be reviewed later'],
            ['A new category appears in a handful of rows', 'Quarantine, and alert', 'Someone must decide what the new code means'],
        ]),
        WARN('''The worst option is the silent third one: dropping bad rows without recording it. If a pipeline
        quietly discards 40 percent of the data, the model is trained on a different population from the one it will
        serve, and nobody knows. Always count what you drop, log the count, and fail if it exceeds a threshold.'''),

        H('One command, settings in a file'),
        P('''A pipeline you can only run by opening a notebook is not automated. The goal is a single command, such as
        python train.py --config config.json, that runs every step in order and needs no human decisions. Everything
        that might change between runs, such as the data path, the parameters, the seed and the minimum improvement
        required to publish, goes into the configuration file, which is versioned in Git with the code.'''),
        CODE('python', '''
            import argparse, json

            DEFAULTS = {"data": "data/raw/houses.csv", "seed": 42, "alpha": 1.0, "min_gain": 0.02}

            def load_config(argv=None):
                parser = argparse.ArgumentParser(description="Train the house price model")
                parser.add_argument("--config", help="JSON file overriding the defaults")
                args = parser.parse_args(argv)
                config = dict(DEFAULTS)
                if args.config:
                    with open(args.config, encoding="utf-8") as f:
                        config.update(json.load(f))
                return config

            with open("config.json", "w", encoding="utf-8") as f:
                json.dump({"alpha": 0.5}, f)
            print(load_config(["--config", "config.json"]))
        ''', result="{'data': 'data/raw/houses.csv', 'seed': 42, 'alpha': 0.5, 'min_gain': 0.02}", run=True),
        P('''Defaults live in the code so the pipeline always has a complete configuration, and the file overrides
        only what differs. The resolved configuration, after merging, is what you log with the run, so the record
        shows the values that were actually used.'''),

        H('What does not go in the configuration'),
        P('''Secrets never go in the configuration file, because the file is committed to Git. Database passwords,
        API keys and tokens are read from environment variables, which the scheduler or the operating system provides
        at run time, and the code fails with a clear message if one is missing. The configuration file can name which
        environment variable to read, but never contain its value. The same applies to logs and tracking: log that a
        connection was made to the warehouse, never the connection string that made it.'''),
        P('''Keep machine-specific paths out of it too. A configuration that says C:/Users/amal/Desktop/data.csv
        works on one laptop and nowhere else. Use paths relative to the project root, and let the scheduler or an
        environment variable point at shared storage when the pipeline runs elsewhere.'''),

        H('Versioned outputs and reruns'),
        P('''Each run writes its outputs to a new folder named after the run, never to a fixed path such as
        models/latest. Inside go the fitted pipeline, the resolved configuration, the validation report and the
        evaluation metrics. Because nothing is overwritten, a rerun cannot destroy the result of an earlier one, and
        any past run can be inspected or restored. If you use MLflow from Module 2, the run's artefact store gives you
        this structure for free.'''),
        P('''This is the same idempotency principle as in the Production Pipelines course, applied to training:
        running the pipeline twice with the same inputs should produce two equivalent results side by side, not one
        corrupted result. Combined with the seeds and fingerprints from Module 2, two runs from the same commit,
        configuration and data should produce the same metrics.'''),

        H('Logging what the pipeline did'),
        P('''An automated pipeline runs when nobody is watching, so it has to leave a written account of itself.
        Python's logging module is the standard way to do that. Unlike print, each message has a level that says how
        serious it is, a timestamp and the name of the component that wrote it, and the destination can be changed,
        to a file or a log service, without touching the code that writes the messages.'''),
        CODE('python', '''
            import logging, sys

            logging.basicConfig(stream=sys.stdout, level=logging.INFO,
                                format="%(levelname)s %(name)s: %(message)s")
            log = logging.getLogger("train")

            rows_in, rows_kept = 1200, 1188
            log.info("loaded %d rows from %s", rows_in, "data/raw/houses-2026-12-01.csv")
            log.warning("quarantined %d rows with area_m2 out of range", rows_in - rows_kept)
            log.info("candidate mae=%.1f champion mae=%.1f", 28.5, 30.0)
        ''', result='''
            INFO train: loaded 1200 rows from data/raw/houses-2026-12-01.csv
            WARNING train: quarantined 12 rows with area_m2 out of range
            INFO train: candidate mae=28.5 champion mae=30.0
        ''', run=True),
        P('''Log at every boundary: what came in, what was dropped or quarantined and why, which configuration was
        used, what the evaluation found and what the gate decided. Pass values as arguments rather than building the
        string yourself, as in the example, so a log service can treat them as fields. And never log secrets or
        personal data; a log file is read by far more people than a database.'''),

        H('A run, end to end'),
        P('''It helps to see the pieces in the order they execute. The scheduler starts python train.py --config
        config.json. The configuration is loaded and merged with the defaults, and the resolved values are logged.
        The data is loaded, its fingerprint computed and logged. Validation runs; if it reports a problem that affects
        the whole batch, the run stops with a clear message and a non-zero exit code, which the scheduler records as a
        failure and turns into an alert.'''),
        P('''If the data passes, the split is made with the configured seed and the scikit-learn pipeline from the
        previous lesson is fitted on the training part. The candidate is evaluated on held-out data, together with the
        baseline and the current champion on exactly the same rows. The gate decides. If it publishes, the fitted
        pipeline, its configuration and its evaluation are written to the run's own folder or to MLflow, and the
        champion alias is moved. If it does not, everything is still recorded, and the champion keeps serving.
        Either way, the log tells the whole story in a dozen lines.'''),
        TIP('''Make the exit code meaningful. A pipeline that ends with sys.exit(1) on failure lets cron, Airflow and
        GitHub Actions all detect the failure without parsing any text. A pipeline that prints "error" and exits with 0
        looks successful to every scheduler.'''),

        H('The evaluation gate'),
        P('''The last step decides whether the new model is published. A good gate asks two questions. Does the
        candidate beat a simple baseline, so we know it learned something? And does it beat the current champion by a
        margin that matters, on the same held-out data? The margin is a business decision recorded in the
        configuration, not an afterthought, and it protects users from a stream of releases that each change behaviour
        without improving it.'''),
        CODE('python', '''
            def gate(candidate_mae, champion_mae, baseline_mae, min_gain):
                if candidate_mae >= baseline_mae:
                    return "reject: no better than the baseline"
                if champion_mae is None:
                    return "publish: first model"
                gain = (champion_mae - candidate_mae) / champion_mae
                if gain < min_gain:
                    return f"keep champion: gain {gain:.1%} below {min_gain:.0%}"
                return f"publish: {gain:.1%} better than the champion"

            print(gate(30.0, None, 48.0, 0.02))
            print(gate(29.7, 30.0, 48.0, 0.02))
            print(gate(28.5, 30.0, 48.0, 0.02))
            print(gate(50.0, 30.0, 48.0, 0.02))
        ''', result='''
            publish: first model
            keep champion: gain 1.0% below 2%
            publish: 5.0% better than the champion
            reject: no better than the baseline
        ''', run=True),
        TIP('''Record every gate decision, including rejections, with the run. A long series of rejected candidates is
        useful information: it may mean the model has reached the limit of what the features can tell it, and that the
        next improvement has to come from better data rather than more tuning.'''),

        H('Reproducing a past run'),
        P('''Everything in this lesson adds up to one capability: given the identifier of any past run, you can
        reproduce it. Check out the commit it recorded, restore the data whose fingerprint it logged, rebuild the
        environment from the pinned requirements and run the same command with the same configuration. If the
        metrics match, the run is confirmed. When a regulator, a customer or a colleague asks how a model was built,
        that procedure is the answer, and it takes minutes rather than a week of guessing.'''),

        H('Scheduling the pipeline'),
        P('''Once the pipeline is one command, scheduling it is a separate and simpler problem. On one machine, cron
        on Linux or Task Scheduler on Windows can run it nightly. In a team, an orchestrator such as Apache Airflow,
        covered in the Building Data Pipelines course, runs each step as a task, retries failures and keeps a history
        of runs. In Module 5 you will run the same command from GitHub Actions. The pipeline does not care which
        scheduler calls it, which is exactly why it is worth making it a single command first.'''),

        H('Common mistakes'),
        LIST(
            'Validation that only logs warnings, so a broken extract still trains and publishes a model.',
            'Expected values derived automatically from each new batch, which makes every batch pass its own checks.',
            'Writing every run to models/latest.joblib, so a failed or worse run overwrites the good one.',
            'Comparing the candidate with the champion on different test data, which makes the gate meaningless.',
            'A gate with no minimum gain, so models are replaced for improvements that are only noise.',
        ),

        H('In practice'),
        P('''Write the pipeline as five functions called in order from a main function: load, validate, train,
        evaluate, publish. Make validate return a list of problems and stop the run if it is not empty. Read every
        setting from a configuration file and log the resolved values. Write outputs to a folder named after the run.
        Publish only through the gate. Each of those decisions is small; together they are the difference between a
        script that trained a model once and a pipeline you can leave running.'''),

        EX(
            id='ex1', title='Count what you drop',
            description='Write the guard that stops a pipeline from silently discarding too much data.',
            instructions='''Write check_drops(total, kept, max_share) that returns the string "ok: dropped N of T" when
            the share of dropped rows is at most max_share, and raises ValueError with the message
            "dropped N of T rows, above the 5% limit" (with the real numbers and the limit as a whole percentage)
            when it is larger. Print check_drops(1000, 970, 0.05), then call check_drops(1000, 900, 0.05) inside
            try/except ValueError and print the error message.''',
            starter='''
                def check_drops(total, kept, max_share):
                    pass
            ''',
            solution='''
                def check_drops(total, kept, max_share):
                    dropped = total - kept
                    if dropped / total > max_share:
                        raise ValueError(f"dropped {dropped} of {total} rows, above the {max_share:.0%} limit")
                    return f"ok: dropped {dropped} of {total}"

                print(check_drops(1000, 970, 0.05))
                try:
                    check_drops(1000, 900, 0.05)
                except ValueError as error:
                    print(error)
                # Why: dropping rows is sometimes right, but never silently; above the limit
                # the run stops so a person decides instead of the pipeline.
            ''',
            expected='''
                ok: dropped 30 of 1000
                dropped 100 of 1000 rows, above the 5% limit
            ''',
            hint='''dropped = total - kept. Compare dropped / total with max_share, and format the limit with
            f"{max_share:.0%}" to print 5%.''',
            checks=['def check_drops(', 'raise ValueError(', 'except ValueError'],
            explanation='Dropping 30 of 1,000 rows, 3%, passes; dropping 100, 10%, raises with the real numbers in the message. A pipeline that stops loudly when it discards more than expected turns a silent data problem into a visible failure someone can investigate.',
        ),
        SUMMARY(
            'Validate schema, types, missing values, ranges, allowed values and volume before any learning happens.',
            'Fail fast when a problem affects the whole batch; quarantine rows when only a few are bad; never drop data silently.',
            'An automated pipeline is one command with every changeable setting in a versioned configuration file.',
            'Each run writes to its own folder, so reruns never overwrite earlier results.',
            'Publish only through a gate that compares the candidate with a baseline and with the champion on the same data, by a minimum margin.',
        ),
    ],
)

QUIZ = quiz('mo-m3-quiz', 'Module 3 quiz: Machine learning pipelines', 'mo-m3', [
    Q('code-output', 'The labels are coin flips unrelated to the 5,000 random features. Roughly what will this print?',
      ['About 0.50', 'About 0.80, because the features were chosen using every row', 'Exactly 1.00', 'An error, because there are more features than rows'],
      1, 'Selecting features with all rows, including those later used for testing in each fold, picks columns that correlate with the labels by chance. The reported accuracy is inflated well above the true 50 percent. Selecting inside a pipeline gives about 0.50.',
      ('sklearn-pitfalls', 'Data leakage during pre-processing'),
      code='''
          X_best = SelectKBest(f_classif, k=20).fit_transform(X, y)
          print(cross_val_score(LogisticRegression(max_iter=1000), X_best, y, cv=5).mean())
      '''),
    Q('mcq', 'Why should the fitted preprocessing be saved inside the same Pipeline object as the model?',
      ['It makes the model train faster', 'It guarantees serving applies exactly the statistics learned in training, removing a source of skew', 'scikit-learn cannot save a model without it', 'It reduces the file size'],
      1, 'A single artefact carries the learned medians, scaling statistics and category lists with the model, so serving cannot compute them differently.',
      ('sklearn-compose', 'Pipeline: chaining estimators')),
    Q('find-the-bug', 'What is wrong with this training code?',
      ['StandardScaler cannot be used before LogisticRegression', 'The scaler is fitted on all rows before the split, so the test rows influence the scaling: leakage', 'test_size must be 0.3', 'fit_transform returns a list, not an array'],
      1, 'fit_transform on the full dataset learns the mean and standard deviation from test rows too. Split first, then fit the scaler, ideally inside a Pipeline, on the training part only.',
      ('sklearn-pitfalls', 'Data leakage'),
      code='''
          X_scaled = StandardScaler().fit_transform(X)
          X_tr, X_te, y_tr, y_te = train_test_split(X_scaled, y, test_size=0.2, random_state=0)
          model = LogisticRegression().fit(X_tr, y_tr)
      '''),
    Q('scenario', 'Overnight, the row count of the training extract drops from 120,000 to 61,000 and every row passes the per-row checks. What should the pipeline do?',
      ['Train on the 61,000 rows; every row is valid', 'Fail fast and alert, because a halved volume probably means a partial load', 'Quarantine half of the rows', 'Duplicate the rows to restore the count'],
      1, 'Per-row checks cannot see a missing half of the data. A volume check that compares with previous runs catches partial loads, and the safe response is to stop and alert rather than train on a biased sample.',
      ('ml-test-score', 'Tests for features and data')),
    Q('true-false', 'True or false: with handle_unknown="ignore", OneHotEncoder raises an error when a category that was not seen during fit appears at prediction time.',
      ['True', 'False'],
      1, 'False. With handle_unknown="ignore", an unseen category is encoded as all zeros, so prediction continues. It is still worth logging how often it happens.',
      ('sklearn-compose', 'ColumnTransformer for heterogeneous data')),
    Q('scenario', 'The champion has MAE 30.0. A candidate scores 29.8 on the same test data, and the configured minimum gain is 2 percent. What should the gate decide?',
      ['Publish, because 29.8 is lower', 'Keep the champion, because the gain is about 0.7 percent, below the 2 percent minimum', 'Reject both models', 'Publish both and let traffic decide'],
      1, '(30.0 - 29.8) / 30.0 is about 0.67 percent, below the agreed 2 percent. Replacing the model for a gain that small risks changing behaviour without a real improvement.',
      ('google-rules-ml', 'Rule #9: Detect problems before exporting models')),
], minutes=12)

LESSONS = [L6, L7]
