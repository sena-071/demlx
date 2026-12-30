"""Writing Real Python, module 5: debugging methodically, testing with pytest and keeping code clean."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, lesson, quiz

M = ('pc-m5', 'Debugging, Testing and Clean Code')

L9 = lesson(
    'pc-l9', 'Debugging Methodically', 'pc-m5',
    objectives=[
        'Apply a repeatable method to find bugs: reproduce, minimise, hypothesise, test, fix and prevent',
        'Use targeted prints, assertions and the pdb debugger to inspect a running program',
        'Recognise the bug families most common in data code, from aliasing to floating-point comparison',
        'Isolate the records or changes that trigger a failure',
    ],
    prerequisites=['Lessons 1 to 8 of this course'],
    references=[
        ('py-pdb', 'pdb: debugger commands and breakpoint()'),
        ('py-errors', 'Errors and exceptions'),
        ('py-logging', 'Logging guide'),
    ],
    blocks=[
        P('''Every programmer writes bugs; what separates experienced programmers is how quickly and reliably they find them.
           Debugging by changing things until the symptom disappears sometimes works, but it often hides the cause rather
           than removing it, and it does not scale to bugs that appear once a week on a server. A methodical approach is
           faster on average and leaves behind a test that stops the bug from returning. This lesson teaches that method
           and the tools that support it, using bugs typical of data code.'''),
        H('A method for debugging'),
        LIST(
            '''Reproduce. Find inputs that trigger the bug every time. A bug you cannot reproduce cannot be confirmed as
               fixed.''',
            '''Minimise. Shrink the input and the code until the bug still appears but nothing irrelevant remains. Often
               the cause becomes obvious during this step.''',
            '''Hypothesise. State a specific, testable explanation: the totals for every month are equal because the
               months share one list.''',
            '''Test the hypothesis. Inspect the program to confirm or reject it, with a print, an assertion or a
               debugger. If it is rejected, form a new one; do not change code on a hunch.''',
            '''Fix the cause, not the symptom, and make the smallest change that does so.''',
            '''Prevent. Write a test that fails without the fix and passes with it, so the bug can never silently
               return.''',
        ),
        H('A bug to find'),
        P('''The function below should total payments by month. Its output is clearly wrong: every month shows the same
           total, the sum of all payments. The data is tiny, so the bug is already reproduced and minimised, which in real
           work is often the hardest part.'''),
        CODE('python', '''
            def monthly_totals(rows):
                totals = dict.fromkeys(range(1, 4), [])
                for month, amount in rows:
                    totals[month].append(amount)
                return {m: sum(v) for m, v in totals.items()}

            rows = [(1, 500), (2, 300), (3, 820)]
            print(monthly_totals(rows))
            ''', result='''
            {1: 1620, 2: 1620, 3: 1620}
            ''', run=True),
        P('''A useful hypothesis comes from the symptom: if every month has the same total, which is the sum of everything,
           then every amount is being added to every month, or all months are looking at the same list. The second
           explanation is testable directly by asking whether the list for January is the same object as the list for
           February.'''),
        H('Targeted prints'),
        P('''Print debugging is legitimate when it is targeted: print the values that test the hypothesis, not everything.
           repr shows exactly what a value contains, the = specifier in f-strings prints an expression with its value,
           and the is operator or id() reveals whether two names refer to the same object.'''),
        CODE('python', '''
            totals = dict.fromkeys(range(1, 4), [])
            print(f"{totals=}")
            print(f"{totals[1] is totals[2]=}")
            totals[1].append(500)
            print(f"{totals=}")
            ''', result='''
            totals={1: [], 2: [], 3: []}
            totals[1] is totals[2]=True
            totals={1: [500], 2: [500], 3: [500]}
            ''', run=True),
        P('''The hypothesis is confirmed: dict.fromkeys uses the same list object as the value for every key, so appending to
           January's list appends to all of them. This is the shared mutable value trap of lesson 5 in another form.
           Remove debugging prints once the bug is understood, or turn the useful ones into logging calls at DEBUG level
           so that they can be switched on later without editing code.'''),
        H('The debugger'),
        P('''A debugger pauses a running program so that you can inspect variables, step through lines and evaluate
           expressions in the paused context. Python's built-in debugger is pdb. Calling breakpoint() anywhere in the code
           pauses there; running python -m pdb script.py starts the script paused on its first line. Editors such as VS
           Code provide the same features graphically, with clickable breakpoints, which most people prefer day to day;
           knowing pdb remains useful on servers and in terminals.'''),
        TABLE(['Command', 'Effect'], [
            ['b 4', 'set a breakpoint at line 4 of the current file'],
            ['c', 'continue running until the next breakpoint'],
            ['n', 'execute the current line and stop at the next line in the same function'],
            ['s', 'step into a function called on the current line'],
            ['p expr', 'print the value of an expression'],
            ['l, ll', 'list source around the current line, or the whole current function'],
            ['w', 'show the call stack (where am I?)'],
            ['q', 'quit the debugger and the program'],
        ]),
        P('''The example runs a real pdb session on the buggy file, feeding the commands b 4, c, p month, amount, p totals, n,
           p totals, p totals[1] is totals[2] and q through standard input. Interactive use is the same, except that you
           type the commands at the (Pdb) prompt and see them echoed. The long temporary path pdb prints before the file
           name is removed so that the output is the same on every machine.'''),
        CODE('python', '''
            from pathlib import Path
            import re, subprocess, sys

            Path("buggy.py").write_text(\'\'\'def monthly_totals(rows):
                totals = dict.fromkeys(range(1, 4), [])
                for month, amount in rows:
                    totals[month].append(amount)
                return {m: sum(v) for m, v in totals.items()}

            rows = [(1, 500), (2, 300), (3, 820)]
            print(monthly_totals(rows))
            \'\'\', encoding="utf-8")
            commands = "b 4\\nc\\np month, amount\\np totals\\nn\\np totals\\np totals[1] is totals[2]\\nq\\n"
            session = subprocess.run([sys.executable, "-m", "pdb", "buggy.py"], input=commands, capture_output=True, text=True)
            print(re.sub(r"\\S*buggy\\.py", "buggy.py", session.stdout).rstrip())
            ''', result='''
            > buggy.py(1)<module>()
            -> def monthly_totals(rows):
            (Pdb) Breakpoint 1 at buggy.py:4
            (Pdb) > buggy.py(4)monthly_totals()
            -> totals[month].append(amount)
            (Pdb) (1, 500)
            (Pdb) {1: [], 2: [], 3: []}
            (Pdb) > buggy.py(3)monthly_totals()
            -> for month, amount in rows:
            (Pdb) {1: [500], 2: [500], 3: [500]}
            (Pdb) True
            (Pdb)
            ''', run=True),
        P('''The session stops at line 4 before the first append, shows that the first row is month 1 with 500 and that all
           lists are empty, executes the append with n, and then shows 500 in every month. The final check prints True,
           the same evidence as the targeted print, obtained without editing the code. On a large program, that is the
           debugger's advantage: you can ask questions you did not think of in advance, at the exact moment the state goes
           wrong.'''),
        CODE('python', '''
            def monthly_totals(rows):
                totals = {month: [] for month in range(1, 4)}     # a new list for each month
                for month, amount in rows:
                    totals[month].append(amount)
                return {m: sum(v) for m, v in totals.items()}

            print(monthly_totals([(1, 500), (2, 300), (3, 820)]))
            assert monthly_totals([(1, 500), (2, 300), (3, 820)]) == {1: 500, 2: 300, 3: 820}
            assert monthly_totals([]) == {1: 0, 2: 0, 3: 0}
            print("regression checks pass")
            ''', result='''
            {1: 500, 2: 300, 3: 820}
            regression checks pass
            ''', run=True),
        P('''The dictionary comprehension evaluates [] once per key, giving each month its own list. The two assertions are
           the prevention step in miniature; the next lesson turns them into proper pytest tests that run automatically.
           Note that the fix is one line: understanding the cause made the change small and certain.'''),
        H('Assertions'),
        P('''An assert statement checks a condition that must be true if the code is correct and raises AssertionError
           otherwise. Assertions document assumptions and catch bugs close to their cause, before a wrong value travels
           through the program. Use them for internal invariants, such as a total that must equal the sum of its parts.
           Do not use them to validate input data or user arguments: running Python with the -O flag removes every assert
           statement, so a check that must always happen needs an if and a raise.'''),
        H('Isolating the trigger'),
        P('''Bugs in data code are often triggered by a few unusual records in a large input. Instead of reading through the
           data, let the program find them: process records one at a time, catch failures, and collect the offending
           records with the error. When the failure depends on combinations of records rather than single ones, bisection,
           repeatedly splitting the input in half and keeping the half that still fails, finds a small failing input in a
           handful of steps even for millions of rows.'''),
        CODE('python', '''
            def share_of_total(amount, total):
                return round(100 * amount / total, 1)

            branches = [("Ksar", 500, 2000), ("Arafat", 300, 0), ("Riyad", "820", 2000), ("Sebkha", 400, 1600)]
            culprits = []
            for name, amount, total in branches:
                try:
                    share_of_total(amount, total)
                except Exception as err:
                    culprits.append((name, type(err).__name__, str(err)))
            for culprit in culprits:
                print(culprit)
            ''', result='''
            ('Arafat', 'ZeroDivisionError', 'division by zero')
            ('Riyad', 'TypeError', "unsupported operand type(s) for /: 'str' and 'int'")
            ''', run=True),
        P('''Collecting the culprits reveals two different problems at once: a branch with a total of zero, and an amount
           stored as text. The second is instructive. Multiplying the string "820" by 100 did not fail; Python repeated the
           string a hundred times, and the error appeared only at the division, one step later and with a message about
           strings that hardly points at the real cause, a number loaded as text. Wrong types often travel some distance
           before they fail, which is why validating types at the boundary, as in lessons 2 and 6, saves so much debugging.
           Catching Exception is acceptable in a throwaway diagnostic loop like this one, run by a developer to survey the
           failures; it is not acceptable in the pipeline itself.'''),
        H('Bugs that happen elsewhere'),
        P('''The hardest bugs occur where you cannot watch: in a scheduled job at three in the morning, or on a colleague's
           machine. There, the evidence is whatever the program recorded. Log enough context to reproduce a failure later:
           the input file, the record identifier, the effective settings and the version of the code. Inside an except
           block, log.exception records the message together with the full traceback, which a plain log.error does not.
           When a script crashes during development, python -m pdb -c continue script.py runs it normally and, if an
           unhandled exception occurs, opens the debugger at the point of failure, with every variable still available
           for inspection; this is called post-mortem debugging. In a notebook, the %debug magic does the same after an
           error. Finally, when a bug appeared after a change but you do not know which one, git bisect performs the
           bisection described above on the commit history, testing the midpoint between a good and a bad version until
           the change that introduced the bug is found.'''),
        H('Bug families in data code'),
        TABLE(['Symptom', 'Likely cause', 'Check'], [
            ['several records change together', 'shared mutable object (aliasing)', 'is, id(), copy or create inside the loop'],
            ['one row missing or one too many', 'off-by-one in range, slice or date boundary', 'test the first and last items'],
            ['0.1 + 0.2 != 0.3', 'binary floating point', 'math.isclose, Decimal, or integers of the smallest unit'],
            ['result truncated to a whole number', 'integer division //', 'use / for true division'],
            ['TypeError with NoneType', 'a function returned None on some path', 'check every return path; type hints help'],
            ['totals too large after a join', 'duplicate keys multiplying rows', 'count rows before and after'],
            ['garbled accents', 'wrong encoding', 'open with an explicit encoding'],
            ['dates off by one day', 'time zones or inclusive ends', 'store UTC, state whether ranges include the end'],
        ]),
        CODE('python', '''
            import math
            from decimal import Decimal

            print(0.1 + 0.2 == 0.3, 0.1 + 0.2)
            print(math.isclose(0.1 + 0.2, 0.3), Decimal("0.1") + Decimal("0.2") == Decimal("0.3"))
            print(7 // 2, 7 / 2, -7 // 2)
            ''', result='''
            False 0.30000000000000004
            True True
            3 3.5 -4
            ''', run=True),
        P('''Floating-point numbers are binary fractions, and 0.1 has no exact binary representation, so tiny errors appear
           and accumulate. Compare floats with math.isclose, or keep money in Decimal or in integers of the smallest unit,
           as lesson 5 recommended. Integer division rounds towards negative infinity, so -7 // 2 is -4, not -3, a
           surprise when negative balances are split.'''),
        H('Common mistakes'),
        LIST(
            'Changing code at random until the symptom disappears, without understanding the cause.',
            'Debugging a large input instead of first reproducing the bug on a small one.',
            'Leaving debugging prints in committed code.',
            'Using assert to validate input data, which -O silently removes.',
            'Fixing a bug without adding a test that would have caught it.',
        ),
        EX('ex1', 'Find the off-by-one',
           'Debug a moving-sum function that drops a window.',
           '''window_sums(values, size) should return the sum of every run of size consecutive values: for [1, 2, 3, 4]
              with size 2, the result is [3, 5, 7]. The starter returns one window too few. Find and fix the bug, then
              print the results for ([1, 2, 3, 4], 2) and ([5, 5, 5], 3).''',
           solution='''
            def window_sums(values, size):
                return [sum(values[i:i + size]) for i in range(len(values) - size + 1)]

            print(window_sums([1, 2, 3, 4], 2), window_sums([5, 5, 5], 3))
            ''',
           expected='''
            [3, 5, 7] [15]
            ''',
           hint='How many windows of size k fit in a list of length n? Check the last start index.',
           hints=['The last window starts at index n - k, so range must stop at n - k + 1.'],
           checks=['len(values) - size + 1'],
           starter='''
            def window_sums(values, size):
                return [sum(values[i:i + size]) for i in range(len(values) - size)]

            print(window_sums([1, 2, 3, 4], 2), window_sums([5, 5, 5], 3))
            ''',
           explanation='''range stops before its end, so range(n - k) misses the last start index n - k. Testing the
              boundary case where the window equals the whole list, which should give exactly one sum, exposes the bug
              immediately.'''),
        EX('ex2', 'Compare floats correctly',
           'Replace an exact float comparison with a tolerant one.',
           '''check_total(parts, total) should return True when the parts add up to the total. The starter uses == and
              returns False for [0.1, 0.2] and 0.3. Fix it with math.isclose and print the results for ([0.1, 0.2], 0.3)
              and ([0.1, 0.2], 0.31).''',
           solution='''
            import math

            def check_total(parts, total):
                return math.isclose(sum(parts), total)

            print(check_total([0.1, 0.2], 0.3), check_total([0.1, 0.2], 0.31))
            ''',
           expected='''
            True False
            ''',
           hint='math.isclose compares two floats with a relative tolerance.',
           hints=['The default relative tolerance is 1e-09, which ignores representation error but not real differences.'],
           checks=['math.isclose'],
           starter='''
            def check_total(parts, total):
                return sum(parts) == total

            print(check_total([0.1, 0.2], 0.3), check_total([0.1, 0.2], 0.31))
            ''',
           explanation='''sum([0.1, 0.2]) is 0.30000000000000004, which is not equal to 0.3 but is close to it. A real
              difference of 0.01 is still detected.'''),
        SUMMARY(
            'Debug methodically: reproduce, minimise, hypothesise, test the hypothesis, fix the cause, prevent with a test.',
            'Targeted prints with repr, f"{x=}" and is answer specific questions; remove them afterwards.',
            'pdb and breakpoint() pause a program to inspect state and step through lines.',
            'Use assert for internal invariants, never for input validation, since -O removes asserts.',
            'Know the common data bugs: aliasing, off-by-one, float comparison, integer division, None, joins, encodings.',
        ),
    ])

L10 = lesson(
    'pc-l10', 'Testing with pytest', 'pc-m5',
    objectives=[
        'Write and run pytest tests with plain assert statements, and read a failure report',
        'Cover many cases compactly with parametrize, and test error handling with pytest.raises',
        'Use fixtures such as tmp_path and monkeypatch to test code that touches files and the environment',
        'Decide what to test in data code, and design tests that are fast, independent and readable',
    ],
    prerequisites=['Lesson 9 of this course', 'Lesson 1 of this course: regular expressions'],
    references=[
        ('pytest-start', 'Get started'),
        ('pytest-parametrize', 'Parametrizing tests'),
        ('pytest-raises', 'Assertions about expected exceptions'),
        ('pytest-fixtures', 'Fixtures, tmp_path and monkeypatch'),
    ],
    blocks=[
        P('''A test is code that runs other code and checks the result. Written once, it runs thousands of times: before every
           commit, in continuous integration, and whenever someone changes a function they do not fully understand. Tests
           turn "I think this still works" into evidence, make refactoring safe, and document how code is meant to behave.
           pytest is the most widely used testing tool in the Python ecosystem; its tests are ordinary functions with plain
           assert statements, and it finds and runs them automatically.'''),
        H('A first test file'),
        P('''pytest collects files named test_*.py or *_test.py, and inside them functions whose names start with test. A
           test passes if it finishes without an exception and fails if an assertion or any other error occurs. The module
           under test parses amounts in the French style from lesson 1, and the test file checks it from several angles.
           Both files are written to disk by the example, and pytest is run in a subprocess exactly as you would run it
           in a terminal, with python -m pytest; the timing pytest appends to its summary is removed because it changes
           on every run.'''),
        CODE('python', '''
            from pathlib import Path
            import re, subprocess, sys

            Path("amounts.py").write_text(\'\'\'"""Parse amounts written in the French style."""
            import re

            AMOUNT = re.compile(r"\\\\d{1,3}(?:[ .]\\\\d{3})*(?:,\\\\d+)?")


            def parse_amount(text):
                """Return the amount in text as a float, or raise ValueError."""
                match = AMOUNT.fullmatch(text.strip())
                if not match:
                    raise ValueError(f"not an amount: {text!r}")
                return float(match.group().replace(" ", "").replace(".", "").replace(",", "."))


            def total(path):
                """Sum the amounts in a file with one amount per line, skipping blank lines."""
                lines = path.read_text(encoding="utf-8").splitlines()
                return sum(parse_amount(line) for line in lines if line.strip())
            \'\'\', encoding="utf-8")

            Path("test_amounts.py").write_text(\'\'\'import pytest
            from amounts import parse_amount, total


            def test_plain_number():
                assert parse_amount("250") == 250.0


            @pytest.mark.parametrize("text, expected", [
                ("1 500", 1500.0),
                ("12.000", 12000.0),
                ("1 500,50", 1500.5),
                ("  820,5 ", 820.5),
            ])
            def test_french_formats(text, expected):
                assert parse_amount(text) == expected


            @pytest.mark.parametrize("text", ["", "abc", "1,500.50", "12 34"])
            def test_rejects_invalid(text):
                with pytest.raises(ValueError, match="not an amount"):
                    parse_amount(text)


            def test_decimal_parts_add_up():
                assert parse_amount("0,1") + parse_amount("0,2") == pytest.approx(0.3)


            @pytest.fixture
            def amounts_file(tmp_path):
                path = tmp_path / "amounts.txt"
                path.write_text("1 500\\\\n\\\\n300,25\\\\n", encoding="utf-8")
                return path


            def test_total_skips_blank_lines(amounts_file):
                assert total(amounts_file) == 1800.25
            \'\'\', encoding="utf-8")

            def run_pytest(*args):
                p = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", *args],
                                   capture_output=True, text=True)
                return re.sub(r" in \\d+\\.\\d+s", "", p.stdout).rstrip()

            print(run_pytest("-q", "test_amounts.py"))
            ''', result='''
            ...........                                                              [100%]
            11 passed
            ''', run=True, chain=True),
        P('''Five test functions produced eleven tests, because parametrize runs a test once per set of arguments. Each dot is
           a passing test. The file shows the main tools in a few lines. Plain assert statements are all pytest needs: it
           rewrites them so that a failure reports the values involved. parametrize lists cases as data, so adding a case is
           one line. pytest.raises checks that bad input raises the right exception, here with a message matching a regular
           expression. pytest.approx compares floats with a tolerance, solving the problem of lesson 9 inside tests. And
           the amounts_file fixture prepares a temporary file for any test that names it as a parameter.'''),
        H('Reading a failure'),
        P('''Tests are only useful if their failures are easy to understand. The example introduces a plausible bug, forgetting
           to remove the dot used as a thousands separator, and runs the same tests with --tb=short for compact
           tracebacks.'''),
        CODE('python', '''
            source = Path("amounts.py").read_text(encoding="utf-8")
            Path("amounts.py").write_text(source.replace(\'.replace(".", "")\', ""), encoding="utf-8")
            print(run_pytest("-q", "--tb=short", "test_amounts.py"))
            ''', result='''
            ..F........                                                              [100%]
            ================================== FAILURES ===================================
            _____________________ test_french_formats[12.000-12000.0] _____________________
            test_amounts.py:16: in test_french_formats
                assert parse_amount(text) == expected
            E   AssertionError: assert 12.0 == 12000.0
            E    +  where 12.0 = parse_amount('12.000')
            =========================== short test summary info ===========================
            FAILED test_amounts.py::test_french_formats[12.000-12000.0] - AssertionError:...
            1 failed, 10 passed
            ''', run=True, chain=True),
        P('''The report names the failing case, including its parameters, 12.000 and 12000.0; shows the line of the test; and
           explains the assertion: parse_amount('12.000') returned 12.0 where 12000.0 was expected. Without reading
           amounts.py, a developer already knows the thousands separator is being treated as a decimal point. Parametrized
           ids, which pytest builds from the arguments, are what make the failing case identifiable; for complex
           arguments, pass ids= to parametrize to give each case a readable name.'''),
        H('Fixtures'),
        P('''A fixture is a function that prepares something a test needs, such as a file, a database connection or a sample
           DataFrame, and optionally cleans up afterwards. A test requests a fixture by naming it as a parameter, and pytest
           calls the fixture and passes the result. Fixtures keep set-up code out of the tests themselves and let many
           tests share it. pytest provides useful built-in fixtures. tmp_path gives each test a fresh temporary directory,
           so tests that write files never interfere with each other or leave debris. monkeypatch temporarily changes
           environment variables, attributes or dictionary items and restores them after the test, which is how to test
           code that reads configuration from the environment.'''),
        CODE('python', '''
            Path("settings.py").write_text(\'\'\'import os


            def min_amount():
                value = os.environ.get("MIN_AMOUNT", "0")
                if not value.isdigit():
                    raise ValueError(f"MIN_AMOUNT must be a whole number, got {value!r}")
                return int(value)
            \'\'\', encoding="utf-8")

            Path("test_settings.py").write_text(\'\'\'import pytest
            from settings import min_amount


            def test_default_is_zero(monkeypatch):
                monkeypatch.delenv("MIN_AMOUNT", raising=False)
                assert min_amount() == 0


            def test_reads_environment(monkeypatch):
                monkeypatch.setenv("MIN_AMOUNT", "500")
                assert min_amount() == 500


            def test_rejects_non_numbers(monkeypatch):
                monkeypatch.setenv("MIN_AMOUNT", "five hundred")
                with pytest.raises(ValueError, match="whole number"):
                    min_amount()
            \'\'\', encoding="utf-8")
            print(run_pytest("-v", "--no-header", "test_settings.py"))
            ''', result='''
            ============================= test session starts =============================
            collecting ... collected 3 items

            test_settings.py::test_default_is_zero PASSED                            [ 33%]
            test_settings.py::test_reads_environment PASSED                          [ 66%]
            test_settings.py::test_rejects_non_numbers PASSED                        [100%]

            ============================== 3 passed ==============================
            ''', run=True, chain=True),
        P('''The -v flag lists each test by name, which is why test names should describe the behaviour they check:
           test_rejects_non_numbers reads as a specification. Each test sets the environment it needs, and monkeypatch
           restores the real environment afterwards, so the tests pass in any order and on any machine, whatever
           MIN_AMOUNT happens to be set to there, including in a continuous integration service.'''),
        H('What to test in data code'),
        P('''Test the logic you wrote, not the libraries you call: there is no need to test that pandas can read a CSV, but
           every rule you added on top deserves a test. Pure functions, the transformations at the heart of a pipeline, are
           the cheapest and most valuable to test. For each, think in categories of input rather than individual
           values.'''),
        TABLE(['Category', 'Examples for parse_amount'], [
            ['typical values', '"250", "1 500,50"'],
            ['boundaries', 'the smallest and largest valid forms, a single digit, exactly three digits'],
            ['empty and missing', '"", whitespace only, None if callers can pass it'],
            ['invalid input', 'letters, English formatting, misplaced separators'],
            ['unusual but valid', 'narrow no-break spaces, leading and trailing whitespace'],
            ['regressions', 'every input that once caused a bug'],
        ]),
        P('''Good tests share four properties. They are fast, so that people run them constantly: milliseconds each, with
           slow tests marked and run separately. They are independent: no test relies on another having run first, and
           each prepares its own data. They are deterministic: randomness is seeded, time is fixed or passed in, and
           nothing depends on the network. And they are readable, following the pattern arrange, act, assert: set up the
           input, call the code once, check the result. A test that is hard to write often signals that the code under
           test does too much, mixing input and output with logic; separating them, as lesson 3 recommended, makes both
           easier to test.'''),
        H('Time and randomness'),
        P('''Code that calls date.today() or random without a seed gives a different answer every day or every run, so its
           tests either fail at random or check nothing precise. Pass the current date in as an argument with a default,
           and pass a seeded random generator in the same way; production calls omit the argument, and tests supply a
           fixed value. This is dependency injection applied to the clock.'''),
        CODE('python', '''
            from datetime import date

            def days_overdue(due, today=None):
                today = today or date.today()
                return max(0, (today - due).days)

            assert days_overdue(date(2026, 3, 1), today=date(2026, 3, 11)) == 10
            assert days_overdue(date(2026, 3, 1), today=date(2026, 2, 20)) == 0
            assert days_overdue(date(2026, 2, 28), today=date(2026, 3, 1)) == 1
            print("tests pass on any day")
            ''', result='''
            tests pass on any day
            ''', run=True),
        P('''The third check covers a boundary worth testing in any date logic: the end of February, which in 2026 is the
           28th. Tests that fix the date can cover such cases deliberately instead of waiting for the calendar, and leap
           years such as 2028 deserve a case of their own.'''),
        H('Organising and running tests'),
        P('''In a project, tests live in a tests folder beside the package, one test file per module, with shared fixtures
           in a file named conftest.py, which pytest loads automatically for every test in that folder. pytest's settings
           go in pyproject.toml, so that everyone runs the tests the same way. A handful of command-line options cover
           daily use: -x stops at the first failure, --lf reruns only the tests that failed last time, -k selects tests
           whose names match an expression, and -m selects tests by marker, such as a slow marker for tests that touch a
           real database.'''),
        CODE('toml', '''
            [tool.pytest.ini_options]
            testpaths = ["tests"]
            addopts = "-ra --strict-markers"
            markers = [
                "slow: tests that take more than a second; run with -m slow",
            ]
            '''),
        P('''With this configuration, python -m pytest runs everything under tests, -ra prints a summary of skipped and
           failed tests, and --strict-markers turns a misspelled marker into an error instead of a silently ignored
           label. python -m pytest -m "not slow" -x is a typical command while working: fast tests only, stopping at the
           first failure.'''),
        P('''Coverage tools, such as the pytest-cov plugin, report which lines the tests executed. Coverage is a useful
           guide to untested code, especially untested error paths, but a poor target: a test can execute a line without
           checking its result, and 100 percent coverage says nothing about inputs nobody thought of. Aim for tests of
           every rule and every bug fix, and use the coverage report to find gaps. Data pipelines also need tests of the
           data itself, such as row counts, uniqueness of keys and ranges of values, which run on every batch rather than
           on the code; the Production Pipelines course covers these quality gates.'''),
        H('Replacing external services'),
        P('''Code that calls an API, sends a message or queries a production database should not do so in unit tests: the
           tests would be slow, flaky and possibly harmful. Two techniques help. Dependency injection passes the service
           into the function as an argument, so a test can pass a simple fake. Mocking, with unittest.mock or the
           monkeypatch fixture, replaces an attribute such as a client's get method with an object that returns canned
           data and records how it was called. Prefer injection where you control the design, because it keeps the
           dependency visible; use mocks for code you cannot change.'''),
        CODE('python', '''
            from unittest.mock import Mock

            def latest_rate(client, currency):
                response = client.get(f"/rates/{currency}")
                if response["status"] != "ok":
                    raise RuntimeError(f"rate service error: {response['status']}")
                return response["rate"]

            fake = Mock()
            fake.get.return_value = {"status": "ok", "rate": 0.1}
            print(latest_rate(fake, "UM"), fake.get.call_args)
            fake.get.return_value = {"status": "maintenance"}
            try:
                latest_rate(fake, "UM")
            except RuntimeError as err:
                print(err)
            ''', result='''
            0.1 call('/rates/UM')
            rate service error: maintenance
            ''', run=True),
        P('''The Mock stands in for a real HTTP client: it returns the canned responses and records the call, so the test can
           check both the result and the request that was made. The rate here, 0.1 new ouguiyas per old ouguiya, is the
           fixed redenomination ratio rather than a market rate. The error path, which is hard to trigger against a real
           service, is tested as easily as the happy path.'''),
        TIP('''Write the test for a bug before fixing it, and watch it fail. A test that has never failed has not proven that
           it can detect anything. Some teams write every test before the code, an approach called test-driven development;
           even without adopting it fully, writing a failing test first for each bug fix is an excellent habit.'''),
        H('Common mistakes'),
        LIST(
            'Tests that depend on each other or on the order in which they run.',
            'Tests that read real files, call real services or depend on the current date.',
            'Comparing floats with == instead of pytest.approx.',
            'One giant test that checks many behaviours, so a failure does not say which one broke.',
            'Testing library behaviour instead of your own rules, or only testing the happy path.',
        ),
        EX('ex1', 'Parametrize a test',
           'Write one parametrized test that covers several cases.',
           '''The starter defines is_valid_phone, which accepts eight digits optionally preceded by 222. Write a test file
              with one parametrized test test_phone(text, expected) covering "22123456" (True), "22222123456" (True),
              "1234" (False) and "2212345a" (False), run pytest quietly, and print the summary line without its timing.''',
           solution='''
            from pathlib import Path
            import re, subprocess, sys

            Path("phones.py").write_text(\'\'\'import re

            def is_valid_phone(text):
                return re.fullmatch(r"(?:222)?\\\\d{8}", text) is not None
            \'\'\', encoding="utf-8")
            Path("test_phones.py").write_text(\'\'\'import pytest
            from phones import is_valid_phone

            @pytest.mark.parametrize("text, expected", [
                ("22123456", True),
                ("22222123456", True),
                ("1234", False),
                ("2212345a", False),
            ])
            def test_phone(text, expected):
                assert is_valid_phone(text) is expected
            \'\'\', encoding="utf-8")
            p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_phones.py"],
                               capture_output=True, text=True)
            print(re.sub(r" in \\d+\\.\\d+s", "", p.stdout.strip().splitlines()[-1]))
            ''',
           expected='''
            4 passed
            ''',
           hint='@pytest.mark.parametrize("text, expected", [...]) runs the test once per tuple.',
           hints=["The summary is the last line of pytest's quiet output; remove the timing part with re.sub."],
           checks=['pytest.mark.parametrize', 'def test_phone'],
           starter='''
            from pathlib import Path
            import re, subprocess, sys

            Path("phones.py").write_text(\'\'\'import re

            def is_valid_phone(text):
                return re.fullmatch(r"(?:222)?\\\\d{8}", text) is not None
            \'\'\', encoding="utf-8")
            ''',
           explanation='''Four cases, one test function: pytest reports four tests. Using is expected rather than == expected
              also checks that the function returns a real bool.'''),
        EX('ex2', 'Test the error path',
           'Use pytest.raises to check that invalid input is rejected.',
           '''Write a function safe_ratio(a, b) that raises ValueError("b must not be zero") when b is 0 and returns a / b
              otherwise. Write two tests, one for a normal value with pytest.approx and one using pytest.raises with
              match="must not be zero", run pytest quietly and print the summary without timing.''',
           solution='''
            from pathlib import Path
            import re, subprocess, sys

            Path("ratio.py").write_text(\'\'\'def safe_ratio(a, b):
                if b == 0:
                    raise ValueError("b must not be zero")
                return a / b
            \'\'\', encoding="utf-8")
            Path("test_ratio.py").write_text(\'\'\'import pytest
            from ratio import safe_ratio

            def test_normal():
                assert safe_ratio(1, 3) == pytest.approx(0.3333333)

            def test_zero_rejected():
                with pytest.raises(ValueError, match="must not be zero"):
                    safe_ratio(5, 0)
            \'\'\', encoding="utf-8")
            p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_ratio.py"],
                               capture_output=True, text=True)
            print(re.sub(r" in \\d+\\.\\d+s", "", p.stdout.strip().splitlines()[-1]))
            ''',
           expected='''
            2 passed
            ''',
           hint='with pytest.raises(ValueError, match="..."): wraps the call that should fail.',
           hints=['pytest.approx uses a relative tolerance of one in a million by default.'],
           checks=['pytest.raises(ValueError', 'pytest.approx'],
           starter='''
            from pathlib import Path
            import re, subprocess, sys
            ''',
           explanation='''The error test fails if no exception is raised, if a different exception is raised, or if the
              message does not match, so it pins down the behaviour precisely.'''),
        SUMMARY(
            'pytest collects test_*.py files and test functions; plain assert statements report the values on failure.',
            'parametrize turns cases into data; pytest.raises tests error handling; pytest.approx compares floats.',
            'Fixtures such as tmp_path and monkeypatch prepare files and environments and clean up after each test.',
            'Test your own rules across categories of input; keep tests fast, independent, deterministic and readable.',
            'Replace external services with injected fakes or mocks, and write a failing test before fixing each bug.',
        ),
    ])

L11 = lesson(
    'pc-l11', 'Clean Code and Code Review', 'pc-m5',
    objectives=[
        'Name things clearly and write small functions that do one thing, with guard clauses instead of deep nesting',
        'Replace magic numbers and duplicated logic with named constants and helper functions',
        'Write useful comments and docstrings, and apply PEP 8 with a formatter and a linter',
        'Refactor safely under tests, and review code against a practical checklist',
    ],
    prerequisites=['Lessons 9 and 10 of this course'],
    references=[
        ('pep-8', 'Style Guide for Python Code'),
        ('pep-257', 'Docstring conventions'),
        ('ruff-docs', 'Linter and formatter'),
    ],
    blocks=[
        P('''Code is read far more often than it is written: by colleagues reviewing it, by the person fixing a bug in it next
           year, and by you in a month, when you have forgotten why it works. Clean code is code whose intent is obvious
           to those readers. It is not about elegance for its own sake; it is about making bugs easy to see and changes
           cheap to make. This final lesson collects the habits that matter most, shows a refactoring done safely under
           tests, and ends with a review checklist you can apply to your own projects.'''),
        H('Names'),
        P('''A good name says what a value means, not how it is stored. Names like data, tmp, x2 and df_final force the reader
           to trace where a value came from; names like unpaid_loans, district_totals and min_amount_mru answer the
           question immediately. Functions are named for what they do, usually with a verb: parse_amount, load_payments.
           Booleans read as statements: is_active, has_phone. Units belong in names when they are not obvious, such as
           rain_mm or timeout_seconds, because unit confusion is a classic source of silent errors.'''),
        TABLE(['Unclear', 'Clear', 'Why'], [
            ['d', 'district', 'single letters are fine only for short loops and maths'],
            ['data2', 'valid_payments', 'says what changed between versions'],
            ['flag', 'is_overdue', 'a boolean named as a question'],
            ['amt', 'amount_mru', 'no abbreviation, unit included'],
            ['process()', 'quarantine_invalid_rows()', 'a precise verb and object'],
        ]),
        H('Small functions and guard clauses'),
        P('''A function should do one thing, at one level of detail. Deeply nested conditionals are a warning sign: each level
           adds a condition the reader must hold in mind. Guard clauses handle the special cases first and return early,
           leaving the main logic unindented at the end. The two functions below compute the same fee for a mobile-money
           transfer; the second is the same logic, reorganised.'''),
        CODE('python', '''
            def fee_nested(amount, account_type, is_weekend):
                if amount > 0:
                    if account_type == "merchant":
                        if amount > 100000:
                            fee = amount * 0.5 / 100
                        else:
                            fee = amount * 1 / 100
                    else:
                        if is_weekend:
                            fee = 0
                        else:
                            if amount < 500:
                                fee = 5
                            else:
                                fee = amount * 1 / 100
                    return round(fee)
                else:
                    raise ValueError("amount must be positive")

            MERCHANT_LARGE_THRESHOLD = 100_000
            MERCHANT_LARGE_RATE = 0.005
            STANDARD_RATE = 0.01
            MINIMUM_FEE = 5
            SMALL_TRANSFER_LIMIT = 500

            def transfer_fee(amount, account_type, is_weekend):
                """Fee in whole ouguiyas for a transfer of `amount` ouguiyas."""
                if amount <= 0:
                    raise ValueError("amount must be positive")
                if account_type == "merchant":
                    rate = MERCHANT_LARGE_RATE if amount > MERCHANT_LARGE_THRESHOLD else STANDARD_RATE
                    return round(amount * rate)
                if is_weekend:
                    return 0
                if amount < SMALL_TRANSFER_LIMIT:
                    return MINIMUM_FEE
                return round(amount * STANDARD_RATE)

            cases = [(250, "personal", False), (250, "personal", True), (12_000, "personal", False),
                     (12_000, "merchant", False), (250_000, "merchant", True)]
            print([fee_nested(*c) for c in cases])
            print([transfer_fee(*c) for c in cases])
            ''', result='''
            [5, 0, 120, 120, 1250]
            [5, 0, 120, 120, 1250]
            ''', run=True, chain=True),
        P('''Both versions give identical results on every case, which is what a refactoring must guarantee. The second is
           easier to read because the invalid case is dismissed first, each rule is a separate statement, and the numbers
           have names. Named constants do more than document: if the minimum fee changes, there is one place to edit
           instead of a search through the code for every 5, some of which mean something else. The fee schedule is
           invented for this example and does not describe any real provider.'''),
        P('''Consistency within a project matters more than any single rule. When a codebase already follows a convention,
           follow it too, even where you would have chosen differently, and propose changes to the convention separately.
           PEP 8 itself makes this point: readability comes from code that looks the same throughout, so that readers
           can focus on what differs rather than on how it is written.'''),
        H('Duplication'),
        P('''Duplicated logic drifts: someone fixes one copy and not the other, and two parts of the system start disagreeing.
           When the same rule appears in two places, extract it into a function. Be careful in the other direction too:
           two pieces of code that look alike but represent different rules should stay separate, because they will
           change for different reasons. A useful test is to ask whether a change to one should always change the
           other.'''),
        H('Comments and docstrings'),
        P('''Good code needs fewer comments, but not none. A comment should explain why, not what: the code already says
           what it does. Comments are valuable for business rules, surprising decisions, workarounds and references,
           such as the reason the old ouguiya is divided by ten. Docstrings, the string literal at the start of a module,
           class or function, describe what it does, its arguments, its return value and the exceptions it raises; PEP 257
           sets the conventions, and help() and editors display them.'''),
        CODE('python', '''
            def to_new_ouguiya(amount_old):
                """Convert an amount in old ouguiyas (MRO, written UM) to new ouguiyas (MRU).

                The 2018 redenomination set 1 MRU = 10 MRO. Amounts are integers in
                whole units; results are rounded half to even, as Python's round does.

                Raises:
                    ValueError: if amount_old is negative.
                """
                if amount_old < 0:
                    raise ValueError(f"negative amount: {amount_old}")
                return round(amount_old / 10)

            print(to_new_ouguiya(12_005), to_new_ouguiya(12_015), to_new_ouguiya.__doc__.splitlines()[0])
            ''', result='''
            1200 1202 Convert an amount in old ouguiyas (MRO, written UM) to new ouguiyas (MRU).
            ''', run=True),
        P('''The docstring states the rule and its source, the units, the rounding behaviour and the error, everything a
           caller needs without reading the body. The output illustrates why the rounding sentence matters: 1,200.5 rounds
           to 1,200 and 1,201.5 to 1,202, because round uses banker's rounding to the even neighbour. Whether that is the
           right rule for a financial system is a business decision; the docstring makes sure it is a visible one.'''),
        WARN('''Comments that repeat the code, such as # add one to i, add noise. Comments that contradict the code are worse:
           they mislead. Update comments with the code, delete commented-out code, which version control already keeps,
           and track future work in an issue tracker rather than in scattered TODO notes.'''),
        H('Formatters and linters'),
        P('''PEP 8 is the standard style guide for Python: four-space indentation, lower_case names for functions and
           variables, CapWords for classes, sensible line lengths and consistent spacing. Nobody should spend review time
           on these details, because tools apply them automatically. A formatter, such as Ruff's formatter or Black,
           rewrites code into a consistent layout. A linter, such as Ruff's checker or Flake8, reports likely bugs and
           style problems without changing behaviour. Run both in your editor on save and in continuous integration.'''),
        P('''The file below, report.py, contains several problems that a linter catches. The output was produced locally by
           ruff 0.17 with python -m ruff check --select E,F,B --output-format concise report.py, selecting the pycodestyle
           errors (E), Pyflakes checks (F) and the bugbear rules (B); it was not run in the browser.'''),
        CODE('python', '''
            import os, sys
            import json


            def summarise(rows, seen=[]):
                total = 0
                for r in rows:
                    if r["amount"] == None:
                        continue
                    try:
                        total += int(r["amount"])
                    except:
                        pass
                    seen.append(r["id"])
                l = len(seen)
                return total
            '''),
        CODE('text', '''
            report.py:1:1: E401 [*] Multiple imports on one line
            report.py:1:8: F401 [*] `os` imported but unused
            report.py:1:12: F401 [*] `sys` imported but unused
            report.py:2:8: F401 [*] `json` imported but unused
            report.py:5:26: B006 Do not use mutable data structures for parameter defaults
            report.py:8:27: E711 Comparison to `None` should be `cond is None`
            report.py:12:9: E722 Do not use bare `except`
            report.py:15:5: E741 Ambiguous variable name: `l`
            report.py:15:5: F841 Local variable `l` is assigned to but never used
            Found 9 errors.
            [*] 4 fixable with `--fix` (3 unsafe fixes available with `--fix --unsafe-fixes`).
            '''),
        P('''Nine findings in sixteen lines, and two of them are real bugs rather than style: B006, the mutable default
           argument, means seen keeps growing across calls, the trap from lesson 5; and E722, the bare except with pass,
           silently swallows every error, the anti-pattern from lesson 2, so an unparseable amount simply vanishes from
           the total. A linter is a reviewer that never tires of these checks. The rules marked [*] can be fixed
           automatically with --fix; the others need a human decision.'''),
        H('Refactoring safely'),
        P('''Refactoring changes the structure of code without changing its behaviour. It is safe only with tests that pin
           the behaviour down, so the order is always: make sure tests cover the code, run them, change one small thing,
           run them again, commit, and repeat. The fee example above followed this rule in miniature, comparing old and new
           outputs on the same cases. When code has no tests, first write characterisation tests that record what it does
           today, even where that behaviour looks odd; then refactor; and fix odd behaviour as a separate, deliberate
           change. Mixing a refactoring with a behaviour change in one commit makes both hard to review.'''),
        H('A clean project at a glance'),
        P('''The lessons of this course add up to a project layout that any Python developer will recognise. Each element has
           a purpose described earlier, and together they let a newcomer clone the repository, create an environment, run
           the tests and understand the code within an hour.'''),
        TABLE(['Element', 'Purpose', 'Lesson'], [
            ['src/pipeline/ with __init__.py', 'the package, one module per responsibility', '3'],
            ['tests/ with conftest.py', 'pytest tests and shared fixtures', '10'],
            ['pyproject.toml', 'metadata, dependencies, tool settings for pytest and Ruff', '4 and 10'],
            ['lock or requirements file', 'exact versions for a reproducible environment', '4'],
            ['.gitignore', 'excludes .venv, .env, caches and data outputs', '4'],
            ['README.md', 'what the project does and how to run it', 'this lesson'],
        ]),
        P('''The README is the front door. It should say in two sentences what the project does and for whom; list the steps
           to set it up and run it, as commands that can be copied; describe the input data, where it comes from and under
           what licence; explain how to run the tests; and note known limitations. A README that lets a stranger run the
           project without asking questions is the single best sign of a well-kept repository, and reviewers of the DEMLX
           projects look for it first.'''),
        H('A code review checklist'),
        LIST(
            'Correctness: does it do what was asked, including on empty, invalid and boundary inputs?',
            'Tests: is there a test for each new rule and for each bug fixed, and did the tests fail before the change?',
            'Errors: are expected failures handled specifically and reported, with nothing silently swallowed?',
            'Data: are encodings, units, time zones, money and missing values handled explicitly?',
            'Clarity: do names, function sizes and comments make the intent obvious to a new reader?',
            'Safety: no credentials, personal data or absolute paths in the code; configuration from the environment.',
            'Scope: does the change do one thing, without unrelated edits mixed in?',
        ),
        P('''Review the change, not the author, and phrase comments as questions or suggestions with reasons. Small changes get
           better reviews than large ones, because a reviewer can hold them in mind; a pull request of a few hundred lines
           is a reasonable upper limit. Reviewing other people's code is also one of the fastest ways to improve your own,
           which is why the DEMLX projects encourage peer review of each other's work.'''),
        H('Common mistakes'),
        LIST(
            'Abbreviated or generic names such as data, tmp and df2.',
            'Deep nesting where guard clauses would flatten the logic.',
            'Magic numbers repeated across the code instead of named constants.',
            'Comments that restate the code, and commented-out code left behind.',
            'Refactoring without tests, or mixing refactoring and behaviour changes in one commit.',
        ),
        EX('ex1', 'Flatten with guard clauses',
           'Refactor a nested function without changing its results.',
           '''Rewrite the starter's grade function using guard clauses and no else branches, keeping its behaviour
              identical. The program prints the grades for the test scores, which must be unchanged:
              ['invalid', 'fail', 'pass', 'distinction', 'invalid'].''',
           solution='''
            def grade(score):
                if score < 0 or score > 100:
                    return "invalid"
                if score >= 80:
                    return "distinction"
                if score >= 50:
                    return "pass"
                return "fail"

            print([grade(s) for s in [-5, 49, 50, 80, 101]])
            ''',
           expected='''
            ['invalid', 'fail', 'pass', 'distinction', 'invalid']
            ''',
           hint='Return "invalid" first for out-of-range scores, then test the highest band.',
           hints=['After the invalid case, each band is one if with a return; the last line is the remaining case.'],
           checks=['return "invalid"'],
           starter='''
            def grade(score):
                if score >= 0:
                    if score <= 100:
                        if score >= 50:
                            if score >= 80:
                                result = "distinction"
                            else:
                                result = "pass"
                        else:
                            result = "fail"
                    else:
                        result = "invalid"
                else:
                    result = "invalid"
                return result

            print([grade(s) for s in [-5, 49, 50, 80, 101]])
            ''',
           explanation='''The starter already prints the right grades, so the exercise checker also requires the guard
              clause. The refactored version reads top to bottom as a list of rules, and the boundary scores 50 and 80 in
              the test list confirm that the comparisons were preserved exactly.'''),
        EX('ex2', 'Name the magic numbers',
           'Replace unexplained numbers with named constants.',
           '''The starter computes a late-payment penalty with unexplained numbers. Introduce constants GRACE_DAYS = 3,
              DAILY_RATE = 0.002 and MAX_PENALTY = 5000, rewrite penalty(balance, days_late) to use them, and print the
              penalties for (100_000, 2), (100_000, 10) and (10_000_000, 30).''',
           solution='''
            GRACE_DAYS = 3
            DAILY_RATE = 0.002
            MAX_PENALTY = 5000

            def penalty(balance, days_late):
                """Penalty in whole ouguiyas: a daily rate after a grace period, capped."""
                chargeable_days = max(0, days_late - GRACE_DAYS)
                return min(MAX_PENALTY, round(balance * DAILY_RATE * chargeable_days))

            print(penalty(100_000, 2), penalty(100_000, 10), penalty(10_000_000, 30))
            ''',
           expected='''
            0 1400 5000
            ''',
           hint='Each number in the starter has one meaning; give each a constant at the top of the module.',
           hints=['days_late - 3 is the number of days after the grace period; never let it go below zero.'],
           checks=['GRACE_DAYS = 3', 'DAILY_RATE = 0.002', 'MAX_PENALTY = 5000'],
           starter='''
            def penalty(balance, days_late):
                return min(5000, round(balance * 0.002 * max(0, days_late - 3)))

            print(penalty(100_000, 2), penalty(100_000, 10), penalty(10_000_000, 30))
            ''',
           explanation='''Seven chargeable days at 0.2 percent of 100,000 is 1,400; the last case is capped at 5,000. The
              penalty rule is invented for the exercise. With named constants, a change to the grace period is one
              edit, and a reader can see the rule without reverse-engineering it.'''),
        SUMMARY(
            'Name things for what they mean, with units where needed; name functions with verbs and booleans as questions.',
            'Keep functions small and flat: guard clauses first, main logic last, named constants instead of magic numbers.',
            'Comments explain why; docstrings state behaviour, units, errors and rules for callers.',
            'Let a formatter handle layout and a linter catch likely bugs, in the editor and in CI.',
            'Refactor only under tests, in small committed steps, and review changes against a checklist.',
        ),
    ])

LESSONS = [L9, L10, L11]

QUIZ = quiz('pc-m5-quiz', 'Module 5 quiz: Debugging, testing and clean code', 'pc-m5', difficulty='Intermediate',
            minutes=10, questions=[
    Q('mcq', 'What is the first step in debugging methodically?',
      ['Rewrite the function', 'Reproduce the bug reliably', 'Add try and except around the failing code', 'Upgrade the libraries'], 1,
      '''A bug that cannot be reproduced cannot be confirmed as fixed.''',
      ('py-pdb', 'Debugger commands')),
    Q('code-output', 'What does this dict.fromkeys example print?',
      ['[1] [1]', '[1] []', '[] []', 'An error'], 0,
      '''dict.fromkeys uses the same list object as the value for every key.''',
      ('py-stdtypes-str', 'dict.fromkeys'),
      code='''
        d = dict.fromkeys(["a", "b"], [])
        d["a"].append(1)
        print(d["a"], d["b"])
        '''),
    Q('mcq', 'In pdb, which command executes the current line and stops at the next line of the same function?',
      ['c', 'n', 's', 'q'], 1,
      '''n (next) steps over calls; s (step) steps into them; c continues to the next breakpoint.''',
      ('py-pdb', 'Debugger commands')),
    Q('true-false', 'True or false: assert statements are a reliable way to validate user input in production code.',
      ['True', 'False'], 1,
      '''Running Python with -O removes assert statements, so input validation needs if and raise.''',
      ('py-errors', 'Raising exceptions')),
    Q('mcq', 'Which assertion correctly checks that parse_amount("0,1") + parse_amount("0,2") equals 0.3 in pytest?',
      ['assert x == 0.3', 'assert x == pytest.approx(0.3)', 'assert round(x) == 0', 'assert str(x) == "0.3"'], 1,
      '''pytest.approx compares floats with a tolerance.''',
      ('pytest-start', 'Assertions')),
    Q('scenario', 'A function reads MIN_AMOUNT from the environment. How should a test set it without affecting other tests?',
      ['Set os.environ directly at the top of the test file', 'Use the monkeypatch fixture with setenv', 'Ask developers to export it before running tests', 'Edit the function to hard-code the value'], 1,
      '''monkeypatch restores the original environment after each test.''',
      ('pytest-fixtures', 'monkeypatch')),
    Q('find-the-bug', 'This test is meant to check that zero is rejected, but it passes even if safe_ratio returns a value. Why?',
      ['pytest.raises needs a match argument', 'The call is outside the with block, so the exception, if any, is not checked by pytest.raises', 'ValueError is the wrong type', 'Tests cannot call functions twice'], 1,
      '''Only code inside the with pytest.raises block is checked; here the block is empty apart from pass.''',
      ('pytest-raises', 'pytest.raises'),
      code='''
        def test_zero_rejected():
            result = safe_ratio(5, 0)
            with pytest.raises(ValueError):
                pass
        '''),
    Q('mcq', 'Which linter finding in a data function is most likely a real bug rather than style?',
      ['E401 multiple imports on one line', 'B006 mutable default argument', 'Line too long', 'Import order'], 1,
      '''A mutable default is shared across calls and accumulates values.''',
      ('ruff-docs', 'Rules')),
    Q('scenario', 'You must restructure a 300-line function that has no tests. What should you do first?',
      ['Rewrite it from scratch', 'Write characterisation tests that record its current behaviour', 'Add comments to every line', 'Run the formatter and commit'], 1,
      '''Tests pin down behaviour so that the refactoring can be verified step by step.''',
      ('pytest-start', 'Get started')),
    Q('multiple-answer', '''Which are good comments? (1) # 1 MRU = 10 MRO since the 2018 redenomination (2) # add one to i
       (3) # the API returns dates in UTC; convert before grouping by day (4) a block of commented-out old code''',
      ['1 and 3', '2 and 4', '1, 2 and 3', 'All four'], 0,
      '''Comments should explain why; version control keeps old code.''',
      ('pep-8', 'Comments')),
])

FINAL = quiz('pc-final', 'Final quiz: Writing Real Python', 'pc-m5', difficulty='Intermediate', minutes=25, questions=[
    Q('mcq', 'Why should every open() call that reads text pass an explicit encoding?',
      ['It makes files smaller', 'The default depends on the platform, so the same code can behave differently on another machine', 'Python cannot read text otherwise', 'It enables compression'], 1,
      '''Explicit encodings make code portable and prevent mojibake.''',
      ('py-unicode', 'Reading and writing Unicode data')),
    Q('code-output', 'What does comparing these two Unicode strings print?',
      ['False True', 'True True', 'False False', 'True False'], 0,
      '''The strings differ in composition until normalised with NFC.''',
      ('py-unicodedata', 'unicodedata.normalize'),
      code='''
        import unicodedata
        a, b = "A\\u00efcha", "Ai\\u0308cha"
        print(a == b, unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b))
        '''),
    Q('mcq', 'Which regular expression function requires the pattern to match the entire string?',
      ['re.search', 're.findall', 're.fullmatch', 're.sub'], 2,
      '''fullmatch rejects values with extra characters around a valid part.''',
      ('py-re', 're.fullmatch')),
    Q('find-the-bug', 'What is wrong with this loader?',
      ['Nothing', 'The broad except hides every error, including bugs, and silently drops records', 'float cannot parse strings', 'The list should be a tuple'], 1,
      '''Catch the specific exception and record rejected rows with a reason.''',
      ('py-errors', 'Handling exceptions'),
      code='''
        values = []
        for text in rows:
            try:
                values.append(float(text))
            except Exception:
                pass
        '''),
    Q('scenario', 'A batch contains 12 invalid records out of 50,000. What should a robust loader do?',
      ['Stop at the first invalid record', 'Load the valid records, quarantine the invalid ones with reasons, and report the counts', 'Replace invalid values with zero', 'Skip invalid records silently'], 1,
      '''Nothing bad gets in and nothing is lost silently.''',
      ('py-exceptions', 'Exception hierarchy')),
    Q('mcq', 'What does if __name__ == "__main__": achieve?',
      ['It makes the module run faster', 'Code under it runs only when the file is executed directly, not when imported', 'It is required for every module', 'It prevents circular imports'], 1,
      '''Imported modules have their own name; only the script being run is named __main__.''',
      ('py-modules', 'Executing modules as scripts')),
    Q('scenario', 'A project must run identically on a colleague\'s laptop and on a server. Which combination helps most?',
      ['A global Python installation with the latest packages', 'A virtual environment rebuilt from a committed lock file, and pyproject.toml describing the project', 'Copying the .venv folder to the server', 'Installing packages with sudo'], 1,
      '''Environments are recreated from records; they are not copied.''',
      ('pypa-pyproject', 'Writing your pyproject.toml')),
    Q('code-output', 'What does this print on every operating system?',
      ['data/raw/kiffa.csv kiffa', 'data\\\\raw\\\\kiffa.csv kiffa', 'kiffa.csv csv', 'data/raw kiffa.csv'], 0,
      '''as_posix uses forward slashes everywhere; stem drops the suffix.''',
      ('py-pathlib', 'PurePath.as_posix'),
      code='''
        from pathlib import Path
        p = Path("data") / "raw" / "kiffa.csv"
        print(p.as_posix(), p.stem)
        '''),
    Q('mcq', 'A class defines __eq__ but not __hash__. What happens when an instance is added to a set?',
      ['It works normally', 'TypeError: the instances are unhashable', 'The set ignores it', 'Python calls __eq__ instead'], 1,
      '''Defining __eq__ sets __hash__ to None unless __hash__ is defined too.''',
      ('py-classes', 'Special methods')),
    Q('mcq', 'Which dataclass option makes instances immutable and hashable?',
      ['order=True', 'frozen=True', 'slots=True', 'kw_only=True'], 1,
      '''Frozen dataclasses refuse assignment and generate __hash__.''',
      ('py-dataclasses', 'Frozen instances')),
    Q('true-false', 'True or false: Python raises TypeError at run time when a function is called with arguments that do not match its type hints.',
      ['True', 'False'], 1,
      '''Hints are checked by static tools such as mypy, not by the interpreter.''',
      ('pep-484', 'Non-goals')),
    Q('code-output', 'What does summing the same generator twice print?',
      ['6 0', '6 6', '0 0', 'An error'], 0,
      '''The generator is consumed by the first sum, so the second sum sees nothing.''',
      ('py-functional', 'Generators'),
      code='''
        g = (n for n in [1, 2, 3])
        print(sum(g), sum(g))
        '''),
    Q('scenario', 'A 30 GB log must be scanned for errors on a machine with 4 GB of memory. Which design fits?',
      ['readlines() and a list comprehension', 'A generator pipeline reading one line at a time', 'Loading it into a dictionary', 'Sorting it first'], 1,
      '''Streaming keeps memory constant regardless of file size.''',
      ('py-functional', 'Iterators')),
    Q('mcq', 'Why must input be sorted by the key before itertools.groupby?',
      ['groupby only groups consecutive items with the same key', 'groupby sorts in reverse', 'It is faster', 'Unsorted input raises an error'], 0,
      '''Unsorted input produces several groups for the same key.''',
      ('py-itertools', 'groupby')),
    Q('mcq', 'Which pytest feature runs one test function for several input and output pairs?',
      ['fixtures', 'pytest.mark.parametrize', 'pytest.raises', 'monkeypatch'], 1,
      '''Each tuple of arguments becomes a separately reported test.''',
      ('pytest-parametrize', 'pytest.mark.parametrize')),
    Q('multiple-answer', '''Which habits make code easier to maintain? (1) Guard clauses instead of deep nesting (2) Named
       constants instead of magic numbers (3) Refactoring and changing behaviour in the same commit (4) A linter and
       formatter run automatically''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''Keep refactoring and behaviour changes in separate commits so each can be reviewed.''',
      ('pep-8', 'A Foolish Consistency is the Hobgoblin of Little Minds')),
])
