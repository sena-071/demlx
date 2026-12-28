from dsl import *

M = ('mo-m8', 'End-to-End MLOps Project')

_E2E = '''
    import hashlib, json
    import numpy as np
    import pandas as pd
    from sklearn.compose import ColumnTransformer
    from sklearn.linear_model import Ridge
    from sklearn.metrics import mean_absolute_error
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    from skops.io import dump, load, get_untrusted_types

    # 1. data: synthetic listings, so the run is reproducible and contains no real people
    rng = np.random.default_rng(42)
    n = 600
    data = pd.DataFrame({
        "area_m2": rng.uniform(30, 300, n).round(1),
        "rooms": rng.integers(1, 7, n),
        "district": rng.choice(["ksar", "tevragh-zeina", "arafat"], n),
    })
    uplift = data["district"].map({"ksar": 0, "tevragh-zeina": 90, "arafat": -30})
    data["price"] = (1.9 * data["area_m2"] + 14 * data["rooms"] + uplift + rng.normal(0, 25, n)).round(1)

    # 2. validate before training
    problems = []
    if data[["area_m2", "rooms", "district"]].isna().any().any():
        problems.append("missing values")
    if not data["area_m2"].between(10, 2000).all():
        problems.append("area out of range")
    assert not problems, problems
    print("validation: ok,", len(data), "rows")

    # 3. split, then train one pipeline that contains all preprocessing
    train, test = data.iloc[:480], data.iloc[480:]
    features = ["area_m2", "rooms", "district"]
    pipeline = Pipeline([
        ("prep", ColumnTransformer([
            ("num", StandardScaler(), ["area_m2", "rooms"]),
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["district"]),
        ])),
        ("model", Ridge(alpha=1.0)),
    ])
    pipeline.fit(train[features], train["price"])

    # 4. evaluate against a baseline, then gate
    mae = mean_absolute_error(test["price"], pipeline.predict(test[features]))
    baseline = mean_absolute_error(test["price"], np.full(len(test), train["price"].mean()))
    print(f"model MAE {mae:.1f}, baseline MAE {baseline:.1f}")
    assert mae < 0.5 * baseline, "gate failed: not clearly better than the baseline"
    print("gate: passed")

    # 5. save the artefact with its hash and a release record
    dump(pipeline, "model.skops")
    digest = hashlib.sha256(open("model.skops", "rb").read()).hexdigest()
    record = {"version": "price-e2e-1", "sha256": digest, "mae": round(mae, 1),
              "baseline_mae": round(baseline, 1), "features": features,
              "train_rows": len(train), "area_range": [10, 2000]}
    json.dump(record, open("release.json", "w"), indent=2)
    print("released:", record["version"])

    # 6. serve: verify, load once, validate requests, answer with the version
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from pydantic import BaseModel, Field

    released = json.load(open("release.json"))
    assert hashlib.sha256(open("model.skops", "rb").read()).hexdigest() == released["sha256"]
    assert not get_untrusted_types(file="model.skops")
    model = load("model.skops")

    class Listing(BaseModel):
        area_m2: float = Field(gt=10, le=2000)
        rooms: int = Field(ge=1, le=20)
        district: str

    app = FastAPI()

    @app.post("/predict")
    def predict(listing: Listing):
        row = pd.DataFrame([listing.model_dump()])
        return {"price": round(float(model.predict(row)[0]), 1), "model_version": released["version"]}

    client = TestClient(app)
    print(client.post("/predict", json={"area_m2": 120, "rooms": 3, "district": "ksar"}).json())
    print(client.post("/predict", json={"area_m2": 5, "rooms": 3, "district": "ksar"}).status_code)
'''

L18 = lesson(
    'mo-l18', 'The whole workflow, end to end', 'mo-m8',
    objectives=[
        'Lay out an ML project repository so that every stage of the lifecycle has a clear home',
        'Run one complete workflow: data, validation, training, evaluation, gate, release, serving',
        'Connect the workflow to tracking, CI, containers and monitoring from earlier modules',
        'Explain how each stage protects the next, and what would break if it were removed',
        'Plan the first version of your own end-to-end project with a realistic scope',
    ],
    prerequisites=[
        'Module 1 to Module 7 of this course',
    ],
    references=[
        ('google-rules-ml', 'Rule #4: Keep the first model simple and get the infrastructure right'),
        ('sklearn-compose', 'Pipeline and ColumnTransformer'),
        ('sklearn-persistence', 'Model persistence with skops'),
        ('fastapi-testing', 'TestClient'),
        ('ml-test-score', 'The full rubric as a release checklist'),
    ],
    blocks=[
        P('''Each module of this course took one stage of a model's life and looked at it closely. Real systems are
        all the stages at once, connected, so that the output of one is the checked input of the next. This lesson puts
        them together. First comes a repository layout that gives every stage a home, then a single runnable script
        that goes from raw data to a served, versioned prediction, and finally a map of how the script grows into the
        full system with tracking, CI, containers and monitoring. The last part helps you scope your own project.'''),

        H('A repository with a place for everything'),
        P('''A clear layout is the cheapest reliability tool there is. When every kind of file has an obvious home,
        nobody wonders where the training configuration lives or which notebook produced the released model. The
        layout below is not a standard, but it is typical, and every folder corresponds to a module of this course.'''),
        CODE('text', '''
            price-model/
              README.md                 how to set up, run, test and release (Lesson 19)
              requirements.txt          pinned dependencies (Module 2)
              configs/train.json        data window, features, hyperparameters, gate (Module 3)
              src/
                data.py                 loading and validation (Module 3)
                features.py             feature functions shared by training and serving
                train.py                the training pipeline and evaluation gate
                serve.py                the FastAPI app (Module 4)
              tests/                    unit, integration, model and API tests (Module 5)
                sample.csv              a small fixed dataset for tests
              docs/
                model_card.md           (Module 7)
                datasheet.md
                adr/                    architecture decision records
              monitoring/daily.py       summaries, drift and alerts (Module 6)
              Dockerfile, .dockerignore (Module 4)
              .github/workflows/ci.yml  (Module 5)
        '''),
        P('''Two details matter more than the exact names. First, features.py is imported by both training and
        serving, so the same code computes features in both places and training-serving skew from Module 1 cannot
        creep in. Second, notebooks, if you use them, live outside src and are never imported by it: they are for
        exploration, and anything worth keeping moves into a tested module.'''),

        H('The whole workflow in one script'),
        P('''The script below is the entire lifecycle in miniature. It is deliberately compact so that you can read
        it in one sitting and run it in seconds, and every numbered step corresponds to a module. In a real project each
        step becomes its own function or file, but the order and the checks stay exactly the same.'''),
        CODE('python', _E2E, result='''
            validation: ok, 600 rows
            model MAE 19.3, baseline MAE 126.3
            gate: passed
            released: price-e2e-1
            {'price': 267.0, 'model_version': 'price-e2e-1'}
            422
        ''', run=True),

        H('Reading it step by step'),
        P('''Step 1 creates synthetic data with a known structure: price rises with area and rooms and depends on the
        district, plus noise. Synthetic data is the right choice for teaching and for tests because it is reproducible
        and contains no real people. For your own project you would load real or public data here, documented in a
        datasheet.'''),
        P('''Step 2 validates before anything is trained. Here the checks are two lines; in a project they are the
        validation function from Module 3 with its own tests. The assert stops the run, which is exactly right: a
        pipeline that trains on data it has not checked can only produce a model you cannot trust.'''),
        P('''Step 3 splits the data before fitting anything, and wraps all preprocessing, scaling and one-hot
        encoding, in a single scikit-learn Pipeline. Fitting the pipeline on the training rows only means no
        information from the test rows leaks into the scaler, and saving the pipeline means serving applies exactly the
        same transformations. handle_unknown="ignore" lets the encoder accept a district it never saw instead of
        crashing; whether that is the right behaviour is a product decision, and a service might prefer to refer such
        requests.'''),
        P('''Step 4 compares the model with a baseline that predicts the training mean for everything, and refuses to
        continue unless the model is clearly better, here less than half the baseline error. A model MAE of 19.3 against
        a baseline of 126.3 passes easily, as it should on data built to be learnable. On real data, a model that fails
        this gate is telling you something important about the features or the data, and the gate makes sure you
        listen.'''),
        P('''Step 5 saves the pipeline with skops, computes its SHA-256 hash and writes a release record with the
        version, hash, metrics, features, training size and the input range the model supports. That record is the
        contract between training and serving.'''),
        P('''Step 6 is the service. It recomputes the hash and refuses to continue if it differs from the release
        record, confirms the artefact contains no untrusted types, loads the model once, validates every request with
        Pydantic and returns the model version with every prediction. The last two lines show a valid request and an
        invalid one rejected with 422 before the model is touched.'''),
        TIP('''Run the script, then break it on purpose: change the noise to make the model fail the gate, edit
        model.skops after it is written to see the hash check fail, or send an area of 5. Watching each safeguard catch
        its problem is the fastest way to understand why it is there.'''),

        P('''Notice also what the script does not do. It does not tune hyperparameters, try several model families or
        engineer clever features. Those are worthwhile later, but each of them is an experiment that the surrounding
        workflow evaluates, records and releases safely. Building the workflow first means every later improvement
        arrives through a path that is already tested, instead of through a notebook that someone copies to a server.'''),

        H('Growing the script into a system'),
        P('''The script runs every step in one process on one machine. A production system runs the same steps, but
        split across time and machines and connected by the tools from earlier modules. Nothing about the logic
        changes; what changes is who runs each step, when, and where its outputs are kept.'''),
        TABLE(['Script step', 'In the full system', 'Module'], [
            ['Data and validation', 'A scheduled pipeline reads the latest window and fails loudly on bad data', '3'],
            ['Training', 'train.py runs from a versioned config; parameters, metrics and the data fingerprint are logged to MLflow', '2, 3'],
            ['Gate', 'The candidate is compared with the registry champion on the same recent data', '3, 6'],
            ['Release record', 'The model is registered; the release record and model card are reviewed', '1, 2, 7'],
            ['Tests', 'CI runs unit, integration, model and API tests on every change', '5'],
            ['Serving', 'A Docker image tagged with the version serves behind HTTPS with authentication and rate limits', '4, 7'],
            ['Logging', 'Each prediction is logged as structured JSON with request id and version', '6'],
            ['Monitoring', 'A daily job computes summaries and drift, and alerts on persistent problems', '6'],
            ['Replacement', 'Retrained candidates go through shadow or canary release with rollback ready', '5, 6'],
        ]),
        P('''Read the table as a build order for your own project. Get the script working first; Google's Rule #4,
        keep the first model simple and get the infrastructure right, applies directly. Then add the rows one at a time,
        each with its tests, and keep the system working after every addition. A project that has a simple model and
        all nine rows is far more impressive, and far more useful, than one with a sophisticated model and none of
        them.'''),

        H('The first additions, concretely'),
        P('''Tracking is usually the first addition, because it changes the least code. Wrap steps 3 to 5 in an MLflow
        run: log the configuration as parameters, the data fingerprint as a tag, the model and baseline MAE as metrics,
        and the pipeline as a model, then register it if the gate passes. The script's logic stays exactly as it is;
        the run simply leaves a permanent, searchable record behind, and the registry replaces the hand-written
        release.json.'''),
        CODE('python', '''
            import mlflow

            with mlflow.start_run(run_name="price-e2e"):
                mlflow.log_params({"alpha": 1.0, "train_rows": len(train)})
                mlflow.set_tag("data_sha256", data_fingerprint)      # from Module 2
                pipeline.fit(train[features], train["price"])
                mlflow.log_metrics({"mae": mae, "baseline_mae": baseline})
                if mae < 0.5 * baseline:
                    mlflow.sklearn.log_model(pipeline, name="model", registered_model_name="price-model")
        '''),
        P('''CI comes next. The workflow from Module 5 runs pytest and then the training command on the committed
        sample with the gate switched on, so a change that breaks the pipeline or degrades the model on the sample
        cannot be merged. The Dockerfile comes third, because by then the service code is stable and tested. Adding
        them in this order means each addition is checked by the ones before it.'''),
        P('''Finally, plan one deliberate retraining cycle. Generate or collect a second, later batch of data, run the
        training pipeline on the new window, compare the candidate with the registered champion on the same recent
        evaluation rows, and promote or reject it with a written reason. Doing this once, by hand, before automating
        it, is the best way to discover what your replacement process is missing.'''),

        H('How each stage protects the next'),
        P('''It is instructive to imagine removing a stage and following the consequences. Without validation, a
        half-loaded file trains a bad model. Without the gate, the bad model is released. Without the release record
        and hash, nobody can say which file is in production or whether it is the one that was tested. Without request
        validation, the service invents prices for nonsense inputs. Without version logging, nobody can find which
        predictions the bad model made. Without monitoring, nobody notices at all. Each safeguard is small; together
        they turn silent failures into visible, recoverable ones.'''),
        P('''This chain of protection is the real subject of MLOps. Tools change every year, and the specific
        libraries in this course will have new versions and rivals. The chain does not change: check the data, measure
        honestly against a baseline, release deliberately with a record, serve with validation, log with versions,
        watch, and be able to go back.'''),

        H('Choosing your own project'),
        P('''The Projects section of DEMLX includes an end-to-end capstone that asks you to apply this workflow to a
        problem of your choice. Choosing well matters more than choosing something impressive. A good capstone problem
        has data you are allowed to use, either public, licensed or synthetic; a target you can measure; a clear
        baseline; a plausible user who would act on the predictions; and a size that runs on a laptop.'''),
        LIST(
            'Prefer a modest tabular problem done completely over an ambitious one left half-built.',
            'Decide on batch or real-time serving from how predictions would be used, as in Module 4.',
            'Write the success criterion, baseline and gate in the README before training anything.',
            'Plan for one retraining cycle, so that you exercise the replacement path at least once.',
            'Keep everything free: Git, GitHub Actions, local MLflow, Docker on your machine and SQLite are enough.',
        ),
        WARN('''Do not use personal data you collected without permission, scraped data whose terms forbid reuse, or
        datasets whose licence you have not read. A portfolio project built on data you were not allowed to use is a
        liability, not an asset. Synthetic data, clearly labelled as synthetic, is always acceptable.'''),

        H('Common mistakes'),
        LIST(
            'Starting with a complex model before the end-to-end path works with a simple one.',
            'Computing features differently in training and serving instead of sharing one module.',
            'Releasing without a record of the hash, version, metrics and supported input range.',
            'Adding many tools at once instead of one row of the system at a time, each with tests.',
            'Choosing a capstone whose data cannot legally be used or that does not fit on a laptop.',
        ),

        H('In practice'),
        P('''Copy the script into a new repository with the layout above, split it into data.py, features.py,
        train.py and serve.py, and make the tests from Module 5 pass. Then add MLflow logging, the CI workflow and the
        Dockerfile, in that order. At each step commit with a message that says what you added. By the end you will
        have a small, complete MLOps project, and a Git history that shows how you built it, which is exactly what a
        reviewer or an employer wants to see.'''),

        EX(
            id='ex1', title='Run stages until one fails',
            description='Write the runner that executes pipeline stages in order and stops at the first failure.',
            instructions='''Write run_stages(stages) that takes a list of (name, function) pairs. Each function takes
            no arguments and returns True on success or False on failure. Call them in order and return a list of
            "<name>: ok" strings for each stage that succeeded, followed by "<name>: failed, stopping" for the first
            stage that failed; stages after a failure must not be called. Print the result for the stages in the
            starter code.''',
            starter='''
                calls = []

                def stage(name, result):
                    def run():
                        calls.append(name)
                        return result
                    return name, run

                stages = [stage("validate", True), stage("train", True), stage("gate", False), stage("release", True)]

                def run_stages(stages):
                    pass
            ''',
            solution='''
                calls = []

                def stage(name, result):
                    def run():
                        calls.append(name)
                        return result
                    return name, run

                stages = [stage("validate", True), stage("train", True), stage("gate", False), stage("release", True)]

                def run_stages(stages):
                    report = []
                    for name, run in stages:
                        if not run():
                            report.append(f"{name}: failed, stopping")
                            break
                        report.append(f"{name}: ok")
                    return report

                print(run_stages(stages))
                print("called:", calls)
                # Why: a failed gate must stop the release stage from ever running; the
                # calls list proves it was never called.
            ''',
            expected='''
                ['validate: ok', 'train: ok', 'gate: failed, stopping']
                called: ['validate', 'train', 'gate']
            ''',
            hint='''Loop over the pairs, call each function, and break out of the loop as soon as one returns False,
            after recording the failure.''',
            checks=['def run_stages(', 'if not run():', 'break'],
        ),
        SUMMARY(
            'A clear repository layout gives every lifecycle stage a home, and shares feature code between training and serving.',
            'The whole workflow fits in one script: data, validation, training, evaluation against a baseline, gate, release record, verified serving.',
            'The full system runs the same steps across time and machines with tracking, CI, containers, logging and monitoring.',
            'Each safeguard protects the next stage; together they make silent failures visible and recoverable.',
            'Scope a capstone you can finish, with legal data, a baseline, a user and a laptop-sized footprint.',
        ),
    ],
)

L19 = lesson(
    'mo-l19', 'Documenting, presenting and handing over your project', 'mo-m8',
    objectives=[
        'Write a README that lets a stranger set up, run, test and understand the project',
        'Present results honestly: against a baseline, with uncertainty, limitations and per-group results',
        'Prepare a project for a portfolio on GitHub without exposing secrets or data you may not share',
        'Write a handover and maintenance plan so the system can outlive your involvement',
        'Review a finished project against a release checklist drawn from the whole course',
    ],
    prerequisites=[
        'The whole workflow, end to end (the previous lesson)',
    ],
    references=[
        ('github-repos', 'About READMEs; repository licences'),
        ('model-cards', 'Model card sections'),
        ('datasheets', 'Questions for dataset creators'),
        ('ml-test-score', 'Scoring a system against the rubric'),
        ('google-rules-ml', 'Rule #2: First, design and implement metrics'),
    ],
    blocks=[
        P('''A project is finished when someone else can use it, trust it and keep it running without you. That
        takes documentation, an honest presentation of what the model does and does not do, and a plan for its
        future. This lesson covers all three, and ends with a checklist that gathers the most important checks from the
        whole course into one place, so you can review your own project as a demanding colleague would.'''),

        H('The README is the front door'),
        P('''Most people will only ever read your README. GitHub shows it on the repository's front page, and a
        reviewer decides within a minute whether the project is worth more of their time. A good README answers, in
        order: what problem this solves and for whom; what the results are, honestly; how to set it up; how to run
        training, tests and the service; how the project is organised; and what its limitations are.'''),
        CODE('markdown', '''
            # House price estimator

            Estimates asking prices for residential listings so sellers get a realistic starting point.
            Trained on synthetic data generated by `src/make_data.py` (no real listings or people).

            ## Results
            | Model            | MAE (test, last 120 rows) |
            |------------------|---------------------------|
            | Mean baseline    | 126.3                     |
            | Ridge pipeline   | 19.3                      |

            Supported inputs: 10-2000 m2, 1-20 rooms. See docs/model_card.md for per-district results.

            ## Setup
                python -m venv .venv
                .venv/Scripts/activate        # macOS or Linux: source .venv/bin/activate
                pip install -r requirements.txt

            ## Run
                python src/train.py --config configs/train.json    # trains, gates, writes release.json
                pytest -q                                           # all tests
                fastapi dev src/serve.py                            # API at http://127.0.0.1:8000/docs

            ## Limitations
            Synthetic data with a simple structure; real prices depend on far more than three features.
            No real-time features; estimates are not valuations.
        '''),
        P('''Write the setup instructions on a clean machine or a fresh clone, and follow them literally. Every step
        you do from habit and forget to write down is a step a reader will fail at. If the project needs a dataset that
        cannot be committed, say exactly where to get it, how to place it and how to verify it, for example with its
        fingerprint from Module 2.'''),
        TIP('''Put the results table near the top, with the baseline in it. A reader who sees "MAE 19.3" learns
        nothing; a reader who sees 19.3 against a baseline of 126.3 understands the project's value immediately.'''),

        H('Presenting results honestly'),
        P('''Rule #2 of Google's Rules of Machine Learning is to design and implement metrics first, and the same
        discipline applies when presenting results: decide what you will report before you see the numbers, and then
        report it whether it is flattering or not. Honest reporting is not only an ethical point; it is what makes your
        work credible to anyone who knows the field.'''),
        LIST(
            'Always compare with a baseline, and say what the baseline is.',
            'Report the evaluation setup: which data, which period, how it was split, and why.',
            'Show variation: results across several seeds or time periods, not a single lucky number.',
            'Report results per group where groups matter, and say plainly where the model is weaker.',
            'State the supported input range and the uses the model is not suitable for.',
            'Separate what you measured from what you expect: "on held-out data" is not "in production".',
        ),
        P('''Be specific about uncertainty. Module 2 showed that one model can beat another on three seeds out of
        five while the averages differ by a fraction of a unit. Saying "the new model is better" in that situation is
        misleading; saying "the models perform about the same; differences are within seed-to-seed variation" is
        accurate and shows you understand your own results. Reviewers trust people who show the limits of their
        work.'''),
        WARN('''Never tune the model on the test set and then report the test score as if it were untouched. If you
        looked at the test set while making decisions, it has become a validation set, and you need fresh data, such as
        a later time period, for an honest final number.'''),

        H('Writing for different readers'),
        P('''Different people read a project for different reasons, and one document rarely serves them all. An
        engineer who will run the system wants setup, commands, architecture and the runbook. A manager or client
        wants the problem, the result against the current way of working, the cost and the risks, in a page without
        code. People affected by the model's decisions want to know what it is used for, what it is not used for and
        how to question a decision. Write the README for the engineer, a one-page summary for the decision-maker, and
        make sure the model card covers the questions of the people affected.'''),
        P('''Use plain language everywhere. Say "the model is wrong by about 19 thousand on average" before "MAE 19.3",
        explain any term the reader may not know the first time it appears, and prefer a small table to a paragraph of
        numbers. Clarity is not a simplification of the work; it is the part of the work that lets others use it.'''),

        H('Showing it working'),
        P('''A short demonstration is worth many paragraphs. For an API, FastAPI's interactive /docs page lets anyone
        send a request and see the response, so a few screenshots or a one-minute screen recording of a valid request,
        an invalid one rejected with a clear message, and the health endpoint showing the model version demonstrate the
        most important properties at a glance. For a batch system, show the output table with its version and
        timestamp columns and the monitoring report. Keep demonstrations honest: show the system as it is, including
        the referral or fallback behaviour, not only the happy path.'''),

        H('A portfolio project on GitHub'),
        P('''A public repository is the most convincing evidence of your skills, because anyone can read the code,
        run it and see how it was built. Before making it public, check it carefully, because a public repository is
        copied and indexed within minutes, and anything in its history is effectively permanent.'''),
        TABLE(['Check', 'Why'], [
            ['No secrets anywhere in the history', 'Committed keys must be rotated; deleting them later does not remove them from history'],
            ['No data you may not share', 'Commit only synthetic, public or licensed data whose terms allow redistribution'],
            ['A licence file', 'Without one, others have no permission to reuse your code; GitHub explains the common choices'],
            ['A README that works from a fresh clone', 'Reviewers will try it, and a failed setup ends their interest'],
            ['Tests that pass in CI, visible on the repository', 'A green CI badge is evidence, not a claim'],
            ['A readable Git history', 'Small commits with clear messages show how you work'],
        ]),
        P('''Describe the project in your own words when you share it: the problem, the approach, the result against
        the baseline, and one thing you learned or would do differently. That last point matters more than people
        expect. Every real project involves trade-offs and mistakes, and explaining one shows judgement in a way a list
        of tools never can.'''),

        H('Handover and maintenance'),
        P('''Systems outlive their builders' attention. You move to another project, a colleague takes over, or you
        return to your own work after six months and remember nothing. A short handover document makes that transition
        safe. Keep it in the repository beside the runbook from Module 7, and update it whenever something important
        changes.'''),
        CODE('markdown', '''
            # Handover: price estimator

            Owner: pricing team. Backup owner: data platform team.
            Production model: price-2026-12-01 (registry alias "champion"); previous: price-2026-11-03.

            ## Routine
            - Retraining: first Monday of each month, scheduled workflow, gate vs champion (MAE, 2% margin).
            - Monitoring: daily report; alerts go to the team channel; runbook in docs/runbook.md.
            - Data: source export refreshed nightly; validation rules in src/data.py.

            ## Known issues
            - Outer districts have fewer listings and larger errors (see model card).
            - The source renamed a column once (2026-08); validation now fails on unknown columns.

            ## How to roll back
            Move the "champion" alias to the previous version; redeploy image price-api:2026-11-03 if needed.
        '''),
        P('''The handover answers the questions someone will have at the worst possible moment: who owns this, what
        is running, what happens automatically, what has gone wrong before and how to undo a release. If you can hand
        this page and the repository to a colleague and leave for a month without a phone call, the project is truly
        finished.'''),
        P('''Maintenance also includes deciding when a model should be retired. If its value no longer justifies its
        running and maintenance cost, if the decision it supports has changed, or if a simpler rule now works as well,
        switching it off is a responsible outcome, not a failure. Note the retirement criteria in the handover so the
        decision does not depend on someone remembering to ask.'''),

        P('''Finally, make the handover discoverable. Link it from the README, name it plainly, and mention it in the
        repository description, so that the person who needs it during an incident finds it in seconds rather than
        searching through folders while users wait.'''),

        H('A release checklist from the whole course'),
        P('''The checklist below condenses the course into questions. It is inspired by the ML Test Score rubric from
        Module 1, which scores a system by how many of its tests are in place. Go through it before calling your
        project finished; every "no" is either a task or a documented, deliberate decision.'''),
        TABLE(['Area', 'Question', 'Module'], [
            ['Problem', 'Is there a written success criterion, a baseline and an owner?', '1'],
            ['Reproducibility', 'Can a fresh clone recreate the model from pinned code, data fingerprint and config?', '2'],
            ['Pipeline', 'Is all preprocessing inside the saved pipeline, and does validation stop bad data?', '3'],
            ['Deployment', 'Is the artefact saved safely, verified by hash, and served with input validation?', '4'],
            ['Testing', 'Do unit, integration, model and API tests run in CI on every change?', '5'],
            ['Monitoring', 'Are predictions logged with versions, and are inputs and outputs watched for drift?', '6'],
            ['Reliability', 'Are fallbacks planned and visible, and is rollback tested?', '7'],
            ['Responsibility', 'Are metrics reported per group, and do a model card and datasheet exist?', '7'],
            ['Documentation', 'Do the README, runbook and handover let someone else run it without you?', '8'],
        ]),

        P('''Use the checklist at the start of a project too, not only at the end. Reading it before writing any code
        shows which pieces you will need, and a project planned around it rarely needs a painful rebuild later.'''),

        H('Where to go next'),
        P('''With the full workflow in hand, the natural next steps are breadth and depth. For breadth, apply the same
        chain to a different kind of problem, such as a classifier with an abstention band or a time series with a
        rolling evaluation. For depth, take one stage further: a feature store, a workflow orchestrator, a more complete
        monitoring stack, or the serving of larger models. The DEMLX Projects section offers guided projects at each
        level, and the end-to-end capstone is designed to be the centrepiece of a portfolio.'''),

        H('Common mistakes'),
        LIST(
            'A README written from memory that fails on a fresh clone.',
            'Reporting a single impressive number without a baseline, variation or limitations.',
            'Publishing a repository with secrets or restricted data in its history.',
            'No licence, so nobody is allowed to reuse the code.',
            'No handover, so the system depends on one person remembering how it works.',
        ),

        H('In practice'),
        P('''Clone your project into a new folder and follow your own README word for word; fix every step that
        fails. Add the results table with the baseline, the model card and the datasheet. Fill in the release checklist
        and turn every "no" into an issue or a documented decision. Write the handover page. Then ask someone else to
        set up and run the project from the README alone, and watch where they get stuck: that hour is the most
        valuable review your project will get.'''),

        EX(
            id='ex1', title='Check a README for required sections',
            description='Write the check that a CI step could run to keep documentation complete.',
            instructions='''Write missing_sections(readme, required) that takes the text of a README and a list of
            required section names, and returns the list of required names, in the order given, for which the README
            has no Markdown heading line. A heading line starts with one or more # characters followed by a space; match
            the name against the heading text case-insensitively, ignoring surrounding spaces. Print the result for the
            README and the required list in the starter code.''',
            starter='''
                README = """# House price estimator
                Estimates asking prices.

                ## Results
                MAE 19.3 against a baseline of 126.3.

                ## setup
                pip install -r requirements.txt
                """

                REQUIRED = ["Results", "Setup", "Run", "Limitations"]

                def missing_sections(readme, required):
                    pass
            ''',
            solution='''
                README = """# House price estimator
                Estimates asking prices.

                ## Results
                MAE 19.3 against a baseline of 126.3.

                ## setup
                pip install -r requirements.txt
                """

                REQUIRED = ["Results", "Setup", "Run", "Limitations"]

                def missing_sections(readme, required):
                    headings = set()
                    for line in readme.splitlines():
                        line = line.strip()
                        if line.startswith("#"):
                            hashes, _, text = line.partition(" ")
                            if hashes and set(hashes) == {"#"}:
                                headings.add(text.strip().lower())
                    return [name for name in required if name.lower() not in headings]

                print(missing_sections(README, REQUIRED))
                # Why: documentation decays silently; a check in CI keeps the sections a
                # reader needs from disappearing.
            ''',
            expected="['Run', 'Limitations']",
            hint='''Strip each line; for lines starting with "#", split at the first space with partition and check
            that the first part is only # characters. Compare lowercased names.''',
            checks=['def missing_sections(', 'startswith("#")', '.lower()'],
        ),
        PRACTICE(
            id='p-mo-l19', title='Finish your capstone',
            description='Take your end-to-end project from working to finished.',
            instructions='Use the project you built following the previous lesson.',
            items=[
                'Follow your README from a fresh clone and fix every step that fails.',
                'Add a results table with the baseline, the evaluation setup and variation across seeds or periods.',
                'Write docs/model_card.md and docs/datasheet.md.',
                'Fill in the release checklist from this lesson; open an issue for every "no".',
                'Add a licence, check the history for secrets, and make the repository public only when all checks pass.',
                'Write the handover page and ask someone else to run the project from the README alone.',
            ],
        ),
        SUMMARY(
            'The README explains the problem, honest results against a baseline, setup, how to run, the layout and the limitations.',
            'Report results with the baseline, the evaluation setup, variation, per-group results and the supported input range.',
            'Before publishing, check the history for secrets and restricted data, add a licence and make sure setup works from a fresh clone.',
            'A handover names owners, what runs automatically, known issues, rollback and retirement criteria.',
            'Review the project against the release checklist; every "no" becomes a task or a documented decision.',
        ),
    ],
)

QUIZ = quiz('mo-m8-quiz', 'Module 8 quiz: End-to-end MLOps project', 'mo-m8', [
    Q('mcq', 'Why should features.py be imported by both the training code and the serving code?',
      ['It makes the repository smaller', 'So features are computed by the same code in both places, preventing training-serving skew', 'FastAPI requires it', 'It speeds up training'],
      1, 'Two implementations of the same feature drift apart. Sharing one module guarantees serving computes features exactly as training did.',
      ('sklearn-compose', 'Pipeline')),
    Q('code-output', 'What does this print?',
      ["['a: ok', 'b: ok', 'c: ok']", "['a: ok', 'b: failed, stopping']", "['a: ok', 'b: failed, stopping', 'c: ok']", "['b: failed, stopping']"],
      1, 'Stage a succeeds, stage b returns False, so the runner records the failure and breaks; stage c is never called.',
      ('ml-test-score', 'Release checklist'),
      code='''
          def run_stages(stages):
              report = []
              for name, run in stages:
                  if not run():
                      report.append(f"{name}: failed, stopping")
                      break
                  report.append(f"{name}: ok")
              return report

          print(run_stages([("a", lambda: True), ("b", lambda: False), ("c", lambda: True)]))
      '''),
    Q('scenario', 'Your new model has MAE 30.1 and the old one 30.4, averaged over five seeds that vary by about 0.8. How should you present this?',
      ['The new model is clearly better', 'The models perform about the same; the difference is within seed-to-seed variation', 'The old model is better', 'Report only the best seed'],
      1, 'A difference smaller than the variation between seeds is not evidence of improvement. Saying so is accurate and builds credibility.',
      ('google-rules-ml', 'Rule #2: First, design and implement metrics')),
    Q('find-the-bug', 'This release step runs after training. What important safeguard is missing?',
      ['The model is not saved', 'There is no comparison with a baseline or champion before release, so a bad model would be released', 'json.dump cannot write dictionaries', 'The version string is too short'],
      1, 'Without a gate, any trained model is released, however bad. The release must depend on clearly beating a baseline or the current champion.',
      ('ml-test-score', 'Model tests'),
      code='''
          pipeline.fit(train[features], train["price"])
          dump(pipeline, "model.skops")
          digest = hashlib.sha256(open("model.skops", "rb").read()).hexdigest()
          json.dump({"version": "price-2", "sha256": digest}, open("release.json", "w"))
      '''),
    Q('true-false', 'True or false: if you deleted a committed API key in a later commit, the repository is safe to make public without further action.',
      ['True', 'False'],
      1, 'False. The key remains in the Git history and must be treated as exposed: rotate it before anything else.',
      ('github-repos', 'Repository visibility and history')),
    Q('scenario', 'Which capstone plan is best scoped?',
      ['A large language model trained from scratch on scraped data', 'A tabular churn model on a public or synthetic dataset, served in batch, with tests, CI, a model card and one retraining cycle', 'Five models in five languages with no tests', 'A real-time system using customer data collected without permission'],
      1, 'A modest problem done completely, on data you may use, exercises every stage of the workflow and fits on a laptop.',
      ('google-rules-ml', 'Rule #4: Keep the first model simple and get the infrastructure right')),
], minutes=12)

LESSONS = [L18, L19]
