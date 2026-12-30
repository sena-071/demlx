"""Writing Real Python, module 1: working with text, and errors that are handled instead of hidden."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, F, FIG, Q, lesson, quiz

M = ('pc-m1', 'Text and Errors')

L1 = lesson(
    'pc-l1', 'Working with Text', 'pc-m1',
    objectives=[
        'Clean and standardise messy text with string methods, without losing information you need',
        'Format numbers, dates and tables precisely with f-strings and the format mini-language',
        'Explain the difference between text and bytes, and fix encoding errors and mojibake',
        'Normalise Unicode for reliable matching, and use regular expressions to validate and extract structured values',
    ],
    prerequisites=[
        'Python Foundations: variables, strings, loops and functions',
        'Python Foundations: lists and dictionaries',
    ],
    references=[
        ('py-stdtypes-str', 'Text sequence type: str methods'),
        ('py-string', 'Format specification mini-language'),
        ('py-unicode', 'Unicode guide: encodings and normalisation'),
        ('py-re', 'Regular expression syntax and functions'),
    ],
    blocks=[
        P('''Most data begins as text. Names typed into registration forms, phone numbers copied from spreadsheets,
           amounts exported from a payments system and city names entered by hand in three languages all arrive as
           strings, and before any analysis or model can use them, they have to be cleaned, checked and converted.
           Python Foundations showed what a string is. This lesson shows how to work with real, messy text: standardising
           it without destroying information, formatting output precisely, understanding the bytes underneath, and
           extracting structured values with regular expressions.'''),
        P('''The running example is the kind of data a Mauritanian mobile-money or microfinance service collects: client
           names written with French accents or transliterated from Arabic in several ways, phone numbers with and
           without the country code 222, and amounts written in the French style, with spaces between thousands and a
           comma before the decimals. Every technique in the lesson applies equally to customer records anywhere.'''),
        H('Cleaning names'),
        P('''Strings are immutable sequences of Unicode characters: every method returns a new string and leaves the
           original unchanged. The workhorses of cleaning are strip, which removes whitespace at the ends; split, which
           with no argument splits on any run of whitespace, including tabs and newlines; join, which glues pieces back
           together; and the case methods lower, upper, title and casefold. Combining split and join is the standard way
           to collapse irregular spacing.'''),
        CODE('python', '''
            raw = ["  aïcha MINT Ahmed ", "MOHAMED  ould  sidi", "fatimetou\\tmint\\nbaba", "Ahmed-Salem O. Cheikh"]
            for name in raw:
                print(repr(name), "->", repr(" ".join(name.split()).title()))

            PARTICLES = {"ould", "mint", "ben", "bint"}

            def tidy(name):
                words = name.split()
                return " ".join(w.lower() if w.lower() in PARTICLES else w.title() for w in words)

            print([tidy(name) for name in raw])
            ''', result='''
            '  aïcha MINT Ahmed ' -> 'Aïcha Mint Ahmed'
            'MOHAMED  ould  sidi' -> 'Mohamed Ould Sidi'
            'fatimetou\\tmint\\nbaba' -> 'Fatimetou Mint Baba'
            'Ahmed-Salem O. Cheikh' -> 'Ahmed-Salem O. Cheikh'
            ['Aïcha mint Ahmed', 'Mohamed ould Sidi', 'Fatimetou mint Baba', 'Ahmed-Salem O. Cheikh']
            ''', run=True),
        P('''repr shows exactly what a string contains, including the tab and newline hidden in the third name, which is
           why it is the right tool for inspecting messy data. split and join remove all of that irregular whitespace in
           one step, and title capitalises the first letter of each word, including after a hyphen, so Ahmed-Salem
           survives intact. title knows nothing about naming conventions, however. In Mauritanian names, the particles
           ould (son of) and mint (daughter of) are usually written in lower case, so the tidy function applies a domain
           rule on top of title. Every cleaning rule encodes an assumption about the data; write the assumption down, and
           keep the raw value alongside the cleaned one so that a wrong rule can be corrected later.'''),
        H('Formatting output precisely'),
        P('''f-strings embed expressions in text, and a format specification after a colon controls how each value is
           shown: its width, alignment, padding, sign, thousands separator, precision and type. The same mini-language
           works in format() and str.format(). Learning a dozen specifications covers almost every report, log line and
           table you will write.'''),
        CODE('python', '''
            from datetime import date

            amount = 1234567.891
            share = 0.08765
            print(f"[{amount:,.2f}]")
            print(f"[{amount:>15,.0f}]")
            print(f"[{share:.1%}]")
            print(f"[{'Nouakchott':<12}|{'Nouadhibou':^12}|{'Rosso':>8}]")
            print(f"[{42:05d}] [{255:x}] [{0.000123:.2e}]")
            independence = date(2026, 11, 28)
            print(f"{independence:%d/%m/%Y} | {independence:%A %d %B %Y} | {independence.isoformat()}")
            print(f"{amount=:,.1f}")
            ''', result='''
            [1,234,567.89]
            [      1,234,568]
            [8.8%]
            [Nouakchott  | Nouadhibou |   Rosso]
            [00042] [ff] [1.23e-04]
            28/11/2026 | Saturday 28 November 2026 | 2026-11-28
            amount=1,234,567.9
            ''', run=True),
        TABLE(['Specification', 'Meaning', 'Example output'], [
            [',.2f', 'thousands separator, two decimals', '1,234,567.89'],
            ['>15', 'right-align in 15 characters', '      1,234,568'],
            ['<12, ^12', 'left-align, centre', 'Nouakchott  , Nouadhibou'],
            ['.1%', 'multiply by 100, one decimal, percent sign', '8.8%'],
            ['05d', 'integer padded with zeros to width 5', '00042'],
            ['.2e', 'scientific notation', '1.23e-04'],
            ['%d/%m/%Y', 'date directives, for date and datetime values', '28/11/2026'],
            ['=', 'debugging: print the expression and its value', 'amount=1,234,567.9'],
        ]),
        P('''Formatting changes how a number is displayed, never the number itself, so round only for display and keep full
           precision in calculations. The comma separator follows the English convention; for French-style output, with a
           space between thousands and a comma before the decimals, format with the English convention and swap the
           characters, or use the locale module, whose behaviour depends on the locales installed on the machine and is
           therefore less predictable in a pipeline. Dates are best stored and exchanged in the ISO 8601 form,
           2026-11-28, which sorts correctly as text and is unambiguous, and formatted for people only at the last
           step.'''),
        H('Text and bytes'),
        P('''A str holds characters; files, networks and databases hold bytes. An encoding is the rule that turns one into
           the other. UTF-8, the dominant encoding on the web and the default in modern Python on most systems, uses one
           byte for ASCII characters and two to four for others. Windows-1252 and Latin-1, still common in exports from
           older software, use one byte per character and cannot represent most of the world's scripts. Reading bytes
           with the wrong encoding produces mojibake, the garbled text familiar from badly converted spreadsheets.'''),
        CODE('python', '''
            city = "Nouâdhibou – Ksar"
            data = city.encode("utf-8")
            print(len(city), "characters,", len(data), "bytes")
            print(data)
            garbled = data.decode("cp1252")                  # the classic mistake: UTF-8 bytes read as Windows-1252
            print(garbled)
            print(garbled.encode("cp1252").decode("utf-8"))   # reversing the mistake recovers the text
            print(b"caf\\xe9".decode("utf-8", errors="replace"))
            ''', result='''
            17 characters, 20 bytes
            b'Nou\\xc3\\xa2dhibou \\xe2\\x80\\x93 Ksar'
            NouÃ¢dhibou â€“ Ksar
            Nouâdhibou – Ksar
            caf�
            ''', run=True),
        P('''The city name has 17 characters but 20 bytes in UTF-8: the â takes two bytes and the en dash three. Decoding
           those bytes as Windows-1252 turns each byte into its own character, giving the familiar Ã¢ and â€“. Because no
           information was lost, encoding the garbled text back to Windows-1252 bytes and decoding them correctly as UTF-8
           recovers the original; this trick repairs many files that have been through one bad conversion. The last line
           shows the opposite problem: a byte, 0xE9, that is é in Latin-1 but invalid in UTF-8. errors="replace" puts a
           replacement character in its place instead of raising an error, which keeps a pipeline running but should be
           counted and reported, since each replacement is lost data.'''),
        WARN('''Always pass encoding="utf-8", or the encoding you know the file uses, to open(), read_text() and
           pandas.read_csv(). The default depends on the operating system and its settings, so code that works on one
           machine can produce mojibake or crash on another.'''),
        H('Unicode normalisation and matching'),
        P('''Two strings that look identical can differ. Unicode allows many accented characters to be written either as one
           precomposed code point, such as ï, or as a base letter followed by a combining mark, i plus a diaeresis.
           Keyboards, operating systems and databases differ in which form they produce, so a lookup that compares raw
           strings can miss matches. Normalisation converts strings to a standard form: NFC composes characters, NFD and
           NFKD decompose them, and the K forms also fold compatibility characters such as ligatures. For matching names
           regardless of accents and case, decompose, drop the combining marks and casefold.'''),
        CODE('python', '''
            import unicodedata

            a = "A\\u00efcha"          # ï as one code point
            b = "Ai\\u0308cha"         # i followed by a combining diaeresis
            print(a == b, len(a), len(b), ascii(a), ascii(b))
            print(unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b))

            def fold(text):
                decomposed = unicodedata.normalize("NFKD", text)
                return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()

            print(fold("Aïcha"), fold("AICHA"), fold("Aïcha") == fold("AICHA"))
            print("Straße".lower(), "Straße".casefold())
            ''', result='''
            False 5 6 'A\\xefcha' 'Ai\\u0308cha'
            True
            aicha aicha True
            straße strasse
            ''', run=True),
        P('''The two spellings display identically on screen but compare unequal and even have different lengths; ascii
           reveals the difference, one code point for ï in the first and an i plus a combining mark in the second. After NFC
           normalisation they are equal. The fold function produces a matching key that ignores accents and case, so
           Aïcha, Aicha and AICHA all find the same record. casefold is a stronger lower for matching: it turns the German
           ß into ss, which lower leaves alone. Use such keys for matching and deduplication, never as the value you
           store or display, since removing accents changes names and, in some languages, meanings.'''),
        P('''Accents are only one source of variation. Names transliterated from Arabic appear in many Latin spellings:
           Mohamed, Mohammed, Muhammad and Mahmoud are different names, but Mohamed and Mohammed usually are not.
           Normalisation cannot solve this, and rules that merge spellings must come from people who know the naming
           conventions. Fuzzy matching, which scores how similar two strings are, is the usual next step and is covered
           with data cleaning in Data Analysis and Visualization.'''),
        H('Regular expressions'),
        P('''A regular expression is a small pattern language for describing text. The re module can test whether a whole
           string matches a pattern, search for the first match, find all matches, split on a pattern or substitute
           matches. Patterns should be written as raw strings, r"...", so that backslashes reach the regular expression
           engine unchanged.'''),
        TABLE(['Pattern', 'Matches'], [
            [r'\d, \s, \w', 'a digit, a whitespace character, a word character'],
            ['[234], [^0-9]', 'one of the listed characters; any character except a digit'],
            ['{8}, {1,3}, ?, *, +', 'exactly 8, between 1 and 3, optional, zero or more, one or more'],
            ['(...), (?:...)', 'a capturing group, a non-capturing group'],
            ['(?P<name>...)', 'a named group, read back with match["name"]'],
            ['^ and $', 'start and end of the string (or line, with re.MULTILINE)'],
        ]),
        P('''Phone numbers are a typical case. In this lesson's data, a valid number is eight digits, optionally preceded by
           the country code 222, itself optionally preceded by a plus sign or 00, with spaces, dots, dashes or brackets in
           between. That rule is a simplification for teaching rather than the full national numbering plan, which a real
           system should follow. The strategy is to remove the separators first, then match the compact string against a
           strict pattern with fullmatch, which must match the whole string.'''),
        CODE('python', '''
            import re

            PHONE = re.compile(r"(?:\\+|00)?(?:222)?(\\d{8})")

            def normalise_phone(raw):
                compact = re.sub(r"[\\s.\\-()]", "", raw)
                match = PHONE.fullmatch(compact)
                return f"+222 {match.group(1)}" if match else None

            for raw in ["+222 22 12 34 56", "0022236123456", "36 12 34 56", "2212-3456", "(222) 4612.3456", "12345",
                        "+33 6 12 34 56 78"]:
                print(f"{raw!r:<22} {normalise_phone(raw)}")
            ''', result='''
            '+222 22 12 34 56'     +222 22123456
            '0022236123456'        +222 36123456
            '36 12 34 56'          +222 36123456
            '2212-3456'            +222 22123456
            '(222) 4612.3456'      +222 46123456
            '12345'                None
            '+33 6 12 34 56 78'    None
            ''', run=True),
        P('''Five different spellings collapse to a single standard form, and the two invalid inputs, a number too short and
           a French mobile number, are rejected rather than mangled. Returning None for an invalid value is a deliberate
           choice: the caller can count and report the failures. Silently returning the input unchanged, or a guess,
           would let bad values flow into the database. The non-capturing groups, (?:...), make the prefixes optional
           without capturing them, and the single capturing group returns just the eight-digit number.'''),
        H('Extracting amounts'),
        P('''search finds a pattern anywhere in a string, which suits extracting a value from free text. Named groups make
           the pattern self-documenting. The amount pattern below accepts one to three digits followed by any number of
           groups of three digits separated by a space, a dot or a narrow no-break space, then an optional decimal part
           after a comma, and an optional currency.'''),
        CODE('python', '''
            import re

            AMOUNT = re.compile(r"(?P<number>\\d{1,3}(?:[ .\\u202f]\\d{3})*(?:,\\d+)?)\\s*(?P<currency>MRU|UM)?")

            def parse_amount(text):
                match = AMOUNT.search(text)
                if not match:
                    return None
                number = re.sub(r"[ .\\u202f]", "", match["number"]).replace(",", ".")
                return float(number), match["currency"] or "MRU"

            for text in ["Montant : 1 500,50 MRU", "Total 12.000 UM", "Frais 250", "Aucun montant"]:
                print(text, "->", parse_amount(text))
            ''', result='''
            Montant : 1 500,50 MRU -> (1500.5, 'MRU')
            Total 12.000 UM -> (12000.0, 'UM')
            Frais 250 -> (250.0, 'MRU')
            Aucun montant -> None
            ''', run=True),
        P('''The function returns the currency as well as the number, because the old ouguiya, UM, was replaced by the new
           ouguiya, MRU, at ten old units to one new in 2018, and older records still use it; converting silently would
           hide which records were affected. The pattern also makes an assumption that must be stated: a dot followed by
           exactly three digits is a thousands separator, so 12.000 means twelve thousand. In English-formatted data the
           same string means twelve. No pattern can resolve that ambiguity; only knowledge of where the data came from
           can, which is another reason to record the source of every file.'''),
        H('When not to use a regular expression'),
        P('''Regular expressions are powerful and easy to get wrong. A pattern longer than a line is hard to read, and patterns
           for complex formats such as email addresses, HTML or dates almost always have gaps. Prefer string methods for
           simple tasks, such as startswith, endswith, in and split; use a proper parser for structured formats, such as
           the csv and json modules, datetime.strptime or an HTML parser; and when a regular expression is the right
           tool, compile it once with a descriptive name, test it on valid and invalid examples, and consider the
           re.VERBOSE flag, which allows whitespace and comments inside the pattern.'''),
        H('Common mistakes'),
        LIST(
            'Overwriting raw values with cleaned ones, so that a wrong cleaning rule cannot be undone.',
            'Opening files without an explicit encoding.',
            'Comparing strings that may differ only in Unicode normalisation or case.',
            'Writing regular expressions as normal strings, so that backslashes are interpreted by Python first.',
            'Using search when the whole string must match, which accepts values with junk around them.',
        ),
        EX('ex1', 'A matching key for place names',
           'Build an accent- and case-insensitive key and deduplicate place names.',
           '''Write a function key(name) that collapses whitespace, removes accents (decompose with NFKD and drop combining
              marks) and casefolds. Apply it to the list in the starter and print the sorted list of distinct keys.''',
           solution='''
            import unicodedata

            names = ["Nouakchott", " nouakchott ", "NOUAKCHOTT", "Nouâdhibou", "nouadhibou", "Kiffa"]

            def key(name):
                decomposed = unicodedata.normalize("NFKD", " ".join(name.split()))
                return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()

            print(sorted({key(name) for name in names}))
            ''',
           expected='''
            ['kiffa', 'nouadhibou', 'nouakchott']
            ''',
           hint='Collapse whitespace with " ".join(name.split()) before normalising.',
           hints=['unicodedata.combining(c) is non-zero for combining marks such as the circumflex.',
                  'A set comprehension removes duplicates; sorted turns it into a list.'],
           checks=['unicodedata.normalize("NFKD"', 'casefold()'],
           starter='''
            import unicodedata

            names = ["Nouakchott", " nouakchott ", "NOUAKCHOTT", "Nouâdhibou", "nouadhibou", "Kiffa"]
            ''',
           explanation='''Six spellings reduce to three places. The keys are for matching only; the display name should
              keep its accents.'''),
        EX('ex2', 'A formatted payment summary',
           'Align text and numbers in a small report.',
           '''For the payments in the starter, print one line per district: the name left-aligned in 14 characters, then
              the amount right-aligned in 14 characters with a thousands separator and two decimals, then " MRU". Finish
              with a line in the same format for the total, labelled Total.''',
           solution='''
            payments = [("Tevragh Zeina", 1250000.5), ("Ksar", 87300.0), ("Arafat", 412999.99)]
            for district, amount in payments:
                print(f"{district:<14}{amount:>14,.2f} MRU")
            total = sum(amount for _, amount in payments)
            print(f"{'Total':<14}{total:>14,.2f} MRU")
            ''',
           expected='''
            Tevragh Zeina   1,250,000.50 MRU
            Ksar               87,300.00 MRU
            Arafat            412,999.99 MRU
            Total           1,750,300.49 MRU
            ''',
           hint='The specification for the amount combines alignment, width, separator and precision: >14,.2f.',
           hints=['Use {district:<14} for the name.'],
           checks=[':<14', ',.2f'],
           starter='''
            payments = [("Tevragh Zeina", 1250000.5), ("Ksar", 87300.0), ("Arafat", 412999.99)]
            ''',
           explanation='''Fixed widths keep the decimal points aligned, which makes a column of numbers readable at a
              glance. The total is computed from the unrounded amounts and rounded only for display.'''),
        SUMMARY(
            'Clean text with strip, split, join and case methods, keep the raw value, and state each cleaning rule.',
            'Format output with f-string specifications for width, alignment, separators, precision and dates.',
            'Text is characters, files hold bytes; always name the encoding, and repair mojibake by reversing the bad decode.',
            'Normalise Unicode and casefold to build matching keys; never store the folded form as the value.',
            'Use regular expressions, compiled and tested, to validate and extract values; prefer parsers for complex formats.',
        ),
    ])

L2 = lesson(
    'pc-l2', 'Errors and Exceptions', 'pc-m1',
    objectives=[
        'Read a traceback and locate the cause of an error',
        'Catch specific exceptions, use else and finally correctly, and avoid hiding bugs with broad except clauses',
        'Design custom exceptions and a quarantine pattern so that bad records are reported, never silently dropped',
        'Use context managers, logging and exception groups to handle failures cleanly',
    ],
    prerequisites=['Lesson 1 of this course', 'Python Foundations: functions'],
    references=[
        ('py-errors', 'Errors and exceptions tutorial'),
        ('py-exceptions', 'Built-in exceptions and the exception hierarchy'),
        ('py-contextlib', 'contextmanager and suppress'),
        ('py-logging', 'Logging guide: basic tutorial'),
    ],
    blocks=[
        P('''Every program that touches real data meets values it did not expect: an amount written in words, a missing
           district, a file that is not there, a network that times out. Python reports such problems by raising
           exceptions. The difference between fragile code and robust code is not whether exceptions happen but what the
           code does with them. Fragile code either crashes on the first bad record or, worse, swallows every error and
           carries on with wrong results. Robust code handles the errors it expects, reports them clearly, lets the
           unexpected ones surface, and never lets bad data pass silently.'''),
        H('Reading a traceback'),
        P('''When an exception is not handled, Python prints a traceback: the chain of function calls that led to the error,
           oldest first, ending with the line that failed and the exception's type and message. Read it from the bottom
           up. The last line says what went wrong; the lines above say where.'''),
        CODE('python', '''
            # Traceback (most recent call last):
            #   File "load.py", line 14, in <module>
            #     totals = summarise(rows)
            #   File "load.py", line 9, in summarise
            #     total += parse_amount(row["amount"])
            #   File "load.py", line 4, in parse_amount
            #     return float(text.replace(",", "."))
            # ValueError: could not convert string to float: 'trois cents'
            '''),
        P('''This traceback says that float could not convert the text trois cents, on line 4 of load.py, inside
           parse_amount, which was called by summarise on line 9, which was called from the top level on line 14. The
           message even shows the offending value. The fix might be in parse_amount, which could reject such values with
           a clearer error, or in the data, but the traceback has already narrowed the search to three lines. Recent
           versions of Python also underline the exact expression that failed and suggest corrections for misspelled
           names, so it pays to read the whole message before reaching for a debugger.'''),
        H('try, except, else and finally'),
        P('''A try statement runs a block and, if an exception of a listed type occurs, jumps to the matching except clause.
           The optional else clause runs only if no exception occurred, and finally always runs, whether the block
           succeeded, failed or returned early, which makes it the place for clean-up. Keeping the try block small, with
           only the line that can fail, and putting the follow-up work in else, makes it clear which errors are being
           handled.'''),
        CODE('python', '''
            def parse_amount(text):
                try:
                    value = float(text.replace(" ", "").replace(",", "."))
                except ValueError as err:
                    print(f"rejected {text!r}: {err}")
                    return None
                else:
                    print(f"parsed {text!r} as {value}")
                    return value
                finally:
                    print("finally runs either way")

            for text in ["1 500,50", "deux mille"]:
                parse_amount(text)
            ''', result='''
            parsed '1 500,50' as 1500.5
            finally runs either way
            rejected 'deux mille': could not convert string to float: 'deuxmille'
            finally runs either way
            ''', run=True),
        P('''Notice that finally runs even though both branches return: Python executes it on the way out of the function.
           The error message shows the string after the spaces were removed, deuxmille, a reminder that error messages
           describe the value at the moment of failure, which may differ from the input. A message that includes the
           original input, as the rejected line does, is far more useful to whoever has to fix the data.'''),
        H('Catch what you expect, and nothing more'),
        P('''The most damaging habit in error handling is the broad except, except Exception or a bare except, wrapped
           around a large block. It catches the errors you anticipated and also every bug you did not: a misspelled
           variable, a wrong key, a division by zero in an unrelated calculation. The program carries on with a default
           value, and the bug becomes a wrong number in a report weeks later.'''),
        CODE('python', '''
            def total(rows):
                try:
                    return sum(row["amount"] for row in rows)
                except Exception:
                    return 0

            def total_typo(rows):
                try:
                    return sum(row["amont"] for row in rows)      # typo in the key
                except Exception:
                    return 0

            rows = [{"amount": 100}, {"amount": 250}]
            print(total(rows), total_typo(rows))

            def total_strict(rows):
                try:
                    return sum(row["amount"] for row in rows)
                except KeyError as err:
                    raise ValueError(f"row without an amount: missing {err}") from err

            try:
                total_strict([{"amount": 100}, {"amt": 5}])
            except ValueError as err:
                print(type(err).__name__, err, "| caused by", type(err.__cause__).__name__)
            ''', result='''
            350 0
            ValueError row without an amount: missing 'amount' | caused by KeyError
            ''', run=True),
        P('''The version with a typo returns 0 instead of failing, and a report would show no payments at all. The strict
           version catches only KeyError, the error a missing field actually raises, and converts it into a ValueError
           with a message that explains the problem in the caller's terms. raise ... from err chains the exceptions, so
           the original KeyError is kept as the cause and appears in the traceback, preserving the full story for
           debugging.'''),
        TABLE(['Exception', 'Typical cause in data work'], [
            ['ValueError', 'a value of the right type but wrong content, such as float("abc")'],
            ['TypeError', 'an operation on the wrong type, such as adding a string to a number, or None where a value was expected'],
            ['KeyError, IndexError', 'a missing dictionary key or list position'],
            ['FileNotFoundError, PermissionError', 'subclasses of OSError raised by file operations'],
            ['UnicodeDecodeError', 'bytes that are invalid in the encoding used to read them'],
            ['ZeroDivisionError', 'dividing by zero, often from an empty group'],
        ]),
        H('Designing your own exceptions'),
        P('''When code is used by others, or by your future self, named exceptions make failures easier to handle. Define a
           small hierarchy: a base class for your domain, derived from the closest built-in exception, and specific
           subclasses for the cases a caller might want to treat differently. Callers can then catch the base class to
           handle every data problem, or a subclass to handle one kind.'''),
        P('''The pattern below validates a batch of mobile-money records. Instead of stopping at the first bad record, or
           skipping bad records without a trace, it puts each failure in a quarantine list with the reason, loads the good
           records, and reports both counts. This quarantine pattern is the backbone of reliable data loading: nothing
           bad gets in, nothing is lost silently, and someone can fix the quarantined records and reload them.'''),
        CODE('python', '''
            class RecordError(ValueError):
                """A record that cannot be loaded."""

            class MissingField(RecordError):
                pass

            class BadValue(RecordError):
                pass

            REQUIRED = ("id", "district", "amount")

            def validate(record):
                for field in REQUIRED:
                    if not record.get(field):
                        raise MissingField(f"record {record.get('id', '?')}: missing {field}")
                try:
                    amount = float(record["amount"])
                except ValueError:
                    raise BadValue(f"record {record['id']}: amount {record['amount']!r} is not a number") from None
                if amount <= 0:
                    raise BadValue(f"record {record['id']}: amount must be positive, got {amount}")
                return {**record, "amount": amount}

            batch = [
                {"id": "T-001", "district": "Ksar", "amount": "1500"},
                {"id": "T-002", "district": "", "amount": "300"},
                {"id": "T-003", "district": "Arafat", "amount": "trois cents"},
                {"id": "T-004", "district": "Riyad", "amount": "-20"},
                {"id": "T-005", "district": "Toujounine", "amount": "820.5"},
            ]
            good, quarantine = [], []
            for record in batch:
                try:
                    good.append(validate(record))
                except RecordError as err:
                    quarantine.append((type(err).__name__, str(err)))
            print(f"{len(good)} loaded, {len(quarantine)} quarantined")
            for kind, message in quarantine:
                print(f"{kind:<13} {message}")
            ''', result='''
            2 loaded, 3 quarantined
            MissingField  record T-002: missing district
            BadValue      record T-003: amount 'trois cents' is not a number
            BadValue      record T-004: amount must be positive, got -20.0
            ''', run=True, chain=True),
        P('''Each rejected record carries a specific reason that a person can act on. Two details are worth copying. raise
           ... from None replaces the low-level ValueError from float with a message that names the record, hiding a
           cause that adds nothing; use from err instead when the cause helps. And the loop catches RecordError, the base
           class, so a genuine bug inside validate, such as a TypeError from a coding mistake, is not mistaken for bad data
           and still stops the program.'''),
        H('Asking permission or forgiveness'),
        P('''Python programmers often say it is easier to ask forgiveness than permission, EAFP: try the operation and handle
           the exception, rather than checking every precondition first, which is called look before you leap, LBYL.
           EAFP is usually shorter and avoids race conditions, such as a file deleted between checking that it exists and
           opening it. LBYL is clearer when the check is cheap and the failure common, such as testing whether a field is
           empty, as validate does. Both are acceptable; what matters is that the code handles a specific, expected
           situation.'''),
        H('Context managers'),
        P('''A with statement guarantees that clean-up happens: a file is closed, a lock released or a transaction rolled
           back, even if the block raises an exception. Files are the familiar case. The contextlib module makes it easy
           to write your own: a generator function decorated with contextmanager runs its code up to yield before the
           block, and the code after yield only if the block finishes without an exception. contextlib.suppress ignores a
           named exception for a block, a compact way of saying that a specific failure is acceptable.'''),
        CODE('python', '''
            from contextlib import contextmanager, suppress
            from pathlib import Path

            Path("towns.txt").write_text("Kaédi\\nSélibaby\\n", encoding="utf-8")
            with open("towns.txt", encoding="utf-8") as f:
                print([line.strip() for line in f])
            print("closed after the block:", f.closed)

            @contextmanager
            def staged(target):
                """Work on a copy; keep the changes only if the block finishes without an error."""
                working = list(target)
                yield working
                target[:] = working

            balances = [100, 250]
            with staged(balances) as b:
                b.append(80)
            print(balances)
            try:
                with staged(balances) as b:
                    b.append(999)
                    raise RuntimeError("payment gateway timed out")
            except RuntimeError as err:
                print("error:", err)
            print(balances)
            with suppress(FileNotFoundError):
                open("missing.csv", encoding="utf-8")
            print("carried on")
            ''', result='''
            ['Kaédi', 'Sélibaby']
            closed after the block: True
            [100, 250, 80]
            error: payment gateway timed out
            [100, 250, 80]
            carried on
            ''', run=True),
        P('''The staged context manager gives a block all-or-nothing behaviour: the first block's change is kept, and the
           second block's change is discarded because the block raised, so the balances never contain a half-applied
           update. Databases offer the same guarantee through transactions, which Databases and Data Modeling covers.
           Use suppress sparingly and only for one specific exception whose meaning you understand; it is a broad except
           in disguise if used carelessly.'''),
        H('Retrying transient failures'),
        P('''Some errors are permanent: a record with the amount trois cents will fail however many times it is read. Others
           are transient: a network request that times out, a database that is briefly locked, a service that answers
           "try again later". For transient errors, the right response is to wait and retry, a limited number of times,
           with a delay that grows after each failure so that a struggling service is not overwhelmed. This is called
           exponential backoff.'''),
        CODE('python', '''
            import time

            class TransientError(Exception):
                """A failure that may succeed if tried again."""

            attempts_made = 0

            def fetch_page():
                global attempts_made
                attempts_made += 1
                if attempts_made < 3:
                    raise TransientError(f"timeout on attempt {attempts_made}")
                return {"status": "ok", "rows": 120}

            def retry(func, attempts=4, base_delay=0.01):
                for attempt in range(1, attempts + 1):
                    try:
                        return func()
                    except TransientError as err:
                        if attempt == attempts:
                            raise
                        delay = base_delay * 2 ** (attempt - 1)
                        print(f"attempt {attempt} failed ({err}); retrying in {delay:.2f}s")
                        time.sleep(delay)

            print(retry(fetch_page))
            ''', result='''
            attempt 1 failed (timeout on attempt 1); retrying in 0.01s
            attempt 2 failed (timeout on attempt 2); retrying in 0.02s
            {'status': 'ok', 'rows': 120}
            ''', run=True),
        P('''The simulated service fails twice and succeeds on the third attempt. Three rules make retrying safe. Retry only
           the exceptions you know to be transient, never a ValueError from bad data, which will fail again. Cap the number
           of attempts and re-raise the last error when they run out, so that a service that is really down produces a
           clear failure instead of an endless loop. And retry only operations that are safe to repeat: fetching a page is,
           but sending a payment twice is not, unless the receiving system recognises duplicates. Production code usually
           adds random jitter to the delays, so that many clients do not retry in lockstep, and uses a tested library
           rather than a hand-written loop. Designing operations that can be repeated safely, called idempotency, is the
           first topic of the Production Pipelines course.'''),
        H('Logging instead of printing'),
        P('''print is fine in a notebook, but a pipeline needs logging: messages with a severity level, a source and a
           timestamp, sent to a configurable destination and filterable without changing the code. The logging module
           provides this. Configure it once, at the program's entry point; in each module, get a named logger with
           logging.getLogger and use its methods. Pass values as arguments rather than formatting them into the message,
           so that messages below the configured level cost nothing.'''),
        CODE('python', '''
            import logging
            import sys

            logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
            log = logging.getLogger("loader")
            for kind, message in quarantine:
                log.warning("%s (%s)", message, kind)
            log.info("batch finished: %d loaded, %d quarantined", len(good), len(quarantine))
            log.debug("this message is below the INFO level and is not shown")

            errors = []
            for record in batch:
                try:
                    validate(record)
                except RecordError as err:
                    errors.append(err)
            try:
                raise ExceptionGroup("batch failed validation", errors)
            except* MissingField as group:
                print("missing fields:", len(group.exceptions))
            except* BadValue as group:
                print("bad values:", len(group.exceptions))
            ''', result='''
            WARNING loader: record T-002: missing district (MissingField)
            WARNING loader: record T-003: amount 'trois cents' is not a number (BadValue)
            WARNING loader: record T-004: amount must be positive, got -20.0 (BadValue)
            INFO loader: batch finished: 2 loaded, 3 quarantined
            missing fields: 1
            bad values: 2
            ''', run=True, chain=True),
        P('''The format string here omits the timestamp to keep the output reproducible; a real configuration would add
           %(asctime)s. The second half shows exception groups, added in Python 3.11: when several independent errors
           occur, such as validation failures across a batch, they can be raised together in an ExceptionGroup, and
           except* clauses handle each kind. Exception groups are most useful when a caller needs to react differently to
           different kinds of failure in one batch; for simple reporting, the quarantine list is easier to read.'''),
        H('Common mistakes'),
        LIST(
            'Wrapping large blocks in except Exception, which hides bugs as well as bad data.',
            'Skipping bad records without counting or logging them.',
            'Raising errors with vague messages that omit the record and the value.',
            'Putting code that cannot fail inside the try block, which blurs which errors are being handled.',
            'Using print for diagnostics in a pipeline instead of logging with levels.',
        ),
        EX('ex1', 'A safe integer parser',
           'Catch exactly the exceptions that bad input can raise.',
           '''Write to_int(text, default=None) that returns int(text) and, if text is not a valid integer or is None,
              returns default. Catch only ValueError and TypeError. Print the results for " 42 ", "4.5", None with default
              0, and "x" with default -1, as one list.''',
           solution='''
            def to_int(text, default=None):
                try:
                    return int(text)
                except (ValueError, TypeError):
                    return default

            print([to_int(" 42 "), to_int("4.5"), to_int(None, 0), to_int("x", -1)])
            ''',
           expected='''
            [42, None, 0, -1]
            ''',
           hint='int(None) raises TypeError; int("4.5") raises ValueError.',
           hints=['An except clause can list several exception types in a tuple.'],
           checks=['except (ValueError, TypeError)'],
           starter='''
            def to_int(text, default=None):
                pass
            ''',
           explanation='''int already ignores surrounding whitespace, so " 42 " is valid. Catching only the two expected
              types means a real bug, such as a NameError inside the function, would still surface.'''),
        EX('ex2', 'A custom exception and a quarantine',
           'Reject bad values with a named exception and report them.',
           '''Define NegativeAmount as a subclass of ValueError and a function check(amount) that raises it with the message
              "amount <value> is negative" for negative amounts and returns the amount otherwise. Process the list in the
              starter, summing the accepted amounts and collecting the messages of rejected ones. Print "accepted <sum>,
              rejected <count>", then each message on its own line.''',
           solution='''
            class NegativeAmount(ValueError):
                pass

            def check(amount):
                if amount < 0:
                    raise NegativeAmount(f"amount {amount} is negative")
                return amount

            amounts = [10, -5, 3, -1]
            accepted, rejected = 0, []
            for amount in amounts:
                try:
                    accepted += check(amount)
                except NegativeAmount as err:
                    rejected.append(str(err))
            print(f"accepted {accepted}, rejected {len(rejected)}")
            for message in rejected:
                print(message)
            ''',
           expected='''
            accepted 13, rejected 2
            amount -5 is negative
            amount -1 is negative
            ''',
           hint='class NegativeAmount(ValueError): pass is a complete exception class.',
           hints=['Catch NegativeAmount, not Exception, around the call to check.'],
           checks=['class NegativeAmount(ValueError)', 'except NegativeAmount'],
           starter='''
            amounts = [10, -5, 3, -1]
            ''',
           explanation='''Because NegativeAmount is a ValueError, code that already handles ValueError keeps working, while
              new code can catch the specific case. Every rejected value is reported, none silently dropped.'''),
        SUMMARY(
            'Read tracebacks from the bottom: the last line says what went wrong, the lines above say where.',
            'Keep try blocks small, catch specific exceptions, use else for follow-up and finally for clean-up.',
            'Never hide bugs with broad except clauses; convert low-level errors into clear ones with raise ... from.',
            'Use custom exception hierarchies and a quarantine so bad records are reported, never silently dropped.',
            'Context managers guarantee clean-up; logging gives levelled, configurable diagnostics; exception groups bundle failures.',
        ),
    ])

LESSONS = [L1, L2]

QUIZ = quiz('pc-m1-quiz', 'Module 1 quiz: Text and errors', 'pc-m1', difficulty='Intermediate', minutes=10, questions=[
    Q('code-output', 'What does this name-cleaning line print?',
      ["'Mohamed Ould Sidi'", "'MOHAMED  ould  sidi'", "'Mohamed ould sidi'", "'mohamed ould sidi'"], 0,
      '''split with no argument splits on runs of whitespace; title capitalises each word.''',
      ('py-stdtypes-str', 'str.split and str.title'),
      code='''
        print(repr(" ".join("MOHAMED  ould  sidi".split()).title()))
        '''),
    Q('mcq', 'Which f-string prints 1234567.891 as 1,234,567.89?',
      ['f"{x:,.2f}"', 'f"{x:.2,f}"', 'f"{x:2f,}"', 'f"{x:.2%}"'], 0,
      '''The separator comes before the precision and type.''',
      ('py-string', 'Format specification mini-language')),
    Q('scenario', 'A CSV opened in a script shows "Nouâdhibou" as "NouÃ¢dhibou". What happened?',
      ['The file is corrupted beyond repair', 'UTF-8 bytes were decoded as Windows-1252 or Latin-1', 'The file uses UTF-16', 'Python cannot display accents'], 1,
      '''Read the file with encoding="utf-8"; already-garbled text can often be repaired by reversing the wrong decode.''',
      ('py-unicode', 'Encodings')),
    Q('true-false', 'True or false: two strings that print identically always compare equal in Python.',
      ['True', 'False'], 1,
      '''Composed and decomposed forms of the same accented character differ until normalised.''',
      ('py-unicodedata', 'unicodedata.normalize')),
    Q('mcq', 'Why should regular expressions be written as raw strings, r"..."?',
      ['They run faster', 'Backslashes reach the regular expression engine unchanged', 'They are case-insensitive', 'They can span several lines'], 1,
      '''Without r, Python interprets sequences such as \\b before the regular expression sees them.''',
      ('py-re', 'Regular expression syntax')),
    Q('find-the-bug', 'This function should total the amounts, failing loudly on bad data. What is wrong?',
      ['Nothing', 'except Exception hides bugs such as a misspelled key, returning 0 instead of failing', 'sum cannot take a generator', 'The function should use a while loop'], 1,
      '''Catch the specific exception you expect and let everything else surface.''',
      ('py-errors', 'Handling exceptions'),
      code='''
        def total(rows):
            try:
                return sum(row["amont"] for row in rows)
            except Exception:
                return 0
        '''),
    Q('code-output', 'In what order do the try, else and finally clauses run here?',
      ['a b c', 'a c', 'a b', 'b c'], 0,
      '''else runs because no exception occurred, and finally always runs.''',
      ('py-errors', 'Defining clean-up actions'),
      code='''
        out = []
        try:
            out.append("a")
        except ValueError:
            out.append("x")
        else:
            out.append("b")
        finally:
            out.append("c")
        print(" ".join(out))
        '''),
    Q('scenario', 'A loader meets 40 bad records in a batch of 10,000. Which approach is best?',
      ['Stop at the first bad record', 'Skip bad records silently', 'Load the good records and quarantine the bad ones with reasons, reporting the counts', 'Replace bad values with zero'], 2,
      '''Nothing bad gets in and nothing is lost silently.''',
      ('py-exceptions', 'Exception hierarchy')),
    Q('mcq', 'What does raise BadValue("...") from err do?',
      ['Discards err', 'Raises BadValue and records err as its cause, shown in the traceback', 'Raises err instead', 'Suppresses both exceptions'], 1,
      '''Exception chaining preserves the original error for debugging.''',
      ('py-errors', 'Exception chaining')),
    Q('multiple-answer', '''Which statements are true? (1) A with statement closes a file even if the block raises. (2) logging
       messages below the configured level are not shown. (3) except* handles parts of an ExceptionGroup. (4) open() without
       an encoding behaves identically on every machine.''',
      ['1, 2 and 3', '1 and 4', '2 and 4', 'All four'], 0,
      '''The default encoding depends on the platform, so always pass one.''',
      ('py-contextlib', 'Context managers')),
])
