from dsl import *

M = ('mo-m4', 'Model Deployment')

L8 = lesson(
    'mo-l8', 'Batch or real time, and saving models safely', 'mo-m4',
    objectives=[
        'Compare batch, real-time and streaming inference by latency, freshness, cost and complexity',
        'Write a batch scoring job that records which model produced each prediction',
        'Explain why loading a pickle file can execute code, and who must therefore be trusted',
        'Save and load a scikit-learn model with skops, reviewing untrusted types before loading',
        'Verify an artefact\'s hash and library versions before a service loads it',
    ],
    prerequisites=[
        'Module 3 of this course',
        'Experiment tracking with MLflow (Module 2)',
    ],
    references=[
        ('sklearn-persistence', 'Model persistence: pickle, joblib, skops and ONNX; security and maintainability limitations'),
        ('py-pickle', 'The warning that pickle is not secure'),
        ('google-rules-ml', 'Rule #8: Know the freshness requirements of your system'),
        ('py-hashlib', 'hashlib: sha256'),
    ],
    blocks=[
        P('''A model is deployed when its predictions reach the people or systems that act on them. There are several
        ways to get them there, and the right one depends far more on how predictions are used than on the model.
        This lesson covers the first two decisions of every deployment: when predictions are computed, and how the
        model gets from the training run to the place that computes them without becoming a security hole on the
        way.'''),

        H('Three ways to serve predictions'),
        P('''Batch inference computes predictions for many records at once, on a schedule, and stores them where an
        application can read them: tomorrow's demand forecast for every product, a churn score for every customer each
        night. Real-time, or online, inference computes a prediction when a request arrives and answers within
        milliseconds: a price estimate shown while a user fills in a form, a fraud check during a payment. Streaming
        inference sits in between, scoring events continuously as they flow through a message queue.'''),
        TABLE(['', 'Batch', 'Real time', 'Streaming'], [
            ['When predictions are made', 'On a schedule, for many rows', 'Per request, on demand', 'Continuously, per event'],
            ['Typical latency', 'Minutes to hours, nobody waits', 'Milliseconds to a second', 'Seconds'],
            ['Freshness of inputs', 'As of the last run', 'As of the request', 'As of the event'],
            ['Infrastructure', 'A scheduled job and a table', 'A service that is always on', 'A queue plus consumers'],
            ['Failure impact', 'A late report; rerun the job', 'Users see errors immediately', 'A growing backlog'],
            ['Relative cost and complexity', 'Lowest', 'Medium', 'Highest'],
        ]),
        P('''Google's Rules of Machine Learning advise knowing the freshness requirements of your system, and this is
        where that advice bites. If a prediction is only used the next morning, a nightly batch job is simpler,
        cheaper and easier to rerun than any service, and it can use a heavier model because nobody is waiting. Reach
        for real time only when the input only exists at request time or the answer is needed immediately. Many
        successful systems mix the two: heavy features computed in batch, a light model scored online.'''),
        TIP('''If you are unsure, start with batch. A batch job that works is easy to turn into an API later, because
        the scoring function is the same; an API built prematurely brings uptime, scaling and security work you may not
        have needed.'''),

        H('Three decisions, worked through'),
        P('''It is easier to choose a serving style by working through real situations than by memorising a table.
        Consider three models a small company might build.'''),
        P('''A model forecasts how many kilograms of each fish species a market stall will sell tomorrow. The owner
        looks at the forecast before the morning auction. Nothing happens between the forecast and the decision except
        a night's sleep, so a batch job that runs at 4 a.m. and writes one row per species is the obvious choice. It can
        use a slow, accurate model, and if it fails the job is simply rerun before the auction.'''),
        P('''A model estimates the price of a used car while a seller types its details into a form. The input only
        exists once the seller has typed it, and the estimate is useless if it arrives after they leave the page. This
        has to be real time, which means a service that is always running, answers in well under a second and keeps
        working when many sellers use it at once.'''),
        P('''A model flags suspicious transactions in a payment system that processes a steady stream of events. A
        nightly batch is too late, because the money will be gone, but nobody is waiting on each event the way the car
        seller waits on the form. Scoring events continuously from a queue, with an alert when a score crosses a
        threshold, fits. Each of these decisions was made from how the prediction is used, not from the model.'''),

        H('A batch scoring job'),
        P('''A batch job reads the records to score, applies the saved pipeline, and writes the predictions with
        enough context to trace them. Two columns are not optional: the identifier of the record, so the prediction can
        be joined back, and the version of the model, so anyone reading the table months later knows which model made
        each number. A timestamp of the run completes the record.'''),
        CODE('python', '''
            import pandas as pd
            from datetime import datetime, timezone
            from sklearn.linear_model import LinearRegression

            model = LinearRegression().fit([[50], [100], [150]], [150, 260, 370])
            MODEL_VERSION = "price-2026-12-01-c4e7"

            def score_batch(frame, model, version):
                out = frame[["listing_id"]].copy()
                out["predicted_price"] = model.predict(frame[["area_m2"]].to_numpy()).round(1)
                out["model_version"] = version
                out["scored_at"] = datetime.now(timezone.utc).date().isoformat()
                return out

            listings = pd.DataFrame({"listing_id": [101, 102], "area_m2": [80, 120]})
            result = score_batch(listings, model, MODEL_VERSION)
            print(result.drop(columns="scored_at").to_string(index=False))
        ''', result='''
            listing_id  predicted_price         model_version
                   101            216.0 price-2026-12-01-c4e7
                   102            304.0 price-2026-12-01-c4e7
        ''', run=True),
        P('''In production the same function would read from and write to a database instead of a DataFrame in
        memory, and the job would be scheduled like the training pipeline in Module 3. Write the results to a new
        partition or a new table per run, then switch readers over, rather than updating rows in place, so that a
        failed run never leaves a half-scored table behind. That is the idempotency principle from the Production
        Pipelines course again.'''),

        H('Watching the batch job itself'),
        P('''A batch job fails differently from an API: nobody sees an error page, the table is simply stale or
        incomplete the next morning. Record, for every run, how many rows were read, how many were scored, how long it
        took and when it finished, and alert when the table is older than expected or the row count falls outside its
        usual range. The people reading the predictions should be able to see when they were produced, so they never
        act on yesterday's numbers believing they are today's.'''),

        H('How a model travels'),
        P('''Whatever the serving style, the trained model has to be written to a file in one place and read back in
        another. That step is called serialization, and the format you choose has consequences for security, for
        portability and for how long the file stays usable.'''),
        P('''Python's built-in pickle format, and joblib, which builds on it and is efficient for large NumPy arrays,
        can store almost any Python object, including a fitted scikit-learn pipeline. The price of that flexibility is
        that loading a pickle can execute arbitrary code. The Python documentation states plainly that the pickle
        module is not secure and that you should only unpickle data you trust. A model file is data that can run code
        on your server the moment it is loaded.'''),
        WARN('''Never load a pickle or joblib file that came from somewhere you do not control: a download, an upload
        from a user, a shared drive anyone can write to, an email attachment. Loading it is equivalent to running a
        program its author wrote. This applies to models you find online too.'''),
        P('''Two further limitations come from the same design. A pickled scikit-learn model is tied to the version
        of scikit-learn that saved it. Loading it with a different version may work, may produce different predictions
        or may fail, and scikit-learn warns with an InconsistentVersionWarning when the versions differ. And the file
        can only be loaded from Python with the same classes available, which makes it a poor format for sharing a
        model with a service written in another language.'''),

        P('''None of this means pickle is forbidden. Inside a pipeline you control end to end, where only your own
        training job writes model files and only your own service reads them, joblib is common and reasonable,
        provided the storage location is protected and the versions are pinned. The risk appears at trust
        boundaries: whenever a file crosses from someone else's control into yours, choose a format that cannot run
        code.'''),

        H('Safer formats'),
        P('''scikit-learn's model persistence guide describes the alternatives. skops is a format designed for
        scikit-learn models that does not execute arbitrary code on load: it only reconstructs types you explicitly
        trust, and it lets you inspect which types a file contains before loading it. As you saw in Module 2, recent
        MLflow versions use skops by default for scikit-learn models. ONNX converts a model into a standard
        computation graph that can be run without Python at all, which suits fast serving and other languages, at the
        cost of a conversion step that does not support every estimator.'''),
        CODE('python', '''
            from sklearn.linear_model import LogisticRegression
            from skops.io import dump, load, get_untrusted_types

            model = LogisticRegression().fit([[0.0], [1.0], [2.0], [3.0]], [0, 0, 1, 1])
            dump(model, "model.skops")

            unknown = get_untrusted_types(file="model.skops")
            print("types to review:", unknown)          # empty: only well-known types inside
            loaded = load("model.skops", trusted=unknown)
            print(loaded.predict([[2.5]]).tolist())
        ''', result='''
            types to review: []
            [1]
        ''', run=True),
        P('''get_untrusted_types lists any types in the file that skops does not trust by default. For a plain
        scikit-learn model the list is empty. If a file you received lists a type you do not recognise, do not pass it
        to trusted; find out what it is first. That review step is exactly the check pickle cannot offer.'''),
        TABLE(['Format', 'Runs code on load?', 'Tied to library version?', 'Use it when'], [
            ['pickle or joblib', 'Yes, arbitrary code', 'Yes', 'The file never leaves systems you control, and the versions are pinned'],
            ['skops', 'No, only trusted types', 'Partly; pin versions anyway', 'Sharing or storing scikit-learn models more safely'],
            ['ONNX', 'No; it is a computation graph', 'No, for the runtime', 'Serving from another language or needing fast, portable inference'],
        ]),

        H('What a released artefact contains'),
        P('''A model release is more than the model file. Everything the serving side needs to use the model
        correctly, and to check it is the right one, should travel together as one versioned bundle. If you use the
        MLflow registry from Module 2, much of this is stored for you; if not, a folder per release with these files
        does the same job.'''),
        TABLE(['Item', 'Why the serving side needs it'], [
            ['The fitted pipeline, preprocessing included', 'So inputs are transformed exactly as in training'],
            ['The model version and the Git commit', 'So every prediction can be traced'],
            ['The input schema: names, types and valid ranges', 'So the service can reject what the model cannot handle'],
            ['Library versions used in training', 'So the service can refuse a mismatched environment'],
            ['The SHA-256 hash of the model file', 'So the service can prove it loaded the released file'],
            ['Evaluation results and the release record', 'So anyone can see what the model was judged on'],
        ]),

        H('Verify before you load'),
        P('''Whichever format you use, the serving side should check that the file it is about to load is the file
        that was released. Record the SHA-256 hash of the artefact when it is published, alongside the model version,
        and have the service recompute the hash and refuse to start if it differs. This protects against a corrupted
        download, a half-written file and a file swapped by someone who should not have been able to.'''),
        CODE('python', '''
            import hashlib

            def sha256_file(path):
                with open(path, "rb") as f:
                    return hashlib.sha256(f.read()).hexdigest()

            def checked_path(path, expected_sha256):
                actual = sha256_file(path)
                if actual != expected_sha256:
                    raise RuntimeError(f"{path}: hash {actual[:12]} does not match the release {expected_sha256[:12]}")
                return path

            open("model.bin", "wb").write(b"pretend these are model bytes")
            released = sha256_file("model.bin")
            print("verified:", checked_path("model.bin", released))

            open("model.bin", "ab").write(b"!")            # the file changes after release
            try:
                checked_path("model.bin", released)
            except RuntimeError as error:
                print("refused:", str(error).split(":")[0])
        ''', result='''
            verified: model.bin
            refused: model.bin
        ''', run=True),
        P('''Store the library versions with the artefact too: at least the Python and scikit-learn versions it was
        trained with. The service can compare them with its own environment at start-up and log a clear warning or
        refuse to start, rather than serving quietly different predictions.'''),

        H('Common mistakes'),
        LIST(
            'Building a real-time API for predictions that are only read once a day.',
            'Writing batch predictions without the model version, so nobody can tell which model made them.',
            'Loading a pickle that was downloaded, uploaded or shared, which runs whatever code it contains.',
            'Training with one scikit-learn version and serving with another, and ignoring the InconsistentVersionWarning.',
            'Loading whatever file is at models/latest without checking it is the one that was released.',
        ),

        H('In practice'),
        P('''For every model you deploy, write down three decisions before writing code: batch or real time, and why;
        which serialization format, and who can write to the place the file is stored; and how the service will check
        the file before loading it. Most deployment failures and most model-related security problems trace back to one
        of those three decisions having been made by default instead of on purpose.'''),

        EX(
            id='ex1', title='Refuse a model trained with another version',
            description='Write the start-up check a service runs before it loads a model artefact.',
            instructions='''A release record stores the versions a model was trained with. Write
            version_problems(trained, serving) that takes two dictionaries mapping package names to version strings and
            returns a sorted list of messages "<package>: trained <a>, serving <b>" for every package whose versions
            differ, and "<package>: missing" for any package in trained that is absent from serving. Print the result for
            the two dictionaries in the starter code.''',
            starter='''
                trained = {"python": "3.12.8", "scikit-learn": "1.9.1", "numpy": "2.4.4"}
                serving = {"python": "3.12.8", "scikit-learn": "1.10.0"}

                def version_problems(trained, serving):
                    pass
            ''',
            solution='''
                trained = {"python": "3.12.8", "scikit-learn": "1.9.1", "numpy": "2.4.4"}
                serving = {"python": "3.12.8", "scikit-learn": "1.10.0"}

                def version_problems(trained, serving):
                    problems = []
                    for package, version in trained.items():
                        if package not in serving:
                            problems.append(f"{package}: missing")
                        elif serving[package] != version:
                            problems.append(f"{package}: trained {version}, serving {serving[package]}")
                    return sorted(problems)

                print(version_problems(trained, serving))
                # Why: a model loaded under a different scikit-learn version may predict
                # differently without any error, so the service should know before it serves.
            ''',
            expected="['numpy: missing', 'scikit-learn: trained 1.9.1, serving 1.10.0']",
            hint='''Loop over trained.items(). Check membership in serving first, then compare the versions, and sort
            the list of messages at the end.''',
            checks=['def version_problems(', 'not in serving', 'sorted('],
            explanation='Comparing every package the model was trained with catches both a different version and a package missing at serving time. A model loaded under another scikit-learn version may fail or, worse, predict slightly differently without any error, so the release refuses to start instead.',
        ),
        SUMMARY(
            'Batch inference is simplest and cheapest; use real time only when inputs exist only at request time or answers are needed immediately.',
            'Batch outputs record the record id, the model version and the run time, and are written idempotently.',
            'Loading a pickle or joblib file can execute arbitrary code, so only load files from sources you control.',
            'skops loads only trusted types and lets you review unknown ones; ONNX serves models without Python.',
            'Verify an artefact\'s hash and library versions at start-up before serving from it.',
        ),
    ],
)

L9 = lesson(
    'mo-l9', 'A prediction API with FastAPI', 'mo-m4',
    objectives=[
        'Describe what a REST prediction endpoint receives and returns',
        'Validate requests and responses with Pydantic models and field constraints',
        'Build a FastAPI service with a health endpoint and a prediction endpoint that loads the model once',
        'Return the model version with every prediction and handle invalid input with clear errors',
        'Test the API in-process with FastAPI\'s TestClient',
    ],
    prerequisites=[
        'Batch or real time, and saving models safely (the previous lesson)',
        'Python functions, classes and type hints',
    ],
    references=[
        ('fastapi-first-steps', 'Creating an app and a path operation; the interactive docs at /docs'),
        ('fastapi-body', 'Declaring a request body with Pydantic models'),
        ('fastapi-response-model', 'response_model and return types'),
        ('fastapi-testing', 'TestClient'),
        ('pydantic-models', 'BaseModel and validation'),
    ],
    blocks=[
        P('''When predictions are needed at request time, the model is usually put behind a small web service. Other
        programs send it input as JSON over HTTP and receive the prediction as JSON in return. This lesson builds that
        service with FastAPI, a free Python web framework built on standard type hints, and Pydantic, the validation
        library FastAPI uses to check every request and response. The result is small, fast to write and, with a few
        deliberate choices, robust enough to put in front of real users.'''),

        H('What a prediction API is'),
        P('''REST is a style of designing web APIs around resources and the standard HTTP methods. For a model, the
        design is usually simple: a POST request to a path such as /predict carries the input as a JSON body, and the
        response carries the prediction as JSON with a status code that says whether it worked. A GET request to
        /health lets the platform that runs the service check that it is alive. That is enough for most models.'''),
        TABLE(['Request', 'Purpose', 'Typical responses'], [
            ['GET /health', 'Is the service up, and which model is loaded?', '200 with the model version'],
            ['POST /predict', 'Score one record', '200 with a prediction; 422 if the input is invalid'],
            ['POST /predict/batch', 'Score a small list of records in one call', '200 with a list; 413 or 422 if it is too large or invalid'],
        ]),
        P('''Status codes are part of the contract. 200 means success. 422 means the request was understood but its
        content failed validation, for example a negative area, and FastAPI returns it automatically. 500 means the
        service itself failed and should never be the answer to bad input. Clients rely on the difference: a 422 should
        not be retried, a 503 might be.'''),

        H('Validating input with Pydantic'),
        P('''Most errors in a prediction service come from input it did not expect: a missing field, a string where a
        number should be, a value outside any range seen in training. Pydantic turns a class with type hints into a
        validator. Field adds constraints such as gt (greater than), ge (greater or equal) and le (less or equal). When
        a request does not match, FastAPI rejects it with a 422 response that names the offending field, before your
        code ever runs.'''),
        CODE('python', '''
            from fastapi import FastAPI
            from fastapi.testclient import TestClient
            from pydantic import BaseModel, Field

            class House(BaseModel):
                area_m2: float = Field(gt=10, le=2000, description="Living area in square metres")
                rooms: int = Field(ge=1, le=20)

            class Quote(BaseModel):
                price: float
                model_version: str

            app = FastAPI(title="House price service")

            @app.post("/predict", response_model=Quote)
            def predict(house: House) -> Quote:
                price = 2.4 * house.area_m2 + 10 * house.rooms     # stand-in for a real model
                return Quote(price=round(price, 1), model_version="demo-1")

            client = TestClient(app)
            ok = client.post("/predict", json={"area_m2": 100, "rooms": 3})
            print(ok.status_code, ok.json())
            bad = client.post("/predict", json={"area_m2": -5, "rooms": 3})
            print(bad.status_code, bad.json()["detail"][0]["loc"], bad.json()["detail"][0]["type"])
        ''', result='''
            200 {'price': 270.0, 'model_version': 'demo-1'}
            422 ['body', 'area_m2'] greater_than
        ''', run=True),
        P('''The ranges are a modelling decision, not just input hygiene. A model trained on flats between 20 and 400
        square metres has no basis for a prediction about a 5,000 square metre warehouse. Rejecting such input with a
        clear message is more honest than returning a confident number the model cannot support. Base the limits on
        the training data and on what is physically possible, and keep them next to the training code so they change
        together.'''),
        P('''The response model matters as much as the request model. response_model=Quote tells FastAPI to validate
        and filter what the function returns, so an internal field can never leak into the response by accident, and
        it documents the response shape for client developers. Including model_version in every response is the
        real-time equivalent of the version column in a batch table: whoever stores the prediction can always say
        which model made it.'''),

        H('Loading the model once'),
        P('''Loading a model takes time, sometimes seconds. Doing it inside the prediction function would repeat that
        cost on every request. Load it once when the service starts, verify it as in the previous lesson, and keep it
        in memory. The simplest correct pattern is to load it at module level, so it happens when the application is
        imported; FastAPI also offers a lifespan handler for start-up and shutdown work that needs more control.'''),
        CODE('python', '''
            # app/main.py: the structure of a real service
            import os
            from fastapi import FastAPI
            from pydantic import BaseModel, Field
            from skops.io import load, get_untrusted_types

            MODEL_PATH = os.environ.get("MODEL_PATH", "models/price-2026-12-01.skops")
            MODEL_VERSION = os.environ.get("MODEL_VERSION", "price-2026-12-01-c4e7")

            untrusted = get_untrusted_types(file=MODEL_PATH)
            if untrusted:
                raise RuntimeError(f"refusing to load unreviewed types: {untrusted}")
            model = load(MODEL_PATH)                      # once, at start-up

            app = FastAPI(title="House price service")

            class House(BaseModel):
                area_m2: float = Field(gt=10, le=2000)
                rooms: int = Field(ge=1, le=20)

            class Quote(BaseModel):
                price: float
                model_version: str

            @app.get("/health")
            def health():
                return {"status": "ok", "model_version": MODEL_VERSION}

            @app.post("/predict", response_model=Quote)
            def predict(house: House) -> Quote:
                row = [[house.area_m2, house.rooms]]
                return Quote(price=round(float(model.predict(row)[0]), 1), model_version=MODEL_VERSION)
        '''),
        P('''The model path and version come from environment variables, so the same code serves any release and the
        container in the next lesson can be configured without rebuilding it. The service refuses to start if the
        artefact contains types nobody reviewed, which turns a possible security incident into a failed deployment
        that is noticed immediately.'''),
        P('''To run it locally, install the framework with pip install "fastapi[standard]" and start the development
        server with fastapi dev app/main.py. Open http://127.0.0.1:8000/docs and FastAPI shows interactive
        documentation generated from your Pydantic models, where you can send test requests from the browser. For
        production, the documentation recommends fastapi run, which does not reload on file changes.'''),
        TIP('''Keep the prediction function boring: validate, transform with the saved pipeline, predict, return. Any
        business rule, such as rounding prices to the nearest thousand or refusing to quote above a limit, should be
        explicit, tested and logged, not hidden inside the model call.'''),

        H('Scoring several records in one call'),
        P('''Some clients need predictions for a handful of records at once, for example every item in a basket.
        Calling /predict once per item works but multiplies network overhead. A batch endpoint accepts a list, with a
        limit on its length so that one request cannot monopolise the service, and returns the predictions in the same
        order. Pydantic validates every element of the list with the same rules as a single request.'''),
        CODE('python', '''
            from fastapi import FastAPI
            from fastapi.testclient import TestClient
            from pydantic import BaseModel, Field

            class House(BaseModel):
                area_m2: float = Field(gt=10, le=2000)
                rooms: int = Field(ge=1, le=20)

            class Batch(BaseModel):
                houses: list[House] = Field(min_length=1, max_length=100)

            app = FastAPI()

            @app.post("/predict/batch")
            def predict_batch(batch: Batch):
                prices = [round(2.4 * h.area_m2 + 10 * h.rooms, 1) for h in batch.houses]
                return {"prices": prices, "model_version": "demo-1"}

            client = TestClient(app)
            body = {"houses": [{"area_m2": 80, "rooms": 2}, {"area_m2": 120, "rooms": 4}]}
            print(client.post("/predict/batch", json=body).json())
            print(client.post("/predict/batch", json={"houses": []}).status_code)
        ''', result='''
            {'prices': [212.0, 328.0], 'model_version': 'demo-1'}
            422
        ''', run=True),
        P('''In a real service, pass the whole list to the model's predict at once instead of looping, because
        scikit-learn models are much faster on one array of rows than on many single rows. The limit of 100 is an
        example; choose it by measuring how long the largest allowed batch takes.'''),

        H('Logging every prediction'),
        P('''Monitoring, the subject of Module 6, depends on a record of what the model was asked and what it
        answered. Log one structured line per prediction with the request time, the model version, the validated
        input features, the prediction and how long it took. Structured means machine-readable, typically JSON, so the
        lines can be loaded into a table later and compared with the training data.'''),
        P('''Be deliberate about what goes into that log. Inputs may include personal data, and a log file is read by
        more people, kept longer and copied to more places than the database the data came from. Log only the
        features the model uses, never names, contact details or free text the model does not need, and decide how
        long the logs are kept before the service goes live. Module 7 covers privacy in more depth; the habit starts
        with the first log line you write.'''),
        TIP('''Give each request an identifier, return it in a response header and include it in the log line. When a
        client reports a strange prediction, the identifier lets you find the exact input and model version in
        seconds.'''),

        H('Timeouts and slow clients'),
        P('''Decide how long a prediction may take and enforce it. A client waiting on your service usually has its
        own timeout; if your service regularly takes longer, the client gives up while your server keeps working on an
        answer nobody will read. Measure the time of each prediction, include it in the log line, and alert when the
        slowest requests, not only the average, get close to the limit. Slow outliers are often the first sign of an
        input the model handles badly.'''),

        H('Protecting a public endpoint'),
        P('''A service reachable from the internet will receive requests you did not plan for. Three protections
        cover most of the risk. Require authentication, for example an API key sent in a header and checked against a
        value read from an environment variable, so only known clients can use the model. Limit the request rate per
        client, either in the service or in the platform in front of it, so one client or one bug cannot exhaust it.
        And serve only over HTTPS, which managed platforms and reverse proxies usually handle for you.'''),
        P('''Be careful with what errors reveal. FastAPI's validation messages name fields and constraints, which is
        helpful to legitimate clients and harmless. Stack traces, file paths and library versions are not harmless:
        catch unexpected exceptions, log the details on the server and return a short generic message with the
        request identifier instead.'''),

        H('Concurrency in one paragraph'),
        P('''FastAPI can run endpoint functions declared with def in a thread pool, so a slow prediction does not
        block other requests, and functions declared with async def on an event loop, which suits endpoints that wait
        on the network. CPU-heavy model inference is usually best left as a plain def function. To use more than one
        processor core, run several worker processes or, more commonly, several containers behind a load balancer.
        Measure before optimising: for most tabular models, validation and network time dominate, not the model.'''),

        H('Testing the service'),
        P('''FastAPI's TestClient calls the application in-process, without starting a server or opening a network
        port, which makes API tests as fast as ordinary unit tests. The example earlier in this lesson already used it.
        In a project, the tests live in a tests folder and run with pytest. Test the contract rather than the exact
        numbers: valid input returns 200 with every response field, each kind of invalid input returns 422, the health
        endpoint reports the expected model version.'''),
        CODE('python', '''
            # tests/test_api.py
            from fastapi.testclient import TestClient
            from app.main import app

            client = TestClient(app)

            def test_health_reports_model_version():
                body = client.get("/health").json()
                assert body["status"] == "ok"
                assert body["model_version"]

            def test_valid_request_returns_a_price():
                r = client.post("/predict", json={"area_m2": 100, "rooms": 3})
                assert r.status_code == 200
                assert set(r.json()) == {"price", "model_version"}

            def test_negative_area_is_rejected():
                r = client.post("/predict", json={"area_m2": -5, "rooms": 3})
                assert r.status_code == 422
        '''),

        H('Designing for the clients you will have'),
        P('''A prediction API is a promise to other developers, and changing it breaks their code. A few decisions
        made early save painful migrations later. Version the API path, for example /v1/predict, so a future
        incompatible change can live at /v2 while old clients keep working. Add fields to responses rather than
        renaming or removing them. Limit the size of batch requests so one client cannot exhaust the service. And
        write down what each field means, including units, in the field descriptions, because FastAPI puts them
        straight into the generated documentation.'''),
        P('''Think about failure from the client's side too. If the model cannot produce a prediction, a clear error
        with a status code the client can act on is better than a default value that looks real. Module 7 returns to
        fallbacks; for now, the rule is that the API never returns a number it would not stand behind.'''),

        H('Common mistakes'),
        LIST(
            'Loading the model inside the prediction function, so every request pays the loading cost.',
            'Accepting any JSON with a dictionary parameter instead of a Pydantic model, which removes validation and documentation.',
            'Returning 500 for invalid input, which tells clients the server is broken when the request was.',
            'Omitting the model version from responses, so stored predictions cannot be traced.',
            'Hard-coding the model path, which forces a code change for every model release.',
            'Testing against a server started by hand instead of with TestClient, so tests are slow and depend on the machine.',
        ),

        H('In practice'),
        P('''Write the request and response models first, from the training data's columns and ranges, before any
        endpoint code. Then write the three tests above and watch them fail. Then write the endpoints until they pass.
        Starting from the contract keeps the service honest about what the model can and cannot handle, and the tests
        you wrote first become the safety net for every later change.'''),

        EX(
            id='ex1', title='Describe a request with Pydantic',
            description='Write the validation model for a churn prediction endpoint.',
            instructions='''Write a Pydantic model Customer with three fields: tenure_months, an int that must be
            between 0 and 600 inclusive; monthly_spend, a float that must be greater than or equal to 0; and plan, a
            str. Then validate the two inputs in the starter code with Customer.model_validate inside try/except
            ValidationError, printing the tenure_months of the valid one and, for the invalid one, the name of the first
            field that failed (error.errors()[0]["loc"][0]).''',
            starter='''
                from pydantic import BaseModel, Field, ValidationError

                good = {"tenure_months": 14, "monthly_spend": 32.5, "plan": "basic"}
                bad = {"tenure_months": 14, "monthly_spend": -3, "plan": "basic"}
            ''',
            solution='''
                from pydantic import BaseModel, Field, ValidationError

                good = {"tenure_months": 14, "monthly_spend": 32.5, "plan": "basic"}
                bad = {"tenure_months": 14, "monthly_spend": -3, "plan": "basic"}

                class Customer(BaseModel):
                    tenure_months: int = Field(ge=0, le=600)
                    monthly_spend: float = Field(ge=0)
                    plan: str

                print(Customer.model_validate(good).tenure_months)
                try:
                    Customer.model_validate(bad)
                except ValidationError as error:
                    print(error.errors()[0]["loc"][0])
                # Why: the constraint lives in the model, so FastAPI would reject this
                # request with a 422 naming monthly_spend before any prediction code runs.
            ''',
            expected='''
                14
                monthly_spend
            ''',
            hint='''Use Field(ge=0, le=600) for the tenure and Field(ge=0) for the spend. model_validate raises
            ValidationError, whose errors() method returns a list of dictionaries with a "loc" key.''',
            checks=['class Customer(BaseModel)', 'Field(ge=0', 'model_validate('],
            explanation='Field(ge=0, le=600) and Field(ge=0) put the business rules into the type. model_validate checks the whole input before any model code runs, and the ValidationError names the offending field, monthly_spend, which the API can return to the caller as a clear 422 error.',
        ),
        SUMMARY(
            'A prediction API usually needs GET /health and POST /predict, with JSON in and out and meaningful status codes.',
            'Pydantic models with Field constraints validate every request; invalid input gets a 422 before your code runs.',
            'response_model validates and documents the output; every response includes the model version.',
            'Load and verify the model once at start-up, with its path and version from environment variables.',
            'TestClient tests the API in-process; test the contract: valid input, each kind of invalid input and health.',
        ),
    ],
)

L10 = lesson(
    'mo-l10', 'Containers with Docker, and choosing where to run them', 'mo-m4',
    objectives=[
        'Explain what a container image and a container are, and what problem they solve',
        'Write a Dockerfile for a FastAPI model service that runs as a non-root user',
        'Order Dockerfile instructions so rebuilds reuse cached layers',
        'Build, run and check a container locally, passing configuration through environment variables',
        'Compare common deployment targets by cost, effort and fit for a student or small team',
    ],
    prerequisites=[
        'A prediction API with FastAPI (the previous lesson)',
        'Docker Desktop or Docker Engine installed (free for personal and educational use; check the current terms for your situation)',
    ],
    references=[
        ('docker-container', 'What a container is'),
        ('dockerfile-ref', 'FROM, WORKDIR, COPY, RUN, USER, EXPOSE, CMD'),
        ('docker-best-practices', 'Build cache, .dockerignore, small base images, non-root users'),
        ('fastapi-docker', 'Building a Docker image for FastAPI; fastapi run'),
        ('docker-compose', 'Defining multi-container applications'),
    ],
    blocks=[
        P('''Your API runs on your laptop because your laptop has the right Python, the right packages and the model
        file in the right place. Another machine has none of that by default. Containers solve this by packaging the
        application together with everything it needs to run into one image, which behaves the same on your laptop, a
        colleague's laptop and a server. This lesson packages the FastAPI service from the previous lesson and then
        looks at where such a container can run.'''),
        WARN('''The Dockerfile and commands in this lesson follow the Docker and FastAPI documentation, but they were
        not executed while this lesson was written, because the authoring environment has no Docker engine. Run them
        yourself as part of the practice at the end; if a command behaves differently on your system, the official
        documentation linked in the references is the authority.'''),

        H('Images and containers'),
        P('''A container image is a read-only package: a minimal filesystem with an operating system layer, your
        runtime, your dependencies and your code, plus a default command to run. A container is a running instance of
        an image, isolated from other processes on the machine with its own filesystem view, network and process
        space. You build an image once and can run many containers from it. Docker's documentation compares this to a
        class and its objects, which is a fair analogy for a Python programmer.'''),
        P('''Containers are not virtual machines. They share the host's operating system kernel, which makes them
        start in seconds and use far less memory than a virtual machine. They still isolate the application well
        enough that "it works in the container" means it works the same everywhere the container runs, which is the
        property deployment needs.'''),
        TABLE(['Term', 'Meaning'], [
            ['Dockerfile', 'A text file of instructions that builds an image'],
            ['Image', 'The built, read-only package, identified by a name and a tag such as price-api:2026-12-01'],
            ['Container', 'A running instance of an image'],
            ['Registry', 'A store for images, such as Docker Hub or GitHub Container Registry'],
            ['Layer', 'The result of one instruction; unchanged layers are reused from the cache'],
        ]),

        H('A Dockerfile for the model service'),
        P('''Assume the project from the previous lesson: an app folder with main.py, a models folder with the
        released skops file, and a requirements.txt with pinned versions that includes fastapi[standard] and the
        libraries the model needs.'''),
        CODE('dockerfile', '''
            # a small official Python base image, pinned to a minor version
            FROM python:3.12-slim

            # Python settings for containers: no .pyc files, unbuffered logs
            ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

            WORKDIR /srv

            # dependencies first: this layer is rebuilt only when requirements change
            COPY requirements.txt .
            RUN pip install --no-cache-dir -r requirements.txt

            # then the code and the released model
            COPY app ./app
            COPY models ./models

            # run as an unprivileged user, not root
            RUN useradd --create-home appuser
            USER appuser

            ENV MODEL_PATH=models/price-2026-12-01.skops MODEL_VERSION=price-2026-12-01-c4e7
            EXPOSE 8000
            CMD ["fastapi", "run", "app/main.py", "--host", "0.0.0.0", "--port", "8000"]
        '''),
        P('''Read it from top to bottom. FROM chooses the base image; the slim variant leaves out tools a service does
        not need, which makes the image smaller and reduces what an attacker could use. WORKDIR sets the folder later
        instructions run in. COPY puts files into the image and RUN executes a command while building. USER switches to
        an unprivileged account so that a compromised service does not run as root. EXPOSE documents the port, and CMD
        is what runs when a container starts. The --host 0.0.0.0 option makes the server listen on every network
        interface inside the container, which is necessary for it to be reachable from outside.'''),

        H('Why the order of instructions matters'),
        P('''Docker builds an image one instruction at a time and caches each resulting layer. When you rebuild, it
        reuses cached layers until it reaches the first instruction whose inputs changed, and rebuilds everything from
        there. Copying requirements.txt and installing dependencies before copying the code means an ordinary code
        change only rebuilds the last few layers, in seconds, instead of reinstalling every package. Docker's building
        best practices put it as: order your layers from the least to the most frequently changed.'''),
        P('''A .dockerignore file keeps files out of the build context, the set of files sent to Docker when you
        build. Exclude the virtual environment, Git history, data, tracking files and secrets. This makes builds faster
        and, more importantly, prevents a .env file or a dataset from being copied into an image that may later be
        shared.'''),
        CODE('text', '''
            # .dockerignore
            .venv
            .git
            data
            mlruns
            mlflow.db
            .env
            __pycache__
            tests
        '''),
        WARN('''Never put secrets in a Dockerfile with ENV or COPY. Anyone who can pull the image can read every layer,
        including layers you later "delete" a file from. Pass secrets at run time through environment variables or the
        platform's secret store.'''),

        H('Build, run, check'),
        CODE('bash', '''
            docker build -t price-api:2026-12-01 .
            docker run --rm -p 8000:8000 --name price-api price-api:2026-12-01

            # in a second terminal
            curl http://127.0.0.1:8000/health
            curl -X POST http://127.0.0.1:8000/predict \\
                 -H "Content-Type: application/json" \\
                 -d '{"area_m2": 100, "rooms": 3}'
        '''),
        P('''-t names and tags the image. --rm removes the container when it stops. -p 8000:8000 maps port 8000 on
        your machine to port 8000 in the container, which is how the curl commands reach it. Tag images with the model
        version or a date rather than only latest, so a deployment always names exactly what it runs and a rollback is
        a matter of running the previous tag.'''),
        P('''To serve a different model without rebuilding, pass different environment variables at run time and
        mount the model folder: docker run -e MODEL_PATH=... -e MODEL_VERSION=... -v ./models:/srv/models:ro. The
        :ro suffix mounts the folder read-only, so the service cannot modify the artefacts it serves. Whether to bake
        the model into the image or mount it is a trade-off: baked in, the image is a complete, immutable release;
        mounted, you can change models without building images. Many teams bake it in for exactly the immutability.'''),
        TIP('''When the service needs other containers, such as a database for predictions or an MLflow server,
        Docker Compose describes them all in one compose.yaml and starts them together with docker compose up. It is
        the simplest way to reproduce a small production setup on one machine.'''),

        H('Health checks and graceful starts'),
        P('''A platform that runs containers needs to know whether each one is ready to receive traffic and whether
        it is still healthy. The /health endpoint from the previous lesson exists for exactly this. Most platforms
        let you configure an HTTP check against it; Docker itself supports a HEALTHCHECK instruction in the Dockerfile
        that runs a command periodically and marks the container unhealthy if it fails.'''),
        P('''Make the health endpoint honest. It should succeed only when the model has been loaded and verified, so
        a container that failed to load its model is never sent traffic. Some teams distinguish a liveness check, "is
        the process running?", from a readiness check, "can it answer predictions right now?". For a single model
        service, one endpoint that reports the loaded model version is usually enough.'''),
        P('''Starting and stopping matter too. When a new version is deployed, the platform starts the new containers,
        waits for them to pass their health checks, moves traffic over and then stops the old ones. A service that
        loads its model at start-up, as in the previous lesson, fits this pattern naturally: it is not healthy until it
        can serve, so it never receives a request it cannot answer.'''),

        H('Keeping images secure over time'),
        P('''An image is a snapshot, and snapshots age. The base image and every installed package receive security
        fixes after you build, and your image does not get them until you rebuild. Rebuild regularly, not only when
        your code changes, and pin the base image to a minor version such as python:3.12-slim so rebuilds pick up
        patch releases without jumping to a new Python. Image scanning tools, including ones built into Docker and into
        most registries, list known vulnerabilities in an image; run one before a release and treat serious findings
        as bugs.'''),
        P('''Keep the image small for the same reason. Every package in the image is something that might need
        patching and something an attacker might use. The slim base image, installing only what requirements.txt
        lists, cleaning pip's cache with --no-cache-dir and excluding tests and data with .dockerignore all reduce the
        attack surface as well as the download size.'''),

        H('Where to run the container'),
        P('''A container image runs anywhere a container runtime exists, which gives you many options. They differ in
        how much you manage yourself and in how costs behave. Free tiers change often, so check the provider's current
        terms before relying on one, and set spending limits on any account linked to a payment card.'''),
        TABLE(['Option', 'You manage', 'Good for', 'Watch out for'], [
            ['Your own machine or a classroom server', 'Everything', 'Learning, demos, portfolio projects', 'Not reachable or not reliable for real users'],
            ['A single virtual machine', 'The OS, Docker, updates, security', 'Small services with steady traffic', 'Patching and monitoring are your job'],
            ['A managed container platform', 'The image and its settings', 'Services that need little operations work', 'Per-request or per-instance pricing; cold starts'],
            ['Kubernetes', 'A cluster and many concepts', 'Many services and teams at scale', 'Far more complexity than one model needs'],
        ]),
        P('''For a student or a small team, running the container locally and on one small machine teaches every
        concept that matters, and a managed container platform is a reasonable next step. Kubernetes solves problems of
        scale you probably do not have yet. The skills transfer either way, because they all start from the same
        image.'''),

        P('''Keep build and run separate in your head as well. Building is done once per release, ideally by an
        automated workflow as in the next module; running happens wherever and as often as needed, with configuration
        supplied by the environment. When the two are mixed, for example by installing packages when a container
        starts, every start becomes a new, untested build.'''),

        H('The image as the unit of release'),
        P('''Once the service is containerized, the image becomes the thing you release, test and roll back. The
        same tag that passed the tests is the one that is deployed, byte for byte, and returning to the previous
        release means running the previous tag. Record the image tag with the model version in the release record, so
        the chain from a prediction to its code, data and runtime is complete.'''),

        H('Common mistakes'),
        LIST(
            'Copying the whole project before installing dependencies, so every code change reinstalls every package.',
            'Running the service as root inside the container.',
            'Shipping secrets, data or the .venv folder into the image because there is no .dockerignore.',
            'Using only the latest tag, so nobody knows which version is running and rollback is guesswork.',
            'Binding the server to 127.0.0.1 inside the container, which makes it unreachable from outside.',
        ),

        H('In practice'),
        P('''Containerize the smallest working version of your service first, before adding features. Check the image
        size with docker image ls and look for anything that should not be there. Run the container, call /health and
        /predict, stop it, change one line of code, and rebuild to watch the cache do its job. Those few minutes give
        you a deployment artefact you can run anywhere, and the confidence that comes from having seen every step
        work.'''),

        EX(
            id='ex1', title='Find unpinned requirements',
            description='Write the check that stops an image being built from loose dependency versions.',
            instructions='''Write unpinned(text) that takes the contents of a requirements file and returns a sorted
            list of the package names on lines that do not pin an exact version with ==. Ignore blank lines and lines
            starting with #. For a line such as fastapi[standard]>=0.115, report the name before any [ or comparison
            sign, here fastapi. Print unpinned(REQUIREMENTS) for the text in the starter code.''',
            starter='''
                REQUIREMENTS = """
                # runtime
                fastapi[standard]>=0.115
                scikit-learn==1.9.1
                skops
                numpy==2.4.4

                pydantic<3
                """

                def unpinned(text):
                    pass
            ''',
            solution='''
                import re

                REQUIREMENTS = """
                # runtime
                fastapi[standard]>=0.115
                scikit-learn==1.9.1
                skops
                numpy==2.4.4

                pydantic<3
                """

                def unpinned(text):
                    loose = []
                    for line in text.splitlines():
                        line = line.strip()
                        if not line or line.startswith("#"):
                            continue
                        if "==" not in line:
                            loose.append(re.split(r"[\\[<>=!~ ]", line, maxsplit=1)[0])
                    return sorted(loose)

                print(unpinned(REQUIREMENTS))
                # Why: a loose line installs whatever is newest on build day, so two images
                # built a week apart can contain different libraries.
            ''',
            expected="['fastapi', 'pydantic', 'skops']",
            hint='''Strip each line, skip empty lines and comments, keep lines without "==", and take the part before
            the first [, <, >, =, ! or ~ with re.split.''',
            checks=['def unpinned(', 'startswith("#")', '"==" not in'],
            explanation='A line without == lets pip install whatever version is newest on the day, so two builds of the same code can differ. Splitting at the first bracket, comparison sign or space extracts the package name from forms such as fastapi[standard]>=0.115 and pydantic<3.',
        ),
        PRACTICE(
            id='p-mo-l10', title='Ship your service in a container',
            description='Package the API you wrote in the previous lesson and run it the way a server would.',
            instructions='You need Docker installed and the FastAPI project from the previous practice.',
            items=[
                'Add the Dockerfile and .dockerignore from this lesson to your project and adjust the paths and versions.',
                'Build with docker build -t <your-name>-api:<date> . and note how long it takes.',
                'Run it with docker run --rm -p 8000:8000 and call /health and /predict with curl or the /docs page.',
                'Change one line in app/main.py and rebuild; confirm that the dependency layer was reused from the cache.',
                'Run docker exec <container> whoami and confirm the service is not running as root.',
                'Check the image size with docker image ls and look for anything that should not be inside.',
            ],
        ),
        SUMMARY(
            'An image packages the runtime, dependencies, code and model; a container is a running instance of it.',
            'A good Dockerfile uses a slim pinned base image, installs dependencies before copying code, and runs as a non-root user.',
            'Order layers from least to most frequently changed, and use .dockerignore to keep secrets, data and environments out.',
            'Tag images with a version, pass configuration and secrets at run time, and map ports with -p.',
            'Run locally or on one small machine first; managed platforms and Kubernetes trade money or complexity for less operations work.',
        ),
    ],
)

QUIZ = quiz('mo-m4-quiz', 'Module 4 quiz: Model deployment', 'mo-m4', [
    Q('scenario', 'A sales team reads a churn score for every customer each Monday morning. Which serving style fits best?',
      ['A real-time API scaled to handle every customer at once', 'A weekly batch job that writes scores with the model version to a table', 'A streaming pipeline that scores every click', 'Scoring by hand in a notebook every Monday'],
      1, 'The predictions are consumed once a week, so a scheduled batch job is simplest, cheapest and easiest to rerun. Real time and streaming add infrastructure without benefit here.',
      ('google-rules-ml', 'Rule #8: Know the freshness requirements of your system')),
    Q('true-false', 'True or false: loading a pickle or joblib file can execute arbitrary code, so it is only safe for files from sources you trust.',
      ['True', 'False'],
      0, 'True. The Python documentation warns that pickle is not secure; a model file can run code the moment it is loaded.',
      ('py-pickle', 'Warning: the pickle module is not secure')),
    Q('code-output', 'What status code does this request receive?',
      ['200', '400', '422', '500'],
      2, 'The body fails the Field constraint gt=10, so FastAPI rejects it with 422 Unprocessable Content and names the field, before predict runs.',
      ('fastapi-body', 'Request body validation'),
      code='''
          class House(BaseModel):
              area_m2: float = Field(gt=10, le=2000)
              rooms: int = Field(ge=1, le=20)

          @app.post("/predict")
          def predict(house: House): ...

          client.post("/predict", json={"area_m2": 4, "rooms": 2}).status_code
      '''),
    Q('find-the-bug', 'Every small code change makes this image rebuild take several minutes. Why?',
      ['python:3.12-slim is too large', 'The whole project is copied before dependencies are installed, so any code change invalidates the pip install layer', 'EXPOSE is missing', 'WORKDIR must come first'],
      1, 'Docker reuses cached layers until the first instruction whose inputs changed. Copying requirements.txt and installing dependencies before copying the code keeps the slow layer cached across code changes.',
      ('docker-best-practices', 'Leverage the build cache; order layers'),
      code='''
          FROM python:3.12-slim
          WORKDIR /srv
          COPY . .
          RUN pip install --no-cache-dir -r requirements.txt
          CMD ["fastapi", "run", "app/main.py", "--port", "8000"]
      '''),
    Q('mcq', 'Why should a prediction API load the model at start-up rather than inside the prediction function?',
      ['FastAPI forbids file access inside endpoints', 'Loading is slow, so doing it per request adds that delay to every prediction', 'Models can only be loaded once per process', 'It makes the model more accurate'],
      1, 'Loading and verifying a model can take seconds. Doing it once at start-up keeps each request fast and lets the service refuse to start if the artefact is wrong.',
      ('fastapi-first-steps', 'Creating the application')),
    Q('scenario', 'A colleague wants to put the production database password in the Dockerfile with ENV so the container "just works". What do you advise?',
      ['Fine, as long as the image is private', 'Use COPY to add a .env file instead', 'Pass the secret at run time through an environment variable or the platform\'s secret store; never bake it into an image', 'Encode the password in base64 first'],
      2, 'Every layer of an image can be read by anyone who can pull it, including layers where a file was later deleted. Secrets belong to the runtime, not the image.',
      ('docker-best-practices', 'Secrets and build context')),
], minutes=12)

LESSONS = [L8, L9, L10]
