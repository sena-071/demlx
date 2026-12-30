"""Writing Real Python, module 4: iterators, generators and functional tools for data that does not fit in memory."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, lesson, quiz

M = ('pc-m4', 'Streams of Data')

L7 = lesson(
    'pc-l7', 'Iterators and Generators', 'pc-m4',
    objectives=[
        'Explain the iterator protocol and why for loops work on lists, files, dictionaries and generators alike',
        'Write generator functions and generator expressions that process data lazily, one item at a time',
        'Build memory-efficient pipelines of generators to read, clean, filter and aggregate large files',
        'Recognise the pitfalls of laziness: exhausted iterators, delayed errors and hidden state',
    ],
    prerequisites=['Lessons 1 to 6 of this course', 'Python Foundations: loops and list comprehensions'],
    references=[
        ('py-functional', 'Iterators, generator expressions and generators'),
        ('py-itertools', 'itertools: islice, chain, batched'),
        ('py-csv', 'csv.reader and DictReader as iterators'),
    ],
    blocks=[
        P('''A list holds all its items in memory at once. That is fine for a thousand transactions and a problem for a
           hundred million. Log files, sensor streams, national mobile-money records and database exports routinely exceed
           the memory of the machine processing them. The solution is to process data as a stream: read one record, deal
           with it, forget it, and move to the next. Python supports this style throughout the language through iterators
           and generators. Files, csv readers, database cursors and many library functions already work this way, and once
           you know the protocol you can write your own.'''),
        H('The iterator protocol'),
        P('''A for loop works on anything iterable. Behind the scenes, it calls iter() on the object to obtain an iterator,
           then calls next() on the iterator repeatedly until it raises StopIteration. An iterable is anything that can
           produce an iterator: lists, tuples, strings, dictionaries, sets, files. An iterator is an object that produces
           items one at a time and remembers where it is. Every iterator is also iterable, returning itself from iter().'''),
        CODE('python', '''
            districts = ["Ksar", "Arafat", "Riyad"]
            it = iter(districts)
            print(next(it), next(it), next(it))
            try:
                next(it)
            except StopIteration:
                print("StopIteration: the iterator is exhausted")

            it = iter(districts)
            print(list(it), list(it))
            print(iter(it) is it, iter(districts) is iter(districts))
            ''', result='''
            Ksar Arafat Riyad
            StopIteration: the iterator is exhausted
            ['Ksar', 'Arafat', 'Riyad'] []
            True False
            ''', run=True),
        P('''The second list(it) is empty: an iterator is consumed as it is read and does not restart. The list itself is not
           consumed; each call to iter(districts) returns a fresh, independent iterator, which is why you can loop over a
           list as often as you like. This difference between iterables that can be traversed many times and iterators
           that are used up is the source of the most common bug with streams, shown later in the lesson.'''),
        H('Generator functions'),
        P('''Writing an iterator class by hand, with __iter__ and __next__, is possible but verbose. A generator function is
           the convenient way: any function containing yield returns a generator when called. Calling it runs none of the
           body. Each next() runs the body until the next yield, hands the yielded value to the caller and pauses, keeping
           all local variables intact. When the function returns, the generator raises StopIteration.'''),
        CODE('python', '''
            def countdown(n):
                print("starting")
                while n > 0:
                    yield n
                    n -= 1
                print("finished")

            gen = countdown(3)
            print("generator created:", type(gen).__name__)
            print(next(gen))
            print(next(gen))
            for value in gen:
                print("loop got", value)
            ''', result='''
            generator created: generator
            starting
            3
            2
            loop got 1
            finished
            ''', run=True),
        P('''starting is printed only at the first next(), not when the generator is created: generators are lazy and do no
           work until a value is requested. The loop picks up where the second next() left off, and finished is printed
           when the loop asks for a value after 1 and the function runs to its end. This pause-and-resume behaviour is what
           lets a generator read a huge file one line at a time while presenting it to the caller as a simple
           sequence.'''),
        H('Iterator classes and generators compared'),
        P('''A generator is the short way to write an iterator. The long way is a class with two special methods: __iter__,
           which returns the iterator itself, and __next__, which returns the next item or raises StopIteration. Writing one
           by hand shows exactly what a generator does for you, and is occasionally useful when the iterator needs extra
           methods or attributes, such as a progress counter that the caller can read.'''),
        CODE('python', '''
            class Pages:
                """Split a list into pages of a fixed size, as a paginated API would."""

                def __init__(self, items, size):
                    self.items, self.size, self.position = items, size, 0

                def __iter__(self):
                    return self

                def __next__(self):
                    if self.position >= len(self.items):
                        raise StopIteration
                    page = self.items[self.position:self.position + self.size]
                    self.position += self.size
                    return page

            def pages(items, size):
                for start in range(0, len(items), size):
                    yield items[start:start + size]

            print(list(Pages(list(range(7)), 3)))
            print(list(pages(list(range(7)), 3)))
            ''', result='''
            [[0, 1, 2], [3, 4, 5], [6]]
            [[0, 1, 2], [3, 4, 5], [6]]
            ''', run=True),
        P('''Both produce the same pages. The class needs explicit state, position, and an explicit end condition; the
           generator keeps its state in an ordinary local variable and ends when the loop ends. Generators can also run
           clean-up code: a try and finally block, or a with statement, around the yield runs its finally part when the
           generator finishes, when it is closed with its close method, or when it is garbage collected. That is how
           read_rows, below, keeps its file open exactly as long as rows are being read.'''),
        H('Generator expressions'),
        P('''A generator expression looks like a list comprehension with parentheses instead of brackets. The list
           comprehension builds the whole list immediately; the generator expression produces items on demand. When the
           result is consumed once, by sum, max, any or a for loop, the generator expression gives the same answer
           without storing the intermediate list.'''),
        CODE('python', '''
            import sys

            squares_list = [n * n for n in range(1_000_000)]
            squares_gen = (n * n for n in range(1_000_000))
            print(sum(squares_list) == sum(squares_gen))
            print("list object:", sys.getsizeof(squares_list) > 8_000_000, "| generator object:", sys.getsizeof(squares_gen) < 1_000)
            print(any(n > 10 for n in [3, 7, 12, 5]), max(len(d) for d in ["Ksar", "Toujounine", "Riyad"]))
            ''', result='''
            True
            list object: True | generator object: True
            True 10
            ''', run=True),
        P('''The list of a million squares needs more than 8 megabytes just for its array of references, plus the integers
           themselves, while the generator object is a few hundred bytes whatever the length. The exact sizes depend on the
           Python version and platform, so the example checks thresholds rather than printing them. any stops at the first
           true value, so with a generator it never even computes the values after 12. When a generator expression is the
           only argument to a function, the extra parentheses can be dropped, as in the max call.'''),
        H('Pipelines of generators'),
        P('''Generators compose. Each stage takes an iterable and yields transformed items, and stages can be chained so that
           each record flows through the whole pipeline before the next one is read. Memory use stays constant however
           large the file, because only one record is in flight at a time. The example processes a transaction file:
           read lines, parse them, drop invalid records while counting them, and total the amounts by district.'''),
        CODE('python', '''
            import csv
            import random
            from collections import Counter
            from pathlib import Path

            random.seed(7)
            districts = ["Ksar", "Arafat", "Riyad", "Tevragh Zeina", "Sebkha"]
            with open("transactions.csv", "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["tx_id", "district", "amount"])
                for i in range(200_000):
                    amount = random.randint(50, 20_000) if random.random() > 0.01 else "n/a"
                    writer.writerow([f"T-{i:06d}", random.choice(districts), amount])

            def read_rows(path):
                with open(path, newline="", encoding="utf-8") as f:
                    yield from csv.DictReader(f)

            def parse(rows, rejected):
                for row in rows:
                    try:
                        yield row["district"], int(row["amount"])
                    except ValueError:
                        rejected["bad amount"] += 1

            def large(records, threshold):
                return ((district, amount) for district, amount in records if amount >= threshold)

            rejected = Counter()
            totals = Counter()
            for district, amount in large(parse(read_rows("transactions.csv"), rejected), threshold=1_000):
                totals[district] += amount
            print(dict(rejected))
            for district, total in totals.most_common():
                print(f"{district:<14}{total:>14,}")
            ''', result='''
            {'bad amount': 1952}
            Arafat           398,470,236
            Tevragh Zeina    396,526,537
            Sebkha           395,906,726
            Ksar             393,539,267
            Riyad            391,995,961
            ''', run=True, chain=True),
        P('''The file of 200,000 synthetic transactions is never held in memory: read_rows yields one dictionary at a time,
           parse converts it or counts it as rejected, large filters it, and the loop adds it to a running total. yield from
           delegates to another iterable, here the csv reader, and keeps the file open until the reader is exhausted. The
           same code would process two hundred million rows with the same memory; only the time would grow. Each stage is
           a small function that is easy to test with a short list instead of a file, which is the practical benefit of
           this design beyond memory.'''),
        TIP('''The same streaming design scales beyond one machine. Spark jobs and Kafka consumers, covered in the Data
           Platforms course, process data as streams or partitions of records passed through a chain of small transformation steps.
           A pipeline of generators is the single-machine version of that idea, and a good way to prototype and test the
           logic on a laptop before moving it to a distributed engine on a cluster of machines.'''),
        H('The exhausted iterator bug'),
        P('''Because iterators are consumed, passing one to two consumers silently gives the second one nothing. The bug
           produces no error, only a wrong result, which makes it dangerous. It typically appears when a function receives
           a generator and loops over it twice, for example once to count and once to total.'''),
        CODE('python', '''
            def summarise(amounts):
                total = sum(amounts)
                count = sum(1 for _ in amounts)      # second pass over the same iterable
                return total, count

            print(summarise([100, 250, 50]))
            print(summarise(a for a in [100, 250, 50]))

            def summarise_once(amounts):
                total = count = 0
                for amount in amounts:               # one pass computes both
                    total += amount
                    count += 1
                return total, count

            print(summarise_once(a for a in [100, 250, 50]))
            ''', result='''
            (400, 3)
            (400, 0)
            (400, 3)
            ''', run=True),
        P('''With a list, two passes work; with a generator, the second pass finds nothing and the count is zero. Three fixes
           exist. Compute everything in one pass, as summarise_once does, which is the best option for large data. Convert
           to a list first, when the data is known to fit in memory. Or use itertools.tee to split one iterator into
           several, which buffers items internally and only saves memory when the consumers stay close together. Document
           whether a function needs a re-iterable input, and test it with a generator as well as a list.'''),
        H('Laziness delays errors and effects'),
        P('''Because generators do no work until consumed, errors appear at consumption time, not where the generator was
           created. A misspelled file name passed to read_rows raises FileNotFoundError only when the first row is
           requested, possibly far from the line that made the mistake. Side effects are delayed in the same way: a
           generator that writes to a log does so only as it is consumed, and not at all if nobody consumes it. When a
           failure should happen early, validate arguments in an ordinary function that then returns the generator, or
           open the resource before creating it.'''),
        CODE('python', '''
            gen = read_rows("missing.csv")          # no error yet: nothing has run
            print("generator created")
            try:
                next(gen)
            except FileNotFoundError as err:
                print("error only on first use:", type(err).__name__)

            def read_rows_checked(path):
                path = Path(path)
                if not path.exists():
                    raise FileNotFoundError(f"no such file: {path.as_posix()}")
                return read_rows(path)

            try:
                read_rows_checked("missing.csv")
            except FileNotFoundError as err:
                print("immediate:", err)
            ''', result='''
            generator created
            error only on first use: FileNotFoundError
            immediate: no such file: missing.csv
            ''', run=True, chain=True),
        H('Working in batches'),
        P('''Some operations are inefficient one item at a time: inserting into a database, calling an API or writing to a
           cloud store all have a cost per call. Batching groups a stream into chunks of fixed size, keeping memory bounded
           while amortising the per-call cost. itertools.batched, added in Python 3.12, does this directly; islice takes a
           slice of any iterator, which is useful for previews and tests.'''),
        CODE('python', '''
            from itertools import batched, islice

            rows = read_rows("transactions.csv")
            print([r["tx_id"] for r in islice(rows, 3)])
            sizes = [len(batch) for batch in batched(read_rows("transactions.csv"), 50_000)]
            print(sizes)
            ''', result='''
            ['T-000000', 'T-000001', 'T-000002']
            [50000, 50000, 50000, 50000]
            ''', run=True, chain=True),
        P('''islice reads only the first three rows and stops, so previewing a huge file costs almost nothing. batched yields
           tuples of up to 50,000 rows; the last batch would be shorter if the total were not a multiple of the batch size.
           A loader would insert each batch in one database transaction, bounding both memory and the amount of work lost
           if a batch fails. In pandas, read_csv with the chunksize argument offers the same pattern for DataFrames.'''),
        TABLE(['Tool', 'Use it for'], [
            ['generator function with yield', 'a reusable stage with setup, state or several steps'],
            ['generator expression', 'a one-line transformation or filter consumed once'],
            ['yield from', 'delegating to another iterable, such as a csv reader'],
            ['itertools.islice', 'previews, tests and skipping a header'],
            ['itertools.batched', 'grouping a stream into fixed-size chunks for bulk operations'],
            ['list(...)', 'materialising when the data fits in memory and is needed more than once'],
        ]),
        H('Common mistakes'),
        LIST(
            'Iterating over the same generator twice and getting nothing the second time.',
            'Calling list() on a huge generator "to have a look", which loads everything into memory.',
            'Expecting errors where a generator is created rather than where it is consumed.',
            'Writing a list comprehension inside sum, max or any, where a generator expression would avoid the list.',
            'Returning a generator from a function that opened a file with with, then closing the file before consumption.',
        ),
        EX('ex1', 'A cleaning generator',
           'Write a generator that cleans and filters lines lazily.',
           '''Write a generator function clean(lines) that strips each line, skips empty lines and lines starting with "#",
              and yields the rest in lower case. Print list(clean(raw)) for the starter data, then show that the generator
              is lazy by printing next() of a fresh generator over an infinite source made with itertools.cycle.''',
           solution='''
            from itertools import cycle

            raw = ["  Ksar ", "", "# comment", "ARAFAT", "   ", "Riyad"]

            def clean(lines):
                for line in lines:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        yield line.lower()

            print(list(clean(raw)))
            print(next(clean(cycle(["", "Sebkha"]))))
            ''',
           expected='''
            ['ksar', 'arafat', 'riyad']
            sebkha
            ''',
           hint='A function with yield in its body returns a generator.',
           hints=['Strip first, then test the stripped line for emptiness and the comment marker.',
                  'cycle repeats its input forever; next takes only the first value the generator yields.'],
           checks=['yield', 'def clean'],
           starter='''
            from itertools import cycle

            raw = ["  Ksar ", "", "# comment", "ARAFAT", "   ", "Riyad"]
            ''',
           explanation='''The infinite input shows the point of laziness: clean processes only as much input as needed to
              produce the requested value, so it works even on a source that never ends.'''),
        EX('ex2', 'Fix the two-pass bug',
           'Make a summary function work with a generator.',
           '''The starter's stats function returns the wrong count when given a generator. Rewrite it to compute the
              minimum, maximum and count in a single pass, so that it works with any iterable, and print the results for
              the list and for the generator in the starter.''',
           solution='''
            def stats(values):
                count = 0
                low = high = None
                for v in values:
                    count += 1
                    low = v if low is None or v < low else low
                    high = v if high is None or v > high else high
                return low, high, count

            data = [820, 150, 4300, 900]
            print(stats(data))
            print(stats(v for v in data))
            ''',
           expected='''
            (150, 4300, 4)
            (150, 4300, 4)
            ''',
           hint='Keep running values for the minimum, maximum and count, updated inside one for loop.',
           hints=['Start low and high at None and replace them on the first value.'],
           checks=['for v in values'],
           starter='''
            def stats(values):
                return min(values), max(values), sum(1 for _ in values)

            data = [820, 150, 4300, 900]
            print(stats(data))
            print(stats(v for v in data))
            ''',
           explanation='''With a generator, min consumed every value, so max raised ValueError on an empty sequence. A single
              loop reads each value once and works the same for lists, generators and files.'''),
        SUMMARY(
            'for loops call iter() and then next() until StopIteration; iterables restart, iterators are consumed.',
            'A function with yield returns a lazy generator that pauses at each yield and keeps its local state.',
            'Generator expressions avoid building lists when results are consumed once by sum, max, any or a loop.',
            'Chain generator stages into pipelines whose memory use stays constant however large the input.',
            'Beware exhausted iterators and delayed errors; batch streams with itertools.batched for bulk operations.',
        ),
    ])

L8 = lesson(
    'pc-l8', 'Functions as Tools: Closures, Decorators and the Standard Library', 'pc-m4',
    objectives=[
        'Pass functions as values and use key functions with sorted, min, max and groupby',
        'Write closures and decorators, preserving metadata with functools.wraps',
        'Use the collections and itertools modules to replace hand-written loops with tested building blocks',
        'Cache expensive pure functions and measure performance before optimising',
    ],
    prerequisites=['Lesson 7 of this course'],
    references=[
        ('py-functools', 'wraps, lru_cache, partial, reduce'),
        ('py-collections', 'Counter, defaultdict, deque'),
        ('py-itertools', 'groupby, chain, accumulate, pairwise'),
        ('py-timeit', 'Measuring execution time'),
    ],
    blocks=[
        P('''In Python, functions are values. They can be stored in variables, passed to other functions, returned from
           functions and kept in dictionaries. This simple fact underlies a set of techniques that make data code shorter
           and more reliable: key functions that tell sorted how to order records, closures that remember configuration,
           decorators that add logging, timing or retries to any function, and a standard library full of tested building
           blocks that replace hand-written loops. This lesson covers each, and ends with how to measure whether code is
           actually slow before trying to make it fast.'''),
        H('Functions as values and key functions'),
        P('''sorted, min, max and many other functions accept a key argument: a function applied to each item to produce the
           value that is compared. Passing a function, rather than calling it, is the key idea: write key=len, not
           key=len(). A lambda creates a small anonymous function inline, which suits one-off keys; operator.itemgetter
           and attrgetter build key functions for dictionary keys and attributes, and are slightly faster and clearer for
           that common case.'''),
        CODE('python', '''
            from operator import itemgetter

            clients = [
                {"name": "Mariem", "district": "Ksar", "balance": 12500},
                {"name": "Ahmed", "district": "Arafat", "balance": 3000},
                {"name": "Vatma", "district": "Ksar", "balance": 47000},
                {"name": "Oumar", "district": "Arafat", "balance": 3000},
            ]
            print([c["name"] for c in sorted(clients, key=itemgetter("balance"), reverse=True)])
            print([c["name"] for c in sorted(clients, key=lambda c: (c["district"], -c["balance"]))])
            print(max(clients, key=itemgetter("balance"))["name"], min(["Kiffa", "Atar", "Nema"], key=len))

            def by_balance_band(client):
                return "high" if client["balance"] >= 10_000 else "low"

            rules = {"band": by_balance_band, "initial": lambda c: c["name"][0]}
            print({name: [rule(c) for c in clients] for name, rule in rules.items()})
            ''', result='''
            ['Vatma', 'Mariem', 'Ahmed', 'Oumar']
            ['Ahmed', 'Oumar', 'Vatma', 'Mariem']
            Vatma Atar
            {'band': ['high', 'low', 'high', 'low'], 'initial': ['M', 'A', 'V', 'O']}
            ''', run=True, chain=True),
        P('''Sorting is stable: Ahmed and Oumar have equal balances and keep their original relative order. Returning a tuple
           from the key sorts by several criteria at once, district first and then balance descending, which the minus
           sign achieves for numbers. min with key=len returns the first of the shortest names, Atar, since Atar and Nema
           both have four letters. The rules dictionary shows functions stored as data, a pattern for configurable
           validation or feature computation where each rule is a small, separately testable function.'''),
        H('Closures'),
        P('''A function defined inside another function can use the enclosing function's variables, and keeps access to them
           even after the outer function has returned. Such a function is called a closure. Closures are a lightweight way
           to create configured functions: a factory takes the configuration and returns a function that uses it.
           functools.partial achieves the same for the simple case of fixing some arguments of an existing function.'''),
        CODE('python', '''
            from functools import partial

            def make_threshold_check(minimum, maximum):
                def check(amount):
                    return minimum <= amount <= maximum
                return check

            retail = make_threshold_check(50, 20_000)
            merchant = make_threshold_check(1_000, 500_000)
            print(retail(30_000), merchant(30_000), retail.__closure__ is not None)

            def convert(amount, rate):
                return round(amount * rate, 2)

            old_to_new = partial(convert, rate=0.1)
            print(old_to_new(12_000), old_to_new(55))

            checks = [lambda x: x > i for i in range(3)]
            print([c(1) for c in checks])
            checks = [lambda x, i=i: x > i for i in range(3)]
            print([c(1) for c in checks])
            ''', result='''
            False True True
            1200.0 5.5
            [False, False, False]
            [True, False, False]
            ''', run=True, chain=True),
        P('''Each call to the factory creates a separate closure with its own limits. The last two lines show the classic
           closure trap: closures capture variables, not values, so all three lambdas in the first list see the final value
           of i, which is 2, and every check asks whether 1 is greater than 2. Binding the current value as a default
           argument, i=i, captures it at definition time. The same trap appears when functions are created in a loop for
           callbacks or rules.'''),
        H('Decorators'),
        P('''A decorator is a function that takes a function and returns a replacement, usually a wrapper that does something
           before or after calling the original. The @decorator line above a definition is shorthand for f = decorator(f).
           Decorators add cross-cutting behaviour, such as logging, timing, validation, caching or retrying, without
           editing each function. functools.wraps copies the original's name and docstring onto the wrapper, so that
           tracebacks, logs and help() still show the real function.'''),
        CODE('python', '''
            import functools

            def count_calls(func):
                @functools.wraps(func)
                def wrapper(*args, **kwargs):
                    wrapper.calls += 1
                    return func(*args, **kwargs)
                wrapper.calls = 0
                return wrapper

            def reject_negative(func):
                @functools.wraps(func)
                def wrapper(amount, *args, **kwargs):
                    if amount < 0:
                        raise ValueError(f"{func.__name__}: negative amount {amount}")
                    return func(amount, *args, **kwargs)
                return wrapper

            @count_calls
            @reject_negative
            def fee(amount, percent=1):
                """Transfer fee in whole ouguiyas, at least 5."""
                return max(5, amount * percent // 100)

            print(fee(10_000), fee(200), fee(10_000, percent=2), fee.calls)
            print(fee.__name__, "|", fee.__doc__)
            try:
                fee(-50)
            except ValueError as err:
                print(err, "| calls:", fee.calls)
            ''', result='''
            100 5 200 3
            fee | Transfer fee in whole ouguiyas, at least 5.
            fee: negative amount -50 | calls: 4
            ''', run=True, chain=True),
        P('''Decorators stack from the bottom up: reject_negative wraps fee first, and count_calls wraps the result, so the
           failing call is still counted. *args and **kwargs let the wrapper accept and forward any arguments, which keeps
           a decorator general. Without functools.wraps, fee.__name__ would be wrapper and the docstring would be lost. The
           retry loop of lesson 2 is a natural decorator, and libraries provide tested versions; the fee schedule here is
           invented for the example.'''),
        H('collections: counting, grouping and queues'),
        P('''The collections module provides specialised containers that replace common hand-written patterns. Counter counts
           hashable items and finds the most common. defaultdict creates missing values automatically, which removes the
           check-then-insert dance when grouping. deque is a double-ended queue with fast appends and pops at both ends,
           and with maxlen it keeps only the most recent items, a sliding window.'''),
        CODE('python', '''
            from collections import Counter, defaultdict, deque

            events = ["deposit", "transfer", "deposit", "withdrawal", "transfer", "deposit"]
            counts = Counter(events)
            print(counts.most_common(2), counts["airtime"])

            by_district = defaultdict(list)
            for c in clients:
                by_district[c["district"]].append(c["name"])
            print(dict(by_district))

            window = deque(maxlen=3)
            averages = []
            for amount in [100, 200, 300, 400, 1000]:
                window.append(amount)
                averages.append(sum(window) / len(window))
            print(averages)
            ''', result='''
            [('deposit', 3), ('transfer', 2)] 0
            {'Ksar': ['Mariem', 'Vatma'], 'Arafat': ['Ahmed', 'Oumar']}
            [100.0, 150.0, 200.0, 300.0, 566.6666666666666]
            ''', run=True, chain=True),
        P('''A Counter returns zero for a missing item instead of raising KeyError. The deque with maxlen=3 drops the oldest
           value automatically, so each average covers at most the last three amounts, a moving average computed in
           constant memory over a stream of any length.'''),
        H('itertools: building blocks for streams'),
        P('''itertools provides fast, memory-efficient tools that work on any iterable and return iterators, so they fit the
           generator pipelines of the previous lesson. groupby groups consecutive items with the same key, which requires
           the input to be sorted by that key; chain joins iterables end to end; accumulate produces running totals;
           pairwise yields overlapping pairs, useful for differences between consecutive readings.'''),
        CODE('python', '''
            from itertools import groupby, chain, accumulate, pairwise

            key = itemgetter("district")
            for district, group in groupby(sorted(clients, key=key), key=key):
                print(district, sum(c["balance"] for c in group))

            unsorted = ["Ksar", "Arafat", "Ksar"]
            print([(k, len(list(g))) for k, g in groupby(unsorted)])
            print(list(chain(["Kiffa"], ("Atar", "Nema"))), list(accumulate([100, 250, -80, 30])))
            readings = [12.0, 15.5, 15.0, 21.0]
            print([round(b - a, 1) for a, b in pairwise(readings)])
            ''', result='''
            Arafat 6000
            Ksar 59500
            [('Ksar', 1), ('Arafat', 1), ('Ksar', 1)]
            ['Kiffa', 'Atar', 'Nema'] [100, 350, 270, 300]
            [3.5, -0.5, 6.0]
            ''', run=True, chain=True),
        WARN('''groupby only groups consecutive items. On unsorted input, as the second example shows, Ksar appears twice as
           separate groups. Sort by the same key first, or use a defaultdict or Counter, which group regardless of order.
           Also consume each group before moving to the next: the groups share the underlying iterator.'''),
        H('map, filter, reduce and comprehensions'),
        P('''map applies a function to every item of an iterable, filter keeps the items for which a function returns true,
           and functools.reduce combines the items into one value with a two-argument function. All three return or
           consume iterators lazily. In modern Python, comprehensions and generator expressions express most uses of map
           and filter more readably, and loops or built-ins such as sum express most uses of reduce more clearly; map and
           filter remain neat when an existing function, such as int or str.isdigit, is applied directly.'''),
        CODE('python', '''
            from functools import reduce

            amounts = ["1500", "300", "n/a", "820"]
            valid = list(map(int, filter(str.isdigit, amounts)))
            same = [int(a) for a in amounts if a.isdigit()]
            print(valid, valid == same)
            merged = reduce(lambda acc, d: {**acc, **d}, [{"Ksar": 1}, {"Arafat": 2}, {"Ksar": 3}], {})
            print(merged)
            ''', result='''
            [1500, 300, 820] True
            {'Ksar': 3, 'Arafat': 2}
            ''', run=True),
        P('''The reduce call merges dictionaries from left to right, so the later value for Ksar wins. It works, but a reader
           has to simulate it mentally; a for loop calling update on one dictionary says the same thing more plainly. Use
           whichever form a colleague will understand fastest, which is usually the one with the fewest moving parts.'''),
        H('Key functions for human sorting'),
        P('''Key functions also solve a problem from lesson 1. Python sorts strings by Unicode code point, which puts every
           capital letter before every lower-case one and accented capitals such as É after z. Lists of names sorted that
           way look wrong to readers. Passing the accent- and case-folding function from lesson 1 as the key sorts names
           the way people expect, without changing the names themselves.'''),
        CODE('python', '''
            import unicodedata

            def fold(text):
                decomposed = unicodedata.normalize("NFKD", text)
                return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()

            names = ["Émile", "Zeinabou", "Aïcha", "ahmed"]
            print(sorted(names))
            print(sorted(names, key=fold))
            ''', result='''
            ['Aïcha', 'Zeinabou', 'ahmed', 'Émile']
            ['ahmed', 'Aïcha', 'Émile', 'Zeinabou']
            ''', run=True),
        P('''The default order puts ahmed after Zeinabou and Émile last. With the folding key, the names are ordered
           alphabetically regardless of case and accents. Full language-specific collation, which differs between French,
           Arabic transliterations and other languages, needs the locale module or a dedicated library such as PyICU, but a
           folding key is enough for most reports.'''),
        H('Pure functions and testability'),
        P('''The techniques in this lesson favour pure functions: small functions whose result depends only on their
           arguments and which change nothing outside themselves. Pure functions are easy to test, since a test only needs
           to call them with values and compare the result; easy to cache, as shown next; and easy to combine, because
           they can be passed to sorted, map or a pipeline without surprises. A good structure for data code keeps reading
           and writing at the edges and makes the middle a chain of pure functions, the same design recommended for module
           boundaries in lesson 3.'''),
        H('Caching pure functions'),
        P('''A pure function always returns the same result for the same arguments and has no side effects. Such a function
           can be cached: functools.lru_cache, or functools.cache without a size limit, stores results keyed by the
           arguments and returns the stored result on repeated calls. Caching suits expensive lookups or computations that
           repeat, such as resolving the same district code thousands of times. It must never be applied to functions that
           read changing data, such as the current time or a database, or that have side effects, because later calls
           would silently return stale results.'''),
        CODE('python', '''
            from functools import lru_cache

            @lru_cache(maxsize=1024)
            def region_of(district):
                """Pretend this is a slow lookup in a reference table."""
                table = {"Ksar": "Nouakchott-Ouest", "Arafat": "Nouakchott-Sud", "Riyad": "Nouakchott-Sud"}
                return table.get(district, "unknown")

            regions = [region_of(c["district"]) for c in clients * 1000]
            print(Counter(regions), region_of.cache_info())
            ''', result='''
            Counter({'Nouakchott-Ouest': 2000, 'Nouakchott-Sud': 2000}) CacheInfo(hits=3998, misses=2, maxsize=1024, currsize=2)
            ''', run=True, chain=True),
        P('''Four thousand calls caused only two real lookups; every other call was answered from the cache. cache_info shows
           hits and misses, which is how to check that a cache is actually helping. The arguments must be hashable, since
           they become dictionary keys, so a function taking a list cannot be cached as it stands.'''),
        H('Measure before optimising'),
        P('''Intuition about performance is unreliable. Before optimising, measure: timeit runs a small piece of code many
           times and reports the time, avoiding the noise of a single run, and the profilers in the standard library,
           cProfile and profile, show which functions a whole program spends its time in. Optimise only the part that
           dominates, and keep the simple version if the gain is small. Timings depend on the machine and change between
           runs, so the example prints only which version was faster, not the times themselves.'''),
        CODE('python', '''
            import timeit

            amounts = list(range(100_000))

            def loop_total():
                total = 0
                for a in amounts:
                    total += a
                return total

            def builtin_total():
                return sum(amounts)

            t_loop = min(timeit.repeat(loop_total, number=20, repeat=3))
            t_sum = min(timeit.repeat(builtin_total, number=20, repeat=3))
            print(loop_total() == builtin_total(), "sum is faster:", t_sum < t_loop)
            ''', result='''
            True sum is faster: True
            ''', run=True),
        P('''Built-in functions such as sum, min, max and sorted run in C and are much faster than an equivalent Python loop,
           which is a good reason to prefer them beyond readability. Taking the minimum of several repeats is the
           recommended way to read timeit results, because the fastest run is the one least disturbed by other activity on
           the machine. For numerical work on large arrays, NumPy and pandas go further by moving the whole loop into
           compiled code, as Data Analysis and Visualization shows.'''),
        H('Common mistakes'),
        LIST(
            'Calling the key function instead of passing it: key=len() instead of key=len.',
            'Creating closures in a loop that all see the loop variable\'s final value.',
            'Writing decorators without functools.wraps, which hides the original function\'s name and docstring.',
            'Using groupby on unsorted input.',
            'Caching functions that depend on changing data or have side effects, and optimising without measuring.',
        ),
        EX('ex1', 'Group and summarise with the standard library',
           'Replace a hand-written grouping loop with collections.',
           '''For the payments in the starter, print a dictionary mapping each district to the total amount, built with a
              defaultdict(int), and then the two most frequent districts using a Counter.''',
           solution='''
            from collections import Counter, defaultdict

            payments = [("Ksar", 500), ("Arafat", 200), ("Ksar", 300), ("Riyad", 50), ("Arafat", 100), ("Ksar", 20)]
            totals = defaultdict(int)
            for district, amount in payments:
                totals[district] += amount
            print(dict(totals))
            print(Counter(district for district, _ in payments).most_common(2))
            ''',
           expected='''
            {'Ksar': 820, 'Arafat': 300, 'Riyad': 50}
            [('Ksar', 3), ('Arafat', 2)]
            ''',
           hint='defaultdict(int) starts every missing key at 0.',
           hints=['Counter accepts any iterable, including a generator expression of district names.'],
           checks=['defaultdict(int)', 'Counter('],
           starter='''
            from collections import Counter, defaultdict

            payments = [("Ksar", 500), ("Arafat", 200), ("Ksar", 300), ("Riyad", 50), ("Arafat", 100), ("Ksar", 20)]
            ''',
           explanation='''Dictionaries keep insertion order, so districts appear in the order first seen. Both containers
              remove the need to check whether a key exists before updating it.'''),
        EX('ex2', 'A timing decorator that keeps metadata',
           'Write a decorator that records how many times and with what arguments a function was called.',
           '''Write a decorator log_calls that appends a tuple (function name, args) to a list CALLS before calling the
              wrapped function, and uses functools.wraps. Decorate a function area(width, height) returning width *
              height, call it twice, then print the results, CALLS and area.__name__.''',
           solution='''
            import functools

            CALLS = []

            def log_calls(func):
                @functools.wraps(func)
                def wrapper(*args, **kwargs):
                    CALLS.append((func.__name__, args))
                    return func(*args, **kwargs)
                return wrapper

            @log_calls
            def area(width, height):
                return width * height

            print(area(3, 4), area(10, 2))
            print(CALLS)
            print(area.__name__)
            ''',
           expected='''
            12 20
            [('area', (3, 4)), ('area', (10, 2))]
            area
            ''',
           hint='Define wrapper(*args, **kwargs) inside log_calls and return it.',
           hints=['Decorate wrapper with @functools.wraps(func) so area.__name__ stays "area".'],
           checks=['functools.wraps(func)', '*args'],
           starter='''
            import functools

            CALLS = []
            ''',
           explanation='''The decorator works for any function because it forwards arbitrary arguments. Without wraps,
              area.__name__ would print wrapper.'''),
        SUMMARY(
            'Functions are values: pass them as key functions, store them in dictionaries, return them from factories.',
            'Closures remember the enclosing variables, not their values at creation; bind values with defaults in loops.',
            'Decorators wrap functions to add behaviour; always use functools.wraps.',
            'collections and itertools replace hand-written counting, grouping, windows and running totals.',
            'Cache only pure functions with hashable arguments, and measure with timeit or a profiler before optimising.',
        ),
    ])

LESSONS = [L7, L8]

QUIZ = quiz('pc-m4-quiz', 'Module 4 quiz: Streams of data', 'pc-m4', difficulty='Intermediate', minutes=10, questions=[
    Q('code-output', 'What does reading the same iterator twice print?',
      ['[1, 2, 3] []', '[1, 2, 3] [1, 2, 3]', '[] []', 'An error'], 0,
      '''An iterator is consumed by the first list() call and does not restart.''',
      ('py-functional', 'Iterators'),
      code='''
        it = iter([1, 2, 3])
        print(list(it), list(it))
        '''),
    Q('mcq', 'When does the body of a generator function start running?',
      ['When the function is called', 'When the first value is requested with next() or a loop', 'When the module is imported', 'When the generator is garbage collected'], 1,
      '''Calling a generator function only creates the generator; the body runs on demand.''',
      ('py-functional', 'Generators')),
    Q('scenario', 'A 40 GB CSV must be totalled by district on a laptop with 8 GB of memory. Which approach fits?',
      ['Read it into a list first', 'A generator pipeline that reads, parses and accumulates one row at a time', 'Sort the file in memory', 'Convert it to JSON first'], 1,
      '''Streaming keeps memory constant whatever the file size.''',
      ('py-csv', 'Reader objects')),
    Q('find-the-bug', 'Called with a generator, this function returns a count of 0. Why?',
      ['sum cannot take a generator', 'The first sum consumes the generator, so the second pass sees nothing', 'The function needs a return type', 'Generators cannot hold integers'], 1,
      '''Compute both values in one pass, or convert to a list if the data fits in memory.''',
      ('py-functional', 'Iterators'),
      code='''
        def summary(values):
            return sum(values), sum(1 for _ in values)
        '''),
    Q('code-output', 'What do these lambdas created in a loop return?',
      ['[2, 2, 2]', '[0, 1, 2]', '[0, 0, 0]', 'An error'], 0,
      '''The lambdas capture the variable i, whose final value is 2.''',
      ('py-functional', 'Small functions and the lambda expression'),
      code='''
        fs = [lambda: i for i in range(3)]
        print([f() for f in fs])
        '''),
    Q('mcq', 'Why use functools.wraps in a decorator?',
      ['It makes the wrapper faster', 'It copies the original function\'s name, docstring and other metadata onto the wrapper', 'It caches results', 'It is required for decorators to work'], 1,
      '''Without it, tracebacks, logs and help() show the wrapper instead of the real function.''',
      ('py-functools', 'functools.wraps')),
    Q('true-false', 'True or false: itertools.groupby groups all items with the same key, whatever their order.',
      ['True', 'False'], 1,
      '''groupby groups only consecutive items, so sort by the key first.''',
      ('py-itertools', 'groupby')),
    Q('mcq', 'Which container gives a sliding window of the last 7 readings with automatic removal of older ones?',
      ['Counter', 'defaultdict(list)', 'deque(maxlen=7)', 'a set'], 2,
      '''A deque with maxlen discards items from the opposite end when full.''',
      ('py-collections', 'deque objects')),
    Q('scenario', 'Which function is safe to decorate with functools.lru_cache?',
      ['One that returns the current exchange rate from an API', 'One that converts a district code to a region name from a fixed table', 'One that writes a log line', 'One that returns a random number'], 1,
      '''Only pure functions, with the same output for the same input and no side effects, can be cached safely.''',
      ('py-functools', 'lru_cache')),
    Q('multiple-answer', '''Which practices are sound? (1) Measure with timeit before optimising. (2) Prefer built-ins such as sum
       over equivalent Python loops. (3) Read the minimum of several timeit repeats. (4) Print exact timings in tests and
       compare them with fixed expected values.''',
      ['1, 2 and 3', '1 and 4', '2 and 4', 'All four'], 0,
      '''Timings vary between machines and runs, so tests should not compare exact times.''',
      ('py-timeit', 'Basic examples')),
])
