from dsl import *

M = ('mo-m1', 'Introduction to MLOps')

L1 = lesson(
    'mo-l1', 'What MLOps is, and why models fail after they ship', 'mo-m1',
    objectives=[
        'Define MLOps in your own words and say which disciplines it draws on',
        'Walk through the machine learning lifecycle and name the artefact each stage produces',
        'Explain why ML systems fail silently where ordinary software fails loudly',
        'Recognise training-serving skew in code and remove it by sharing one feature function',
        'Describe who usually owns each part of a production ML system',
    ],
    prerequisites=[
        'Training Your First Model: you can split data, fit a scikit-learn model and score it',
        'Python Foundations: functions, dictionaries and lists',
        'Recommended: Models That Survive Contact, which introduces leakage and drift',
    ],
    references=[
        ('hidden-debt', 'Figure 1 and section 1: the model code is a small part of a real ML system'),
        ('google-rules-ml', 'Rule #29, Rule #32 and Rule #37: training-serving skew'),
        ('ml-test-score', 'Introduction: why ML systems need their own production tests'),
    ],
    blocks=[
        P('''You have trained a model, scored it on a test set and seen a number you were happy with. That is the
        moment most courses end. In a real organisation it is the moment the hard part begins: somebody has to feed
        that model fresh data every day, return its predictions to an application in time to be useful, notice when
        it starts to be wrong, and replace it without breaking anything. MLOps is the name for the practices that
        make those jobs routine rather than heroic.'''),
        P('''This lesson gives you the map for the rest of the course. You will see what MLOps covers, why
        machine learning needs practices of its own on top of ordinary software engineering, and what goes wrong
        when those practices are missing. Every later module zooms into one region of this map.'''),

        H('What MLOps is'),
        P('''MLOps is a set of engineering practices for building, deploying and operating machine learning systems
        so that they are reproducible, testable and maintainable over time. It borrows from three older disciplines.
        From software engineering and DevOps it takes version control, automated testing, continuous integration and
        careful releases. From data engineering it takes reliable pipelines, data validation and lineage. From
        machine learning itself it takes experiment design, evaluation and an understanding of how models degrade.'''),
        P('''The word you should notice in that definition is system. A trained model on its own is a file of
        numbers. It becomes useful only when it is surrounded by code that collects data, validates it, turns it into
        features, calls the model, returns the answer, logs what happened and raises an alarm when something looks
        wrong. Sculley and colleagues made this point famous in 2015 with a diagram in which the box labelled ML code
        is a small square in the middle of much larger boxes for configuration, data collection, feature extraction,
        serving infrastructure and monitoring. Most of the engineering effort, and most of the failures, live in those
        surrounding boxes.'''),
        TIP('''A useful working definition: MLOps is everything you have to do so that a model you trained once can
        be trained again, deployed again and trusted again by someone who is not you.'''),

        H('Why machine learning needs its own practices'),
        P('''Ordinary software encodes rules a developer wrote down. If the rules are wrong, a test written from the
        specification usually catches it, and if the program crashes, the crash is visible. A machine learning system
        encodes rules that were learned from data. The behaviour depends on the code and on the data the model was
        trained on and on the data it receives today. That creates three properties that ordinary software practices
        do not handle on their own.'''),
        P('''First, ML systems fail silently. When the input data changes shape — a column starts arriving in
        different units, a category is renamed, a sensor is recalibrated — the model still returns a number. Nothing
        crashes. The predictions simply get worse, and nobody notices until a business metric moves weeks later.'''),
        P('''Second, results are hard to reproduce. Rerunning the same notebook a month later can give a different
        model because the data was refreshed, a library was upgraded, a random seed was not fixed or a preprocessing
        step was run by hand in a different order. If you cannot reproduce a model, you cannot debug it, audit it or
        compare an improvement against it fairly.'''),
        P('''Third, the world moves. A model is a snapshot of the relationship between inputs and outcomes at
        training time. Customer behaviour, prices, seasons and regulations change, and the snapshot slowly stops
        matching reality. Software does not usually rot just because the calendar advanced; models do.'''),

        H('The machine learning lifecycle'),
        P('''It helps to see the whole journey of a model as a loop rather than a line. Each stage hands an artefact
        to the next one, and the last stage feeds back into the first. Keeping the artefacts explicit — named, stored
        and versioned — is most of what makes the loop repeatable.'''),
        TABLE(['Stage', 'The question it answers', 'What it produces'], [
            ['Problem framing', 'What decision will the prediction improve, and how will we measure that?', 'A written objective, a success metric and a baseline'],
            ['Data collection', 'Which data describes the problem, and are we allowed to use it?', 'Raw datasets with a recorded source and date'],
            ['Data preparation', 'Is the data valid, and how do we turn it into features?', 'Validated, versioned training data and feature code'],
            ['Training and experimentation', 'Which model and settings work best?', 'Tracked runs with parameters, metrics and artefacts'],
            ['Evaluation', 'Is the best candidate good enough, and better than what we have?', 'An evaluation report and a go or no-go decision'],
            ['Deployment', 'How do predictions reach the people or systems that use them?', 'A versioned model behind a batch job or an API'],
            ['Monitoring', 'Is it still working, and is the data still what it saw in training?', 'Dashboards, logs and alerts'],
            ['Retraining or retirement', 'Should we refresh, replace or switch the model off?', 'A new candidate, a rollback, or a retired service'],
        ]),
        P('''Notice that only one of the eight stages is training. A beginner's portfolio usually shows that stage
        and nothing else. A production system needs all eight, and the stages after deployment run for as long as the
        model is in use — often years.'''),

        H('Training-serving skew: the classic silent failure'),
        P('''The most common way a model breaks in production is not a bug in the model. It is a difference between
        how features were computed during training and how they are computed when the model serves real requests. This
        is called training-serving skew. It typically happens because the training code lives in a notebook written
        by one person and the serving code is rewritten later, by someone else, in a different place.'''),
        P('''Here is a deliberately small example. During training, an amount is scaled using the mean and the range
        of the training data. Months later, the serving code is written without access to those statistics, so it
        scales each incoming batch using that batch's own numbers.'''),
        CODE('python', '''
            # training: scale with statistics of the training data
            train_amounts = [120.0, 80.0, 200.0, 40.0]
            mean = sum(train_amounts) / len(train_amounts)
            spread = max(train_amounts) - min(train_amounts)

            def scale_train(x):
                return (x - mean) / spread

            # serving, written later by someone else: scales each request on its own
            def scale_serving(batch):
                m = sum(batch) / len(batch)
                s = (max(batch) - min(batch)) or 1.0
                return [(x - m) / s for x in batch]

            print(round(scale_train(200.0), 2))
            print(scale_serving([200.0]))
        ''', result='''
            0.56
            [0.0]
        ''', run=True),
        P('''The same amount, 200, reaches the model as 0.56 during training and as 0.0 in production. The serving
        code runs without an error, the model returns a prediction, and every prediction for a single-row request is
        made on a value the model never saw in training. No unit test of the serving function would fail, because the
        function does exactly what its author intended.'''),
        P('''The fix is a design decision rather than a clever line of code. Compute the statistics once, at training
        time, store them with the model, and call one shared function in both places. Google's Rules of Machine
        Learning give the same advice in several forms: reuse code between the training pipeline and the serving
        pipeline wherever possible, and measure the skew between them so you find out when they drift apart.'''),
        CODE('python', '''
            def fit_scaler(values):
                return {"mean": sum(values) / len(values),
                        "spread": max(values) - min(values)}

            def scale(x, stats):
                return (x - stats["mean"]) / stats["spread"]

            stats = fit_scaler([120.0, 80.0, 200.0, 40.0])   # saved next to the model
            print(round(scale(200.0, stats), 2))              # training and serving agree
        ''', result='0.56', run=True),
        WARN('''A common mistake is to "fix" skew by copying the training formula into the serving code. The two
        copies agree on the day you copy them and drift apart the first time someone edits one and forgets the other.
        Share the function and the stored statistics; do not duplicate them.'''),

        H('Other ways production ML goes wrong'),
        P('''Skew is the most famous failure, but it has relatives. You will meet each of these again later in the
        course, so treat this list as a preview rather than something to memorise.'''),
        LIST(
            'Data drift: the distribution of the inputs changes, for example a new customer segment arrives. Covered in Module 6, building on the drift lesson in Models That Survive Contact.',
            'Concept drift: the relationship between inputs and the outcome changes, so the same inputs now mean something different.',
            'Stale models: the model was never retrained, and nobody owns the decision to retrain it.',
            'Unreproducible models: the code, data or environment that produced the model in production cannot be recovered.',
            'Broken upstream data: a pipeline feeding the model fails or changes format, and the model receives nulls or defaults.',
            'No way back: a new model is deployed and is worse, but the previous version was overwritten.',
            'Feedback loops: the model influences the data it will later be trained on, for example a recommender that only learns from items it chose to show.',
        ),
        P('''Every item on that list has the same shape: the system keeps running while quietly doing the wrong
        thing. That is why MLOps puts so much weight on validation, versioning and monitoring. They are the tools
        that turn a silent failure into a visible one.'''),

        H('Who does what'),
        P('''In a large company these responsibilities are split between several roles. In a small team, or in your
        own portfolio project, one person wears every hat. Knowing the roles still helps, because it tells you which
        questions somebody has to answer even if that somebody is you.'''),
        TABLE(['Role', 'Usually responsible for'], [
            ['Data engineer', 'Reliable pipelines that collect, validate and deliver data on schedule'],
            ['Data scientist', 'Framing the problem, exploring the data, choosing and evaluating models'],
            ['ML engineer', 'Turning a model into a tested, deployable, monitored service'],
            ['Platform or DevOps engineer', 'The shared infrastructure: compute, CI/CD, containers, access control'],
            ['Product owner and domain expert', 'Deciding what good enough means and whether the prediction is actually used well'],
        ]),
        P('''The handovers between these roles are where things go missing. A data scientist hands over a notebook
        without the preprocessing statistics. A data engineer renames a column without knowing a model depends on it.
        A platform team upgrades a library and changes a default. A large part of MLOps is making those handovers
        explicit: written contracts for data, stored artefacts for models and automated checks at the boundaries.'''),

        P('''A concrete case makes the loop easier to picture. Imagine a model that predicts how long a delivery
        will take. Problem framing decides the prediction is shown to customers at checkout, so it must answer in
        under a second and be judged by how often the real delivery lands within the promised window. Data collection
        pulls past deliveries with their routes and timestamps. Preparation validates that every delivery has a start
        and an end time. Training compares a few models. Evaluation checks the winner against the current rule of thumb.
        Deployment puts it behind an API. Monitoring watches the share of late deliveries. When a new warehouse opens
        and the routes change, the loop starts again.'''),

        H('In practice: what changes about the way you work'),
        P('''Starting today, the habit to build is to ask, for every artefact you create, how someone else would
        recreate it. Where did this dataset come from, and on what date? Which version of the code produced this
        model? Which statistics were used to scale its inputs? What would tell us it has stopped working? If the
        answer is "it is in my notebook" or "I remember", that is the next thing to fix.'''),
        P('''The rest of this course turns those questions into concrete tools. Module 2 makes runs reproducible and
        tracks experiments. Module 3 turns notebooks into pipelines. Module 4 serves the model, Module 5 automates
        testing and delivery, Module 6 monitors it, Module 7 hardens it, and Module 8 puts everything together in a
        project you can show to an employer.'''),

        EX(
            id='ex1', title='Share one scaling function',
            description='Remove training-serving skew by computing statistics once and reusing them.',
            instructions='''Write make_scaler(values), which returns a dictionary with the keys "mean" and "spread"
            computed from a list of training values (spread is max minus min). Then write scale(x, stats), which
            scales one value using a stats dictionary. Build stats from [120.0, 80.0, 200.0, 40.0] and print
            scale(200.0, stats) and scale(40.0, stats), each rounded to 2 decimal places, on separate lines.''',
            starter='''
                def make_scaler(values):
                    # return {"mean": ..., "spread": ...}
                    pass

                def scale(x, stats):
                    pass

                stats = make_scaler([120.0, 80.0, 200.0, 40.0])
            ''',
            solution='''
                def make_scaler(values):
                    # computed once, at training time, and stored with the model
                    return {"mean": sum(values) / len(values),
                            "spread": max(values) - min(values)}

                def scale(x, stats):
                    # the same function runs in training and in serving
                    return (x - stats["mean"]) / stats["spread"]

                stats = make_scaler([120.0, 80.0, 200.0, 40.0])
                print(round(scale(200.0, stats), 2))
                print(round(scale(40.0, stats), 2))
                # Why: the mean (110) and spread (160) come from training data only,
                # so a single-row request is scaled exactly as it was in training.
            ''',
            expected='''
                0.56
                -0.44
            ''',
            hint='''The mean of the four values is 110 and the spread is 160. scale should use those stored numbers,
            never statistics computed from the value it is given.''',
            checks=['def make_scaler(', 'def scale(', 'stats['],
            explanation='The statistics are computed once from the training values and stored, and the same scale function runs in training and in serving. If serving recomputed the mean and spread from live requests, or used a second copy of the code, the model would receive differently scaled inputs and quietly degrade: training-serving skew.',
        ),
        SUMMARY(
            'MLOps is the set of practices that make ML systems reproducible, testable and maintainable after the first training run.',
            'The model is a small part of an ML system; most effort and most failures live in the data, serving and monitoring code around it.',
            'ML systems fail silently: they keep returning predictions while the data or the world changes underneath them.',
            'The lifecycle is a loop of eight stages, and only one of them is training.',
            'Training-serving skew is removed by storing preprocessing statistics with the model and sharing one feature function, not by copying formulas.',
            'Roles split the work in large teams; in a small team you still have to answer every role\'s questions yourself.',
        ),
    ],
)

L2 = lesson(
    'mo-l2', 'From experiment to production: what changes, and how to know you are ready', 'mo-m1',
    objectives=[
        'Contrast experimentation and production code by goal, inputs, failure modes and audience',
        'Describe the levels of automation a team moves through as its ML practice matures',
        'Use the four sections of the ML Test Score to judge how production-ready a system is',
        'Write a release record that captures what a model is, where it came from and how to undo it',
        'Check a release record automatically before a model is allowed to ship',
    ],
    prerequisites=[
        'What MLOps is, and why models fail after they ship (the previous lesson)',
        'Python dictionaries, loops and functions',
    ],
    references=[
        ('ml-test-score', 'Sections on data, model, infrastructure and monitoring tests; computing the final score'),
        ('google-rules-ml', 'Rule #1, Rule #2, Rule #4 and Rule #5'),
        ('model-cards', 'Section 4: what a model card records'),
    ],
    blocks=[
        P('''A notebook that produces a good model and a system that keeps producing good predictions are different
        objects, even when they contain the same algorithm. This lesson is about the gap between them: what changes
        when a model leaves the experiment, how teams grow from doing everything by hand to automating it, and how
        you can tell, honestly, whether a system is ready to be relied on.'''),

        H('Two kinds of code with different jobs'),
        P('''Experimentation code exists to answer a question quickly. Is there signal in this data? Does a gradient
        boosted model beat logistic regression here? Speed of iteration matters more than anything else, so it is
        normal for experimental code to load a CSV from your laptop, hard-code a threshold and print results to the
        screen. That is not bad practice; it is the right practice for the job.'''),
        P('''Production code exists to deliver the same correct behaviour every time, for people who will never read
        it. Its job is different, so its qualities are different. The comparison below is the single most useful
        thing to remember from this lesson, because almost every MLOps practice exists to move code from the left
        column to the right one.'''),
        TABLE(['', 'Experimentation', 'Production'], [
            ['Goal', 'Find out what works', 'Keep working, predictably'],
            ['Data', 'A fixed snapshot, often a file', 'Fresh data arriving on a schedule or per request'],
            ['Code', 'Notebook cells run in any order', 'Versioned modules run by an automated pipeline'],
            ['Environment', 'Whatever is installed on one laptop', 'Pinned dependencies rebuilt identically anywhere'],
            ['Success', 'A good offline metric', 'A good offline metric, plus latency, uptime and a business outcome'],
            ['Failure', 'An error message you read immediately', 'A silent drop in quality nobody is watching for'],
            ['Audience', 'You', 'Users, other services, auditors and your future colleagues'],
        ]),
        P('''A frequent trap is to treat the move to production as a copy-and-paste job: take the notebook, wrap it
        in a function and deploy it. The algorithm survives that move; the assumptions do not. The notebook assumed
        the data was already clean, the column order never changed and somebody would look at the output. Production
        has to make each of those assumptions explicit and check it.'''),

        H('Requirements a notebook never asked about'),
        P('''An experiment is judged on one number. A production system is judged on several, and most of them have
        nothing to do with accuracy. Engineers call these non-functional requirements: they describe how well the
        system must behave rather than what it computes. Writing them down before you build anything changes the
        design, sometimes completely. A model that must answer within 50 milliseconds on a cheap server cannot be the
        same model that may take an hour overnight.'''),
        TABLE(['Requirement', 'The question to ask', 'Why it changes the design'], [
            ['Latency', 'How quickly must one prediction come back?', 'Decides between an online API and a nightly batch job, and limits model size'],
            ['Throughput', 'How many predictions per second or per day?', 'Decides how many copies of the service run, and whether batching helps'],
            ['Freshness', 'How old may the data behind a prediction be?', 'Decides how often features are recomputed and the model retrained'],
            ['Availability', 'What happens if the model is down for ten minutes?', 'Decides whether you need a fallback rule and a second instance'],
            ['Cost', 'What may it cost per month, including people\'s time?', 'Rules out some infrastructure and favours simple, local tools'],
            ['Privacy and access', 'Who may see the inputs, the predictions and the logs?', 'Decides what is logged, how long it is kept and who can read it'],
            ['Explainability', 'Will someone need to know why a prediction was made?', 'May favour simpler models or require stored feature values'],
        ]),
        P('''None of these has a universally right answer. A fraud check during a card payment needs low latency and
        high availability. A weekly demand forecast for a fish market can run overnight on a laptop. The mistake is
        not choosing the wrong answer; it is never asking the question, then discovering after launch that the
        model is too slow, too expensive or not allowed to log what it needs to debug itself.'''),

        H('Start simple, and get the plumbing right first'),
        P('''Google's Rules of Machine Learning open with advice that surprises many beginners. Rule #1 says not to
        be afraid to launch a product without machine learning at all, if a simple heuristic does the job. Rule #2
        says to design and implement your metrics before you build the model. Rule #4 says to keep the first model
        simple and get the infrastructure right, and Rule #5 says to test that infrastructure independently from the
        machine learning.'''),
        P('''The reasoning is practical. Your first model's real job is to prove that data can flow from its source,
        through features, into a model and back out to a user, with monitoring at every step. If that pipeline is
        built around a simple model, every later improvement is a safe, measurable swap. If it is built around a
        complex model, you cannot tell whether a problem comes from the plumbing or from the model.'''),
        TIP('''A rule-based baseline is not wasted work. It gives you a number to beat, a fallback when the model
        is unavailable, and a sanity check: if a sophisticated model only just beats a three-line rule, ask why.'''),

        H('How teams mature'),
        P('''Teams rarely jump straight to full automation. A practical way to describe the journey is in three
        levels. The levels are not a ranking of how good a team is; they describe how much of the loop from the
        previous lesson runs without a person pressing buttons.'''),
        TABLE(['Level', 'What it looks like', 'Typical pain'], [
            ['Manual', 'A person runs the notebook, exports a model file and hands it over to be deployed', 'Retraining is rare and risky; nobody can reproduce last quarter\'s model'],
            ['Automated pipeline', 'Training, evaluation and packaging run as one scripted pipeline on fresh data', 'Changes to the pipeline itself are still tested and released by hand'],
            ['Automated delivery', 'Code changes trigger tests and builds; models pass automatic gates before release', 'Requires discipline in testing, versioning and monitoring to be trustworthy'],
        ]),
        P('''For a student project or a small team, the second level is a realistic and impressive target: one
        command retrains, evaluates and packages a model from versioned data, and the result can be compared with
        the model currently in use. You will build exactly that in Module 3 and automate its checks in Module 5.'''),

        H('Measuring readiness with the ML Test Score'),
        P('''"Is this ready for production?" is a question that invites optimism. Breck and colleagues at Google
        proposed a rubric that replaces optimism with a checklist. The ML Test Score groups 28 specific tests into
        four sections: tests for features and data, tests for model development, tests for the ML infrastructure, and
        monitoring tests. Examples include checking that feature distributions match expectations, that the model is
        compared against a simple baseline, that training is reproducible, and that the system watches for skew and
        for stale models.'''),
        P('''The scoring rule is the part worth copying. Each test earns half a point if it is carried out manually
        with documented results and a full point if it is automated and run regularly. Each section is summed, and
        the final score is the minimum of the four section scores, not their average. A team with excellent model
        tests and no monitoring therefore scores low, which is exactly right: the weakest area is where the system
        will fail.'''),
        CODE('python', '''
            POINTS = {"automated": 1.0, "manual": 0.5, "none": 0.0}

            sections = {
                "data":           ["automated", "manual", "none"],
                "model":          ["automated", "automated", "manual"],
                "infrastructure": ["manual", "manual", "none"],
                "monitoring":     ["none", "none", "manual"],
            }

            scores = {name: sum(POINTS[t] for t in tests) for name, tests in sections.items()}
            for name, value in scores.items():
                print(f"{name:<15}{value}")
            print("final score:", min(scores.values()))
        ''', result='''
            data           1.5
            model          2.5
            infrastructure 1.0
            monitoring     0.5
            final score: 0.5
        ''', run=True),
        P('''The model section looks healthy at 2.5, yet the final score is 0.5 because monitoring is almost absent.
        This is the honest answer to "are we ready?": not until somebody can tell when the model stops working. Using
        the minimum also tells you where to spend the next week of effort.'''),
        WARN('''Do not invent precise readiness numbers to put on a slide. The value of the rubric is the
        conversation it forces about each missing test, not the score itself. A score is only meaningful if every
        point is backed by a test you could show someone.'''),

        H('The release record'),
        P('''Before a model ships, someone should be able to answer a short list of questions about it without
        opening a notebook. Mitchell and colleagues call the fuller version of this document a model card; Module 7
        returns to it. For now, the minimum is a release record that travels with every model version.'''),
        TABLE(['Field', 'Why it is there'], [
            ['model_version', 'So predictions, logs and rollbacks can name exactly which model was used'],
            ['owner', 'So there is a person to ask, and to page, when it misbehaves'],
            ['code_version', 'The Git commit that produced it, so the training can be rerun'],
            ['data_version', 'A fingerprint or tag of the training data, for the same reason'],
            ['metric and value', 'The evaluation result on held-out data'],
            ['baseline', 'What it was compared against, so "good" has a reference point'],
            ['intended_use', 'What it may and may not be used for'],
            ['rollback', 'Which version to return to, and how, if this one fails'],
        ]),
        P('''A release record is boring on purpose. Its value comes from being filled in every single time, which is
        why the next step is to check it automatically. A pipeline that refuses to publish a model with an empty
        owner field enforces a habit far more reliably than a reminder in a meeting.'''),
        CODE('python', '''
            record = {
                "model_version": "churn-2026-12-01",
                "owner": "data-team@example.org",
                "code_version": "a1b2c3d",
                "data_version": "",
                "metric": "recall",
                "value": 0.71,
            }

            empty = [key for key, value in record.items() if value in ("", None)]
            print("empty fields:", empty)
        ''', result="empty fields: ['data_version']", run=True),

        H('Common mistakes when a model moves to production'),
        LIST(
            'Shipping the notebook: wrapping exploratory cells in a function without removing hidden state, manual steps or hard-coded file paths.',
            'Forgetting the preprocessing: deploying the model file but not the fitted scaler, encoder or vocabulary it depends on.',
            'Measuring only accuracy: launching without agreed targets for latency, cost or the business metric the model is supposed to move.',
            'No baseline: reporting that a model scores 0.82 without saying what a trivial rule or the current system scores.',
            'Overwriting the previous model: publishing a new file under the same name, so there is nothing to roll back to.',
            'No named owner: everyone assumes someone else will notice when it degrades.',
        ),
        P('''Each of these mistakes is easy to make and cheap to prevent if you know to look for it. The release record
        and the readiness review below exist precisely to catch them before a user does.'''),

        H('In practice: a readiness review you can run on your own project'),
        P('''When you finish a model in this course or in your own projects, run a short review before calling it
        done. Can someone else reproduce it from a clean checkout? Is it compared with a baseline that a non-expert
        would understand? Is there a release record with no empty fields? What is the first signal that would tell
        you it has stopped working, and who would see it? Is the previous version still available?'''),
        P('''Answering those questions honestly will often show that the work is not finished. That is the point.
        It is much cheaper to discover a missing rollback plan during a review than during an incident.'''),
        P('''Keep the review short and repeatable rather than exhaustive. Five questions asked every time beat fifty
        asked once. Write the answers into the release record, so the next person who touches the model starts from
        what you knew instead of rediscovering it.'''),

        EX(
            id='ex1', title='Gate a release on its record',
            description='Write the check a pipeline runs before it is allowed to publish a model.',
            instructions='''Write missing_fields(record, required) that returns a sorted list of the required keys
            that are absent from record or whose value is an empty string or None. Then call it with the record and
            required list in the starter code and print the result.''',
            starter='''
                required = ["model_version", "owner", "code_version", "data_version", "rollback"]
                record = {"model_version": "price-v3", "owner": "", "code_version": "9f8e7d",
                          "data_version": "sha256:4be1", "metric": "mae"}

                def missing_fields(record, required):
                    pass
            ''',
            solution='''
                required = ["model_version", "owner", "code_version", "data_version", "rollback"]
                record = {"model_version": "price-v3", "owner": "", "code_version": "9f8e7d",
                          "data_version": "sha256:4be1", "metric": "mae"}

                def missing_fields(record, required):
                    # absent keys and empty values are equally unusable in an incident
                    return sorted(key for key in required if record.get(key) in (None, ""))

                print(missing_fields(record, required))
                # Why: "owner" is present but empty and "rollback" is absent; record.get()
                # returns None for a missing key, so one test covers both cases.
            ''',
            expected="['owner', 'rollback']",
            hint='''record.get(key) returns None when the key is missing, so you can test for missing and empty values
            in one expression: record.get(key) in (None, "").''',
            checks=['def missing_fields(', 'sorted(', '.get('],
            explanation='record.get(key) returns None for an absent key, so one test, in (None, ""), catches both missing and empty fields. Sorting gives a stable list for the release log. A release without an owner or a rollback plan is the one you cannot handle at 3 a.m., which is why the gate refuses it.',
        ),
        SUMMARY(
            'Experimentation code optimises for speed of learning; production code optimises for predictable behaviour for people who will never read it.',
            'Keep the first model simple and invest in the pipeline around it; a rule-based baseline is a benchmark and a fallback.',
            'Teams mature from manual work, to an automated training pipeline, to automated testing and delivery.',
            'The ML Test Score checks data, model, infrastructure and monitoring, and its final score is the weakest section, not the average.',
            'Every model version needs a release record, and the record should be checked automatically before release.',
        ),
    ],
)

QUIZ = quiz('mo-m1-quiz', 'Module 1 quiz: Introduction to MLOps', 'mo-m1', [
    Q('mcq', 'Which statement best describes what MLOps adds on top of training a model?',
      ['A faster algorithm for training models on large datasets',
       'Practices that make ML systems reproducible, testable and maintainable after the first training run',
       'A cloud service that hosts models automatically',
       'A replacement for data engineering'],
      1, 'MLOps is about the system around the model: reproducing it, testing it, deploying it and keeping it healthy. It is not an algorithm or a product.',
      ('hidden-debt', 'Section 1'),
      distractors=['Training speed is an ML concern, not what MLOps is about.', '', 'Hosting services exist, but MLOps is a set of practices, not a product.', 'MLOps builds on data engineering; it does not replace it.']),
    Q('code-output', 'A model was trained on amounts scaled with the training mean (110) and spread (160). What does this serving code print for a single request of 200?',
      ['0.56', '[0.0]', '[0.56]', 'A ZeroDivisionError'],
      1, 'The serving function computes the mean and spread from the batch itself. For one value the mean is 200 and the spread is 0, replaced by 1.0, so the scaled value is 0.0, not the 0.56 the model saw in training.',
      ('google-rules-ml', 'Rule #37: Measure training/serving skew'),
      code='''
          def scale_serving(batch):
              m = sum(batch) / len(batch)
              s = (max(batch) - min(batch)) or 1.0
              return [(x - m) / s for x in batch]

          print(scale_serving([200.0]))
      '''),
    Q('scenario', 'Your churn model has excellent automated model tests and reproducible training, but nothing watches its inputs or predictions after release. Using the ML Test Score\'s rule, how ready is it?',
      ['Very ready, because the model section scores highly',
       'Moderately ready, because the average across sections is fine',
       'Not ready, because the final score is the minimum across sections and monitoring scores near zero',
       'The rubric does not apply to churn models'],
      2, 'The ML Test Score takes the minimum of the four section scores. A system with no monitoring cannot tell when it fails, so it scores low however good the model tests are.',
      ('ml-test-score', 'Computing the final ML Test Score')),
    Q('true-false', 'True or false: according to Google\'s Rules of Machine Learning, the first model you deploy should be as sophisticated as possible so the infrastructure only has to be built once.',
      ['True', 'False'],
      1, 'False. Rule #4 says to keep the first model simple and get the infrastructure right. A simple model makes problems in the pipeline easier to see and later improvements easier to measure.',
      ('google-rules-ml', 'Rule #4: Keep the first model simple and get the infrastructure right')),
    Q('find-the-bug', 'This check is meant to block a release when the owner or rollback field is missing or empty. What happens when it is given {"rollback": "v2"}, a record with no owner key at all?',
      ['It returns True and the release is blocked',
       'It returns False and the release goes ahead',
       'It raises a KeyError instead of reporting the missing owner',
       'It returns None'],
      2, 'record["owner"] raises a KeyError when the key is absent, so the check crashes instead of naming the problem. Using record.get("owner") in (None, "") treats an absent field and an empty one the same way.',
      ('model-cards', 'Section 4: model card sections'),
      code='''
          def blocked(record):
              return record["owner"] == "" or record.get("rollback") in (None, "")
      '''),
    Q('mcq', 'Which of these is training-serving skew?',
      ['The model is retrained every week',
       'A feature is computed one way in the training notebook and another way in the serving code',
       'The serving API takes 300 milliseconds to respond',
       'The training data is stored in a different database from the logs'],
      1, 'Skew means the features the model sees in production differ from the ones it was trained on because they are computed differently. Retraining schedules, latency and storage locations are separate concerns.',
      ('google-rules-ml', 'Rule #32: Re-use code between your training pipeline and your serving pipeline')),
], minutes=10)

LESSONS = [L1, L2]
