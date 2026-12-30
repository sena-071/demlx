"""Writing Real Python, module 2: modules, packages, environments, files and command-line programs."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, lesson, quiz

M = ('pc-m2', 'Organising Code and Environments')

L3 = lesson(
    'pc-l3', 'Modules and Packages', 'pc-m2',
    objectives=[
        'Split a growing script into modules with clear responsibilities, and import them correctly',
        'Explain how Python finds modules, what happens on first import, and why the __main__ guard matters',
        'Build a package with __init__.py, relative imports and a small public interface',
        'Diagnose the common import errors: shadowed names, circular imports and wrong working directories',
    ],
    prerequisites=['Lessons 1 and 2 of this course', 'Python Foundations: functions'],
    references=[
        ('py-modules', 'Modules, the module search path and packages'),
        ('pep-8', 'Imports and naming conventions'),
        ('pep-257', 'Module and function docstrings'),
    ],
    blocks=[
        P('''A script that starts at fifty lines and does one job tends to grow. A loader gains a cleaning step, then a
           validation step, then a report, then a second data source, and soon one file of eight hundred lines holds
           everything, with functions that depend on global variables defined three hundred lines away. Nobody can test
           one part without running all of it, and two people cannot work on it at once without conflicts. Modules and
           packages are Python's answer: they let you split code into files and folders with clear responsibilities,
           each importable and testable on its own.'''),
        H('A module is a file'),
        P('''Any file ending in .py is a module, and its name is the file name without the extension. Importing a module runs
           the file from top to bottom, once, and makes the names it defines, its functions, classes and variables,
           available through the module object. There are three common forms of import. import cleaning binds the module
           itself, so you write cleaning.tidy. from cleaning import tidy binds one name directly. import cleaning as cl
           binds the module under a shorter alias, a convention used for libraries such as pandas and NumPy. Avoid from
           cleaning import *, which pulls in every public name and makes it impossible to tell where a name came
           from.'''),
        P('''The example below writes two small modules to disk, then imports them from a third file, exactly as a real
           project would. The first module holds text cleaning; the second holds validation and imports the first. The
           files are written by the example only so that it can run on its own; in a project they would simply exist in
           the folder.'''),
        CODE('python', '''
            from pathlib import Path
            import subprocess, sys

            Path("cleaning.py").write_text(\'\'\'"""Text cleaning for client records."""
            PARTICLES = {"ould", "mint"}

            def tidy(name):
                """Collapse whitespace and apply title case, keeping particles lower case."""
                words = name.split()
                return " ".join(w.lower() if w.lower() in PARTICLES else w.title() for w in words)

            print("cleaning imported")
            \'\'\', encoding="utf-8")

            Path("checks.py").write_text(\'\'\'"""Validation rules."""
            from cleaning import tidy

            def valid_name(name):
                return len(tidy(name).split()) >= 2
            \'\'\', encoding="utf-8")

            Path("main.py").write_text(\'\'\'import cleaning
            import checks
            from cleaning import tidy as clean_name

            print(cleaning.tidy("  aïcha MINT ahmed "))
            print(clean_name("SIDI"), checks.valid_name("SIDI"), checks.valid_name("sidi ould baba"))
            print(cleaning.__name__, cleaning.__doc__)
            \'\'\', encoding="utf-8")

            result = subprocess.run([sys.executable, "main.py"], capture_output=True, text=True, encoding="utf-8")
            print(result.stdout, end="")
            ''', result='''
            cleaning imported
            Aïcha mint Ahmed
            Sidi False True
            cleaning Text cleaning for client records.
            ''', run=True, chain=True),
        P('''cleaning imported is printed once, although cleaning is imported three times: by checks, by main directly and
           again under an alias. Python keeps every imported module in a cache, the dictionary sys.modules, and a second
           import simply returns the cached module without running the file again. This is why module-level code should
           be limited to definitions and cheap constants: anything else, such as printing, reading a large file or
           connecting to a database, happens as a side effect of importing, often at a surprising moment. The module's
           docstring, its first string literal, is available as __doc__ and is what help() displays.'''),
        H('The __main__ guard'),
        P('''When Python runs a file directly, as in python report.py, it gives that module the name __main__ instead of
           its file name. Testing for this name lets a file work both as a program and as an importable module. Code under
           if __name__ == "__main__": runs only when the file is executed directly, so a test, a notebook or another
           module can import its functions without triggering the program's work.'''),
        CODE('python', '''
            Path("report.py").write_text(\'\'\'def summarise(amounts):
                return {"count": len(amounts), "total": sum(amounts)}

            def main():
                print("report:", summarise([1500, 300, 820]))

            print("module name is", __name__)
            if __name__ == "__main__":
                main()
            \'\'\', encoding="utf-8")
            Path("uses_report.py").write_text(\'\'\'from report import summarise
            print("imported:", summarise([10, 20]))
            \'\'\', encoding="utf-8")

            for script in ["report.py", "uses_report.py"]:
                out = subprocess.run([sys.executable, script], capture_output=True, text=True, encoding="utf-8").stdout
                print(f"$ python {script}")
                print(out, end="")
            ''', result='''
            $ python report.py
            module name is __main__
            report: {'count': 3, 'total': 2620}
            $ python uses_report.py
            module name is report
            imported: {'count': 2, 'total': 30}
            ''', run=True, chain=True),
        P('''Run directly, the file's name is __main__ and the report runs. Imported, its name is report, and only the
           function definition is used. Putting the program's work in a main function, called from the guard, is a
           widely used convention: it keeps the module importable, keeps variables out of the global scope, and makes the
           entry point obvious to a reader.'''),
        H('How Python finds a module'),
        P('''When you write import cleaning, Python searches the directories listed in sys.path, in order, and uses the
           first match. The list begins with the directory of the script being run (or the current directory in an
           interactive session), followed by the directories in the PYTHONPATH environment variable if it is set, the
           standard library, and the site-packages directory where pip installs third-party packages. Two problems follow
           from this order.'''),
        LIST(
            '''Shadowing. A file of your own named csv.py, random.py, json.py or pandas.py, in the script's directory,
               is found before the real module. Importing csv then imports your file, and the error, often an
               AttributeError about a missing function, seems to make no sense. Never give a module the name of a
               standard or installed library.''',
            '''Working-directory surprises. Code that imports sibling modules works when run from its own folder and
               fails with ModuleNotFoundError when run from elsewhere, or when a notebook in another folder tries to import
               it. The robust fix is to make the code an installable package, which the next lesson shows; adding paths
               to sys.path by hand works but is fragile.''',
        ),
        CODE('python', '''
            Path("random.py").write_text("print('this is my random.py, not the standard library')\\n", encoding="utf-8")
            Path("draw.py").write_text("import random\\nprint(random.randint(1, 6))\\n", encoding="utf-8")
            run = subprocess.run([sys.executable, "draw.py"], capture_output=True, text=True, encoding="utf-8")
            print(run.stdout, end="")
            print(run.stderr.strip().splitlines()[-1].split(" (")[0])
            ''', result='''
            this is my random.py, not the standard library
            AttributeError: module 'random' has no attribute 'randint'
            ''', run=True, chain=True),
        P('''The file named random.py in the same folder was imported instead of the standard library, so randint does not
           exist. Recent versions of Python append a hint to this message, in brackets, suggesting that a local file
           may be shadowing the library; the example cuts the hint off only because it contains a temporary path. A
           shadowed module is the first thing to check whenever a well-known library seems to be missing a function.'''),
        H('Packages'),
        P('''A package is a directory of modules. Adding a file named __init__.py makes the directory a regular package,
           which you import with dotted names such as pipeline.clean. The __init__.py file runs when the package is first
           imported and is the place to define the package's public interface: importing the most useful names into it
           lets users write from pipeline import load instead of remembering which submodule holds each function. Inside
           a package, modules can import each other with relative imports, where a leading dot means the current package,
           so that the package keeps working if it is renamed or moved.'''),
        CODE('python', '''
            files = {
                "pipeline/__init__.py": \'\'\'"""A small loading pipeline."""
            from .load import load
            __all__ = ["load"]
            __version__ = "0.1.0"
            \'\'\',
                "pipeline/clean.py": \'\'\'def clean_amount(text):
                return float(text.replace(" ", "").replace(",", "."))
            \'\'\',
                "pipeline/load.py": \'\'\'from .clean import clean_amount

            def load(rows):
                return [clean_amount(r) for r in rows]
            \'\'\',
                "run_pipeline.py": \'\'\'import pipeline
            from pipeline import load
            from pipeline.clean import clean_amount
            print(pipeline.__version__, load(["1 500,50", "300"]), clean_amount("2,5"))
            \'\'\',
            }
            for name, body in files.items():
                Path(name).parent.mkdir(parents=True, exist_ok=True)
                Path(name).write_text(body, encoding="utf-8")
            out = subprocess.run([sys.executable, "run_pipeline.py"], capture_output=True, text=True, encoding="utf-8")
            print(out.stdout, end="")
            ''', result='''
            0.1.0 [1500.5, 300.0] 2.5
            ''', run=True, chain=True),
        P('''The package exposes load at its top level, through __init__.py, while clean_amount remains reachable through its
           submodule for anyone who needs it. __all__ lists the names that from pipeline import * would import and, more
           usefully, documents the public interface. __version__ is a common convention for recording the package
           version. Keep __init__.py short: importing many heavy submodules there slows down every import of the package,
           even by code that needs only one function.'''),
        TABLE(['Layout', 'Purpose'], [
            ['pipeline/__init__.py', 'marks the package and defines its public interface'],
            ['pipeline/clean.py, load.py, validate.py', 'one module per responsibility'],
            ['pipeline/__main__.py', 'optional: lets python -m pipeline run the package as a program'],
            ['tests/test_clean.py', 'tests, outside the package, one file per module (module 5)'],
            ['pyproject.toml', 'project metadata and dependencies (next lesson)'],
        ]),
        H('Absolute or relative imports'),
        P('''Inside a package, from .clean import clean_amount and from pipeline.clean import clean_amount do the same thing.
           PEP 8 recommends absolute imports as more readable, and accepts explicit relative imports inside packages,
           especially in deep hierarchies. Either is fine if used consistently. What does not work is running a module
           inside a package directly, as in python pipeline/load.py: Python then treats load.py as a top-level script with
           no parent package, and the relative import fails with an ImportError. Run modules inside packages with
           python -m pipeline.load from the project root instead, which keeps the package context.'''),
        H('Circular imports'),
        P('''A circular import happens when module a imports module b and b imports a. Python starts executing a, reaches
           the import of b, starts executing b, reaches the import of a and receives the partly initialised a from the
           cache. If b then uses a name that a has not yet defined, an ImportError or AttributeError follows. Many Python
           versions say that the module is partially initialized, most likely due to a circular import; Python 3.14, used
           for the example below, instead appends a hint about renaming the file, which is misleading here. Whatever the
           wording, the traceback shows the two modules importing each other. The fix is almost always a better division of
           responsibilities: move the shared code into a third module that both import, so that dependencies flow in one
           direction. Deferring an import into the function that needs it also breaks the cycle, but treats the symptom
           rather than the cause.'''),
        CODE('python', '''
            Path("orders.py").write_text("from customers import vip\\nTAX = 0.16\\n", encoding="utf-8")
            Path("customers.py").write_text("from orders import TAX\\nvip = {'C-01'}\\n", encoding="utf-8")
            Path("start.py").write_text("import orders\\n", encoding="utf-8")
            err = subprocess.run([sys.executable, "start.py"], capture_output=True, text=True, encoding="utf-8").stderr
            print(err.strip().splitlines()[-1].split(" (")[0])
            ''', result='''
            ImportError: cannot import name 'TAX' from 'orders'
            ''', run=True, chain=True),
        P('''The example prints only the start of the last line, because the hint that follows contains a temporary path.
           orders starts, imports customers, which tries to import TAX from orders before orders has defined it. Moving
           TAX into a separate settings module that both import removes the cycle. The example's rate is only a value
           for the demonstration, not a statement of any real tax rate.'''),
        H('Designing module boundaries'),
        P('''Good modules have one reason to change. A common and effective split for data code separates input and output
           (reading files, calling APIs, writing to databases) from pure transformations (functions that take values and
           return values without side effects) and from configuration (paths, thresholds, credentials read from the
           environment). Pure transformation modules are the easiest to test and reuse, because they need no files,
           networks or databases. Keep the dependency direction simple: the input and output module and the
           transformation module may import configuration, the entry point imports everything, and transformations
           import nothing from input and output.'''),
        TIP('''Name modules and packages in short lower-case words, with underscores only if they improve readability, as
           PEP 8 recommends: clean.py, load.py, mobile_money.py. Give each module a one-line docstring saying what it is
           for; if you cannot write that line, the module probably has more than one job.'''),
        H('Common mistakes'),
        LIST(
            'Naming a file after a standard or installed library, such as random.py, csv.py or pandas.py.',
            'Doing real work at module level, so that importing the module triggers it.',
            'Running a module inside a package directly instead of with python -m, which breaks relative imports.',
            'Circular imports between modules that should share a third module.',
            'Using from module import *, which hides where names come from.',
        ),
        EX('ex1', 'Add a __main__ guard',
           'Make a module importable without running its program.',
           '''The starter writes a module tool.py whose last line calls main() unconditionally, then imports it from
              another script. Change the module so that main() runs only when tool.py is executed directly. The checker
              runs the importing script, which must print only "double: 8", and then runs tool.py itself, which must
              print "running tool".''',
           solution='''
            from pathlib import Path
            import subprocess, sys

            Path("tool.py").write_text(\'\'\'def double(x):
                return 2 * x

            def main():
                print("running tool")

            if __name__ == "__main__":
                main()
            \'\'\', encoding="utf-8")
            Path("caller.py").write_text("from tool import double\\nprint('double:', double(4))\\n", encoding="utf-8")
            for script in ["caller.py", "tool.py"]:
                print(subprocess.run([sys.executable, script], capture_output=True, text=True).stdout, end="")
            ''',
           expected='''
            double: 8
            running tool
            ''',
           hint='Wrap the call to main() in if __name__ == "__main__":.',
           hints=['When tool.py is imported, its __name__ is "tool", not "__main__".'],
           checks=['if __name__ == "__main__":'],
           starter='''
            from pathlib import Path
            import subprocess, sys

            Path("tool.py").write_text(\'\'\'def double(x):
                return 2 * x

            def main():
                print("running tool")

            main()
            \'\'\', encoding="utf-8")
            Path("caller.py").write_text("from tool import double\\nprint('double:', double(4))\\n", encoding="utf-8")
            for script in ["caller.py", "tool.py"]:
                print(subprocess.run([sys.executable, script], capture_output=True, text=True).stdout, end="")
            ''',
           explanation='''Without the guard, importing tool from caller.py ran main() as a side effect and printed
              "running tool" before "double: 8". With the guard, importing defines the functions only.'''),
        EX('ex2', 'Build a package with a public interface',
           'Create a package and expose one function at its top level.',
           '''Create a package money with two modules: money/convert.py defining old_to_new(amount), which converts old
              ouguiyas to new ouguiyas by dividing by 10, and money/__init__.py, which imports old_to_new with a relative
              import so that from money import old_to_new works. Write and run a script that prints old_to_new(12000).''',
           solution='''
            from pathlib import Path
            import subprocess, sys

            Path("money").mkdir(exist_ok=True)
            Path("money/convert.py").write_text("def old_to_new(amount):\\n    return amount / 10\\n", encoding="utf-8")
            Path("money/__init__.py").write_text("from .convert import old_to_new\\n", encoding="utf-8")
            Path("use_money.py").write_text("from money import old_to_new\\nprint(old_to_new(12000))\\n", encoding="utf-8")
            print(subprocess.run([sys.executable, "use_money.py"], capture_output=True, text=True).stdout, end="")
            ''',
           expected='''
            1200.0
            ''',
           hint='The relative import inside __init__.py is from .convert import old_to_new.',
           hints=['Create the directory with Path("money").mkdir(exist_ok=True) before writing files into it.'],
           checks=['from .convert import old_to_new'],
           starter='''
            from pathlib import Path
            import subprocess, sys
            ''',
           explanation='''The 2018 redenomination replaced ten old ouguiyas with one new ouguiya, so 12,000 UM is 1,200 MRU.
              Exposing the function in __init__.py hides the internal layout from users of the package.'''),
        SUMMARY(
            'A module is a .py file; importing runs it once and caches it in sys.modules.',
            'Keep module-level code to definitions; put the program in main() behind the __main__ guard.',
            'Python searches sys.path in order, so a local file can shadow a library of the same name.',
            'A package is a directory with __init__.py, which defines its public interface; run its modules with python -m.',
            'Break circular imports by moving shared code into a third module, and keep dependencies flowing one way.',
        ),
    ])

L4 = lesson(
    'pc-l4', 'Environments, Files and Command-Line Programs', 'pc-m2',
    objectives=[
        'Create and use a virtual environment, install packages with pip, and record dependencies reproducibly',
        'Describe a project in pyproject.toml and install it in editable mode',
        'Work with files and folders portably using pathlib, and read and write CSV and JSON safely',
        'Turn a script into a command-line program with argparse, configuration from the environment and exit codes',
    ],
    prerequisites=['Lesson 3 of this course'],
    references=[
        ('py-venv', 'venv: creating virtual environments'),
        ('pypa-pyproject', 'Writing your pyproject.toml'),
        ('py-pathlib', 'pathlib: object-oriented filesystem paths'),
        ('py-csv', 'csv: reading and writing CSV files'),
    ],
    blocks=[
        P('''Code that runs on your laptop is only half finished. It also has to run on a colleague's machine, on a server,
           in a scheduled job and in a year's time, after every library it uses has released new versions. Three habits
           make that possible: isolating each project's dependencies in a virtual environment, describing the project
           and its dependencies in a standard file, and writing code that does not depend on where it is run from. This
           lesson covers all three, then shows how to turn a script into a small command-line program that a scheduler,
           or another person, can run with options.'''),
        H('Virtual environments'),
        P('''A virtual environment is a folder containing its own Python interpreter link and its own site-packages
           directory. Packages installed while it is active go into that folder, not into the system Python, so each
           project can have its own versions: one project on pandas 2, another on pandas 3, without conflict. Deleting
           the folder removes everything, and recreating it from a list of dependencies takes a minute. The standard
           library module venv creates environments; the commands below are run in a terminal, not in Python, and are
           shown for both families of operating system.'''),
        CODE('bash', '''
            # create an environment in the folder .venv (once per project)
            python -m venv .venv

            # activate it: Windows (PowerShell), then macOS and Linux
            .venv\\Scripts\\Activate.ps1
            source .venv/bin/activate

            # install packages into it, then check where Python now comes from
            python -m pip install pandas pytest
            python -c "import sys; print(sys.prefix)"

            # leave the environment
            deactivate
            '''),
        P('''Activating an environment only changes which python and pip are found first on the command line; it is a
           convenience, not a requirement. Running .venv/bin/python, or .venv\\Scripts\\python.exe on Windows, uses the
           environment without activating it, which is how schedulers and editors usually do it. Writing python -m pip
           instead of plain pip guarantees that packages are installed for the interpreter you are actually using, the
           most common source of the error "I installed it but Python cannot find it". The environment folder is
           machine-specific and should never be committed to version control; add .venv to .gitignore.'''),
        H('Recording dependencies'),
        P('''An environment that cannot be recreated is a liability. There are two complementary records. The first states
           what the project needs, with loose version ranges: pandas at least 2.2, for example. The second, a lock file,
           records the exact version of every installed package, including indirect dependencies, so that an environment
           can be rebuilt identically. pip freeze produces the second kind, a requirements file pinned with ==, which pip
           install -r requirements.txt reproduces.'''),
        CODE('bash', '''
            python -m pip freeze > requirements.txt       # exact versions of everything installed
            python -m pip install -r requirements.txt     # rebuild the same environment elsewhere
            python -m pip list --outdated                 # see what could be upgraded
            '''),
        P('''Pinned files guarantee reproducibility but age: security fixes arrive in new versions, so the pins need to be
           updated deliberately, tested, and committed, rather than drifting silently. Tools such as pip-tools, Poetry and
           uv automate the two-level pattern of declared ranges and a generated lock file. Any of them is a good choice;
           what matters is that the project has both records and that they are in version control.'''),
        H('Describing a project with pyproject.toml'),
        P('''pyproject.toml is the standard file describing a Python project: its name, version, the Python versions it
           supports, its dependencies, optional groups of dependencies such as those needed only for testing, and the
           commands it installs. With it, the package from the previous lesson can be installed into an environment with
           pip, which puts it on sys.path wherever the code is run from and ends the working-directory problems seen
           earlier. Installing in editable mode, with the -e flag, links the installed package to your source folder, so
           changes take effect without reinstalling.'''),
        CODE('toml', '''
            [build-system]
            requires = ["setuptools>=69"]
            build-backend = "setuptools.build_meta"

            [project]
            name = "pipeline"
            version = "0.1.0"
            description = "Load and validate mobile-money transactions"
            requires-python = ">=3.11"
            dependencies = ["pandas>=2.2"]

            [project.optional-dependencies]
            test = ["pytest>=8"]

            [project.scripts]
            load-transactions = "pipeline.cli:main"
            '''),
        P('''With this file at the project root and the package in a pipeline folder beside it, python -m pip install -e
           ".[test]" installs the package, pandas and pytest into the active environment, and creates a command named
           load-transactions that calls the main function in pipeline/cli.py. Many projects place the package inside a
           src folder, which prevents tests from accidentally importing the uninstalled copy; the packaging guide
           describes both layouts. TOML is a simple configuration format that Python can read with the standard library
           module tomllib.'''),
        H('Paths that work everywhere'),
        P('''Windows separates folders with backslashes and macOS and Linux with forward slashes, and code that builds paths
           by gluing strings together breaks when it moves between them. The pathlib module represents paths as objects:
           the / operator joins them correctly on every system, and methods read and write files, list folders and
           inspect names. The most important habit is to locate files relative to something stable, such as the folder
           containing the code, rather than the current working directory, which depends on where the program was
           started.'''),
        CODE('python', '''
            from pathlib import Path

            root = Path("project")
            raw = root / "data" / "raw"
            raw.mkdir(parents=True, exist_ok=True)
            (raw / "ksar_2026-03.csv").write_text("id,amount\\nT-1,1500\\nT-2,300\\n", encoding="utf-8")
            (raw / "arafat_2026-03.csv").write_text("id,amount\\nT-9,820.5\\n", encoding="utf-8")
            (raw / "notes.txt").write_text("not data", encoding="utf-8")

            for path in sorted(raw.glob("*.csv")):
                district, month = path.stem.split("_")
                print(path.name, "|", path.suffix, "|", district, month, "|", path.parent.as_posix())

            target = root / "data" / "clean" / "transactions.csv"
            print(target.as_posix(), target.exists(), target.with_suffix(".parquet").name)
            print([p.name for p in sorted(raw.iterdir()) if p.is_file()])
            ''', result='''
            arafat_2026-03.csv | .csv | arafat 2026-03 | project/data/raw
            ksar_2026-03.csv | .csv | ksar 2026-03 | project/data/raw
            project/data/clean/transactions.csv False transactions.parquet
            ['arafat_2026-03.csv', 'ksar_2026-03.csv', 'notes.txt']
            ''', run=True, chain=True),
        P('''glob finds files matching a pattern, here every CSV file, ignoring the notes; sorted makes the order
           deterministic, since the order in which the operating system lists files is not guaranteed. stem, suffix, name
           and parent take a path apart without any string slicing, and with_suffix builds a related name. Inside a
           module, Path(__file__).resolve().parent gives the folder containing that module, a stable anchor for finding
           data files shipped with the code, whatever the working directory.'''),
        H('Reading and writing CSV and JSON safely'),
        P('''The csv module handles the details that make CSV deceptively hard: quoted fields containing commas, embedded
           newlines and different delimiters. DictReader yields one dictionary per row, keyed by the header. Open CSV
           files with newline="" as the documentation requires, so that the module itself controls line endings, and with
           an explicit encoding. The json module converts between Python dictionaries and lists and JSON text; pass
           ensure_ascii=False to keep accented characters readable in the output file.'''),
        CODE('python', '''
            import csv
            import json

            rows = []
            for path in sorted(raw.glob("*.csv")):
                with open(path, newline="", encoding="utf-8") as f:
                    for record in csv.DictReader(f):
                        rows.append({"district": path.stem.split("_")[0], "id": record["id"], "amount": float(record["amount"])})

            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["district", "id", "amount"])
                writer.writeheader()
                writer.writerows(rows)
            print(target.read_text(encoding="utf-8"), end="")

            summary = {"source": "Ksar et Arafat", "rows": len(rows), "total": sum(r["amount"] for r in rows)}
            (root / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
            print(json.loads((root / "summary.json").read_text(encoding="utf-8")))
            ''', result='''
            district,id,amount
            arafat,T-9,820.5
            ksar,T-1,1500.0
            ksar,T-2,300.0
            {'source': 'Ksar et Arafat', 'rows': 3, 'total': 2620.5}
            ''', run=True, chain=True),
        WARN('''Writing a file in place is risky: if the program crashes halfway, the file is left truncated and the old
           data is gone. For files that matter, write to a temporary file in the same folder and then replace the target
           with Path.replace, which is atomic on most systems when both are on the same drive, so readers see either the
           old file or the new one, never half of each.'''),
        H('Configuration from the environment'),
        P('''Paths, thresholds and especially credentials should not be written into code. Credentials in code end up in
           version control, where they are effectively public, and hard-coded paths stop the code running anywhere else.
           Read configuration from environment variables instead, with os.environ.get and a sensible default for
           settings that have one, and fail clearly at start-up when a required setting such as a database password is
           missing. A local .env file can hold values during development, provided it is listed in .gitignore and never
           committed.'''),
        P('''Settings that are not secret but too numerous for environment variables, such as a list of districts, column
           names or validation thresholds, belong in a configuration file kept in version control. TOML, the format of
           pyproject.toml, is a good choice: it is readable, supports comments, and the standard library module tomllib
           reads it into ordinary dictionaries and lists. tomllib only reads; the file is edited by people.'''),
        CODE('python', '''
            import os
            import tomllib

            (root / "settings.toml").write_text(\'\'\'# loader settings
            [input]
            folder = "data/raw"
            pattern = "*.csv"

            [checks]
            min_amount = 100
            districts = ["Ksar", "Arafat", "Riyad"]
            \'\'\', encoding="utf-8")

            with open(root / "settings.toml", "rb") as f:
                settings = tomllib.load(f)
            min_amount = float(os.environ.get("MIN_AMOUNT", settings["checks"]["min_amount"]))
            print(settings["input"], settings["checks"]["districts"], min_amount)
            ''', result='''
            {'folder': 'data/raw', 'pattern': '*.csv'} ['Ksar', 'Arafat', 'Riyad'] 100.0
            ''', run=True, chain=True),
        P('''tomllib.load requires the file to be opened in binary mode, "rb", because TOML is defined to be UTF-8 and the
           module decodes it itself. The last line shows a common layering of configuration: the file provides the
           default, and an environment variable, when set, overrides it for one run or one machine without editing the
           file. Whatever the layering, log the effective settings at start-up, so that anyone reading a failed run's log
           knows exactly which values it used.'''),
        H('A command-line program'),
        P('''A script becomes a program when people can run it with options instead of editing it. The argparse module parses
           command-line arguments, generates a --help message, converts types and reports errors for invalid input. A
           well-behaved program also returns an exit code: zero for success and non-zero for failure, which is how
           schedulers, shell scripts and CI systems know whether it worked. The program below loads every CSV file in a
           folder and fails with exit code 1 if any amount is below a threshold; it is run here with
           subprocess, exactly as a scheduler would run it.'''),
        CODE('python', '''
            Path("loader.py").write_text(\'\'\'"""Load transaction files and check amounts."""
            import argparse, csv, os, sys
            from pathlib import Path

            def parse_args(argv=None):
                parser = argparse.ArgumentParser(description=__doc__)
                parser.add_argument("folder", type=Path, help="folder containing CSV files")
                parser.add_argument("--min-amount", type=float, default=float(os.environ.get("MIN_AMOUNT", "0")),
                                    help="reject amounts below this value (default: $MIN_AMOUNT or 0)")
                parser.add_argument("--verbose", action="store_true")
                return parser.parse_args(argv)

            def main(argv=None):
                args = parse_args(argv)
                files = sorted(args.folder.glob("*.csv"))
                if not files:
                    print(f"error: no CSV files in {args.folder.as_posix()}", file=sys.stderr)
                    return 2
                bad = 0
                for path in files:
                    with open(path, newline="", encoding="utf-8") as f:
                        for row in csv.DictReader(f):
                            if float(row["amount"]) < args.min_amount:
                                bad += 1
                                if args.verbose:
                                    print(f"{path.name}: {row['id']} below {args.min_amount}")
                print(f"checked {len(files)} files: {bad} amount(s) below {args.min_amount}")
                return 1 if bad else 0

            if __name__ == "__main__":
                sys.exit(main())
            \'\'\', encoding="utf-8")

            import os, subprocess, sys
            runs = [({}, ["project/data/raw"]), ({}, ["project/data/raw", "--min-amount", "500", "--verbose"]),
                    ({"MIN_AMOUNT": "1000"}, ["project/data/raw"]), ({}, ["project/empty"])]
            for extra_env, argv in runs:
                p = subprocess.run([sys.executable, "loader.py", *argv], capture_output=True, text=True,
                                   env=dict(os.environ, **extra_env))
                prefix = "".join(f"{key}={value} " for key, value in extra_env.items())
                print(f"$ {prefix}python loader.py {' '.join(argv)}")
                print((p.stdout + p.stderr).strip())
                print("exit code", p.returncode)
            ''', result='''
            $ python loader.py project/data/raw
            checked 2 files: 0 amount(s) below 0.0
            exit code 0
            $ python loader.py project/data/raw --min-amount 500 --verbose
            ksar_2026-03.csv: T-2 below 500.0
            checked 2 files: 1 amount(s) below 500.0
            exit code 1
            $ MIN_AMOUNT=1000 python loader.py project/data/raw
            checked 2 files: 2 amount(s) below 1000.0
            exit code 1
            $ python loader.py project/empty
            error: no CSV files in project/empty
            exit code 2
            ''', run=True, chain=True),
        P('''The four runs show the program's whole contract. A clean folder exits with 0. Amounts below the threshold
           exit with 1, and --verbose names each offending record. A missing or empty folder is a different kind of
           failure, a usage error, so it exits with 2 and writes its message to standard error, where logs and
           schedulers look for problems, rather than to standard output, which may be piped into another program. In
           real use, a scheduler would see any non-zero code and mark the run as failed. The
           threshold can come from the command line, from the MIN_AMOUNT environment variable, or from the default, in
           that order of priority, which is the usual convention. main takes an optional argv list, so tests can call
           main(["folder", "--min-amount", "500"]) directly without starting a new process.'''),
        H('Common mistakes'),
        LIST(
            'Installing packages into the system Python, so that projects interfere with each other.',
            'Committing the .venv folder, or not committing any record of dependencies.',
            'Building paths with string concatenation and backslashes.',
            'Locating data files relative to the working directory instead of the code.',
            'Writing credentials into code, and programs that always exit with code 0 even when they fail.',
            'Reading configuration in many places instead of once at start-up, so that parts of one run can disagree.',
        ),
        EX('ex1', 'Find and summarise files with pathlib',
           'List files by pattern and take their names apart.',
           '''The starter creates a folder reports with four files. For every file whose suffix is .csv, in sorted order,
              print its stem and its number of data rows (lines after the header), separated by a space. Finish with
              "total <n> rows".''',
           solution='''
            from pathlib import Path

            folder = Path("reports")
            folder.mkdir(exist_ok=True)
            for name, text in [("kiffa.csv", "id\\n1\\n"), ("atar.csv", "id\\n1\\n2\\n"), ("readme.md", "x"), ("rosso.csv", "id\\n")]:
                (folder / name).write_text(text, encoding="utf-8")

            total = 0
            for path in sorted(folder.glob("*.csv")):
                rows = len(path.read_text(encoding="utf-8").splitlines()) - 1
                total += rows
                print(path.stem, rows)
            print(f"total {total} rows")
            ''',
           expected='''
            atar 2
            kiffa 1
            rosso 0
            total 3 rows
            ''',
           hint='folder.glob("*.csv") finds the CSV files, and path.stem gives the name without the suffix.',
           hints=['Sort the paths so that the order does not depend on the operating system.',
                  'read_text().splitlines() gives the lines; subtract one for the header.'],
           checks=['.glob("*.csv")', '.stem'],
           starter='''
            from pathlib import Path

            folder = Path("reports")
            folder.mkdir(exist_ok=True)
            for name, text in [("kiffa.csv", "id\\n1\\n"), ("atar.csv", "id\\n1\\n2\\n"), ("readme.md", "x"), ("rosso.csv", "id\\n")]:
                (folder / name).write_text(text, encoding="utf-8")
            ''',
           explanation='''glob skips readme.md, sorting makes the order deterministic, and stem avoids slicing file names
              by hand. Counting lines rather than bytes also keeps the answer the same on every operating system, since
              Windows writes two bytes for each line ending.'''),
        EX('ex2', 'A small command-line program',
           'Parse arguments and return an exit code.',
           '''Write main(argv) using argparse with a positional integer argument count and an optional --limit integer
              defaulting to 10. It prints "ok" and returns 0 if count is at most limit, and otherwise prints "too many"
              and returns 1. Print the return values of main(["4"]) and main(["40", "--limit", "20"]).''',
           solution='''
            import argparse

            def main(argv=None):
                parser = argparse.ArgumentParser()
                parser.add_argument("count", type=int)
                parser.add_argument("--limit", type=int, default=10)
                args = parser.parse_args(argv)
                if args.count <= args.limit:
                    print("ok")
                    return 0
                print("too many")
                return 1

            print(main(["4"]), main(["40", "--limit", "20"]))
            ''',
           expected='''
            ok
            too many
            0 1
            ''',
           hint='parser.add_argument("count", type=int) declares a positional integer.',
           hints=['Passing an explicit list to parse_args lets you test without a real command line.'],
           checks=['argparse.ArgumentParser', 'type=int'],
           starter='''
            import argparse
            ''',
           explanation='''Both calls run before print shows their results, so the two messages come first. Accepting argv
              makes the program testable; in the real script, sys.exit(main()) passes the return value to the operating
              system.'''),
        SUMMARY(
            'Give every project its own virtual environment, and install with python -m pip.',
            'Record declared dependencies and an exact lock, and commit both; never commit the environment.',
            'Describe the project in pyproject.toml and install it in editable mode to end import-path problems.',
            'Use pathlib for portable paths, anchor data files to the code, and read CSV and JSON with explicit encodings.',
            'Build programs with argparse, configuration from the environment, messages on stderr and meaningful exit codes.',
        ),
    ])

LESSONS = [L3, L4]

QUIZ = quiz('pc-m2-quiz', 'Module 2 quiz: Organising code and environments', 'pc-m2', difficulty='Intermediate',
            minutes=10, questions=[
    Q('mcq', 'A module prints a message at top level and is imported three times in one program. How many times is the message printed?',
      ['Once', 'Three times', 'Never', 'Once per importing module'], 0,
      '''Imported modules are cached in sys.modules; later imports reuse the cached module.''',
      ('py-modules', 'More on modules')),
    Q('code-output', 'This file is saved as report.py and imported by another script. What does the import print?',
      ['report', '__main__', 'main', 'Nothing'], 0,
      '''An imported module's __name__ is its module name; only a file run directly is named __main__.''',
      ('py-modules', 'Executing modules as scripts'),
      code='''
        print(__name__)
        if __name__ == "__main__":
            print("running")
        '''),
    Q('scenario', 'import random; random.randint(1, 6) fails with "module random has no attribute randint". What is the most likely cause?',
      ['randint was removed from Python', 'A file named random.py in the script folder shadows the standard library', 'The random module needs to be installed with pip', 'randint needs a seed'], 1,
      '''The script's own folder is searched first, so a local file with a library's name is imported instead.''',
      ('py-modules', 'The module search path')),
    Q('mcq', 'What is the purpose of __init__.py in a package directory?',
      ['It stores compiled bytecode', 'It marks a regular package and defines what importing the package provides', 'It lists the dependencies', 'It is required in every folder of a project'], 1,
      '''It runs on first import and commonly imports the public names.''',
      ('py-modules', 'Packages')),
    Q('find-the-bug', 'pipeline/load.py contains from .clean import clean_amount. Running python pipeline/load.py fails. Why?',
      ['clean.py is missing', 'Run directly, load.py has no parent package, so the relative import fails; use python -m pipeline.load', 'Relative imports are not allowed in Python 3', 'The dot should be two dots'], 1,
      '''python -m keeps the package context that relative imports need.''',
      ('py-modules', 'Intra-package references')),
    Q('true-false', 'True or false: activating a virtual environment is required before its Python can be used.',
      ['True', 'False'], 1,
      '''Running the environment's python executable directly uses the environment without activation.''',
      ('py-venv', 'How venvs work')),
    Q('mcq', 'Why prefer python -m pip install over pip install?',
      ['It is faster', 'It installs into the environment of the interpreter you are actually running', 'It installs globally', 'It skips dependency resolution'], 1,
      '''A bare pip on the PATH may belong to a different interpreter.''',
      ('py-venv', 'Creating virtual environments')),
    Q('code-output', 'What does this print (on any operating system)?',
      ['ksar_2026-03 .csv data', 'ksar_2026-03.csv csv data', 'ksar .csv raw', 'ksar_2026-03 csv raw'], 0,
      '''stem drops the suffix, suffix keeps the dot, and parent.name is the last folder name.''',
      ('py-pathlib', 'PurePath properties'),
      code='''
        from pathlib import Path
        p = Path("project") / "data" / "ksar_2026-03.csv"
        print(p.stem, p.suffix, p.parent.name)
        '''),
    Q('scenario', 'A nightly loader finds invalid records. What should it do so that the scheduler marks the run as failed?',
      ['Print the word error', 'Exit with a non-zero exit code', 'Write a file called failed.txt', 'Raise and catch an exception'], 1,
      '''Schedulers, shells and CI systems read the exit code: zero means success.''',
      ('py-errors', 'Raising exceptions')),
    Q('multiple-answer', '''Which belong in version control? (1) pyproject.toml (2) the .venv folder (3) a pinned requirements or lock
       file (4) a .env file with database passwords''',
      ['1 and 3', '1, 2 and 3', '2 and 4', 'All four'], 0,
      '''Environments are rebuilt from the records; secrets never go into the repository.''',
      ('pypa-pyproject', 'Writing your pyproject.toml')),
])
