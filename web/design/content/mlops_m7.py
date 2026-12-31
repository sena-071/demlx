from dsl import *

M = ('mo-m7', 'Reliability, Security and Responsible ML')

L15 = lesson(
    'mo-l15', 'Failure handling, fallbacks and graceful degradation', 'mo-m7',
    objectives=[
        'List the ways a model service fails, from bad input to unavailable dependencies',
        'Design a fallback order for when the model cannot answer, and keep every fallback honest',
        'Retry transient failures with exponential backoff, and know which failures must not be retried',
        'Let a model abstain when it is unsure and send the case to a person',
        'Protect a service from a failing dependency with timeouts and a simple circuit breaker',
    ],
    prerequisites=[
        'Module 4 to Module 6 of this course',
        'Python exceptions: try, except, raise',
    ],
    references=[
        ('google-rules-ml', 'Rule #10: Watch for silent failures'),
        ('hidden-debt', 'Configuration debt; dealing with changes in the external world'),
        ('sklearn-calibration', 'Probability calibration: why predict_proba needs checking before thresholds'),
        ('fastapi-first-steps', 'Path operations and responses'),
        ('fowler-circuit', 'The circuit breaker pattern'),
    ],
    blocks=[
        P('''Every system fails sometimes. A database is slow, a network call times out, an upstream pipeline sends a
        value nobody expected, a new model version has a bug that tests missed. Reliable systems are not the ones that
        never fail; they are the ones that fail in a controlled, visible and recoverable way. This lesson is about
        deciding in advance what your model service does when something goes wrong, so that the answer is never "it
        returned a confident number that was nonsense".'''),

        H('How a model service fails'),
        P('''It is worth listing the failure modes explicitly, because each needs a different response. Some are
        caused by the request, some by the service, some by things the service depends on, and some by the model
        itself. The last group is the hardest because it produces no error at all.'''),
        TABLE(['Failure', 'Example', 'Visible as an error?', 'Right response'], [
            ['Invalid input', 'A negative area, a missing field', 'Yes, if validated', 'Reject with 422 and a clear message; never guess'],
            ['Unusual but valid input', 'A 900 m2 villa when training stopped at 400 m2', 'No', 'Flag it, abstain or use a fallback; log it'],
            ['Dependency unavailable', 'The feature store or database times out', 'Yes', 'Time out quickly; retry if transient; fall back'],
            ['Model artefact problem', 'Wrong file, wrong library version', 'At start-up, if checked', 'Refuse to start; keep the previous version serving'],
            ['Overload', 'Traffic ten times normal', 'Yes, as latency then errors', 'Limit rates; scale out; shed low-priority work'],
            ['Silent model failure', 'Drift, a pipeline bug, a bad release', 'No', 'Monitoring, staged releases, rollback'],
        ]),
        P('''The first and fourth rows were handled in Module 4 with Pydantic validation and artefact checks at
        start-up. The last row was Module 6. This lesson concentrates on the middle: the cases where the service is
        running but cannot, or should not, give its normal answer.'''),

        H('Fallbacks: what to answer when the model cannot'),
        P('''A fallback is a planned alternative answer. The important word is planned: the fallback is designed,
        tested and documented before it is needed, and the response says which answer was given. Common fallbacks, in
        rough order of preference, are the previous model version, a simpler model that needs fewer inputs, a business
        rule or a historical average, and finally an honest "no prediction available".'''),
        TABLE(['Fallback', 'When it fits', 'Risk'], [
            ['Previous model version', 'The new version fails or misbehaves', 'Low, if the previous version is still loaded'],
            ['Simpler model on fewer features', 'A feature is unavailable', 'Lower quality; must be evaluated like any model'],
            ['Rule or historical average', 'The model cannot run at all', 'Can be badly wrong for unusual cases'],
            ['No prediction, clearly stated', 'Nothing trustworthy is available', 'The client must handle it, which is the point'],
        ]),
        CODE('python', '''
            def predict_with_fallback(row, primary, fallback):
                try:
                    return {"value": primary(row), "source": "primary"}
                except Exception as error:            # in a real service: log error with the request id
                    reason = type(error).__name__
                try:
                    return {"value": fallback(row), "source": "fallback", "reason": reason}
                except Exception:
                    return {"value": None, "source": "none", "reason": reason}

            def model(row):
                return round(2.4 * row["area_m2"] + 10 * row["rooms"], 1)

            def district_average(row):
                return {"ksar": 260.0, "tevragh-zeina": 410.0}[row["district"]]

            print(predict_with_fallback({"area_m2": 100, "rooms": 3, "district": "ksar"}, model, district_average))
            print(predict_with_fallback({"rooms": 3, "district": "ksar"}, model, district_average))
            print(predict_with_fallback({"rooms": 3, "district": "unknown"}, model, district_average))
        ''', result='''
            {'value': 270.0, 'source': 'primary'}
            {'value': 260.0, 'source': 'fallback', 'reason': 'KeyError'}
            {'value': None, 'source': 'none', 'reason': 'KeyError'}
        ''', run=True),
        P('''Every response says where its number came from. A client that stores the prediction stores the source
        too, monitoring can count how often each fallback is used, and nobody mistakes a district average for a model
        estimate. A sudden rise in fallback use is itself a monitoring signal worth an alert: it usually means an
        upstream feature has disappeared.'''),
        WARN('''A fallback that silently returns a plausible default is worse than an error. If a price service
        returns the average price whenever anything goes wrong and does not say so, every failure becomes a
        confident wrong answer that nobody investigates. Fallbacks must be visible in the response and in the logs.'''),

        H('Retrying transient failures'),
        P('''Some failures are transient: a network blip, a database briefly overloaded, a service restarting. Trying
        again a moment later often succeeds. Others are permanent: a missing column, invalid input, a bug. Retrying a
        permanent failure only wastes time and load, so retry only errors you know to be transient, such as connection
        errors and timeouts, and never validation errors.'''),
        P('''Wait longer between each attempt, typically doubling the delay, which is called exponential backoff, and
        give up after a small number of attempts. If many clients retry at exactly the same moments, they hit the
        recovering service together; adding a small random amount to each delay, called jitter, spreads them out. The
        example below passes the sleep function in as a parameter so that it can be tested without actually waiting,
        a useful trick for any code that involves time.'''),
        CODE('python', '''
            import time

            def call_with_retries(fn, attempts=3, base_delay=0.5, sleep=time.sleep):
                for attempt in range(1, attempts + 1):
                    try:
                        return fn()
                    except ConnectionError:            # transient: worth another try
                        if attempt == attempts:
                            raise
                        sleep(base_delay * 2 ** (attempt - 1))

            calls = {"n": 0}
            def flaky_feature_store():
                calls["n"] += 1
                if calls["n"] < 3:
                    raise ConnectionError("feature store busy")
                return {"avg_price_district": 260.0}

            waits = []
            print(call_with_retries(flaky_feature_store, sleep=waits.append))
            print("waited:", waits, "attempts:", calls["n"])
        ''', result='''
            {'avg_price_district': 260.0}
            waited: [0.5, 1.0] attempts: 3
        ''', run=True),
        P('''Retries multiply load on a dependency that may already be struggling, and they add latency for the
        client. Keep the total time spent retrying within the request's time budget: if the client gives up after one
        second, three retries with a two-second wait are pointless. For a real-time prediction, one quick retry is
        often the most you can afford; batch jobs can retry more patiently.'''),

        H('Retries and duplicate work'),
        P('''Retrying is only safe when doing the same thing twice has the same effect as doing it once, the property
        called idempotency in the Production Pipelines course. Reading a feature or computing a prediction is
        naturally idempotent. Writing is not: a batch job that appends predictions and is retried after a timeout may
        write them twice, because the first attempt may have succeeded just before the connection dropped. Make writes
        idempotent with a unique key per record and run, so a repeated write replaces rather than duplicates, or write
        each run to its own partition and switch readers over at the end.'''),
        P('''The same applies to clients calling your API. If a client retries a prediction request, the service
        answers twice, which is harmless. If the request also triggers an action, such as sending an offer to a
        customer, a retry could send it twice. Separate the prediction from the action, and let the system that acts
        check whether it has already acted on that request identifier.'''),

        H('Timeouts and circuit breakers'),
        P('''Every call to something outside the service, a database, a feature store, another API, needs a timeout.
        Without one, a slow dependency makes your service slow, requests pile up waiting, and a problem in one system
        spreads to every system that calls it. Most client libraries accept a timeout argument; set it to a value you
        have measured, not the library default, which is sometimes infinite.'''),
        P('''A circuit breaker goes one step further. After a number of consecutive failures, it stops calling the
        dependency for a while and goes straight to the fallback, giving the dependency time to recover instead of
        hammering it. After a pause it lets one call through to test whether the dependency is back. The name comes
        from electrical circuits, where a breaker cuts the current to prevent damage.'''),
        CODE('python', '''
            class CircuitBreaker:
                def __init__(self, max_failures=3):
                    self.max_failures = max_failures
                    self.failures = 0

                def call(self, fn, fallback):
                    if self.failures >= self.max_failures:
                        return fallback(), "open"           # do not even try the dependency
                    try:
                        result = fn()
                    except ConnectionError:
                        self.failures += 1
                        return fallback(), "failed"
                    self.failures = 0                         # a success closes the circuit again
                    return result, "ok"

            def down():
                raise ConnectionError

            breaker = CircuitBreaker(max_failures=2)
            print([breaker.call(down, lambda: "cached")[1] for _ in range(4)])
        ''', result='''
            ['failed', 'failed', 'open', 'open']
        ''', run=True),
        P('''This version omits the timer that lets a test call through after a pause, to keep the idea visible; a
        production breaker would reset after, say, thirty seconds. Libraries exist for this, but the logic is small
        enough to write and test yourself, and writing it once makes the behaviour of the libraries much easier to
        reason about.'''),

        H('Letting the model say "I am not sure"'),
        P('''A classifier's predict_proba returns a score between 0 and 1. If the scores are well calibrated, a score
        near 0.5 means the model genuinely does not know. Instead of forcing a yes or no, a service can abstain on
        uncertain cases and route them to a person, which is often the best use of human review time: people look at
        the hard cases, the model handles the clear ones.'''),
        CODE('python', '''
            from sklearn.linear_model import LogisticRegression

            X = [[0], [1], [2], [3], [4], [5], [6], [7]]
            y = [0, 0, 0, 1, 0, 1, 1, 1]
            model = LogisticRegression().fit(X, y)

            def decide(x, low=0.35, high=0.65):
                p = model.predict_proba([[x]])[0, 1]
                if p >= high:
                    return f"x={x}: p={p:.2f} approve"
                if p <= low:
                    return f"x={x}: p={p:.2f} decline"
                return f"x={x}: p={p:.2f} refer to a person"

            for x in [0.5, 3.5, 6.5]:
                print(decide(x))
        ''', result='''
            x=0.5: p=0.07 decline
            x=3.5: p=0.50 refer to a person
            x=6.5: p=0.93 approve
        ''', run=True),
        P('''Abstention only works if the scores mean what they say. Many models produce scores that are not
        probabilities in any reliable sense: a score of 0.8 might correspond to a 60 percent chance in reality.
        scikit-learn's probability calibration guide explains how to check this with a calibration curve and how to
        correct it. Check calibration on held-out data before choosing the abstention band, and choose the band from
        how many cases your reviewers can handle, the same way the Models in Production course chose thresholds from
        costs.'''),
        TIP('''Abstention is also a fallback for unusual inputs. If a request falls outside the range seen in training,
        such as a house far larger than any in the data, refer it rather than extrapolate. Record the training ranges
        with the model, as Module 4 suggested, so the service can check them.'''),

        P('''Abstaining has a cost too: every referred case needs a person. Track the referral rate in monitoring, and
        treat a sudden rise as a signal, just like a rise in fallback use.'''),

        H('Degrading gracefully under load'),
        P('''When traffic exceeds what the service can handle, something has to give. Graceful degradation means
        deciding in advance what gives first. Rate limits per client stop one caller from starving the others.
        Low-priority work, such as batch requests or explanations, can be refused with a clear 503 response and a
        Retry-After header while single predictions continue. Scaling out by running more containers is the long-term
        answer, but it takes time to react, and the service has to stay sensible in the meantime.'''),

        H('Telling people what happened'),
        P('''The end of every failure path is a person: a client developer reading an error, a user looking at a
        page, an operator reading an alert. Each needs a different message. Client developers need a status code and a
        machine-readable reason. Users need a plain sentence about what they can do, such as "An estimate is not
        available for this property; you can still list it". Operators need the request identifier, the failing
        component and a link to the runbook. Writing those three messages in advance is part of designing the failure,
        and it is the difference between a calm incident and a confusing one.'''),
        P('''Keep a short runbook per service in the repository: how to check health, how to read the logs, how to
        switch to the fallback, how to roll back, who to contact. The best time to write it is right after building the
        service, when every detail is fresh; the worst time is during an incident.'''),

        H('Testing the failure paths'),
        P('''Failure handling that has never run is failure handling you hope works. Write tests for every path: the
        primary model raising, the fallback raising, a dependency timing out, the circuit opening and closing again, an
        input outside the training range being referred. The examples in this lesson pass dependencies in as
        parameters precisely so these tests are easy to write. In a staging environment, go further and switch a
        dependency off on purpose to watch the whole system react.'''),

        H('Common mistakes'),
        LIST(
            'Returning a plausible default when something fails, without saying so in the response or the logs.',
            'Retrying validation errors and bugs, which can never succeed, and multiplying load on a struggling dependency.',
            'Calling databases and other services without a timeout, so one slow system slows everything.',
            'Choosing an abstention band from uncalibrated scores, so "uncertain" does not mean uncertain.',
            'Never testing the fallback path until the day it is needed.',
        ),

        H('In practice'),
        P('''For your service, write down each dependency, its timeout, whether its failures are transient, and the
        fallback when it is unavailable. Add a source field to every prediction response. Add a counter for fallback
        use to your daily monitoring summary. Then write one test per failure path. An hour of this work turns a
        future incident from a mystery into a line in a dashboard that says exactly what happened.'''),

        EX(
            id='ex1', title='Try predictors in order',
            description='Write a general fallback chain that reports which predictor answered.',
            instructions='''Write first_available(predictors, row) that takes a list of (name, function) pairs and a
            row. It should call each function with the row in order and return (name, value) for the first one that
            does not raise an exception and does not return None. If none succeeds, return ("none", None). Print the
            result for the two rows in the starter code.''',
            starter='''
                def model(row):
                    return 2.4 * row["area_m2"]

                def simple(row):
                    return None if row["rooms"] == 0 else 80.0 * row["rooms"]

                def average(row):
                    return 250.0

                predictors = [("model", model), ("simple", simple), ("average", average)]

                def first_available(predictors, row):
                    pass
            ''',
            solution='''
                def model(row):
                    return 2.4 * row["area_m2"]

                def simple(row):
                    return None if row["rooms"] == 0 else 80.0 * row["rooms"]

                def average(row):
                    return 250.0

                predictors = [("model", model), ("simple", simple), ("average", average)]

                def first_available(predictors, row):
                    for name, predict in predictors:
                        try:
                            value = predict(row)
                        except Exception:
                            continue                 # in a service: log which predictor failed and why
                        if value is not None:
                            return name, value
                    return "none", None

                print(first_available(predictors, {"rooms": 3}))
                print(first_available(predictors, {"area_m2": 100, "rooms": 0}))
                # Why: the caller always learns which predictor produced the number, so a
                # fallback can never pass itself off as the model.
            ''',
            expected='''
                ('simple', 240.0)
                ('model', 240.0)
            ''',
            hint='''Loop over the pairs. Wrap each call in try/except and continue on an exception; return as soon as
            a value is not None.''',
            checks=['def first_available(', 'except Exception:', 'is not None'],
            explanation='The chain tries the best predictor first and falls back only when it raises or returns None. For the first row the model fails on the missing area and the simple rule answers; for the second the model works. Returning the name with the value lets monitoring count how often each fallback serves.',
        ),
        SUMMARY(
            'List failure modes explicitly: invalid input, unusual input, dependencies, artefacts, overload and silent model failure.',
            'Fallbacks are planned, tested and visible: every response says which source produced it.',
            'Retry only transient failures, with exponential backoff, jitter and a limit within the time budget.',
            'Give every external call a timeout; a circuit breaker stops calling a failing dependency for a while.',
            'Let a calibrated model abstain on uncertain or out-of-range cases and send them to a person.',
        ),
    ],
)

L16 = lesson(
    'mo-l16', 'Security, privacy and responsible ML', 'mo-m7',
    objectives=[
        'Describe the main attacks on ML systems named in the OWASP Machine Learning Security Top Ten',
        'Apply practical controls: dependency audits, secret handling, artefact verification and access control',
        'Minimise and pseudonymise personal data with keyed hashing, and set retention limits',
        'Measure model quality per group and explain why one fairness number is never enough',
        'Write a model card and a datasheet, and relate them to the NIST AI Risk Management Framework',
    ],
    prerequisites=[
        'Module 4 to Module 6 of this course',
        'Failure handling, fallbacks and graceful degradation (the previous lesson)',
    ],
    references=[
        ('owasp-ml-top10', 'ML01 Input Manipulation, ML02 Data Poisoning, ML03 Model Inversion, ML04 Membership Inference, ML05 Model Theft, ML06 ML Supply Chain Attacks'),
        ('pip-audit', 'Auditing requirements files for known vulnerabilities'),
        ('py-hashlib', 'BLAKE2: keyed hashing'),
        ('fairlearn-assess', 'Assessment: disaggregated metrics with MetricFrame'),
        ('model-cards', 'Model card sections'),
        ('datasheets', 'Questions for dataset creators'),
        ('nist-ai-rmf', 'AI RMF 1.0 core functions: Govern, Map, Measure, Manage'),
    ],
    blocks=[
        P('''A model in production handles real people's data and influences real decisions. That brings
        responsibilities that a notebook never had: keeping attackers out, keeping personal data safe, and making sure
        the model works acceptably for everyone it affects. None of these is solved by one tool. This lesson gives you
        the vocabulary, the practical controls that matter most for a small team, and the documents that make your
        choices visible to others.'''),

        H('How ML systems are attacked'),
        P('''ML systems have all the vulnerabilities of ordinary software, and some of their own. The OWASP
        Foundation, known for its web security guidance, publishes a Machine Learning Security Top Ten. Six of its
        entries are especially relevant to the kind of systems in this course.'''),
        TABLE(['OWASP entry', 'What happens', 'A first defence'], [
            ['ML01 Input Manipulation Attack', 'Inputs crafted so the model gives a chosen answer', 'Validate inputs and ranges; do not let one model decide alone on high-stakes cases'],
            ['ML02 Data Poisoning Attack', 'Bad examples slipped into training data change what the model learns', 'Control who can write training data; validate and review data before training'],
            ['ML03 Model Inversion Attack', 'Repeated queries reconstruct information about training data', 'Rate limits; return only what clients need; avoid exposing raw scores unnecessarily'],
            ['ML04 Membership Inference Attack', 'Queries reveal whether a person was in the training data', 'Limit outputs; regularise models; minimise sensitive training data'],
            ['ML05 Model Theft', "Enough queries let an attacker copy the model's behaviour", 'Authentication, rate limits and monitoring of query patterns'],
            ['ML06 ML Supply Chain Attacks', 'A compromised package, pretrained model or dataset enters your system', 'Pin and audit dependencies; verify artefacts; load only trusted formats'],
        ]),
        P('''The defences are mostly familiar. Many of them, validation, artefact verification, rate limits, safe
        serialization, were introduced in earlier modules for reliability reasons and turn out to be security
        controls too. Security for a small ML system is less about exotic countermeasures than about doing the basic
        things consistently.'''),

        P('''Think about who might want to misuse your particular system and what they would gain. A price estimator
        attracts people who want a higher estimate for their own listing; a fraud model attracts people who want to
        avoid detection; a public demo attracts people who want free compute. Naming the likely attackers keeps the
        security work focused on the threats that matter.'''),

        H('Controls that matter most'),
        P('''Dependencies first. A typical ML project installs dozens of packages, each with its own dependencies, and
        known vulnerabilities are published for popular packages regularly. pip-audit, maintained by the Python
        Packaging Authority, checks a requirements file or an environment against public vulnerability databases. Add
        it to the CI workflow from Module 5 so that every change is checked.'''),
        CODE('bash', '''
            pip install pip-audit
            pip-audit -r requirements.txt       # reports known vulnerabilities and fixed versions
        '''),
        P('''Secrets next. API keys, database passwords and signing keys never go into code, notebooks, Docker images
        or logs. They are read from environment variables or a secret store at run time, and in GitHub Actions they
        are stored as encrypted secrets, as Module 5 showed. If a secret is ever committed, treat it as exposed: rotate
        it immediately, because removing it from the latest commit does not remove it from history or from copies
        others have already made.'''),
        P('''Then artefacts and access. Verify model files by hash before loading and use formats that do not execute
        code, as in Module 4. Give each system only the permissions it needs: the serving container needs to read the
        model, not write to the training data; the training job needs to read data, not deploy services. Require
        authentication on any API that is reachable from outside, and log who called it.'''),
        WARN('''Never paste production data, credentials or customer details into public tools, issue trackers or
        chat assistants while debugging. Reproduce the problem with synthetic data instead. Many data leaks start with
        a well-meaning attempt to get help quickly.'''),

        H('Protecting the training data'),
        P('''Data poisoning sounds exotic, but its everyday form is simple: anyone who can write to the training data
        can change what the model learns. That includes a compromised account, a misconfigured upload form that feeds
        user submissions straight into training, and an honest colleague who relabels a batch of examples by mistake.
        The controls are the ones a careful data team uses anyway: restrict who can write to training data, keep a
        version history with the fingerprints from Module 2 so every change is visible, validate new data against
        expectations before training, and review large or unusual changes, especially changes to labels.'''),
        P('''Be particularly careful with data that comes from users of the system itself, such as feedback buttons or
        corrections. It is valuable, but it is also the easiest place for someone to push the model in a chosen
        direction. Treat it as untrusted input: rate-limit it, look for unusual patterns, and keep the ability to
        exclude a source and retrain without it.'''),

        H('Privacy: collect less, keep less'),
        P('''The most effective privacy control is not having the data. Before a feature goes into a model, ask whether
        it is needed, and drop it if not. Names, contact details and exact addresses rarely improve a model and always
        increase risk. Where an identifier is needed to join tables or link predictions to outcomes, replace it with a
        pseudonym that cannot be reversed without a secret key.'''),
        P('''A plain hash is not enough for this. Identifiers such as phone numbers or national ID numbers come from a
        small, predictable space, so an attacker can hash every possible value and look the results up. A keyed hash,
        which mixes in a secret key, prevents that: without the key, nobody can compute the pseudonym for a given
        identifier. Python's hashlib supports keyed hashing directly with BLAKE2.'''),
        CODE('python', '''
            import hashlib

            KEY = b"read-me-from-a-secret-store"     # placeholder: never hard-code a real key

            def pseudonym(customer_id: str) -> str:
                return hashlib.blake2b(customer_id.encode(), key=KEY, digest_size=8).hexdigest()

            print(pseudonym("C-1042") == pseudonym("C-1042"))   # stable: the same id gives the same pseudonym
            print(pseudonym("C-1042") != pseudonym("C-1043"))   # different ids give different pseudonyms
            print(len(pseudonym("C-1042")))                     # 8 bytes as 16 hexadecimal characters
        ''', result='''
            True
            True
            16
        ''', run=True),
        P('''Pseudonymised data is still personal data under laws such as the European Union's General Data
        Protection Regulation, because whoever holds the key can link it back. It reduces risk; it does not remove
        obligations. Decide how long each kind of data is kept, delete it on schedule, and make it possible to remove a
        person's data if they ask. Data protection rules differ by country, so check the ones that apply to you, and
        ask someone qualified when the stakes are high.'''),

        H('Does the model work for everyone?'),
        P('''A model can have a good overall score and still perform badly for a particular group of people: a region,
        an age band, speakers of a particular language. The overall number averages those failures away. The first and
        most important responsible-ML practice is therefore simple: compute your metrics separately for the groups that
        matter, and look at the differences. The Fairlearn library calls these disaggregated metrics and provides a
        MetricFrame class for them; pandas groupby is enough to start.'''),
        CODE('python', '''
            import pandas as pd
            from sklearn.metrics import recall_score

            results = pd.DataFrame({
                "region":    ["north"] * 6 + ["south"] * 6,
                "actual":    [1, 1, 1, 0, 0, 0,   1, 1, 1, 0, 0, 0],
                "predicted": [1, 1, 1, 0, 0, 1,   1, 0, 0, 0, 0, 0],
            })
            for region, part in results.groupby("region"):
                recall = recall_score(part["actual"], part["predicted"])
                flagged = part["predicted"].mean()
                print(f"{region}: recall {recall:.2f}, share flagged {flagged:.2f}")
        ''', result='''
            north: recall 1.00, share flagged 0.67
            south: recall 0.33, share flagged 0.17
        ''', run=True),
        P('''Suppose the positive class means "eligible for a support programme". The model finds every eligible
        person in the north and only a third of them in the south. Overall recall, four out of six, would hide that
        completely. The difference might come from less training data for the south, a feature that means something
        different there, or a label that was recorded differently. Finding the cause takes investigation; noticing the
        problem takes one groupby.'''),
        P('''There are many formal definitions of fairness: equal selection rates between groups, equal recall, equal
        precision, and others. They often cannot all hold at once, so choosing between them is a decision about values
        and context, made with the people affected and the people accountable, not a technical default. What is not
        optional is measuring, documenting the choice and revisiting it when the data changes.'''),
        TIP('''You often cannot use a sensitive attribute as a model feature, and sometimes you are not allowed to
        collect it at all. You may still be able to evaluate on it, with a separate, protected dataset used only for
        assessment. Check what applies before collecting anything.'''),

        H('People must be able to question a decision'),
        P('''When a model contributes to a decision about a person, such as eligibility, pricing or a risk flag, that
        person may need to understand it and contest it. Plan for this from the start. Keep enough information to
        reconstruct any individual decision: the inputs, the model version and the output, which the logging from
        Module 6 already provides. Give people a route to a human review. And be honest about the limits of
        explanations: a list of the most influential features is useful, but it describes the model's behaviour, not a
        justification, and it can mislead if the features are correlated.'''),

        H('Documenting models and data'),
        P('''Two short documents make a model's strengths and limits visible to people who did not build it. A model
        card, proposed by Mitchell and colleagues, describes the model: intended use and uses to avoid, the data it was
        trained and evaluated on, metrics overall and per group, ethical considerations and caveats. A datasheet,
        proposed by Gebru and colleagues, describes a dataset: why and how it was collected, what it contains, how it
        was labelled and cleaned, and what it should and should not be used for.'''),
        CODE('markdown', '''
            # Model card: house price estimator, version price-2026-12-01

            ## Intended use
            Rough price estimates for residential listings, shown to sellers as a starting point.
            Not for mortgage decisions, valuations with legal effect, or commercial property.

            ## Training and evaluation data
            Listings from 2022-2026, 18,400 rows. Evaluation: the most recent 3 months, held out.
            Areas 20-400 m2; requests outside this range are referred, not estimated.

            ## Metrics
            Mean absolute error overall: 28.9 thousand. By district: see table (largest gap 9.1 thousand).

            ## Limitations and ethical considerations
            Fewer listings from outer districts, where errors are larger. Prices reflect past listings,
            including past inequalities between districts. Re-evaluated monthly.

            ## Owner and contact
            Pricing team; model-owner@example.org
        '''),
        P('''Keep these documents in the repository next to the code and update them with every release, so that they
        are versioned with the model they describe. They are also what a reviewer, an auditor or a future colleague
        reads first, and writing them often reveals gaps, such as an evaluation that never looked at a particular
        group, before anyone else finds them.'''),

        P('''A model card is also where you write down what the model must not be used for. Stating explicitly that a
        price estimator is not a valuation for lending, or that a churn score is not a judgement about a customer's
        worth, protects the people affected when the model is reused by someone who never spoke to its builders, which
        happens more often than anyone plans.'''),

        H('A framework for the whole picture'),
        P('''The NIST AI Risk Management Framework, AI RMF 1.0, published by the United States National Institute of
        Standards and Technology in January 2023, is a voluntary framework that many organisations use to structure
        this work. Its core has four functions. Govern sets up the policies, roles and culture for managing AI risk.
        Map establishes the context: who the system affects and how. Measure assesses and tracks the risks, with
        methods like the ones in this lesson. Manage prioritises and acts on them. You do not need to adopt the
        framework formally to benefit from asking its four questions about your own project.'''),

        H('Common mistakes'),
        LIST(
            'Committing a secret and assuming deleting it in the next commit is enough, instead of rotating it.',
            'Hashing identifiers without a key, so anyone can recompute the pseudonym from a guessed identifier.',
            'Reporting only an overall metric, which hides groups for whom the model performs badly.',
            'Treating one fairness definition as the technical answer instead of a documented, context-specific decision.',
            'Writing a model card once and never updating it as the model changes.',
        ),

        H('In practice'),
        P('''For your project, add pip-audit to CI, check that no secret appears anywhere in the repository history,
        replace any raw identifiers in training data with keyed pseudonyms, and compute your main metric for at least
        two meaningful groups. Then write a one-page model card and a one-page datasheet. The whole exercise takes an
        afternoon and puts your project ahead of many production systems.'''),

        EX(
            id='ex1', title='Recall by group',
            description='Compute a metric per group without any library, to see exactly what it measures.',
            instructions='''Write recall_by_group(rows) that takes a list of (group, actual, predicted) tuples, where
            actual and predicted are 0 or 1, and returns a dictionary mapping each group, in sorted order, to its recall
            rounded to 2 decimals: the number of rows with actual 1 and predicted 1, divided by the number of rows with
            actual 1. Print the result for the rows in the starter code.''',
            starter='''
                rows = [("north", 1, 1), ("north", 1, 1), ("north", 1, 0), ("north", 0, 0),
                        ("south", 1, 0), ("south", 1, 0), ("south", 1, 1), ("south", 0, 1)]

                def recall_by_group(rows):
                    pass
            ''',
            solution='''
                rows = [("north", 1, 1), ("north", 1, 1), ("north", 1, 0), ("north", 0, 0),
                        ("south", 1, 0), ("south", 1, 0), ("south", 1, 1), ("south", 0, 1)]

                def recall_by_group(rows):
                    positives, found = {}, {}
                    for group, actual, predicted in rows:
                        if actual == 1:
                            positives[group] = positives.get(group, 0) + 1
                            found[group] = found.get(group, 0) + (predicted == 1)
                    return {group: round(found[group] / positives[group], 2) for group in sorted(positives)}

                print(recall_by_group(rows))
                # Why: overall recall here is 3 of 6, which hides that the model finds twice
                # as many eligible people in the north as in the south.
            ''',
            expected="{'north': 0.67, 'south': 0.33}",
            hint='''Only rows with actual == 1 count towards recall. Keep two dictionaries of counts per group, then
            divide them.''',
            checks=['def recall_by_group(', 'if actual == 1', 'sorted(positives)'],
            explanation='Only rows whose actual label is 1 enter recall, so the counts are kept per group for those rows alone. The south finds one positive in three and the north two in three: the same overall model serves the two groups very differently, which one overall recall would hide.',
        ),
        SUMMARY(
            'The OWASP ML Top Ten names attacks such as input manipulation, data poisoning, model inversion, membership inference, model theft and supply chain attacks.',
            'Most defences are basic controls done consistently: audited dependencies, secrets out of code, verified artefacts, least privilege, authentication and rate limits.',
            'Collect less, keep less, and pseudonymise identifiers with a keyed hash; pseudonymised data is still personal data.',
            'Compute metrics per group; choosing a fairness definition is a documented, context-specific decision.',
            'Model cards and datasheets document models and data; the NIST AI RMF organises the work into Govern, Map, Measure and Manage.',
        ),
    ],
)

L17 = lesson(
    'mo-l17', 'Cost, performance and system architecture', 'mo-m7',
    objectives=[
        'Identify where an ML system spends money and time: training, serving, storage and people',
        'Measure latency correctly with percentiles, and use bulk prediction where it fits',
        'Estimate compute hours for batch and always-on serving before choosing an architecture',
        'Describe reference architectures for batch and real-time ML systems and their components',
        'Record architecture decisions so that future maintainers understand them',
    ],
    prerequisites=[
        'Module 4 to Module 6 of this course',
        'Security, privacy and responsible ML (the previous lesson)',
    ],
    references=[
        ('sklearn-perf', 'Prediction latency, bulk versus atomic mode, prediction throughput'),
        ('google-rules-ml', 'Rule #4: Keep the first model simple and get the infrastructure right'),
        ('hidden-debt', 'System-level spaghetti; glue code; pipeline jungles'),
        ('docker-compose', 'Running a multi-container application on one machine'),
    ],
    blocks=[
        P('''A model that is accurate, reliable and secure can still fail as a project if it costs more to run than it
        is worth, or if nobody can understand how its pieces fit together a year later. This lesson looks at the
        economics and the shape of ML systems: what costs money, how to measure performance honestly, how to estimate
        before you build, and how to choose and document an architecture that a small team can actually maintain.'''),

        H('Where the money and time go'),
        P('''Newcomers usually think of training as the expensive part. For most production systems it is not.
        Training runs occasionally; serving runs all the time; storage grows forever; and people's time to maintain the
        whole thing is usually the largest cost of all. The Hidden Technical Debt paper makes the point that the model
        code is a small fraction of a real ML system, surrounded by much larger amounts of data collection, feature
        extraction, serving infrastructure, configuration and monitoring.'''),
        TABLE(['Cost', 'Driven by', 'Levers'], [
            ['Training compute', 'Data size, model complexity, how often you retrain', 'Smaller models, sampling, retraining only when it helps'],
            ['Serving compute', 'Requests, latency target, hours the service runs', 'Batch instead of real time, bulk prediction, scaling to zero when idle'],
            ['Storage', 'Data versions, logs, artefacts kept forever', 'Retention limits, compressed columnar formats, deleting old runs'],
            ['People', 'Complexity, number of moving parts, incidents', 'Fewer components, automation, documentation'],
        ]),
        P('''Rule #4 of Google's Rules of Machine Learning advises keeping the first model simple and getting the
        infrastructure right. Its cost argument is strong: a simple model on solid infrastructure is cheap to run, easy
        to debug and easy to improve. A complex model on fragile infrastructure is expensive in every column of the
        table above.'''),

        H('Estimate before you build'),
        P('''The serving style from Module 4 dominates compute cost, and a few lines of arithmetic make that obvious.
        A nightly batch job that runs for twenty minutes uses about ten hours of compute a month. A real-time service
        that must answer at any moment runs every hour of every day, whether or not anyone calls it, unless the platform
        can scale it to zero when idle.'''),
        CODE('python', '''
            def monthly_compute_hours(kind, minutes_per_run=0, runs_per_day=0, instances=1):
                if kind == "batch":
                    return round(minutes_per_run * runs_per_day * 30 / 60, 1)
                return 24 * 30 * instances          # an always-on service, per instance

            print("nightly batch, 20 min:     ", monthly_compute_hours("batch", 20, 1), "hours")
            print("hourly batch, 3 min:       ", monthly_compute_hours("batch", 3, 24), "hours")
            print("always-on API, 2 instances:", monthly_compute_hours("service", instances=2), "hours")
        ''', result='''
            nightly batch, 20 min:      10.0 hours
            hourly batch, 3 min:        36.0 hours
            always-on API, 2 instances: 1440 hours
        ''', run=True),
        P('''Multiply the hours by your provider's current price for the machine size you need to get a monthly
        figure; prices vary by provider, region and over time, so look them up rather than trusting a number in a
        course. The ratio is what matters here: the always-on service uses well over a hundred times the compute of the
        nightly job. If the predictions can be computed in advance, that difference is pure cost with no benefit.'''),
        TIP('''Always set a budget alert or spending limit on any cloud account linked to a payment card, before you
        deploy anything. A forgotten service or a loop that retrains every minute can produce a surprising bill, and
        free tiers have limits that change.'''),

        H('Measuring latency honestly'),
        P('''Latency, the time to answer one request, is the performance number users feel. Measure it as a
        distribution, not an average. The median, or 50th percentile, describes a typical request. The 95th and 99th
        percentiles describe the slow ones, which are the ones users complain about and the ones that time out. One
        slow request in twenty barely moves the average but dominates the 95th percentile.'''),
        P('''Measure in conditions that resemble production: the same container, the same machine size, realistic
        inputs, and a warm service, since the first requests after a start are often slower while caches fill. And
        measure the whole request, validation and serialization included, not only the model call. For tabular models,
        the model is frequently the smallest part.'''),

        H('Bulk versus one at a time'),
        P('''scikit-learn's guide to computational performance distinguishes atomic prediction, one row per call, from
        bulk prediction, many rows per call. Each call has fixed overhead for input checking and conversion, so
        predicting a thousand rows in one call is far faster than a thousand calls of one row. Batch jobs should always
        predict in bulk, and an API that receives several records at once should pass them to the model together.'''),
        CODE('python', '''
            import time
            import numpy as np
            from sklearn.linear_model import LinearRegression

            rng = np.random.default_rng(0)
            X = rng.normal(size=(1000, 5))
            model = LinearRegression().fit(X, X @ [1, 2, 3, 4, 5])

            start = time.perf_counter()
            model.predict(X)                                   # bulk: one call, 1,000 rows
            bulk = time.perf_counter() - start

            start = time.perf_counter()
            for row in X:
                model.predict(row.reshape(1, -1))              # atomic: 1,000 calls, one row each
            atomic = time.perf_counter() - start

            print("bulk is faster:", bulk < atomic)
            print("at least 10 times faster:", atomic > 10 * bulk)
        ''', result='''
            bulk is faster: True
            at least 10 times faster: True
        ''', run=True),
        P('''The exact times depend on the machine, so the example prints comparisons rather than timings. On typical
        hardware the gap is large, often more than a hundred times. The same guide lists other levers for latency:
        fewer features, simpler models, and model compression. Try them in that order, and only after measuring shows
        that latency is actually a problem.'''),

        H('Scaling, and when not to'),
        P('''When one instance of a service is not enough, there are two directions. Scaling up gives the instance a
        larger machine: more processors and memory, with no code changes, until you reach the largest machine
        available. Scaling out runs more identical instances behind a load balancer, which works because the
        prediction service from Module 4 keeps no state between requests. Managed container platforms scale out
        automatically based on traffic, and many can scale to zero instances when idle, so a rarely used service costs
        almost nothing.'''),
        P('''Before scaling at all, check whether the work needs doing. Caching is often the cheapest speed-up: if the
        same inputs arrive repeatedly, such as estimates for popular listings, store recent predictions keyed by the
        input and the model version, and reuse them. Including the model version in the key matters, so that a new
        release never serves a cached answer from the old model.'''),

        H('Storage grows quietly'),
        P('''Storage is cheap per gigabyte, which is exactly why it gets out of hand. Every data version, every
        experiment's artefacts, every prediction log line and every Docker image is kept by default, and after a year
        the total can exceed every other cost. Set retention rules from the start: keep released model versions and the
        data fingerprints that produced them, keep raw prediction logs for a fixed period and summaries for longer, and
        delete experiment runs that were never promoted after a few months. Compressed columnar file formats, such as
        Parquet, typically store tabular data in a fraction of the space of CSV and load faster.'''),

        H('Build, run or buy'),
        P('''For each component you can build it yourself, run an open-source tool, or use a managed service. Building
        gives control and costs time. Running open-source tools such as MLflow costs no licence fees but needs
        maintenance. Managed services cost money and reduce operations work, and they tie you to a provider. There is
        no universal answer; the right one depends on what your team is good at and what it can afford to maintain.
        For learning and for small projects, free open-source tools on your own machine teach the most, which is why
        this course uses them throughout.'''),

        H('Reference architectures'),
        P('''Most ML systems are variations on two shapes. Knowing them helps you see which components you need and,
        just as important, which you do not.'''),
        P('''A batch architecture has a scheduler that starts a job; the job reads data from a database or files,
        validates it, loads the released model from the registry, predicts in bulk and writes results with the model
        version to a table that applications read. Training runs on its own schedule through the pipeline from Module 3
        and registers new versions. Monitoring reads the prediction table and the input data. There is no always-on
        service at all.'''),
        P('''A real-time architecture adds a prediction service, the container from Module 4, behind a load balancer
        or a managed platform that handles HTTPS and scaling. The service loads the model at start-up, validates each
        request, may call a feature store or database for extra features, logs each prediction and returns the answer.
        Training, the registry and monitoring work as in the batch case.'''),
        TABLE(['Component', 'Batch system', 'Real-time system', 'Free option for learning'], [
            ['Source control and CI', 'Yes', 'Yes', 'Git, GitHub, GitHub Actions'],
            ['Training pipeline', 'Yes', 'Yes', 'Python scripts and a config file'],
            ['Experiment tracking and registry', 'Yes', 'Yes', 'MLflow running locally'],
            ['Scheduler', 'Yes', 'For training only', 'cron, Windows Task Scheduler or a scheduled GitHub workflow'],
            ['Prediction service', 'No', 'Yes', 'FastAPI in Docker on your machine'],
            ['Prediction store', 'Results table', 'Logs, optionally a table', 'SQLite or files'],
            ['Monitoring', 'Yes', 'Yes', 'A scheduled script and charts'],
        ]),
        P('''Docker Compose, from Module 4, can run the real-time version on one machine: the API container, an MLflow
        server and a small database, started with one command. That is enough to learn every concept, demonstrate a
        project in a portfolio and serve a modest real workload.'''),

        P('''Start with the smallest architecture that meets the requirements, measure it under realistic load, and
        let the measurements, not expectations, decide what to add. Most systems that are redesigned for scale were
        never measured before the redesign, and many of them never needed it. A simple system that is well
        instrumented tells you exactly when and where it needs to grow, which is far cheaper than guessing in advance
        and maintaining the guess.'''),

        H('Recording decisions'),
        P('''Architecture is a series of decisions, and the reasons for them are the first thing lost when people
        move on. An architecture decision record, or ADR, is a short document per significant decision: the context,
        the decision, the alternatives considered and the consequences. Kept in the repository, a folder of ADRs lets a
        new colleague understand in an hour why the system looks the way it does, and lets the team revisit a decision
        when its context changes instead of arguing from memory.'''),
        CODE('markdown', '''
            # ADR 003: Serve price estimates in batch, not in real time

            ## Context
            Estimates are shown on listing pages. Listings change at most a few times a day.
            Peak traffic is 40 requests per second; the team has no on-call rota.

            ## Decision
            Score all active listings every hour in bulk and store results with the model version.
            The website reads the stored estimate.

            ## Alternatives considered
            A real-time API: fresher for brand-new listings, but always on, needs scaling and on-call.

            ## Consequences
            New listings show an estimate up to one hour after creation. Roughly 36 compute hours per
            month instead of over 700. Revisit if sellers need instant estimates while typing.
        '''),

        P('''An ADR does not need to be long or formal. Five to fifteen lines, written on the day the decision is made,
        are enough. Number them, never edit a past decision, and when a decision changes, write a new ADR that
        replaces the old one and says why. The history of changed decisions is often the most useful part: it shows
        what the team learned, and it stops the next team from repeating an experiment that already failed for a reason
        nobody remembers.'''),

        H('Avoiding accidental complexity'),
        P('''The Hidden Technical Debt paper describes how ML systems decay into glue code and pipeline jungles:
        tangles of scripts, special cases and intermediate files that nobody fully understands. The cure is restraint.
        Add a component only when a concrete problem requires it, prefer one well-understood tool over three
        overlapping ones, delete experiments and features that are no longer used, and keep the path from data to
        prediction short enough to draw on one page. Every component you do not add is one that never breaks, never
        needs upgrading and never confuses a new colleague.'''),

        H('Common mistakes'),
        LIST(
            'Building an always-on service for predictions that could be computed in advance.',
            'Reporting average latency, which hides the slow requests users actually notice.',
            'Predicting one row at a time in batch jobs instead of in bulk.',
            'Deploying to a paid cloud account without a budget alert.',
            'Adding tools and components before a concrete problem needs them, and never writing down why.',
        ),

        H('In practice'),
        P('''For your project, estimate monthly compute hours for a batch and a real-time design and pick one with a
        written reason. Measure the 50th and 95th percentile latency of your service with realistic inputs. Draw your
        architecture as a list of components, as in the table above, and cross out anything you do not strictly need.
        Then write your first ADR. These small habits are what separate a system that lasts from one that is rebuilt
        from scratch by the next team.'''),

        EX(
            id='ex1', title='Summarise latency',
            description='Turn raw latency measurements into the numbers that matter.',
            instructions='''Write latency_summary(ms) that takes a list of latencies in milliseconds and returns a
            dictionary with "p50" and "p95", computed with numpy.percentile and rounded to 1 decimal place as floats,
            and "max", the largest value as given. Print the summary for the measurements in the starter code.''',
            starter='''
                import numpy as np

                measurements = [12, 15, 11, 240, 14, 13, 16, 12, 15, 13]

                def latency_summary(ms):
                    pass
            ''',
            solution='''
                import numpy as np

                measurements = [12, 15, 11, 240, 14, 13, 16, 12, 15, 13]

                def latency_summary(ms):
                    return {
                        "p50": round(float(np.percentile(ms, 50)), 1),
                        "p95": round(float(np.percentile(ms, 95)), 1),
                        "max": max(ms),
                    }

                print(latency_summary(measurements))
                # Why: the median says a typical request takes about 14 ms, but the 95th
                # percentile exposes the slow outlier that an average of 36 ms would blur.
            ''',
            expected="{'p50': 13.5, 'p95': 139.2, 'max': 240}",
            hint='''np.percentile(ms, 50) gives the median and np.percentile(ms, 95) the 95th percentile. Convert with
            float before rounding.''',
            checks=['def latency_summary(', 'np.percentile(ms, 95)', 'max(ms)'],
            explanation='The median, 13.5 ms, describes a typical request, while the 95th percentile, 139.2 ms, reveals the slow tail that users actually notice. The single 240 ms request barely moves the median, and a mean would blur it into a misleading middle value, which is why services set targets on percentiles.',
        ),
        SUMMARY(
            'Serving, storage and people usually cost more than training; keep the first model and system simple.',
            'Estimate compute hours before building: a nightly batch job can use a hundredth of an always-on service.',
            'Measure latency as percentiles in production-like conditions, and predict in bulk wherever possible.',
            'Batch and real-time reference architectures share training, registry and monitoring; only real time needs an always-on service.',
            'Record significant decisions in ADRs and add components only when a concrete problem needs them.',
        ),
    ],
)

QUIZ = quiz('mo-m7-quiz', 'Module 7 quiz: Reliability, security and responsible ML', 'mo-m7', [
    Q('scenario', 'The feature store is down and the price model cannot get the district average it needs. What should the service do?',
      ['Return the overall average price without mentioning it', 'Crash so that someone notices', 'Return a planned fallback, such as a simpler model, and mark the response with its source', 'Retry the feature store forever until it answers'],
      2, 'A planned, tested fallback keeps the service useful, and marking the source keeps it honest. Silent defaults hide failures; infinite retries pile up requests.',
      ('google-rules-ml', 'Rule #10: Watch for silent failures')),
    Q('code-output', 'What does this print?',
      ['[0.5, 0.5]', '[0.5, 1.0]', '[1.0, 2.0]', '[0.5, 1.0, 2.0]'],
      1, 'The call fails twice and succeeds on the third attempt. The waits double from the base delay: 0.5 after the first failure, 1.0 after the second.',
      ('hidden-debt', 'Dealing with changes in the external world'),
      code='''
          def call_with_retries(fn, attempts=3, base_delay=0.5, sleep=None):
              for attempt in range(1, attempts + 1):
                  try:
                      return fn()
                  except ConnectionError:
                      if attempt == attempts:
                          raise
                      sleep(base_delay * 2 ** (attempt - 1))

          state = {"n": 0}
          def flaky():
              state["n"] += 1
              if state["n"] < 3:
                  raise ConnectionError
              return "ok"

          waits = []
          call_with_retries(flaky, sleep=waits.append)
          print(waits)
      '''),
    Q('find-the-bug', 'This code pseudonymises phone numbers before storing them for analysis. What is the weakness?',
      ['SHA-256 is too slow', 'Phone numbers come from a small space, so anyone can hash every possible number and reverse the pseudonyms; a keyed hash is needed', 'hexdigest should be digest', 'Pseudonyms must be numeric'],
      1, 'An unkeyed hash of a predictable identifier can be reversed by hashing every candidate. A keyed hash such as BLAKE2 with a secret key prevents this.',
      ('py-hashlib', 'BLAKE2: keyed hashing'),
      code='''
          import hashlib

          def pseudonym(phone):
              return hashlib.sha256(phone.encode()).hexdigest()
      '''),
    Q('mcq', 'A model has 91% accuracy overall. What is the most important next check before calling it fair?',
      ['Train a larger model', 'Compute the main metrics separately for the groups the model affects', 'Increase the decision threshold', 'Remove the test set'],
      1, 'Overall metrics average away groups for whom the model performs badly. Disaggregated metrics, per group, are the first responsible-ML check.',
      ('fairlearn-assess', 'Disaggregated metrics')),
    Q('true-false', 'True or false: an attacker who can send unlimited queries to a model API may be able to copy its behaviour, which OWASP lists as Model Theft.',
      ['True', 'False'],
      0, 'True. With enough queries and answers, an attacker can train a copy. Authentication, rate limits and monitoring of query patterns make this harder.',
      ('owasp-ml-top10', 'ML05:2023 Model Theft')),
    Q('scenario', 'Predictions are only read once a day on a dashboard. A colleague proposes an always-on API with two instances. What is the strongest argument for a nightly batch job instead?',
      ['APIs cannot serve dashboards', 'The batch job uses a small fraction of the compute hours, with fewer moving parts and no on-call burden, at no loss of freshness', 'Batch jobs are always more accurate', 'Docker cannot run APIs'],
      1, 'Two always-on instances run about 1,440 hours a month; a 20-minute nightly job about 10. When freshness requirements allow it, batch is cheaper and simpler.',
      ('sklearn-perf', 'Prediction throughput')),
    Q('mcq', 'Which latency figure best reflects the slow requests that users complain about?',
      ['The average', 'The minimum', 'The 95th or 99th percentile', 'The median'],
      2, 'High percentiles describe the slowest requests. The average and median can stay low while one request in twenty takes seconds.',
      ('sklearn-perf', 'Prediction latency')),
], minutes=14)

LESSONS = [L15, L16, L17]
