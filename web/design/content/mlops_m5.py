from dsl import *

M = ('mo-m5', 'Automation and CI/CD')

_FEATURES = '''
    def area_per_room(area_m2, rooms):
        if rooms <= 0:
            raise ValueError("rooms must be positive")
        return area_m2 / rooms

    def clean_district(name):
        return name.strip().lower() if isinstance(name, str) else "unknown"
'''

_TEST_FEATURES = '''
    import pytest
    from features import area_per_room, clean_district

    def test_area_per_room_divides():
        assert area_per_room(90, 3) == 30

    def test_area_per_room_rejects_zero_rooms():
        with pytest.raises(ValueError):
            area_per_room(90, 0)

    @pytest.mark.parametrize("raw, clean", [(" Ksar ", "ksar"), ("TEVRAGH", "tevragh"), (None, "unknown")])
    def test_clean_district(raw, clean):
        assert clean_district(raw) == clean
'''

_TEST_MODEL = '''
    import numpy as np
    import pytest
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error

    @pytest.fixture(scope="module")
    def data():
        rng = np.random.default_rng(0)
        area = rng.uniform(40, 200, 300)
        rooms = rng.integers(1, 6, 300)
        listing_id = np.arange(300)
        price = 2.5 * area + 12 * rooms + rng.normal(0, 15, 300)
        X = np.c_[area, rooms, listing_id]
        return X[:240], price[:240], X[240:], price[240:]

    @pytest.fixture(scope="module")
    def model(data):
        X_tr, y_tr, _, _ = data
        return LinearRegression().fit(X_tr[:, :2], y_tr)     # listing_id is not a feature

    def test_beats_mean_baseline(model, data):
        X_tr, y_tr, X_te, y_te = data
        baseline = mean_absolute_error(y_te, np.full_like(y_te, y_tr.mean()))
        assert mean_absolute_error(y_te, model.predict(X_te[:, :2])) < 0.5 * baseline

    def test_more_area_means_higher_price(model):
        small, large = model.predict([[60, 2], [120, 2]])
        assert large > small

    def test_listing_id_is_ignored(model, data):
        _, _, X_te, _ = data
        a = X_te[:5].copy(); b = X_te[:5].copy(); b[:, 2] += 1000
        assert np.allclose(model.predict(a[:, :2]), model.predict(b[:, :2]))
'''

_RUN_PYTEST = '''
    import contextlib, io, re, sys
    import pytest

    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = pytest.main(["-q", "-p", "no:cacheprovider", "TESTFILE"])
    summary = buffer.getvalue().strip().splitlines()[-1]
    print(re.sub(r" in [0-9.]+s", "", summary))
    print("exit code:", int(code))
'''

L11 = lesson(
    'mo-l11', 'Testing ML code: unit, integration and model tests', 'mo-m5',
    objectives=[
        'Explain what can go wrong in ML code that tests can catch, and what they cannot',
        'Write unit tests with pytest, including fixtures and parametrised cases',
        'Write an integration test that runs the training pipeline end to end on a small sample',
        'Write model tests: a minimum quality bar, directional expectations and invariances',
        'Organise tests so they run in seconds and can run automatically on every change',
    ],
    prerequisites=[
        'Module 3 and Module 4 of this course',
        'Production Pipelines: the lesson on testing a transformation',
    ],
    references=[
        ('pytest-start', 'Installing pytest, writing and running a first test'),
        ('pytest-fixtures', 'Fixtures, fixture scope and parametrisation'),
        ('ml-test-score', 'Tests for features and data; tests for model development'),
        ('fastapi-testing', 'TestClient for API tests'),
    ],
    blocks=[
        P('''Automated tests are the reason an engineer can change code on a Friday afternoon without fear. For
        machine learning they matter even more, because so many failures are silent: a feature computed slightly
        wrongly still produces a model, and the model still produces predictions. This lesson builds a test suite for
        the kind of project you have been creating, in three layers, and shows what each layer can and cannot
        catch.'''),

        H('What tests can catch in an ML project'),
        P('''It is worth being precise, because tests in ML are sometimes oversold. Tests can check that code does
        what it is supposed to do, that the pipeline runs from end to end, that a model meets a minimum bar and that
        it behaves sensibly in situations you can describe in advance. Tests cannot tell you that the model will keep
        working on next month's data; that is the job of monitoring, in Module 6. The two complement each other: tests
        guard the code you change, monitoring guards against the world changing.'''),
        TABLE(['Layer', 'What it checks', 'Speed', 'Example'], [
            ['Unit tests', 'One function or transformer in isolation', 'Milliseconds', 'area_per_room(90, 3) returns 30'],
            ['Integration tests', 'Steps working together on a small sample', 'Seconds', 'The training command produces a loadable model and a metrics file'],
            ['Model tests', "The trained model's quality and behaviour", 'Seconds to minutes', 'It beats a baseline; more area never lowers the price'],
            ['API tests', 'The service contract', 'Milliseconds', '/predict returns 200 for valid input and 422 for invalid input'],
        ]),
        P('''The ML Test Score from Module 1 lists tests of exactly these kinds in its data and model sections.
        Building them in layers keeps the suite fast: hundreds of unit tests run in under a second, a handful of
        integration and model tests run on a small sample in seconds, and the whole suite can run on every change.'''),

        H('Unit tests with pytest'),
        P('''pytest is the most widely used test runner for Python and is installed with pip install pytest. It
        discovers files named test_*.py, runs every function whose name starts with test_, and reports a failure
        whenever a plain assert statement is false, showing the values involved. There is no special class to inherit
        from and no special assertion methods to learn.'''),
        P('''Here is a small feature module and its tests. Notice that the tests cover the normal case, the edge case
        that should raise an error and several input variations at once with parametrize, which runs the same test
        function once per pair of values.'''),
        CODE('python', _FEATURES),
        CODE('python', _TEST_FEATURES),
        CODE('python', _RUN_PYTEST.replace('TESTFILE', 'test_features.py'), result='''
            5 passed
            exit code: 0
        ''', run=True, files={'features.py': _FEATURES, 'test_features.py': _TEST_FEATURES}),
        P('''Five tests ran: two ordinary ones and three generated by parametrize. In your own project you would simply
        type pytest in the terminal; the last block runs pytest from Python only so that its output can be shown here
        without timings. The exit code is what automation cares about: 0 means every test passed, anything else means
        at least one failed, and that number is how the CI system in the next lesson decides whether a change may be
        merged.'''),
        TIP('''Write the test for a bug before fixing it. Reproduce the bug as a failing test, fix the code until the
        test passes, and keep the test. That bug can then never return unnoticed.'''),

        H('Fixtures: shared setup without shared state'),
        P('''Many tests need the same setup: a small DataFrame, a trained model, a temporary folder. pytest fixtures
        provide it. A fixture is a function decorated with @pytest.fixture, and any test that names it as a parameter
        receives its return value. Fixtures can depend on other fixtures, and their scope controls how often they run:
        once per test by default, or once per module or session for expensive setup such as training a model.'''),
        P('''pytest also provides built-in fixtures. tmp_path gives each test a fresh temporary directory, which is
        ideal for testing code that writes files, such as a training script that saves artefacts. Using it instead of
        writing to the project folder means tests never interfere with each other or leave files behind.'''),
        WARN('''Keep tests independent. A test that only passes when another test ran first, because it relies on a
        file or a global variable the other created, will fail mysteriously when tests run in a different order or in
        parallel. Each test should create what it needs, usually through fixtures.'''),

        H('Model tests'),
        P('''Testing a model is different from testing a function, because there is no single correct output. Instead
        you test properties. Three kinds are especially useful, and none of them requires a large dataset.'''),
        LIST(
            'A minimum quality bar: the model beats a trivial baseline on held-out data by a clear margin. This catches broken features, shuffled labels and preprocessing bugs.',
            'Directional expectations: changing one input in a known direction moves the prediction in the expected direction. More area should not lower a price; more missed payments should not lower a risk score.',
            'Invariances: changing something that should not matter does not change the prediction. An identifier, the order of rows or a column the model is not supposed to use should have no effect.',
        ),
        CODE('python', _TEST_MODEL),
        CODE('python', _RUN_PYTEST.replace('TESTFILE', 'test_model.py'), result='''
            3 passed
            exit code: 0
        ''', run=True, files={'test_model.py': _TEST_MODEL}),
        P('''The model fixture has module scope, so the model is trained once and shared by all three tests. The
        baseline test uses a generous margin, half the baseline's error, so that ordinary noise does not make it fail
        randomly. A test that fails one run in twenty for no reason is worse than no test, because people learn to
        ignore it. Seed everything, use clear margins, and keep the data small enough to run in seconds.'''),
        P('''Directional and invariance tests deserve special attention because they encode domain knowledge that
        metrics miss. A model can have an excellent average error while predicting that a larger flat is cheaper,
        because of a quirk in a few training rows. A metric averages that away; a directional test catches it, and
        it does so in the language a domain expert would use to describe the problem.'''),

        P('''Choose the properties with someone who knows the domain. Ask them which changes should always raise the
        prediction, which should never matter, and which combinations of inputs would make them distrust the model
        immediately. Each answer becomes a test. This is also one of the most effective ways to involve people who do
        not write code in the quality of a model, because the tests are written in their terms.'''),

        H('Integration tests'),
        P('''An integration test runs real steps together. For a training pipeline, the most valuable one runs the
        whole training command on a small sample of data in a temporary folder and checks the outputs: the command
        exits with code 0, a model file and a metrics file appear, the model can be loaded and can predict on one row,
        and the metrics are in a plausible range. It will not tell you the model is good, but it tells you the
        pipeline is not broken, which is the most common way a change goes wrong.'''),
        CODE('python', '''
            # tests/test_pipeline.py: run the real training command on a small sample
            import json, subprocess, sys

            def test_training_runs_end_to_end(tmp_path):
                result = subprocess.run(
                    [sys.executable, "train.py", "--config", "tests/sample_config.json", "--out", str(tmp_path)],
                    capture_output=True, text=True, timeout=120,
                )
                assert result.returncode == 0, result.stderr
                metrics = json.loads((tmp_path / "metrics.json").read_text())
                assert 0 < metrics["mae"] < 100
                assert (tmp_path / "model.skops").exists()
        '''),
        P('''Keep a small, fixed sample dataset in the repository for this purpose: a few hundred rows that exercise
        every column and every category, including a missing value or two. It is one of the few pieces of data that
        belongs in Git, because it is small, it never changes without review, and the tests depend on it.'''),

        P('''Give the integration test a time limit, as the example does with timeout=120, so that a pipeline that
        hangs fails clearly instead of blocking the whole run. Hangs are a real failure mode, usually caused by a
        network call or a lock, and a test that waits forever hides them.'''),

        H('Data tests'),
        P('''The validation function from Module 3 is itself code, and it deserves tests. Feed it small DataFrames
        with one known problem each, a missing column, an out-of-range value, an unknown category, and assert that it
        reports exactly that problem. Then feed it a clean frame and assert it reports nothing. Validation that has
        never been seen to fail cannot be trusted to fail when it matters.'''),

        H('Testing the API contract'),
        P('''The prediction service from Module 4 is the part of the system other people depend on, so its tests
        protect them as well as you. With FastAPI's TestClient, API tests are as fast as unit tests. Test the contract,
        not the model: a valid request returns 200 with exactly the documented fields, every kind of invalid input
        returns 422, the health endpoint reports the expected model version, and a batch above the size limit is
        rejected. If a later change accidentally renames a response field, these tests fail before any client
        does.'''),
        P('''Load a small test model in the API tests rather than the real one, through the same environment variables
        the service reads in production. The tests then run in seconds without the real artefact, and they also prove
        that the configuration mechanism works.'''),

        H('Coverage, and what it does not tell you'),
        P('''Coverage tools, such as the pytest-cov plugin, report which lines of your code ran during the tests. Low
        coverage is a useful warning: code that never runs in a test can be broken without anyone knowing. High
        coverage is weaker evidence than it looks. A line can run in a test without the test checking that it did the
        right thing, and coverage says nothing at all about the data the code will meet in production.'''),
        P('''Use coverage to find untested areas, especially validation and feature code, not as a target to maximise.
        A suite with 70 percent coverage made of meaningful assertions about edge cases protects you better than one
        with 100 percent coverage made of tests that only check nothing crashed.'''),

        H('A habit that makes tests worth having'),
        P('''Tests that nobody runs decay. Run the fast part of the suite before every commit, which takes seconds if
        the suite is organised as described here, and let CI run everything on every push. When a test fails, treat it
        as information: either the code is wrong or the test's expectation is out of date, and both deserve a fix
        rather than a skip. A suite that is always green because failing tests get deleted is a suite that has stopped
        protecting you.'''),

        H('Common mistakes'),
        LIST(
            'Testing only the happy path, so the edge cases that break in production, empty input, zero, missing values, are never exercised.',
            'Model tests with exact expected metrics, which fail whenever a library or a seed changes even if nothing is wrong.',
            'Flaky tests that fail randomly because something is not seeded, which teaches everyone to ignore failures.',
            'Tests that train on the full dataset and take twenty minutes, so nobody runs them before pushing.',
            "Tests that depend on each other's side effects, or on files outside a temporary folder.",
        ),

        H('In practice'),
        P('''Organise the project with a tests folder containing test_features.py, test_validation.py,
        test_pipeline.py, test_model.py and test_api.py, plus a small sample dataset. Aim for the whole suite to run in
        under a minute on a laptop. Then run pytest before every commit; in the next lesson, a CI workflow will run it
        for you on every push and pull request, so nothing untested can reach the main branch.'''),

        EX(
            id='ex1', title='Write a directional check',
            description='Turn a piece of domain knowledge into an automatic check on a model.',
            instructions='''Write increases_with(predict, base, index, values) that takes a prediction function, a base
            input row (a list), the index of one feature and a list of increasing values for it. It should build one
            row per value by copying base and replacing that feature, call predict on each row, and return True if every
            prediction is strictly greater than the previous one. Print the result for the two prediction functions in
            the starter code, varying feature 0 over [50, 80, 120].''',
            starter='''
                def good_model(row):
                    return 2.5 * row[0] + 12 * row[1]

                def quirky_model(row):
                    return 2.5 * row[0] - 0.02 * row[0] ** 2 + 12 * row[1]

                def increases_with(predict, base, index, values):
                    pass
            ''',
            solution='''
                def good_model(row):
                    return 2.5 * row[0] + 12 * row[1]

                def quirky_model(row):
                    return 2.5 * row[0] - 0.02 * row[0] ** 2 + 12 * row[1]

                def increases_with(predict, base, index, values):
                    predictions = []
                    for value in values:
                        row = list(base)          # copy, so base is never modified
                        row[index] = value
                        predictions.append(predict(row))
                    return all(b > a for a, b in zip(predictions, predictions[1:]))

                print(increases_with(good_model, [100, 3], 0, [50, 80, 120]))
                print(increases_with(quirky_model, [100, 3], 0, [50, 80, 120]))
                # Why: the quirky model rises from 50 to 80 m2 but falls at 120 m2, which an
                # average error metric would hide and a directional test exposes.
            ''',
            expected='''
                True
                False
            ''',
            hint='''Copy base with list(base) before changing it. zip(predictions, predictions[1:]) pairs each
            prediction with the next one.''',
            checks=['def increases_with(', 'list(base)', 'zip('],
            explanation='A directional test states what must be true of any acceptable model, here that predictions rise with area, without fixing exact numbers. The quirky model passes ordinary accuracy checks but bends downwards for large values, and this test catches it. Copying base keeps one test from contaminating the next.',
        ),
        SUMMARY(
            'Tests guard the code you change; monitoring guards against the data changing. You need both.',
            'pytest runs plain assert-based tests; fixtures share setup and parametrize runs one test over many inputs.',
            'Model tests check properties: a clear margin over a baseline, directional expectations and invariances.',
            'An integration test runs the real training command on a small committed sample and checks its outputs.',
            'Keep tests fast, seeded and independent so they can run on every change.',
        ),
    ],
)

_WORKFLOW = '''
    name: ci

    on:
      push:
        branches: [main]
      pull_request:

    jobs:
      test:
        runs-on: ubuntu-latest
        steps:
          - uses: actions/checkout@v6
          - uses: actions/setup-python@v5
            with:
              python-version: "3.12"
              cache: "pip"
          - name: Install dependencies
            run: pip install -r requirements.txt
          - name: Run tests
            run: pytest -q
          - name: Train on the sample and enforce the quality gate
            run: python train.py --config tests/sample_config.json --out build --fail-below-baseline
          - name: Build the service image
            run: docker build -t price-api:${{ github.sha }} .
'''

L12 = lesson(
    'mo-l12', 'Continuous integration and delivery for ML', 'mo-m5',
    objectives=[
        'Explain continuous integration, continuous delivery and continuous deployment, and how they differ',
        'Read and write a GitHub Actions workflow that tests, validates and builds an ML project on every change',
        'Handle secrets in CI safely',
        'Compare recreate, rolling, blue-green, canary and shadow deployment strategies',
        'Plan a rollback and decide when continuous training is appropriate, with guardrails',
    ],
    prerequisites=[
        'Testing ML code: unit, integration and model tests (the previous lesson)',
        'A GitHub repository for your project (Module 2)',
    ],
    references=[
        ('gha-python', 'Building and testing Python: setup-python, caching pip, running pytest'),
        ('gha-syntax', 'on, jobs, runs-on, steps, uses, run, env, secrets, environment'),
        ('google-rules-ml', 'Rule #9 and Rule #10'),
        ('mlflow-registry', 'Aliases for promotion and rollback'),
    ],
    blocks=[
        P('''A test suite only protects you if it runs. Continuous integration makes sure it runs on every change,
        automatically, on a clean machine, and blocks the change if anything fails. Continuous delivery extends the
        same automation to building and releasing what passed. For ML, the automation also has to decide whether a
        newly trained model is good enough to release, and how to undo the release if it turns out not to be. This
        lesson builds that automation with GitHub Actions, which is free for public repositories and includes free
        minutes for private ones, and then covers how releases reach users safely.'''),

        H('Three terms that are often mixed up'),
        TABLE(['Practice', 'What happens automatically', 'What still needs a person'], [
            ['Continuous integration (CI)', 'Every push and pull request is built and tested on a clean machine', 'Deciding to release'],
            ['Continuous delivery (CD)', 'Everything that passed is packaged and ready to release at any moment', 'Pressing the release button'],
            ['Continuous deployment', 'Everything that passes is released to users', 'Nothing, unless something fails'],
        ]),
        P('''Most ML teams practise continuous integration and continuous delivery, and keep a deliberate human
        decision, or at least a strict automatic gate plus a gradual rollout, before a new model reaches all users.
        The reason is that a model can pass every test and still behave worse on live traffic, and that cost is easier
        to contain with a staged release than to explain afterwards.'''),

        H('A GitHub Actions workflow'),
        P('''GitHub Actions runs workflows defined in YAML files inside the .github/workflows folder of your
        repository. A workflow says when it runs (on), and contains jobs, each of which runs on a fresh virtual machine
        (runs-on) and executes a list of steps. A step either uses a published action, such as actions/checkout to fetch
        your code, or runs a shell command.'''),
        CODE('yaml', _WORKFLOW),
        P('''This workflow runs on every push to main and on every pull request. It checks out the code, installs the
        Python version you train with, caching downloaded packages between runs to save time, installs the pinned
        requirements, runs the test suite, trains on the small sample with the quality gate switched on, and builds the
        Docker image tagged with the commit identifier. If any step exits with a non-zero code, the job fails, GitHub
        marks the commit with a red cross, and a pull request shows that it should not be merged.'''),
        CODE('python', '''
            import yaml

            workflow = yaml.safe_load(open("ci.yml", encoding="utf-8"))
            triggers = workflow[True]          # YAML 1.1 reads the bare key "on" as the boolean True
            print("triggers:", sorted(triggers))
            for name, job in workflow["jobs"].items():
                print(name, "runs on", job["runs-on"], "with", len(job["steps"]), "steps")
        ''', result='''
            triggers: ['pull_request', 'push']
            test runs on ubuntu-latest with 6 steps
        ''', run=True, files={'ci.yml': _WORKFLOW}),
        P('''That small script reads the workflow the way a tool would and shows its structure. It also shows a
        classic YAML surprise: in the YAML 1.1 rules that the PyYAML library follows, an unquoted on is read as the
        boolean true. GitHub reads the key correctly, but if you ever process workflow files with your own tools,
        remember it.'''),
        TIP('''Protect the main branch in your repository settings so that pull requests can only be merged when the
        CI workflow passes. Then "the tests pass on main" stops being a hope and becomes a rule enforced by the
        platform.'''),

        H('When a run fails'),
        P('''A red cross is the workflow doing its job. Open the failed run in the Actions tab, expand the step that
        failed and read its log from the bottom up, exactly as you would read a Python traceback. Most failures fall
        into a few groups: a test that genuinely caught a bug, a dependency that installed differently because it was
        not pinned, a file that exists on your laptop but was never committed, or a step that depends on something
        outside the repository.'''),
        P('''The fastest way to debug is to reproduce the failure locally under the same conditions: a fresh clone,
        a fresh environment built from requirements.txt, and the same command the step ran. If it passes locally but
        fails in CI, the difference between the two machines is the bug, and it is usually something your laptop has
        that the clean machine does not. That is exactly the kind of hidden dependency CI exists to expose.'''),

        H('Keeping the evidence'),
        P('''A CI run can save files for later with the actions/upload-artifact action: the metrics file from the
        sample training run, an evaluation report, a coverage report. Attaching the evaluation to every pull request
        means reviewers can see how a change affected the model without running anything, and the history of runs
        becomes a record of how quality evolved. Keep artefacts small and free of personal data, since anyone with
        access to the repository can download them.'''),
        P('''CI minutes are free for public repositories on GitHub and limited for private ones, so keep workflows
        lean: cache dependencies as in the example, train on the small sample rather than the full dataset, and run
        expensive jobs only on the main branch or on a schedule. A workflow that takes three minutes gets run; one that
        takes forty gets skipped.'''),

        H('Secrets in CI'),
        P('''Some steps need credentials: pushing an image to a registry, reading training data from storage,
        reporting to a tracking server. Store them as encrypted secrets in the repository or organisation settings and
        reference them in the workflow as ${{ secrets.NAME }}, usually passed to a step through env. GitHub masks
        secret values in logs, but it cannot protect a secret that your own code prints in a transformed form, so
        never echo secrets or write them to files that are uploaded as artefacts.'''),
        WARN('''Be careful with workflows that run on pull requests from forks of a public repository. Secrets are
        deliberately not available to them, and you should not try to work around that: a pull request can contain any
        code, including code that tries to read your secrets.'''),

        H('Delivering a model: deployment strategies'),
        P('''Once a new model or service version is built and approved, it has to replace the old one without
        surprising anyone. Several strategies exist, and they trade simplicity against how much risk each step takes.'''),
        TABLE(['Strategy', 'How it works', 'Strength', 'Cost'], [
            ['Recreate', 'Stop the old version, start the new one', 'Simplest', 'Downtime, and every user hits a bad version at once'],
            ['Rolling', 'Replace instances a few at a time', 'No downtime', 'Two versions serve at once for a while'],
            ['Blue-green', 'Run the new version beside the old, then switch all traffic', 'Instant switch and instant switch back', 'Twice the resources during the switch'],
            ['Canary', 'Send a small share of traffic to the new version, compare, then increase', 'Limits the blast radius of a bad model', 'Needs metrics good enough to compare the two'],
            ['Shadow', 'The new version scores copies of real requests, but its answers are not used', 'Zero user impact; real inputs', 'Extra compute; no feedback on user outcomes'],
        ]),
        P('''For models, shadow and canary releases are especially valuable because they test the new model on real,
        current inputs, which no offline test set fully represents. A shadow release answers "does it run, how fast, and
        how different are its predictions?" A canary answers "is it at least as good on live outcomes?" A common path is
        shadow first, then a small canary, then everyone.'''),
        CODE('python', '''
            def canary_decision(control_error, canary_error, canary_requests, min_requests=500, tolerance=0.02):
                if canary_requests < min_requests:
                    return "wait: not enough canary traffic yet"
                if canary_error > control_error * (1 + tolerance):
                    return "roll back: canary is worse"
                return "promote: canary is at least as good"

            print(canary_decision(0.120, 0.118, 200))
            print(canary_decision(0.120, 0.131, 800))
            print(canary_decision(0.120, 0.121, 800))
        ''', result='''
            wait: not enough canary traffic yet
            roll back: canary is worse
            promote: canary is at least as good
        ''', run=True),

        P('''Whichever strategy you use, compare the new and old versions on the same traffic over the same period.
        Comparing this week's canary with last month's champion mixes the effect of the model with the effect of the
        calendar: holidays, promotions and seasonal patterns change outcomes on their own. A canary running beside the
        champion at the same time sees the same world, so the difference between them is the difference between the
        models.'''),

        H('Rollback is part of the release'),
        P('''Every release plan needs an answer to "how do we undo this, and how long does it take?" before the
        release starts. The building blocks are already in place from earlier modules: models are never overwritten,
        every image is tagged with a version, and services load models through a registry alias. Rolling back a model
        is therefore moving the champion alias back to the previous version; rolling back a service is redeploying the
        previous image tag. Practise it once on a quiet day, so that it is routine when it matters.'''),
        P('''Decide in advance which signals trigger a rollback, for example an error rate above a threshold, a latency
        above a limit or a canary that is worse by more than the tolerance, and who may make the call. A rollback that
        needs a meeting to approve is too slow.'''),

        P('''Rollback has limits worth knowing in advance. Predictions already served by the bad version stay in
        databases and in decisions that were made with them; rolling back stops new damage but does not undo old. Plan
        how you would find the affected predictions, which is easy when every one carries a model version.'''),

        H('Continuous training'),
        P('''Continuous training means retraining automatically, on a schedule or when new data or drift is detected,
        rather than when someone remembers. It keeps models fresh, but it also means models are produced without a
        person watching each one, so the guardrails from earlier modules become mandatory: data validation that can stop
        the run, an evaluation gate against the champion, a shadow or canary stage, and monitoring after release. Module
        6 covers the triggers. Start with retraining on a schedule with a strict gate; automatic triggers come later,
        once you trust the gate.'''),
        P('''GitHub Actions can run a workflow on a schedule with on: schedule and a cron expression, and can require a
        person to approve a job through a protected environment with required reviewers. Together, those two features
        give you scheduled retraining with a human approval step before release, at no cost for a small project.'''),

        H('Common mistakes'),
        LIST(
            'A CI workflow that runs but whose failures do not block merging, so red crosses are ignored.',
            'Installing unpinned packages in CI, so the build breaks, or changes behaviour, when a new version is published.',
            'Printing secrets in logs or baking them into images built by CI.',
            'Releasing a new model to all traffic at once with no shadow or canary stage and no tested rollback.',
            'Automatic retraining without an evaluation gate, so a model trained on a bad batch of data is released automatically.',
        ),

        H('In practice'),
        P('''Add the workflow above to your project, adapt the commands to your scripts, push, and watch it run in the
        Actions tab of your repository. Then make it fail on purpose, by breaking a test or lowering the model's quality
        below the gate, and confirm that the pull request is blocked. A pipeline you have seen fail correctly is one you
        can trust when it passes.'''),

        EX(
            id='ex1', title='Decide when to roll back',
            description='Write the rule that turns live metrics into a release decision.',
            instructions='''Write should_roll_back(error_rate, p95_latency_ms, max_error_rate=0.01, max_latency_ms=300)
            that returns a list of reasons, as strings, for rolling back: "error rate 2.0% above 1.0%" when error_rate
            exceeds max_error_rate, and "p95 latency 420 ms above 300 ms" when p95_latency_ms exceeds max_latency_ms
            (percentages with one decimal place, latencies as whole numbers). Return an empty list when neither limit is
            exceeded. Print the result for (0.004, 180) and for (0.02, 420).''',
            starter='''
                def should_roll_back(error_rate, p95_latency_ms, max_error_rate=0.01, max_latency_ms=300):
                    pass
            ''',
            solution='''
                def should_roll_back(error_rate, p95_latency_ms, max_error_rate=0.01, max_latency_ms=300):
                    reasons = []
                    if error_rate > max_error_rate:
                        reasons.append(f"error rate {error_rate:.1%} above {max_error_rate:.1%}")
                    if p95_latency_ms > max_latency_ms:
                        reasons.append(f"p95 latency {p95_latency_ms:.0f} ms above {max_latency_ms:.0f} ms")
                    return reasons

                print(should_roll_back(0.004, 180))
                print(should_roll_back(0.02, 420))
                # Why: the limits are agreed before the release, so the decision is a rule,
                # not a debate during an incident.
            ''',
            expected='''
                []
                ['error rate 2.0% above 1.0%', 'p95 latency 420 ms above 300 ms']
            ''',
            hint='''Collect reasons in a list. Format a share as a percentage with f"{value:.1%}" and a latency with
            f"{value:.0f}".''',
            checks=['def should_roll_back(', 'reasons.append(', ':.1%}'],
            explanation='Returning the reasons, not just True or False, tells the person on call why the rollback happened. Thresholds as parameters with defaults let each service set its own limits, and checking error rate and latency separately reports both problems when both occur.',
        ),
        PRACTICE(
            id='p-mo-l12', title='Put your project under CI',
            description='Make every change to your project prove itself before it can be merged.',
            instructions='Use the GitHub repository you created in Module 2.',
            items=[
                'Create .github/workflows/ci.yml from this lesson and adapt the commands to your own scripts.',
                'Push it and open the Actions tab to watch the run; fix anything that fails.',
                'In the repository settings, protect the main branch and require the ci workflow to pass before merging.',
                'Open a pull request that deliberately breaks a test, and confirm that merging is blocked.',
                'Add a scheduled trigger with on: schedule and a cron expression for weekly retraining on your sample data.',
            ],
        ),
        SUMMARY(
            'CI tests every change on a clean machine; continuous delivery keeps what passed ready to release; continuous deployment releases it automatically.',
            'A GitHub Actions workflow lists triggers, jobs and steps; a failing step fails the job and can block a pull request.',
            'Secrets are stored encrypted, referenced as ${{ secrets.NAME }}, and never printed or baked into images.',
            'Shadow and canary releases test a new model on real traffic while limiting the impact of a bad one.',
            'Rollback is planned before release: move the registry alias or redeploy the previous image tag.',
            'Continuous training needs validation, a gate, a staged release and monitoring before it can be trusted.',
        ),
    ],
)

QUIZ = quiz('mo-m5-quiz', 'Module 5 quiz: Automation and CI/CD', 'mo-m5', [
    Q('mcq', 'Which test would catch a model that predicts a lower price for a larger flat, even though its average error is good?',
      ['A minimum-accuracy test', 'A directional expectation test', 'A test that the model file exists', 'A latency test'],
      1, 'A directional test changes one input in a known direction and checks the prediction moves the expected way. An average metric can hide a wrong direction for some inputs.',
      ('ml-test-score', 'Model tests')),
    Q('code-output', 'With pytest, how many tests does this file run?',
      ['1', '2', '3', '4'],
      3, 'The plain test counts once and the parametrised test runs once for each of its three parameter sets, so four tests run.',
      ('pytest-fixtures', 'Parametrizing tests'),
      code='''
          import pytest

          def test_one():
              assert 1 + 1 == 2

          @pytest.mark.parametrize("x", [1, 2, 3])
          def test_positive(x):
              assert x > 0
      '''),
    Q('find-the-bug', 'This model test fails about one run in ten even though nothing in the code changed. What is the most likely cause?',
      ['pytest is unreliable with numpy', 'The data and split are not seeded and the threshold is too tight, so normal noise crosses it', 'mean_absolute_error is non-deterministic', 'Tests must not train models'],
      1, 'Unseeded data and a threshold set exactly at the expected score make the test flaky. Seed every random step and use a clear margin, such as half the baseline error.',
      ('pytest-start', 'Writing tests'),
      code='''
          def test_quality():
              X, y = make_regression(n_samples=200, noise=10.0)
              X_tr, X_te, y_tr, y_te = train_test_split(X, y)
              model = LinearRegression().fit(X_tr, y_tr)
              assert mean_absolute_error(y_te, model.predict(X_te)) < 8.0
      '''),
    Q('scenario', 'You want to know how a new model behaves on real, current requests before any user sees its predictions. Which strategy fits?',
      ['Recreate', 'Blue-green', 'Shadow deployment', 'Rolling update'],
      2, 'In a shadow deployment the new model scores copies of real requests but its answers are not used, so you can compare outputs and latency with zero user impact.',
      ('google-rules-ml', 'Rule #10: Watch for silent failures')),
    Q('true-false', 'True or false: GitHub masks the values of repository secrets in workflow logs, so it is safe to print a secret after reversing its characters.',
      ['True', 'False'],
      1, 'False. Masking only hides the exact secret value. A transformed version, such as the reversed string, is printed in clear text. Never print secrets in any form.',
      ('gha-syntax', 'Using secrets in workflows')),
    Q('scenario', 'Retraining runs automatically every Sunday. One week the source data is half-loaded. Which guardrail stops a bad model reaching users?',
      ['A faster training machine', 'Data validation that fails the run, plus an evaluation gate against the champion', 'Training twice as often', 'Disabling monitoring during retraining'],
      1, 'Automatic training must be protected by validation, which can stop a run on bad data, and by a gate that only releases models better than the champion on the same evaluation data.',
      ('google-rules-ml', 'Rule #9: Detect problems before exporting models')),
], minutes=12)

LESSONS = [L11, L12]
