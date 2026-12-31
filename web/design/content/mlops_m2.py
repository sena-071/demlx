from dsl import *

M = ('mo-m2', 'Reproducibility and Experiment Tracking')

L3 = lesson(
    'mo-l3', 'Reproducible runs: environments, dependencies and randomness', 'mo-m2',
    objectives=[
        'List the five things that must be pinned down for a training run to be reproducible',
        'Create an isolated virtual environment and record its dependencies with exact versions',
        'Control randomness in scikit-learn and NumPy so a run gives the same result twice',
        'Fingerprint a data file so you can prove which data a model was trained on',
        'Record the context of a run alongside its results',
    ],
    prerequisites=[
        'Module 1 of this course',
        'Comfort running Python scripts from a terminal (see the setup guide)',
        'Training Your First Model: train_test_split and fitting a model',
    ],
    references=[
        ('py-venv', 'Creating virtual environments; how venvs work'),
        ('pip-guide', 'Requirements files; pip freeze'),
        ('sklearn-pitfalls', 'Controlling randomness'),
        ('py-hashlib', 'hashlib: hash objects, update() and hexdigest()'),
        ('ml-test-score', 'ML infrastructure tests: training is reproducible'),
    ],
    blocks=[
        P('''A result you cannot reproduce is a rumour. If a model scored 0.84 last month and 0.79 today, you need to
        know whether the data changed, the code changed, a library changed or you were simply lucky with a random
        split. Without that knowledge you cannot debug the drop, you cannot prove an improvement is real, and you cannot
        answer an auditor who asks how a decision was made. Reproducibility is the foundation every later MLOps practice
        stands on.'''),
        P('''This lesson pins down the five ingredients of a training run one at a time. The goal is modest and
        concrete: someone else, on another machine, can run your training from a clean copy of your project and get
        the same model and the same numbers.'''),

        H('The five ingredients of a run'),
        TABLE(['Ingredient', 'What changes it without you noticing', 'How to pin it down'], [
            ['Code', 'Edits made after the model was trained, or a notebook cell run out of order', 'Version control, and training from a committed script'],
            ['Data', 'A table refreshed overnight, a file replaced with a newer export', 'Snapshots or fingerprints recorded with each run'],
            ['Environment', 'A library upgraded, a different Python version on another machine', 'A virtual environment and pinned dependency versions'],
            ['Randomness', 'Unseeded splits, shuffles, initialisations and sampling', 'Explicit seeds passed to every random step'],
            ['Configuration', 'A hyperparameter changed by hand and never written down', 'Parameters in a file or command line, logged with the run'],
        ]),
        P('''Code and configuration are the subject of the next lesson, and logging them is the subject of the one
        after. This lesson covers the environment, randomness and data. They are the three that most often surprise
        people, because they change without anyone touching the project.'''),

        H('Isolated environments'),
        P('''When you run pip install without an environment, the package goes into a Python installation shared by
        every project on the machine. Project A needs pandas 2, project B needs pandas 3, and one of them silently
        breaks. Worse, nobody can tell from the project itself which versions it needs, because the answer depends on
        whatever happens to be installed.'''),
        P('''A virtual environment is a self-contained folder with its own Python interpreter link and its own
        installed packages. The venv module that ships with Python creates one. Each project gets its own environment,
        usually in a folder called .venv at the root of the project, and that folder is never committed to Git: it can
        always be rebuilt from the list of dependencies.'''),
        CODE('bash', '''
            # create the environment once, in the project folder
            python -m venv .venv

            # activate it in each new terminal
            source .venv/bin/activate        # macOS and Linux
            .venv\\Scripts\\activate           # Windows (PowerShell or cmd)

            # confirm which Python you are using
            python -c "import sys; print(sys.prefix)"
        '''),
        P('''After activation, python and pip refer to the environment, and sys.prefix prints the path of the .venv
        folder. If it prints the system installation instead, the environment is not active and anything you install
        will land in the wrong place. That one check prevents a surprising number of "it works on my machine"
        problems.'''),

        H('Pinning dependencies'),
        P('''A requirements file lists the packages a project needs. pip reads it with pip install -r requirements.txt.
        The important decision is how precisely to specify versions. A line such as scikit-learn installs whatever
        version is newest on the day you run it, which means two people installing a week apart can get different
        libraries. A line such as scikit-learn==1.9.1 installs exactly that version every time.'''),
        CODE('text', '''
            # requirements.txt: the packages this project imports directly, pinned
            pandas==3.0.2
            numpy==2.4.4
            scikit-learn==1.9.1
            mlflow==3.19.0
        '''),
        P('''pip freeze prints every package installed in the active environment with its exact version, including
        the dependencies of your dependencies. Redirecting it to a file is a quick way to capture a complete, exact
        snapshot. Run it only inside the project's own environment: run inside a global installation it captures
        dozens of unrelated packages and makes the file meaningless.'''),
        CODE('bash', '''
            pip install pandas==3.0.2 numpy==2.4.4 scikit-learn==1.9.1
            pip freeze > requirements.txt      # exact snapshot of this environment
            pip install -r requirements.txt    # someone else rebuilds the same environment
        '''),
        TIP('''A practical pattern is to keep two files: a short, hand-written list of the packages you import, and
        a full frozen snapshot generated from it. The short list says what you meant; the snapshot says exactly what
        ran. Tools such as pip-tools or uv automate this, but two plain files are enough to start.'''),
        WARN('''Pinning does not make an environment permanent. Old versions eventually stop installing on new
        Python releases, and they miss security fixes. Pin for reproducibility, then upgrade on purpose, rerun your
        tests, and commit the new pins as a deliberate change.'''),

        H('Controlling randomness'),
        P('''Many steps in machine learning are random on purpose: splitting data, shuffling it, initialising model
        weights, bootstrapping samples in a random forest. Randomness in a computer comes from a pseudo-random number
        generator, and a generator started from the same seed produces the same sequence. Fixing the seed therefore
        makes a random step repeatable without making it any less random in the statistical sense.'''),
        P('''In scikit-learn, every function and estimator that involves randomness accepts a random_state argument.
        Pass an integer and the step is repeatable. Leave it out and it changes each run. The scikit-learn
        documentation recommends passing an integer explicitly wherever randomness matters, rather than relying on a
        global seed set somewhere else.'''),
        CODE('python', '''
            from sklearn.model_selection import train_test_split

            rows = list(range(10))

            a, _ = train_test_split(rows, test_size=0.3, random_state=42)
            b, _ = train_test_split(rows, test_size=0.3, random_state=42)
            print("same seed, same split:", a == b)

            c, _ = train_test_split(rows, test_size=0.3, random_state=7)
            print("different seed, same split:", a == c)
        ''', result='''
            same seed, same split: True
            different seed, same split: False
        ''', run=True),
        P('''The same applies to NumPy. Create a generator with numpy.random.default_rng(seed) and draw from it,
        instead of calling the older global functions. A generator you create and pass around is explicit: you can see
        in the code which steps depend on which seed.'''),
        CODE('python', '''
            import numpy as np

            rng = np.random.default_rng(2026)
            first = rng.integers(0, 100, size=5)
            rng = np.random.default_rng(2026)
            again = rng.integers(0, 100, size=5)
            print(first.tolist() == again.tolist())
        ''', result='True', run=True),
        WARN('''A common mistake is to seed the split but not the model. A RandomForestClassifier without
        random_state will still differ between runs even if the data split is identical. Seed every random step, and
        keep the seed in your configuration so it is logged with the run.'''),
        P('''A fixed seed has one honest limitation. If a result only looks good for one particular seed, the seed is
        hiding variance, not removing it. For an important comparison, train with several seeds and report the spread.
        Reproducibility means you can get the same answer again; it does not mean the answer is robust.'''),

        H('Fingerprinting data'),
        P('''Code goes into Git and dependencies go into a requirements file, but training data is often too large or
        too sensitive for either. You still need to prove which data a model was trained on. A cryptographic hash such
        as SHA-256 turns a file's bytes into a short string. If a single byte of the file changes, the hash changes.
        Recording the hash with the run lets you check later whether a file is the same one.'''),
        CODE('python', '''
            import hashlib

            def sha256_of(path, chunk_size=1 << 20):
                digest = hashlib.sha256()
                with open(path, "rb") as f:                      # bytes, not text
                    for chunk in iter(lambda: f.read(chunk_size), b""):
                        digest.update(chunk)
                return digest.hexdigest()

            with open("sales.csv", "wb") as f:
                f.write(b"id,amount\\n1,10\\n2,20\\n")
            print(sha256_of("sales.csv")[:12])
        ''', result='31e26370225c', run=True),
        P('''Two details in that function matter. The file is opened in binary mode, because a hash describes bytes,
        and text mode can translate line endings differently on Windows and on Linux. And it reads in chunks, so a
        file larger than memory can still be hashed. The first twelve characters are enough to tell files apart by eye;
        store the full hash.'''),
        WARN('''A hash proves two files are identical, not that the data is correct. Re-saving the same table with
        Windows line endings or a different column order produces a different hash even though nothing meaningful
        changed. Fix one export format for the files you fingerprint.'''),

        H('Hidden state: the notebook problem'),
        P('''Notebooks are excellent for exploration and treacherous for reproducibility. Cells can be run in any
        order, run twice, edited after running or deleted after their result was stored in a variable. The notebook on
        screen then no longer describes the state of the program that produced your result. A model trained at the
        bottom of a notebook may depend on a variable defined in a cell that was later changed, and nobody can tell
        from reading it.'''),
        P('''The cheapest defence is a habit: before you trust a result, restart the kernel and run every cell from the
        top. If the result changes or a cell fails, the notebook was depending on hidden state. The stronger defence is
        to move anything that produces a model out of the notebook into a script with a single entry point, which is
        what Module 3 does. Keep notebooks for questions; keep scripts for answers you need to repeat.'''),
        TABLE(['Symptom', 'Likely hidden-state cause'], [
            ['Works in the notebook, fails as a script', 'A variable or import defined in a cell that is no longer there'],
            ['A metric changes after "Restart and run all"', 'Cells were run out of order, or a cell was edited after it ran'],
            ['A colleague gets a different result from the same notebook', 'Different execution order, or files created by hand that are not in the project'],
        ]),

        H('The limits of determinism'),
        P('''Even with every seed fixed, a few things can still make results differ slightly between machines.
        Parallel computations may add numbers in a different order on a different number of cores, and floating-point
        addition is not exactly associative, so the last digits can change. Different processor instruction sets,
        different builds of numerical libraries and GPUs add their own small variations. For most tabular models in
        this course the differences are invisible, but you should know they exist.'''),
        P('''The practical response is to decide what "the same" means before you need it. For a regression metric,
        agreeing to three decimal places is usually enough. For a model released to production, the stronger test is
        that predictions on a fixed sample of inputs match within a stated tolerance. Write that tolerance down, and
        test it, instead of expecting bit-for-bit identical files.'''),

        H('Common mistakes'),
        LIST(
            'Installing packages globally and then running pip freeze, which records every package on the machine instead of the project\'s own.',
            'Committing the .venv folder, which is large, specific to one operating system and rebuilt in seconds from requirements.txt.',
            'Seeding the data split but not the model, or the model but not the cross-validation splitter.',
            'Calling the old global numpy.random.seed() in one file while another module creates its own unseeded generator.',
            'Hashing a file opened in text mode, so the same data gets different fingerprints on Windows and Linux.',
            'Re-exporting the training data from a live database and assuming it is the same data as last month.',
        ),

        H('Recording the context of a run'),
        P('''With an environment, seeds and a data fingerprint in place, the last step is to write all of them down
        every time you train. The simplest version is a small dictionary saved next to the model. In the next two
        lessons that dictionary grows a Git commit and moves into an experiment tracker, but the habit starts here.'''),
        CODE('python', '''
            import json, platform
            from importlib.metadata import version

            run_context = {
                "python": platform.python_version(),
                "scikit-learn": version("scikit-learn"),
                "seed": 42,
                "data_sha256": "31e26370225c",
                "params": {"max_depth": 4},
            }
            print(sorted(run_context))
            # json.dump(run_context, open("run.json", "w"), indent=2)
        ''', result="['data_sha256', 'params', 'python', 'scikit-learn', 'seed']", run=True),

        H('In practice'),
        P('''Before your next training run, check that the project has its own .venv that is not committed, a pinned
        requirements file that rebuilds it, a seed passed to every random step, a fingerprint of the training data, and
        a small file that records all of the above with the results. Then do the real test: clone the project into a
        new folder, rebuild the environment and train again. If the metric matches, the run is reproducible. If it
        does not, one of the five ingredients is still loose, and you now know where to look.'''),

        EX(
            id='ex1', title='Fingerprint a data file',
            description='Write the function that proves which data a model was trained on.',
            instructions='''A file called data.csv has been written for you with
            open("data.csv", "wb").write(b"id,amount\\n1,10\\n2,20\\n"). Write fingerprint(path) that returns the first
            12 characters of the file's SHA-256 hex digest, reading the file in binary mode. Print
            fingerprint("data.csv").''',
            starter='''
                import hashlib

                def fingerprint(path):
                    pass
            ''',
            setup='open("data.csv", "wb").write(b"id,amount\\n1,10\\n2,20\\n")',
            solution='''
                import hashlib

                def fingerprint(path):
                    digest = hashlib.sha256()
                    with open(path, "rb") as f:          # bytes: line endings must not change the hash
                        digest.update(f.read())
                    return digest.hexdigest()[:12]

                print(fingerprint("data.csv"))
                # Why "rb": in text mode Windows and Linux can read different line endings,
                # and the hash must describe the exact bytes on disk.
            ''',
            expected='31e26370225c',
            hint='''hashlib.sha256() gives you an object with update() and hexdigest(). Open the file with "rb" and
            slice the hex string with [:12].''',
            checks=['hashlib.sha256(', '"rb"', 'hexdigest()'],
            explanation='Reading in binary mode hashes the exact bytes on disk; text mode could translate line endings and give a different digest on Windows and Linux. Twelve hex characters are plenty to tell versions of a file apart in a log, and the same bytes always give the same fingerprint.',
        ),
        PRACTICE(
            id='p-mo-l3', title='Make a project you can rebuild',
            description='Set up the reproducible skeleton you will reuse for the rest of the course.',
            instructions='Do this in a new, empty folder on your own machine.',
            items=[
                'Create an environment with python -m venv .venv and activate it.',
                'Confirm with python -c "import sys; print(sys.prefix)" that the path ends in .venv.',
                'Install pandas, numpy and scikit-learn with exact versions, then run pip freeze > requirements.txt.',
                'Write train.py that loads a small CSV, splits it with random_state=42, trains a model with random_state=42 and prints one metric.',
                'Run it twice and confirm the metric is identical both times.',
                'Copy the folder without .venv, rebuild the environment from requirements.txt and run train.py again.',
            ],
        ),
        SUMMARY(
            'A run is reproducible when code, data, environment, randomness and configuration are all pinned down.',
            'Each project gets its own virtual environment, which is rebuilt from a requirements file and never committed.',
            'Pin exact versions for reproducibility, and upgrade deliberately with tests rather than by accident.',
            'Pass random_state to every random scikit-learn step and use numpy.random.default_rng(seed) for NumPy.',
            'A SHA-256 fingerprint of the training data, computed on bytes, proves which file a model saw.',
            'Record the full context of every run next to its results.',
        ),
    ],
)

L4 = lesson(
    'mo-l4', 'Versioning code, data and models', 'mo-m2',
    objectives=[
        'Use Git to version an ML project, and decide what belongs in the repository',
        'Write a .gitignore that keeps environments, data, models and secrets out of Git',
        'Explain why large data needs a different versioning approach, and how tools like DVC provide it',
        'Build and compare data manifests to detect exactly which files changed',
        'Name model versions so every prediction can be traced to its code and data',
    ],
    prerequisites=[
        'Reproducible runs: environments, dependencies and randomness (the previous lesson)',
        'Git installed and a GitHub account (both free)',
    ],
    references=[
        ('git-book', 'Getting Started: what Git is, snapshots and the three states'),
        ('github-repos', 'Creating a repository and pushing a first commit'),
        ('dvc-start', 'Data versioning: tracking data with .dvc files'),
        ('hidden-debt', 'Section 3: data dependencies cost more than code dependencies'),
    ],
    blocks=[
        P('''In the last lesson you made a single run reproducible. Real projects produce hundreds of runs over
        months, by several people, on changing data. Versioning is how you keep track of all of them: which code,
        which data and which model belong together, and how to get back to any combination that worked. This lesson
        covers the three kinds of versioning an ML project needs and how they link to each other.'''),

        H('Git, the version control behind everything else'),
        P('''Git records snapshots of a folder over time. Each snapshot is a commit, with a unique identifier, an
        author, a date and a message. You can compare any two commits, return to any of them and work on several lines
        of development at once using branches. The Pro Git book describes Git's model as a series of snapshots of the
        whole project rather than a list of file differences, which is why moving between versions is fast and
        reliable.'''),
        P('''For an ML project the commit identifier is the most valuable thing Git gives you. If every trained model
        records the commit it was trained from, you can always recover the exact code that produced it. That one link
        turns "which version of the preprocessing did we use in March?" from an archaeology project into a single
        command.'''),
        CODE('bash', '''
            git init                              # start versioning this folder
            git add train.py requirements.txt     # choose what goes into the next snapshot
            git commit -m "Train baseline model with fixed seed"
            git log --oneline                     # list snapshots, newest first
            git rev-parse --short HEAD            # the short id of the current commit
        '''),
        TIP('''Write commit messages that say what changed and why, in the imperative: "Scale amounts with training
        statistics" tells a future reader far more than "fix" or "update notebook". When a metric changes, the commit
        log is where you will look first.'''),

        H('What belongs in the repository'),
        P('''Git is designed for source files: text that people write and edit. It handles them brilliantly. It
        handles large binary files badly, because every version of every file is stored forever and every clone
        downloads the whole history. A 500 MB dataset committed ten times makes the repository 5 GB for everyone,
        permanently. Secrets are worse: a password committed once stays in the history even after you delete the
        file.'''),
        TABLE(['Put in Git', 'Keep out of Git', 'Why'], [
            ['Training and serving code', 'The .venv folder', 'Code is the source; the environment is rebuilt from requirements.txt'],
            ['requirements.txt and configuration files', 'Large datasets and exports', 'Data needs storage built for large files'],
            ['Small sample data for tests', 'Trained model binaries', 'Models are outputs; store them in a registry or artefact store'],
            ['Documentation, the README and the model card', 'mlruns/ and mlflow.db', 'Tracking data belongs to the tracking server'],
            ['Tests and CI workflows', 'Secrets, .env files and API keys', 'Anything committed is in the history forever'],
        ]),
        P('''A .gitignore file in the root of the repository tells Git which paths to leave alone. Create it at the
        very start of a project, before the first commit, because a file that was already committed stays tracked
        even after you add it to .gitignore.'''),
        CODE('text', '''
            # environments
            .venv/
            __pycache__/

            # data and models are versioned elsewhere
            data/raw/
            data/processed/
            models/
            *.joblib
            *.skops

            # experiment tracking
            mlruns/
            mlflow.db

            # secrets
            .env
        '''),
        WARN('''If a secret is ever committed, deleting the file in a new commit does not remove it from the
        history. Treat the secret as leaked: revoke or rotate it immediately, then clean the history. Prevention, a
        .gitignore entry for .env from day one, is far cheaper.'''),

        H('Versioning data'),
        P('''Sculley and colleagues point out that data dependencies cost more than code dependencies, because they
        are harder to see. A model silently depends on every column, every filter and every join that produced its
        training data. If that data is overwritten in place, the model's history is gone.'''),
        P('''The basic rule is to never overwrite training data. Write each snapshot to a new location with a date or
        version in its name, treat it as read-only once written, and record which snapshot each run used. On top of
        that rule you need a way to describe a snapshot that fits in Git. A manifest does exactly that: a small text
        file listing every data file with its size and its hash. The manifest goes into Git; the data goes into
        storage built for it.'''),
        CODE('python', '''
            import hashlib, json, os

            def manifest(folder):
                entries = {}
                for name in sorted(os.listdir(folder)):
                    path = os.path.join(folder, name)
                    with open(path, "rb") as f:
                        data = f.read()
                    entries[name] = {"bytes": len(data),
                                     "sha256": hashlib.sha256(data).hexdigest()[:12]}
                return entries

            os.makedirs("snapshot", exist_ok=True)
            open("snapshot/customers.csv", "wb").write(b"id,region\\n1,north\\n")
            open("snapshot/orders.csv", "wb").write(b"id,amount\\n1,10\\n2,20\\n")
            print(json.dumps(manifest("snapshot"), indent=1))
        ''', result='''
            {
             "customers.csv": {
              "bytes": 18,
              "sha256": "c2de627f7d27"
             },
             "orders.csv": {
              "bytes": 20,
              "sha256": "31e26370225c"
             }
            }
        ''', run=True),
        P('''Data Version Control (DVC) is a free tool that automates this idea. dvc add data/raw writes a small
        .dvc file containing the hash of the data and adds the data itself to .gitignore. You commit the .dvc file to
        Git and push the data to a remote storage location such as a shared drive or a cloud bucket. Checking out an
        old commit and running dvc pull restores the matching data. You do not need DVC to follow this course, but
        knowing the pattern means you will recognise it in a team that uses it.'''),
        CODE('bash', '''
            pip install dvc
            dvc init
            dvc add data/raw/orders.csv        # writes data/raw/orders.csv.dvc
            git add data/raw/orders.csv.dvc data/raw/.gitignore
            git commit -m "Track orders snapshot with DVC"
        '''),

        H('Versioning models'),
        P('''A trained model is an output, so it is versioned by recording what produced it rather than by
        committing it. Give every model a version identifier that never gets reused, and store with it the commit,
        the data fingerprint, the parameters and the evaluation results. The identifier then appears in every
        prediction the model makes and in every log line it writes.'''),
        TABLE(['Model version', 'Code', 'Data', 'Metric'], [
            ['churn-2026-11-03-a91f', 'commit a91f2c0', 'sha256 31e263…', 'recall 0.68'],
            ['churn-2026-12-01-c4e7', 'commit c4e7b19', 'sha256 410b09…', 'recall 0.71'],
        ]),
        P('''With that table you can answer the questions that matter during an incident. Which model made this
        prediction? What changed between the model that worked and the one that does not: the code, the data or both?
        Which version do we roll back to? An experiment tracker with a model registry, the subject of the next lesson,
        keeps this table for you automatically.'''),
        WARN('''Never name model files model_final.pkl, model_final_v2.pkl and model_final_REAL.pkl. Names like
        these carry no link to code or data and invite someone to overwrite the one in use. Use generated,
        never-reused identifiers.'''),

        H('Branches and tags for experiments and releases'),
        P('''Branches let you try an idea without disturbing the working version. Create a branch for an experiment,
        commit to it freely, and merge it only if the experiment succeeds. Tags mark a specific commit with a
        permanent name; tagging the commit that produced a released model, for example git tag model-2026-12-01,
        makes it trivial to find later.'''),
        CODE('bash', '''
            git switch -c try-gradient-boosting    # a branch for the experiment
            git commit -am "Swap random forest for gradient boosting"
            git switch main
            git tag model-2026-12-01               # mark the commit behind a release
            git push origin main --tags
        '''),

        H('Releases you can find again'),
        P('''When a model is released, three things should happen together: the commit that trained it is tagged, the
        data snapshot it used is marked read-only, and the model version is recorded with both. Doing them as one step,
        ideally in a script, means a release can never be half-recorded. A short release note in the repository saying
        what changed, why and what it was compared against completes the picture for whoever investigates the next
        incident, which may well be you, months later, with no memory of the details.'''),
        P('''A useful test of your versioning is to pick any model you have released and try to rebuild it from
        scratch: check out its tag, restore its data snapshot, rebuild the environment and train. If the metric matches
        what was recorded, your versioning works. If any step needs guesswork, that is the gap to close before the
        next release.'''),

        H('Pull requests: a second pair of eyes'),
        P('''On GitHub, a pull request proposes merging one branch into another and shows the change for review before
        it lands. For an ML project, the review is where someone asks the questions a tired author forgets: does this
        change the features the model sees, was the evaluation rerun on the same data, did the requirements change, is
        any data or secret being committed by accident? Module 5 adds automated tests that run on every pull request,
        so the reviewer can concentrate on the reasoning rather than on whether the code runs.'''),
        P('''Even working alone, opening a pull request against your own main branch is a useful habit. It gives you
        one page that shows the whole change, a place to write down why you made it, and a record you can link to from
        the release notes of the model it produced.'''),

        H('Lineage: how the three versions connect'),
        P('''Lineage is the chain of links from a prediction back to everything that produced it. Each kind of
        versioning contributes one link, and the chain is only as useful as its weakest link. If the model records its
        commit but not its data, you can rerun the code but not on the right data. If it records both but the
        prediction logs do not record the model version, you cannot tell which model made a given prediction.'''),
        TABLE(['Link', 'Recorded where', 'Answers'], [
            ['Prediction to model', 'model_version in every prediction log line', 'Which model made this decision?'],
            ['Model to code', 'Git commit stored with the model version', 'Which code produced this model?'],
            ['Model to data', 'Data fingerprint or DVC version stored with the model', 'Which data was it trained on?'],
            ['Model to settings', 'Parameters and seed logged with the run', 'How exactly was it trained?'],
        ]),

        H('A worked example: tracing a bad prediction'),
        P('''Suppose a customer complains that their loan application was scored as high risk although nothing in
        their history suggests it. With lineage in place, the investigation is a sequence of lookups rather than
        guesswork. The prediction log shows the request was scored by model churn-2026-12-01-c4e7. The registry shows
        that version was trained from commit c4e7b19 on data with fingerprint 410b09. The previous version used
        commit a91f2c0 and fingerprint 31e263.'''),
        P('''git diff a91f2c0 c4e7b19 shows that a feature was renamed in the code. Comparing the two data manifests
        shows the customers file changed too. Running the old and new models on the complaining customer's stored
        features shows the old model scored them as low risk. You now know the regression arrived with the December
        release, you know the two candidate causes, and you can roll back by moving an alias while you investigate.
        Without lineage, each of those steps would have been an argument.'''),
        CODE('bash', '''
            git log --oneline a91f2c0..c4e7b19      # every commit between the two models
            git diff a91f2c0 c4e7b19 -- features.py  # what changed in the feature code
        '''),

        H('Common mistakes'),
        LIST(
            'Adding .gitignore after the first commit, so the data or the .venv folder is already in the history.',
            'Committing a large dataset "just this once"; it stays in every clone of the repository forever.',
            'Overwriting data/train.csv with a fresh export, destroying the data the current model was trained on.',
            'Recording the model version in the registry but not in the prediction logs, which breaks the chain at the last link.',
            'Training from uncommitted code, so the recorded commit does not contain the changes that produced the model.',
        ),
        TIP('''A training script can refuse to run when the working tree has uncommitted changes: check that
        git status --porcelain prints nothing before training starts. Then every recorded commit really is the code
        that ran.'''),

        H('In practice'),
        P('''Set up the three kinds of versioning together at the start of a project. Git with a .gitignore written
        before the first commit, data written once to dated snapshots with a manifest or DVC file in Git, and models
        named with unique identifiers that record their commit and data fingerprint. Each costs minutes on day one and
        saves days the first time something goes wrong.'''),

        EX(
            id='ex1', title='Find what changed between two snapshots',
            description='Compare two data manifests the way a pipeline decides whether to retrain.',
            instructions='''Write changed(old, new) that takes two manifests, each a dictionary mapping a file name to
            its hash, and returns a sorted list of file names that were added, removed or whose hash differs. Call it
            with the two manifests in the starter code and print the result.''',
            starter='''
                old = {"orders.csv": "31e26370225c", "customers.csv": "c2de627f7d27", "regions.csv": "9c1d"}
                new = {"orders.csv": "410b097cb2da", "customers.csv": "c2de627f7d27", "returns.csv": "77aa"}

                def changed(old, new):
                    pass
            ''',
            solution='''
                old = {"orders.csv": "31e26370225c", "customers.csv": "c2de627f7d27", "regions.csv": "9c1d"}
                new = {"orders.csv": "410b097cb2da", "customers.csv": "c2de627f7d27", "returns.csv": "77aa"}

                def changed(old, new):
                    names = set(old) | set(new)                 # every file in either snapshot
                    return sorted(n for n in names if old.get(n) != new.get(n))

                print(changed(old, new))
                # Why: a file missing from one side gives None from .get(), which never
                # equals a hash, so added and removed files are caught by the same test.
            ''',
            expected="['orders.csv', 'regions.csv', 'returns.csv']",
            hint='''Take the union of the keys of both dictionaries, then keep the names where old.get(name) differs
            from new.get(name).''',
            checks=['def changed(', 'set(old)', '.get('],
            explanation='The union of both key sets covers files on either side. old.get(n) != new.get(n) is true for a changed hash and also for a file present on only one side, because get returns None for the missing side. One comparison therefore finds additions, removals and edits.',
        ),
        PRACTICE(
            id='p-mo-l4', title='Version your project',
            description='Put the project from the previous lesson under version control the way a team would.',
            instructions='Use the folder you created in the previous practice.',
            items=[
                'Write a .gitignore that excludes .venv/, data/, models/, mlruns/, mlflow.db and .env, before anything else.',
                'Run git init, then git add and git commit your code, requirements.txt and .gitignore.',
                'Move your CSV into data/raw/ with a date in its name and write a manifest of it to data/manifest.json; commit the manifest.',
                'Change train.py to save the model under a name that includes the date and the short commit id from git rev-parse --short HEAD.',
                'Create a free GitHub repository and push your commits, following GitHub\'s quickstart.',
            ],
        ),
        SUMMARY(
            'Git versions code and configuration; the commit id is the link from a model back to the code that made it.',
            'Write .gitignore before the first commit, and keep environments, data, models, tracking files and secrets out of Git.',
            'Never overwrite training data: write dated snapshots and describe them with a manifest or a DVC file in Git.',
            'Version models by recording their code commit, data fingerprint, parameters and metrics under a unique id.',
            'Branches isolate experiments; tags mark the exact commit behind each release.',
        ),
    ],
)

L5 = lesson(
    'mo-l5', 'Experiment tracking with MLflow', 'mo-m2',
    objectives=[
        'Explain what an experiment tracker records and why a spreadsheet is not enough',
        'Log parameters, metrics, tags and models for each run with MLflow',
        'Search and compare runs programmatically and in the MLflow UI',
        'Register a model version and point an alias such as champion at it',
        'Load the model a service should use by its alias instead of by a file path',
    ],
    prerequisites=[
        'Versioning code, data and models (the previous lesson)',
        'Training Your First Model: fitting and scoring a scikit-learn model',
    ],
    references=[
        ('mlflow-tracking', 'Runs, parameters, metrics, artifacts; the default local tracking store; mlflow ui'),
        ('mlflow-registry', 'Registered models, versions and aliases'),
        ('sklearn-persistence', 'The skops format and the security of pickle'),
    ],
    blocks=[
        P('''Most people start tracking experiments in a spreadsheet: one row per attempt, a column for the
        parameters, a column for the score. It works for a week. Then a row is missing its data version, two runs used
        different splits so their scores cannot be compared, and the model file that scored best was overwritten. An
        experiment tracker replaces the spreadsheet with a record that is written by the code itself, every time, with
        nothing left to memory.'''),

        H('What a tracker records'),
        P('''MLflow is a free, open-source platform, and its tracking component is the most widely used part. It
        organises work into experiments and runs. An experiment is a named group of related attempts, such as
        house-prices. A run is one execution of your training code. Each run stores four kinds of information.'''),
        TABLE(['Kind', 'Examples', 'Logged with'], [
            ['Parameters', 'max_depth=4, learning_rate=0.1, seed=42', 'mlflow.log_param or log_params'],
            ['Metrics', 'mae=21.3, recall=0.71, a value per epoch', 'mlflow.log_metric or log_metrics'],
            ['Tags', 'data_sha256, git_commit, author', 'mlflow.set_tag or set_tags'],
            ['Artifacts', 'the model, a plot, the evaluation report', 'mlflow.log_artifact, mlflow.sklearn.log_model'],
        ]),
        P('''Parameters are inputs you chose, metrics are results you measured, tags are facts about the context,
        and artifacts are files. Keeping these separate is what makes runs searchable: you can ask for every run with
        max_depth above 3, sorted by mae, that used a particular data fingerprint.'''),

        H('Logging runs'),
        P('''MLflow is installed with pip install mlflow. With no configuration, MLflow 3 stores tracking data in a
        local SQLite database file called mlflow.db in the folder you run from. That is enough for one person on one
        machine, costs nothing and needs no server. The code below trains three decision trees of different depths and
        logs each as a run.'''),
        CODE('python', '''
            import mlflow
            from sklearn.datasets import make_regression
            from sklearn.metrics import mean_absolute_error
            from sklearn.model_selection import train_test_split
            from sklearn.tree import DecisionTreeRegressor

            X, y = make_regression(n_samples=400, n_features=5, noise=10.0, random_state=0)
            X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42)

            mlflow.set_experiment("tree-depth")
            for depth in (2, 4, 8):
                with mlflow.start_run(run_name=f"depth-{depth}"):
                    model = DecisionTreeRegressor(max_depth=depth, random_state=42).fit(X_tr, y_tr)
                    mae = mean_absolute_error(y_te, model.predict(X_te))
                    mlflow.log_params({"max_depth": depth, "seed": 42})
                    mlflow.set_tag("data", "make_regression n=400 seed=0")
                    mlflow.log_metric("mae", mae)

            runs = mlflow.search_runs(order_by=["metrics.mae ASC"])
            print(runs[["tags.mlflow.runName", "metrics.mae"]].round(1).to_string(index=False))
        ''', result='''
            tags.mlflow.runName  metrics.mae
                        depth-8         30.1
                        depth-4         37.7
                        depth-2         47.7
        ''', run=True),
        P('''Every run used the same split, because the split was seeded once and the data did not change, so the
        three mae values are directly comparable. search_runs returns a pandas DataFrame with one row per run and
        columns named params.*, metrics.* and tags.*, which means everything you learned about pandas applies to your
        experiment history.'''),
        WARN('''Comparing runs is only fair if they were evaluated on the same data, with the same split and the same
        metric. Log the data fingerprint and the seed as tags on every run, and filter on them before comparing. A
        better score on an easier test set is not an improvement.'''),
        P('''To browse the runs, run mlflow ui in the same folder and open http://127.0.0.1:5000. The interface lists
        experiments, shows each run's parameters and metrics, and can plot several runs side by side. The UI reads the
        same mlflow.db the code wrote to, so there is nothing to export.'''),

        H('Logging the model itself'),
        P('''Metrics tell you which run was best; to use it you need the model. mlflow.sklearn.log_model stores the
        fitted estimator as an artifact of the run, together with a description of its environment and, if you pass an
        input example, of its expected inputs. In MLflow 3 the location inside the run is given with the name
        argument.'''),
        P('''The format the model is saved in is a security decision, not a detail. Python's pickle format can run
        arbitrary code when a file is loaded, so loading a pickle from an untrusted source is dangerous. Recent MLflow
        versions therefore save scikit-learn models in the skops format by default, which scikit-learn's own
        documentation recommends as the safer option, and log a warning if you choose pickle. Install it alongside
        MLflow with pip install skops. Module 4 returns to model serialization in detail.'''),

        H('The model registry and aliases'),
        P('''Runs are experiments. At some point one of them becomes the model your service should use, and you need
        a stable way to say so. The model registry gives a model a name, such as price-model, and keeps numbered
        versions under that name. Each version points back to the run that produced it, so its parameters, metrics and
        data tags are one click away.'''),
        P('''Aliases are movable labels on versions. You might point champion at the version currently serving and
        challenger at the one being evaluated. Your service loads models:/price-model@champion rather than a file
        path. Promoting a new model then means moving the alias, and rolling back means moving it back; the service
        code never changes. MLflow's documentation recommends aliases for this, in place of the fixed stages older
        versions used.'''),
        CODE('python', '''
            import mlflow, mlflow.sklearn
            from mlflow import MlflowClient
            from sklearn.datasets import make_regression
            from sklearn.linear_model import Ridge

            X, y = make_regression(n_samples=200, n_features=4, noise=5.0, random_state=0)
            mlflow.set_experiment("prices")
            with mlflow.start_run() as run:
                model = Ridge(alpha=1.0).fit(X, y)
                mlflow.sklearn.log_model(model, name="model", input_example=X[:2])

            version = mlflow.register_model(f"runs:/{run.info.run_id}/model", "price-model")
            MlflowClient().set_registered_model_alias("price-model", "champion", version.version)

            serving_model = mlflow.sklearn.load_model("models:/price-model@champion")
            print("champion is version", version.version)
            print("same predictions:", (serving_model.predict(X[:3]) == model.predict(X[:3])).all())
        ''', result='''
            champion is version 1
            same predictions: True
        ''', run=True),
        TIP('''Moving an alias is a release. Treat it like one: record who moved it and why, and only move it after
        the candidate passes the checks you will automate in Module 5.'''),

        H('Is a difference real?'),
        P('''A tracker makes it easy to see that one run scored 30.1 and another 30.6. It cannot tell you whether that
        difference means anything. Small differences between runs are often noise: a slightly different split, a
        different seed, a handful of unusual rows that happened to land in the test set. Promoting a model on noise
        wastes a release and teaches the team to distrust the numbers.'''),
        P('''Two inexpensive checks help. First, repeat the comparison with several seeds or with cross-validation and
        log each repetition as its own run, tagged with a shared group name. If the ranking of the two candidates flips
        between seeds, the difference is not reliable. Second, decide in advance how large an improvement must be to
        matter for the business. A one percent drop in mean absolute error on a price model might be worth a release;
        a 0.1 percent drop probably is not worth the risk of changing anything.'''),
        CODE('python', '''
            # mae of two candidates over five seeds, as logged in five runs each
            a = [30.1, 31.4, 29.8, 30.9, 30.5]
            b = [30.6, 29.9, 30.2, 31.1, 30.0]
            wins = sum(x < y for x, y in zip(a, b))
            print(f"A beats B on {wins} of {len(a)} seeds")
            print(f"mean A {sum(a)/len(a):.2f}, mean B {sum(b)/len(b):.2f}")
        ''', result='''
            A beats B on 3 of 5 seeds
            mean A 30.54, mean B 30.36
        ''', run=True),
        P('''Here A wins on more seeds while B has the lower average: the two candidates trade places depending on the
        seed, and their means differ by less than 0.2. The honest conclusion is that neither is clearly better, and the simpler or cheaper one should win. Logging every
        repetition is what makes that conclusion visible; a tracker that only kept the single best run would have
        crowned whichever candidate got the luckiest seed.'''),
        TIP('''Log the duration of each run and the size of the training data too. When two models score the same,
        the one that trains in two minutes instead of two hours is the better production choice, and you will only
        know which is which if you recorded it.'''),

        H('Deciding what to log'),
        P('''A tracker is only as useful as the consistency of what goes into it. Agree on a few conventions before
        the first run and the history stays searchable for years; skip them and you end up with mae, MAE, val_mae and
        mean_abs_err in the same experiment, none comparable with the others.'''),
        TABLE(['Convention', 'Example', 'Why'], [
            ['One name per metric, in lower case', 'mae, recall, roc_auc', 'Searches and comparisons only work on identical names'],
            ['State the data split in the name when it varies', 'val_mae and test_mae', 'Validation and test results must never be mixed up'],
            ['Units in the name or the description', 'latency_ms, size_mb', 'A number without a unit cannot be compared'],
            ['The same tags on every run', 'git_commit, data_sha256, seed', 'Lets you filter to runs that are fairly comparable'],
            ['Readable run names', 'depth-4, ridge-alpha-1', 'Makes the UI and reports readable at a glance'],
        ]),
        P('''MLflow can also log much of this for you. mlflow.sklearn.autolog(), called before training, records the
        estimator's parameters, standard training metrics and the model automatically. Autologging is a good way to
        start, but it logs the metrics it knows about, not the ones your problem needs. Add your own evaluation metric
        on held-out data, and your own tags for the commit and the data, explicitly.'''),

        H('Common mistakes'),
        LIST(
            'Logging only the best run, so the evidence of what did not work, which is half the knowledge, is lost.',
            'Changing the evaluation data between runs and then comparing their metrics as if nothing changed.',
            'Logging metrics from the training data and reading them as if they were test results.',
            'Committing mlflow.db or mlruns/ to Git, where they grow quickly and conflict between teammates.',
            'Loading a model in a service by its file path instead of through a registry alias, so promotion requires a code change.',
        ),

        H('When to use a shared tracking server'),
        P('''The local mlflow.db is ideal for learning and for solo projects. When a team needs one history, MLflow
        can run as a server with mlflow server and a proper database, and every client points at it by setting
        MLFLOW_TRACKING_URI. That server then needs the usual care of any shared service: access control, backups and
        upgrades. Start local, and move to a server when more than one person needs to see the same runs.'''),
        P('''Whichever you use, remember that the tracking store holds information about your data and your models,
        sometimes including example inputs. Treat it with the same care as the data itself: do not expose an MLflow
        server to the internet without authentication, and do not log personal data as parameters, tags or input
        examples. A tracker that leaks customer records has turned a reproducibility tool into a privacy incident.'''),

        H('From tracking to decisions'),
        P('''Tracking is not the goal; better decisions are. The history of runs should let you answer questions such
        as: which parameters have we already tried, so we stop repeating them? Did the last data refresh change the
        results of an unchanged model? Is the model we are about to promote better than the champion on the same data,
        by enough to matter? When a stakeholder asks why the model behaves as it does, which run produced it and what
        did it see?'''),
        P('''Write down the answers to those questions in the run itself. MLflow lets you set a description on a run
        and attach any file as an artifact, so a short markdown note explaining a decision, or a plot that justified
        it, can live next to the numbers. Six months later, the reasoning is worth more than the numbers alone.'''),

        H('In practice'),
        P('''Make tracking automatic rather than optional. Put the logging inside your training script so that every
        run is recorded whether or not you remember, tag each run with the Git commit and the data fingerprint from
        the previous lessons, and let services find their model through a registry alias. Then the question "what is
        in production and where did it come from?" always has a precise answer.'''),

        EX(
            id='ex1', title='Choose the best run under a constraint',
            description='Pick the run a team should promote when accuracy is not the only requirement.',
            instructions='''Each run in the starter code has a name, an mae (lower is better) and a latency_ms. The
            service must answer within 50 ms. Write best_run(runs, max_latency) that returns the name of the run with
            the lowest mae among runs whose latency_ms is at most max_latency, or None if no run qualifies. Print
            best_run(runs, 50) and best_run(runs, 5).''',
            starter='''
                runs = [
                    {"name": "depth-2", "mae": 47.7, "latency_ms": 4},
                    {"name": "depth-8", "mae": 30.1, "latency_ms": 31},
                    {"name": "boosted", "mae": 22.9, "latency_ms": 140},
                ]

                def best_run(runs, max_latency):
                    pass
            ''',
            solution='''
                runs = [
                    {"name": "depth-2", "mae": 47.7, "latency_ms": 4},
                    {"name": "depth-8", "mae": 30.1, "latency_ms": 31},
                    {"name": "boosted", "mae": 22.9, "latency_ms": 140},
                ]

                def best_run(runs, max_latency):
                    allowed = [r for r in runs if r["latency_ms"] <= max_latency]
                    if not allowed:
                        return None
                    return min(allowed, key=lambda r: r["mae"])["name"]

                print(best_run(runs, 50))
                print(best_run(runs, 5))
                # Why: "boosted" has the best mae but breaks the 50 ms requirement, so it
                # is filtered out before the comparison, not after.
            ''',
            expected='''
                depth-8
                depth-2
            ''',
            hint='''Filter first with a list comprehension, then use min(..., key=lambda r: r["mae"]). Remember to
            handle the case where the filtered list is empty.''',
            checks=['def best_run(', 'min(', 'latency_ms'],
            explanation='Filtering before choosing turns the latency limit into a hard constraint rather than something traded against accuracy. The boosted run has the lowest error but answers in 140 ms, so it can never be chosen at 50 ms; returning None when nothing qualifies forces the caller to handle that case.',
        ),
        PRACTICE(
            id='p-mo-l5', title='Track your own experiments',
            description='Add MLflow to the project you have been building.',
            instructions='Work in your project folder with its environment active.',
            items=[
                'Run pip install mlflow skops and add both, pinned, to requirements.txt.',
                'Wrap your training in mlflow.start_run(), log your parameters and metric, and tag the run with the Git commit and the data fingerprint.',
                'Train at least three variants and run mlflow ui; compare them in the browser at http://127.0.0.1:5000.',
                'Log the best model with mlflow.sklearn.log_model, register it, and set the champion alias.',
                'Load it back with mlflow.sklearn.load_model("models:/<your-name>@champion") and check the predictions match.',
            ],
        ),
        SUMMARY(
            'An experiment tracker records parameters, metrics, tags and artifacts for every run, written by the code itself.',
            'MLflow 3 stores runs locally in mlflow.db by default; mlflow ui shows them at http://127.0.0.1:5000.',
            'Runs are only comparable when they share data, split and metric, so tag every run with its data fingerprint and seed.',
            'Recent MLflow saves scikit-learn models with skops by default because pickle can execute code on load.',
            'The registry versions models under a name; aliases such as champion let a service load a model without changing its code.',
        ),
    ],
)

QUIZ = quiz('mo-m2-quiz', 'Module 2 quiz: Reproducibility and experiment tracking', 'mo-m2', [
    Q('scenario', 'Two teammates run the same training script on the same data a week apart and get different scores. Their scripts are identical and both seed the train_test_split. What is the most likely remaining cause?',
      ['The data was too large', 'Their environments have different library versions, or the model itself is not seeded', 'Git stored the code incorrectly', 'The metric is not deterministic by definition'],
      1, 'If code, data and the split are fixed, the remaining sources of difference are the environment (different library versions) and unseeded random steps inside the model, such as a random forest without random_state.',
      ('sklearn-pitfalls', 'Controlling randomness')),
    Q('code-output', 'What does this print?',
      ['True', 'False', 'It raises an error because the seed is reused', 'It depends on the machine'],
      0, 'A generator created from the same seed produces the same sequence, so both draws are identical on any machine with the same NumPy version.',
      ('sklearn-pitfalls', 'Controlling randomness'),
      code='''
          import numpy as np
          a = np.random.default_rng(7).integers(0, 10, size=3)
          b = np.random.default_rng(7).integers(0, 10, size=3)
          print(a.tolist() == b.tolist())
      '''),
    Q('mcq', 'Which of these should normally be committed to the Git repository of an ML project?',
      ['The .venv folder', 'A 2 GB training dataset', 'requirements.txt and the training code', 'The .env file with database credentials'],
      2, 'Code and dependency lists are source files and belong in Git. Environments are rebuilt from requirements.txt, large data needs dedicated storage, and secrets must never be committed.',
      ('git-book', 'What is Git?')),
    Q('find-the-bug', 'This function is meant to fingerprint a data file so that the same file always gives the same hash on Windows and Linux. What is wrong?',
      ['sha256 is too weak for fingerprinting', 'The file is opened in text mode, so line endings can be translated and the bytes hashed can differ between systems', 'hexdigest() should be digest()', 'Nothing is wrong'],
      1, 'A fingerprint must describe the exact bytes on disk. Text mode decodes the file and can translate line endings, so open it with "rb" and hash the bytes.',
      ('py-hashlib', 'hashlib: hash algorithms; update() and hexdigest()'),
      code='''
          import hashlib
          def fingerprint(path):
              with open(path, "r") as f:
                  return hashlib.sha256(f.read().encode()).hexdigest()
      '''),
    Q('true-false', 'True or false: in the MLflow model registry, moving the champion alias to a new version lets a service that loads models:/price-model@champion switch models without changing its code.',
      ['True', 'False'],
      0, 'True. The service refers to the alias, not to a version number or a file path, so promotion and rollback are done by moving the alias.',
      ('mlflow-registry', 'Model version aliases')),
    Q('mcq', 'Why do recent MLflow versions save scikit-learn models in the skops format by default?',
      ['skops files are always smaller', 'Loading a pickle can execute arbitrary code, and skops avoids that risk', 'pickle cannot store scikit-learn models', 'skops is required by the model registry'],
      1, 'Pickle can run arbitrary code during loading, so a pickle from an untrusted source is dangerous. scikit-learn documents skops as the safer persistence format, and MLflow defaults to it outside Databricks.',
      ('sklearn-persistence', 'Security and maintainability limitations of pickle; skops')),
    Q('scenario', 'Run A scored mae 41 on a test set of 200 rows; run B scored mae 38 on a different, smaller test set. What should you conclude?',
      ['B is better because 38 is lower than 41', 'A is better because its test set was larger', 'Nothing yet: the runs were evaluated on different data, so the numbers are not comparable', 'Average them and use the average'],
      2, 'Scores are only comparable when the evaluation data, split and metric match. Re-evaluate both models on the same held-out data before deciding.',
      ('mlflow-tracking', 'Comparing runs')),
], minutes=12)

LESSONS = [L3, L4, L5]
