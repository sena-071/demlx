"""Challenges in Python, SQL, data analysis and statistics. Imported by challenges.py."""
from challenges_dsl import challenge

CHALLENGES = [
    # ------------------------------------------------------------------ Python
    challenge(
        id='py-word-frequency', title='The most frequent words', subject='python', level='Beginner', minutes=20,
        summary='Count the words in listener messages to a radio station and return the most frequent ones.',
        problem=['''A community radio station in Nouakchott reads listener messages on air and wants to know which words come up
                    most often. Write a function that counts the words in a text and returns the n most frequent, with their
                    counts.''',
                 '''A word is a run of letters, in any alphabet, so accented French words such as kaédi count as one word,
                    while digits and punctuation separate words. Counting ignores case.'''],
        input='text: a string, possibly empty. n: a positive integer.',
        output='''A list of at most n (word, count) tuples, words in lower case, sorted by count from highest to lowest and,
                  for equal counts, alphabetically.''',
        examples=[('top_words("the rain, the RAIN and the river", 2)', '[("the", 3), ("rain", 2)]')],
        starter=r'''
            import re
            from collections import Counter


            def top_words(text, n):
                """Return the n most frequent words of text as (word, count) pairs."""
                # your code here
                return []
        ''',
        tests=r'''
            assert top_words("the rain, the RAIN and the river", 2) == [("the", 3), ("rain", 2)]
            assert top_words("b a c a b", 3) == [("a", 2), ("b", 2), ("c", 1)], "equal counts are sorted alphabetically"
            assert top_words("", 5) == []
            assert top_words("one two", 10) == [("one", 1), ("two", 1)], "n may exceed the number of distinct words"
            assert top_words("Kaédi, kaédi! 2024 KAÉDI", 1) == [("kaédi", 3)], "accented letters belong to words; digits do not"
            assert top_words("well-known well", 1) == [("well", 2)]
            print("all tests passed")
        ''',
        hints=['''Lower-case the text first, then find the words with re.findall. The pattern [^\\W\\d_]+ matches runs of
                  letters in any alphabet: characters that are word characters but neither digits nor underscores.''',
               '''collections.Counter counts the words in one line. Its most_common method breaks ties by first appearance,
                  not alphabetically, so sort the items yourself.''',
               '''Sort with key=lambda pair: (-pair[1], pair[0]): the minus sign puts high counts first, and the word
                  breaks ties.'''],
        edge_cases=['An empty text returns an empty list.', 'n larger than the number of distinct words returns them all.',
                    'Words that differ only in case are the same word.', 'Hyphens and apostrophes split words.'],
        solution=r'''
            import re
            from collections import Counter


            def top_words(text, n):
                """Return the n most frequent words of text as (word, count) pairs."""
                words = re.findall(r"[^\W\d_]+", text.lower())
                counts = Counter(words)
                return sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))[:n]
        ''',
        explanation=['''The regular expression does the hard part. \\w matches letters, digits and the underscore in every
                        alphabet; excluding \\W, \\d and _ leaves letters alone, so kaédi is one word and 2024 is ignored.''',
                     '''Counter.most_common would also work for the counting, but its tie order is the order in which words
                        were first seen, which the specification does not allow; an explicit sort key makes the order
                        deterministic.'''],
        references=[('py-re', 'Regular expression syntax'), ('py-collections', 'Counter objects')],
        courses=['python-craft'], requires=['Python 3.10 or newer'],
    ),
    challenge(
        id='py-merge-intervals', title='Merge pump bookings', subject='python', level='Intermediate', minutes=30,
        summary='Merge overlapping irrigation pump bookings into the periods when the pump is actually in use.',
        problem=['''Farmers in a village on the Senegal River book the shared irrigation pump in periods given as (start, end)
                    minutes after midnight. Bookings overlap. Write a function that merges overlapping or touching bookings
                    into the distinct periods when the pump is in use.'''],
        input='intervals: a list of (start, end) tuples of integers, in any order, possibly empty.',
        output='''A new list of merged (start, end) tuples sorted by start. Intervals that overlap or touch, such as (1, 4) and
                  (4, 5), merge. An interval whose start is after its end raises ValueError. The input list is not
                  modified.''',
        examples=[('merge_intervals([(1, 3), (2, 6), (8, 10), (15, 18)])', '[(1, 6), (8, 10), (15, 18)]')],
        starter=r'''
            def merge_intervals(intervals):
                """Merge overlapping or touching (start, end) intervals; return them sorted by start."""
                # your code here
                return intervals
        ''',
        tests=r'''
            assert merge_intervals([(1, 3), (2, 6), (8, 10), (15, 18)]) == [(1, 6), (8, 10), (15, 18)]
            assert merge_intervals([(1, 4), (4, 5)]) == [(1, 5)], "touching intervals merge"
            assert merge_intervals([(5, 7), (1, 2)]) == [(1, 2), (5, 7)], "the output is sorted"
            assert merge_intervals([]) == []
            assert merge_intervals([(1, 10), (2, 3), (4, 5)]) == [(1, 10)], "contained intervals disappear"
            assert merge_intervals([(3, 3)]) == [(3, 3)]
            data = [(2, 6), (1, 3)]
            merge_intervals(data)
            assert data == [(2, 6), (1, 3)], "the input list must not be modified"
            try:
                merge_intervals([(5, 1)])
            except ValueError:
                pass
            else:
                raise AssertionError("an interval that ends before it starts must raise ValueError")
            print("all tests passed")
        ''',
        hints=['Sort the intervals by start first; then each interval can only overlap the last merged one.',
               '''Walk through the sorted intervals. If the current start is at most the end of the last merged interval,
                  extend that interval's end to the larger of the two ends; otherwise start a new merged interval.''',
               'sorted() returns a new list, so the input is left untouched; check every interval for start <= end first.'],
        edge_cases=['An empty list.', 'Intervals that only touch.', 'An interval contained in another.',
                    'A zero-length interval such as (3, 3).', 'An invalid interval with start after end.'],
        solution=r'''
            def merge_intervals(intervals):
                """Merge overlapping or touching (start, end) intervals; return them sorted by start."""
                for start, end in intervals:
                    if start > end:
                        raise ValueError(f"interval ({start}, {end}) ends before it starts")
                merged = []
                for start, end in sorted(intervals):
                    if merged and start <= merged[-1][1]:
                        merged[-1] = (merged[-1][0], max(merged[-1][1], end))
                    else:
                        merged.append((start, end))
                return merged
        ''',
        explanation=['''After sorting by start, an interval can overlap only the most recent merged interval, so one pass
                        suffices: the algorithm takes O(n log n) time for the sort and O(n) for the pass.''',
                     '''max(merged[-1][1], end) matters for contained intervals: (1, 10) followed by (2, 3) must keep the end
                        at 10. Validating first means a bad interval never produces a partly merged result.'''],
        references=[('py-builtins', 'sorted'), ('py-datastructures', 'More on lists')],
        courses=['python-craft'], requires=['Python 3.10 or newer'],
    ),
    challenge(
        id='py-lru-cache', title='A least-recently-used cache', subject='python', level='Advanced', minutes=45,
        summary='Build a fixed-size cache that evicts the entry used least recently, with constant-time operations.',
        problem=['''A weather service answers the same forecast requests many times a minute. Write a class that caches up to
                    capacity results and, when full, evicts the entry that was read or written least recently. Both reading
                    and writing must take constant time on average, whatever the capacity.'''],
        input='''LRUCache(capacity) with capacity >= 1; get(key, default=None); put(key, value); len(cache).''',
        output='''get returns the stored value, or default when the key is absent, and marks the key as most recently used.
                  put stores or updates a value, marks it most recently used and, if the cache is then over capacity,
                  evicts the least recently used entry. A capacity below 1 raises ValueError.''',
        examples=[('cache = LRUCache(2); cache.put("a", 1); cache.put("b", 2); cache.get("a"); cache.put("c", 3); cache.get("b")',
                   'None: b was the least recently used entry and was evicted')],
        starter=r'''
            class LRUCache:
                def __init__(self, capacity):
                    self.capacity = capacity

                def get(self, key, default=None):
                    raise NotImplementedError

                def put(self, key, value):
                    raise NotImplementedError

                def __len__(self):
                    raise NotImplementedError
        ''',
        tests=r'''
            cache = LRUCache(2)
            cache.put("a", 1)
            cache.put("b", 2)
            assert cache.get("a") == 1                       # a becomes the most recently used
            cache.put("c", 3)                                # evicts b
            assert cache.get("b") is None
            assert cache.get("c") == 3 and len(cache) == 2
            cache.put("a", 10)                               # updating refreshes a
            cache.put("d", 4)                                # evicts c
            assert cache.get("c", "missing") == "missing"
            assert cache.get("a") == 10 and cache.get("d") == 4
            one = LRUCache(1)
            one.put("x", 1)
            one.put("y", 2)
            assert one.get("x") is None and one.get("y") == 2 and len(one) == 1
            try:
                LRUCache(0)
            except ValueError:
                pass
            else:
                raise AssertionError("a capacity below 1 must raise ValueError")
            print("all tests passed")
        ''',
        hints=['''You need a mapping that also remembers an order of use. collections.OrderedDict keeps its keys in order and
                  can move a key to the end in constant time.''',
               'On every get and put of an existing key, call move_to_end(key): the end of the dictionary is "most recent".',
               'When the dictionary grows past capacity, popitem(last=False) removes the oldest entry in constant time.'],
        edge_cases=['Capacity 1, where every new key evicts the previous one.', 'Updating an existing key must not evict anything.',
                    'Reading a key refreshes it, so it survives the next eviction.', 'A missing key returns the default.'],
        solution=r'''
            from collections import OrderedDict


            class LRUCache:
                def __init__(self, capacity):
                    if capacity < 1:
                        raise ValueError("capacity must be at least 1")
                    self.capacity = capacity
                    self._items = OrderedDict()              # oldest first, most recently used last

                def get(self, key, default=None):
                    if key not in self._items:
                        return default
                    self._items.move_to_end(key)
                    return self._items[key]

                def put(self, key, value):
                    if key in self._items:
                        self._items.move_to_end(key)
                    self._items[key] = value
                    if len(self._items) > self.capacity:
                        self._items.popitem(last=False)

                def __len__(self):
                    return len(self._items)
        ''',
        explanation=['''An OrderedDict is a hash table combined with a doubly linked list of its keys, so lookups, moving a key
                        to the end and removing the first key all take constant time. A plain list of keys would make every
                        refresh cost O(capacity).''',
                     '''functools.lru_cache applies the same policy to function calls; writing it yourself is worthwhile when
                        entries must be invalidated or inspected, which the decorator does not allow.'''],
        references=[('py-collections', 'OrderedDict objects'), ('py-functools', 'functools.lru_cache')],
        courses=['python-craft'], requires=['Python 3.10 or newer'],
    ),
    # ------------------------------------------------------------------ SQL
    challenge(
        id='sql-top-customers', title='Top customers of a cooperative shop', subject='sql', level='Beginner', minutes=20,
        summary='Write a query that ranks customers by what they spent, refunds included.',
        problem=['''A cooperative shop records customers and their orders; a refund is an order with a negative amount. Write a
                    query that returns the three customers who spent the most, with their total and their number of
                    orders. Customers without orders do not appear. Equal totals are ordered by name.'''],
        input='''Tables customers(id, name, town) and orders(id, customer_id, amount) in SQLite. Assign your query to the
                 Python string QUERY.''',
        output='''Three rows with the columns name, total and n_orders, ordered by total from highest to lowest, then by
                  name.''',
        examples=[('the test data below', '("Coumba", 950.0, 3), ("Aicha", 750.0, 2), ("Brahim", 750.0, 2)')],
        starter=r'''
            QUERY = """
            SELECT name
            FROM customers
            """
        ''',
        tests=r'''
            import sqlite3

            con = sqlite3.connect(":memory:")
            con.executescript("""
            CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, town TEXT);
            CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(id), amount REAL);
            INSERT INTO customers VALUES (1, 'Aicha', 'Rosso'), (2, 'Brahim', 'Atar'), (3, 'Coumba', 'Kaedi'),
                                         (4, 'Dah', 'Nouakchott'), (5, 'Ely', 'Rosso');
            INSERT INTO orders VALUES (1, 1, 500), (2, 1, 250), (3, 2, 900), (4, 2, -150), (5, 3, 300),
                                      (6, 3, 450), (7, 3, 200), (8, 4, 600);
            """)
            cursor = con.execute(QUERY)
            assert [d[0] for d in cursor.description] == ["name", "total", "n_orders"], "name the columns as specified"
            rows = cursor.fetchall()
            assert rows == [("Coumba", 950.0, 3), ("Aicha", 750.0, 2), ("Brahim", 750.0, 2)], rows
            print("all tests passed")
        ''',
        hints=['Join customers to orders, then GROUP BY the customer.',
               'SUM(amount) gives the total, refunds included; COUNT(*) gives the number of orders.',
               'ORDER BY total DESC, name, then LIMIT 3.'],
        edge_cases=['A refund lowers the total but still counts as an order.', 'Ely has no orders and must not appear.',
                    'Aicha and Brahim tie on 750 and are ordered by name.'],
        solution=r'''
            QUERY = """
            SELECT c.name, SUM(o.amount) AS total, COUNT(*) AS n_orders
            FROM customers AS c
            JOIN orders AS o ON o.customer_id = c.id
            GROUP BY c.id, c.name
            ORDER BY total DESC, c.name
            LIMIT 3
            """
        ''',
        explanation=['''The inner join drops customers without orders. Grouping by c.id as well as the name keeps two customers
                        who happen to share a name apart.''',
                     '''Without the second ORDER BY key, the order of Aicha and Brahim would be whatever the database
                        produced, which can change between runs or versions: always make ties explicit.'''],
        references=[('sqlite-select', 'The SELECT statement: GROUP BY and ORDER BY'), ('sqlbolt', 'Queries with aggregates')],
        courses=['sql-databases'], requires=['Python 3.10 or newer (sqlite3 is in the standard library)'],
    ),
    challenge(
        id='sql-running-balance', title='Running balances of mobile-money accounts', subject='sql', level='Intermediate',
        minutes=30,
        summary='Compute the balance after every mobile-money transaction with a window function.',
        problem=['''A mobile-money operator stores each account's transactions: deposits are positive, payments and withdrawals
                    negative. Write a query that lists every transaction with the account's balance just after it. Two
                    transactions can share a timestamp; the one with the smaller id happened first.'''],
        input='Table tx(id, account, ts, amount) in SQLite, ts as text YYYY-MM-DD HH:MM. Assign your query to QUERY.',
        output='Columns account, ts, amount and balance, one row per transaction, ordered by account, ts and id.',
        examples=[('account A: +1000, then -300 and -200 at the same minute', 'balances 1000, 700, 500')],
        starter=r'''
            QUERY = """
            SELECT account, ts, amount, amount AS balance
            FROM tx
            ORDER BY account, ts, id
            """
        ''',
        tests=r'''
            import sqlite3

            con = sqlite3.connect(":memory:")
            con.executescript("""
            CREATE TABLE tx (id INTEGER PRIMARY KEY, account TEXT, ts TEXT, amount INTEGER);
            INSERT INTO tx VALUES (1, 'A', '2026-01-01 08:00', 1000), (2, 'B', '2026-01-01 09:00', 500),
                                  (3, 'A', '2026-01-01 10:00', -300), (4, 'A', '2026-01-01 10:00', -200),
                                  (5, 'B', '2026-01-02 08:00', -100), (6, 'A', '2026-01-03 12:00', 50);
            """)
            rows = con.execute(QUERY).fetchall()
            assert rows == [
                ("A", "2026-01-01 08:00", 1000, 1000),
                ("A", "2026-01-01 10:00", -300, 700),
                ("A", "2026-01-01 10:00", -200, 500),
                ("A", "2026-01-03 12:00", 50, 550),
                ("B", "2026-01-01 09:00", 500, 500),
                ("B", "2026-01-02 08:00", -100, 400),
            ], rows
            print("all tests passed")
        ''',
        hints=['SUM(amount) OVER (PARTITION BY account ORDER BY ...) gives a cumulative sum per account.',
               '''With ORDER BY ts alone, the two transactions at 10:00 are peers, and the default frame adds both at once.
                  Order by ts and id.''',
               'Or state the frame explicitly: ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW.'],
        edge_cases=['Two transactions with the same timestamp.', 'Accounts must not share a running total.',
                    'A balance may go down to any value; the query reports it, it does not enforce rules.'],
        solution=r'''
            QUERY = """
            SELECT account, ts, amount,
                   SUM(amount) OVER (PARTITION BY account ORDER BY ts, id
                                     ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS balance
            FROM tx
            ORDER BY account, ts, id
            """
        ''',
        explanation=['''A window function computes a value for each row from a set of related rows without collapsing them, as
                        GROUP BY would. PARTITION BY restarts the sum for each account.''',
                     '''The trap is the default frame. With an ORDER BY, it is RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT
                        ROW, which includes every row with the same ordering value; both 10:00 transactions would show 500.
                        A unique ordering key, or a ROWS frame, fixes it.'''],
        references=[('sqlite-window', 'Window functions: frame specifications'), ('pg-window-tutorial', 'Window functions')],
        courses=['sql-databases'], requires=['Python 3.10 or newer (SQLite 3.25 or newer for window functions)'],
    ),
    challenge(
        id='sql-sessions', title='Sessions from a click log', subject='sql', level='Advanced', minutes=45,
        summary='Group each user\'s events into sessions separated by gaps of more than 30 minutes.',
        problem=['''A learning platform logs when each user opens a page. A session is a run of events in which no two
                    consecutive events are more than 30 minutes apart; a gap of exactly 30 minutes stays in the same session.
                    Write a query that reports, for each user, the number of sessions and the length in minutes of the longest
                    one, from its first event to its last.'''],
        input='Table events(user_id, ts) in SQLite, ts as text YYYY-MM-DD HH:MM. Assign your query to QUERY.',
        output='Columns user_id, sessions and longest_minutes, one row per user, ordered by user_id.',
        examples=[('u1 at 08:00, 08:10, 08:35, 09:30, 09:40', '("u1", 2, 35): the 55-minute gap starts a second session')],
        starter=r'''
            QUERY = """
            SELECT user_id, COUNT(*) AS sessions, 0 AS longest_minutes
            FROM events
            GROUP BY user_id
            ORDER BY user_id
            """
        ''',
        tests=r'''
            import sqlite3

            con = sqlite3.connect(":memory:")
            con.executescript("""
            CREATE TABLE events (user_id TEXT, ts TEXT);
            INSERT INTO events VALUES ('u1', '2026-03-01 08:00'), ('u1', '2026-03-01 08:10'), ('u1', '2026-03-01 08:35'),
                                      ('u1', '2026-03-01 09:30'), ('u1', '2026-03-01 09:40'), ('u2', '2026-03-01 10:00'),
                                      ('u3', '2026-03-01 12:00'), ('u3', '2026-03-01 12:30'), ('u3', '2026-03-01 13:01');
            """)
            rows = con.execute(QUERY).fetchall()
            assert rows == [("u1", 2, 35), ("u2", 1, 0), ("u3", 2, 30)], rows
            print("all tests passed")
        ''',
        hints=['''LAG(ts) OVER (PARTITION BY user_id ORDER BY ts) gives each event's previous timestamp; julianday() turns
                  timestamps into days, so multiply a difference by 1440 for minutes.''',
               '''Mark an event 1 if it starts a session (no previous event, or a gap over 30) and 0 otherwise; a running sum
                  of those marks numbers the sessions.''',
               '''Round the gaps: julianday arithmetic is floating point, and a gap of exactly 30 minutes can come out as
                  30.000000004.''',
               'Group by user and session number for each session\'s length, then by user for the final answer.'],
        edge_cases=['A user with a single event has one session of 0 minutes.', 'A gap of exactly 30 minutes does not split.',
                    'A gap of 31 minutes does.', 'Floating-point error in time differences.'],
        solution=r'''
            QUERY = """
            WITH gaps AS (
                SELECT user_id, ts,
                       ROUND((julianday(ts) - julianday(LAG(ts) OVER (PARTITION BY user_id ORDER BY ts))) * 1440) AS gap
                FROM events
            ),
            numbered AS (
                SELECT user_id, ts,
                       SUM(CASE WHEN gap IS NULL OR gap > 30 THEN 1 ELSE 0 END)
                           OVER (PARTITION BY user_id ORDER BY ts ROWS UNBOUNDED PRECEDING) AS session
                FROM gaps
            ),
            sessions AS (
                SELECT user_id, session,
                       CAST(ROUND((julianday(MAX(ts)) - julianday(MIN(ts))) * 1440) AS INTEGER) AS minutes
                FROM numbered
                GROUP BY user_id, session
            )
            SELECT user_id, COUNT(*) AS sessions, MAX(minutes) AS longest_minutes
            FROM sessions
            GROUP BY user_id
            ORDER BY user_id
            """
        ''',
        explanation=['''This is the gaps-and-islands pattern: mark where each island begins, then a running sum of the marks
                        gives every row the number of its island. It works for any rule that decides where a new group
                        starts.''',
                     '''Rounding the gap before comparing it with 30 is essential: julianday returns fractional days, and the
                        conversion to minutes is not exact.'''],
        references=[('sqlite-window', 'Built-in window functions: lag'), ('pg-window-tutorial', 'Window functions')],
        courses=['sql-databases'], requires=['Python 3.10 or newer (SQLite 3.25 or newer for window functions)'],
    ),
    # ------------------------------------------------------------------ Data analysis
    challenge(
        id='da-clean-prices', title='Clean a market price survey', subject='data-analysis', level='Beginner', minutes=25,
        summary='Turn hand-typed prices such as "1 200 MRU" into numbers and summarise them by market.',
        problem=['''Enumerators recorded the price of a 25 kg bag of rice in several markets, typing what they saw: "1 200 MRU",
                    "1,000", " 950 ", "n/a" or nothing. Write a function that converts one typed price to a number, and
                    another that returns the median price per market. In this survey, commas and spaces separate thousands;
                    there are no decimals.'''],
        input='to_number(text): a string or None. median_price_by_market(raw): a DataFrame with columns market and price.',
        output='''to_number returns a float, or NaN for an empty, missing or "n/a" value. median_price_by_market returns a
                  Series indexed by market in alphabetical order; a market with no valid price gets NaN. The input frame
                  is not modified.''',
        examples=[('to_number("1 200 MRU")', '1200.0'), ('to_number("n/a")', 'nan')],
        starter=r'''
            import math
            import re
            import pandas as pd


            def to_number(text):
                # your code here
                return text


            def median_price_by_market(raw):
                # your code here
                return raw
        ''',
        tests=r'''
            import math
            import pandas as pd

            assert to_number("1 200 MRU") == 1200.0
            assert to_number("1,000") == 1000.0
            assert to_number(" 950 ") == 950.0
            assert to_number("1\u00a0300 MRU") == 1300.0, "a non-breaking space also separates thousands"
            assert math.isnan(to_number("n/a")) and math.isnan(to_number("")) and math.isnan(to_number(None))
            raw = pd.DataFrame({"market": ["Rosso", "Rosso", "Kaedi", "Kaedi", "Kaedi", "Atar"],
                                "price": ["1 200 MRU", "1,000", " 950 ", "n/a", "1 100", ""]})
            med = median_price_by_market(raw)
            assert list(med.index) == ["Atar", "Kaedi", "Rosso"]
            assert math.isnan(med["Atar"]) and med["Kaedi"] == 1025.0 and med["Rosso"] == 1100.0
            assert raw["price"].tolist()[0] == "1 200 MRU", "the input frame must not be modified"
            print("all tests passed")
        ''',
        hints=['Handle None and NaN first, then work on str(text).',
               '''Remove the currency, the commas and all whitespace; re.sub(r"\\s+", "", text) removes ordinary and
                  non-breaking spaces alike.''',
               'raw["price"].map(to_number) gives a numeric Series; group it by raw["market"] and take the median.'],
        edge_cases=['Missing values, both None and the text "n/a".', 'A non-breaking space, common in French-formatted exports.',
                    'A market whose prices are all missing.', 'Leading and trailing spaces.'],
        solution=r'''
            import math
            import re
            import pandas as pd


            def to_number(text):
                if text is None or (isinstance(text, float) and math.isnan(text)):
                    return float("nan")
                cleaned = re.sub(r"\s+", "", str(text)).upper().replace("MRU", "").replace(",", "")
                if cleaned in ("", "N/A"):
                    return float("nan")
                return float(cleaned)


            def median_price_by_market(raw):
                prices = raw["price"].map(to_number)
                return prices.groupby(raw["market"]).median().sort_index()
        ''',
        explanation=['''Cleaning one value in a small, testable function keeps the rules in one place: when a new format turns
                        up, one function and one test change.''',
                     '''The thousands-separator rule is an assumption that must be written down. In French notation "1,5"
                        means one and a half, and this function would read it as 15; a survey mixing conventions needs a
                        column that records which one each enumerator used.'''],
        references=[('pandas-text', 'Working with text data'), ('pandas-missing', 'Working with missing data')],
        courses=['data-analysis'], requires=['Python 3.10 or newer', 'pandas'],
    ),
    challenge(
        id='da-monthly-growth', title='Monthly totals and growth by region', subject='data-analysis', level='Intermediate',
        minutes=35,
        summary='Pivot daily sales into a month-by-region table without gaps, then compute month-over-month growth.',
        problem=['''A distributor records each sale with its date, region and amount. Management wants a table of monthly totals,
                    one row per month and one column per region, and the month-over-month growth in percent. Months with no
                    sales must appear with a total of 0, and growth from a total of 0 is undefined.'''],
        input='sales: a DataFrame with a datetime column date, a text column region and a numeric column amount.',
        output='''monthly_totals returns a DataFrame indexed by "YYYY-MM" strings covering every month from the first to the
                  last sale, with regions as columns in alphabetical order and float totals. growth returns a DataFrame of the
                  same shape with the percentage change from the previous month, rounded to one decimal: NaN for the first
                  month and wherever the previous total is 0.''',
        examples=[('North: 150 in January, 120 in February', 'growth in February: -20.0')],
        starter=r'''
            import numpy as np
            import pandas as pd


            def monthly_totals(sales):
                # your code here
                return sales


            def growth(totals):
                # your code here
                return totals
        ''',
        tests=r'''
            import math
            import pandas as pd

            sales = pd.DataFrame({
                "date": pd.to_datetime(["2026-01-05", "2026-01-20", "2026-02-03", "2026-03-15", "2026-03-20",
                                        "2026-01-11", "2026-03-02"]),
                "region": ["North", "North", "North", "North", "North", "South", "South"],
                "amount": [100.0, 50.0, 120.0, 90.0, 60.0, 80.0, 40.0],
            })
            totals = monthly_totals(sales)
            assert list(totals.index) == ["2026-01", "2026-02", "2026-03"]
            assert list(totals.columns) == ["North", "South"]
            assert totals["North"].tolist() == [150.0, 120.0, 150.0]
            assert totals.loc["2026-02", "South"] == 0, "a region with no sales in a month has a total of 0"
            g = growth(totals)
            assert math.isnan(g.loc["2026-01", "North"])
            assert g.loc["2026-02", "North"] == -20.0 and g.loc["2026-03", "North"] == 25.0
            assert g.loc["2026-02", "South"] == -100.0
            assert math.isnan(g.loc["2026-03", "South"]), "growth from 0 is undefined, not infinite"
            gap = pd.DataFrame({"date": pd.to_datetime(["2026-05-02", "2026-07-09"]), "region": ["North", "North"],
                                "amount": [10.0, 30.0]})
            assert list(monthly_totals(gap).index) == ["2026-05", "2026-06", "2026-07"], "months without any sale appear"
            print("all tests passed")
        ''',
        hints=['sales["date"].dt.to_period("M") turns dates into months that sort and subtract correctly.',
               '''pivot_table(index=..., columns="region", values="amount", aggfunc="sum", fill_value=0) builds the table;
                  reindex it with pd.period_range from the first to the last month to add empty months.''',
               '''For growth, divide by the previous row with zeros replaced by NaN: totals.shift(1).replace(0, np.nan).'''],
        edge_cases=['A region with no sales in a month.', 'A month with no sales at all.', 'Growth from zero.',
                    'The first month has no previous month.'],
        solution=r'''
            import numpy as np
            import pandas as pd


            def monthly_totals(sales):
                data = sales.assign(month=sales["date"].dt.to_period("M"))
                totals = data.pivot_table(index="month", columns="region", values="amount", aggfunc="sum", fill_value=0)
                months = pd.period_range(data["month"].min(), data["month"].max(), freq="M")
                totals = totals.reindex(months, fill_value=0).sort_index(axis=1).astype(float)
                totals.index = totals.index.strftime("%Y-%m")
                totals.index.name, totals.columns.name = "month", None
                return totals


            def growth(totals):
                previous = totals.shift(1).replace(0, np.nan)
                return ((totals - previous) / previous * 100).round(1)
        ''',
        explanation=['''A pivot table only has rows for months that occur in the data, so a month without sales would silently
                        vanish and the next month's growth would be computed against the wrong base. Reindexing on a full
                        range of months makes the gap explicit.''',
                     '''Replacing zero with NaN before dividing turns an infinite growth into a missing value, which charts
                        and averages handle sensibly.'''],
        references=[('pandas-reshaping', 'Pivot tables'), ('pandas-timeseries', 'Time spans: Period')],
        courses=['data-analysis'], requires=['Python 3.10 or newer', 'pandas'],
    ),
    challenge(
        id='da-cohort-retention', title='Cohort retention without false zeros', subject='data-analysis', level='Advanced',
        minutes=50,
        summary='Build a cohort retention table and distinguish "nobody came back" from "not observed yet".',
        problem=['''An online seller wants to know how many customers come back. Each customer belongs to the cohort of the month
                    of their first order. For each cohort and each number of months since that first month, compute the share
                    of the cohort's customers who ordered in that month.''',
                 '''Months after the end of the data have not been observed: their retention is unknown, not zero. The last
                    month in the data is the last observed month for every cohort.'''],
        input='orders: a DataFrame with columns customer and date (datetime).',
        output='''A DataFrame indexed by cohort month as "YYYY-MM", with integer columns 0, 1, 2 and so on up to the largest
                  offset in the data. Values are shares rounded to two decimals: 0.0 when an observed month had no returning
                  customer, NaN when the month lies beyond the data.''',
        examples=[('two customers start in January; one orders again in February and April; data ends in April',
                   'January row: 1.0, 0.5, 0.0, 0.5')],
        starter=r'''
            import numpy as np
            import pandas as pd


            def retention(orders):
                # your code here
                return pd.DataFrame()
        ''',
        tests=r'''
            import math
            import pandas as pd


            def same(a, b):
                return len(a) == len(b) and all(x == y or (math.isnan(x) and math.isnan(y)) for x, y in zip(a, b))


            orders = pd.DataFrame({
                "customer": ["c1", "c1", "c1", "c2", "c3", "c3", "c3", "c4", "c4", "c5"],
                "date": pd.to_datetime(["2026-01-05", "2026-02-10", "2026-04-01", "2026-01-20", "2026-02-03",
                                        "2026-02-25", "2026-03-07", "2026-02-14", "2026-04-30", "2026-03-01"]),
            })
            table = retention(orders)
            assert list(table.index) == ["2026-01", "2026-02", "2026-03"]
            assert list(table.columns) == [0, 1, 2, 3]
            assert same(table.loc["2026-01"].tolist(), [1.0, 0.5, 0.0, 0.5])
            assert same(table.loc["2026-02"].tolist(), [1.0, 0.5, 0.5, float("nan")]), "May is not observed"
            assert same(table.loc["2026-03"].tolist(), [1.0, 0.0, float("nan"), float("nan")])
            print("all tests passed")
        ''',
        hints=['''Number months as integers, year * 12 + month - 1, so that differences are whole months. The cohort is each
                  customer's minimum month: groupby("customer").transform("min").''',
               '''Count distinct customers per cohort and offset with nunique, unstack the offsets into columns, then divide
                  each row by the cohort size.''',
               '''A cohort starting in month c can only be observed up to offset last - c, where last is the final month in
                  the data; set later offsets to NaN.'''],
        edge_cases=['A customer ordering twice in one month counts once.', 'Offsets beyond the end of the data.',
                    'Observed months with no returning customer are 0, not NaN.', 'A cohort of one customer.'],
        solution=r'''
            import numpy as np
            import pandas as pd


            def retention(orders):
                month = orders["date"].dt.year * 12 + orders["date"].dt.month - 1
                cohort = month.groupby(orders["customer"]).transform("min")
                data = pd.DataFrame({"customer": orders["customer"], "cohort": cohort, "offset": month - cohort})
                active = data.groupby(["cohort", "offset"])["customer"].nunique().unstack(fill_value=0)
                size = data.groupby("cohort")["customer"].nunique()
                table = active.div(size, axis=0).reindex(columns=range(int(data["offset"].max()) + 1), fill_value=0.0)
                last = month.max()
                for c in table.index:
                    table.loc[c, table.columns > last - c] = np.nan     # not observed yet
                table.index = [f"{c // 12}-{c % 12 + 1:02d}" for c in table.index]
                table.columns.name = None
                return table.round(2)
        ''',
        explanation=['''Integer month numbers avoid date arithmetic surprises: the offset between two months is a plain
                        subtraction.''',
                     '''The censoring step is what separates a correct table from a misleading one. Filling unobserved months
                        with 0 makes recent cohorts look as if everyone left, and an average over cohorts would then
                        understate retention. Marking them NaN keeps "no" and "not yet known" apart.'''],
        references=[('pandas-groupby', 'Transformation'), ('pandas-reshaping', 'Reshaping by stacking and unstacking')],
        courses=['data-analysis'], requires=['Python 3.10 or newer', 'pandas'],
    ),
    # ------------------------------------------------------------------ Statistics
    challenge(
        id='st-summary', title='Summary statistics by hand', subject='statistics', level='Beginner', minutes=25,
        summary='Compute the mean, median, sample variance, standard deviation and range of a list, without libraries.',
        problem=['''Write a function that summarises a list of numbers without NumPy or the statistics module: the count, mean,
                    median, sample variance with n - 1 in the denominator, standard deviation and range. The sample variance
                    of a single value is undefined.'''],
        input='values: a list of numbers.',
        output='''A dict with keys n, mean, median, variance, std and range. variance and std are None when there is only one
                  value. An empty list raises ValueError. The input list is not modified.''',
        examples=[('summary([12, 7, 3, 9, 14, 3])', "{'n': 6, 'mean': 8.0, 'median': 8.0, 'variance': 20.8, ...}")],
        starter=r'''
            import math


            def summary(values):
                # your code here
                return {}
        ''',
        tests=r'''
            import math
            import statistics

            data = [12, 7, 3, 9, 14, 3]
            s = summary(data)
            assert s["n"] == 6 and s["mean"] == 8.0 and s["median"] == 8.0
            assert math.isclose(s["variance"], statistics.variance(data))
            assert math.isclose(s["std"], statistics.stdev(data))
            assert s["range"] == 11
            assert summary([1, 2, 10])["median"] == 2, "an odd count has a middle value"
            single = summary([5])
            assert single["variance"] is None and single["std"] is None and single["median"] == 5 and single["range"] == 0
            assert data == [12, 7, 3, 9, 14, 3], "the input must not be modified"
            try:
                summary([])
            except ValueError:
                pass
            else:
                raise AssertionError("an empty list must raise ValueError")
            print("all tests passed")
        ''',
        hints=['sorted(values) returns a sorted copy; list.sort() would change the caller\'s list.',
               'For an even count, the median is the mean of the two middle values of the sorted list.',
               'The sample variance is the sum of squared deviations from the mean divided by n - 1.'],
        edge_cases=['An empty list.', 'A single value.', 'An even number of values.', 'Repeated values.'],
        solution=r'''
            import math


            def summary(values):
                if not values:
                    raise ValueError("summary needs at least one value")
                n = len(values)
                ordered = sorted(values)
                mean = sum(values) / n
                middle = n // 2
                median = ordered[middle] if n % 2 else (ordered[middle - 1] + ordered[middle]) / 2
                variance = sum((x - mean) ** 2 for x in values) / (n - 1) if n > 1 else None
                return {"n": n, "mean": mean, "median": median, "variance": variance,
                        "std": math.sqrt(variance) if variance is not None else None,
                        "range": ordered[-1] - ordered[0]}
        ''',
        explanation=['''Dividing by n - 1 gives an unbiased estimate of the population variance from a sample; with one value
                        there is no spread to estimate, which is why the result is None rather than 0.''',
                     '''The median needs a sorted copy, and making the copy with sorted() leaves the caller's data alone, a
                        habit that prevents some of the hardest bugs to trace in data code.'''],
        references=[('nist-eda', 'Measures of location and measures of scale'), ('py-builtins', 'sorted')],
        courses=['statistical-inference'], requires=['Python 3.10 or newer'],
    ),
    challenge(
        id='st-bootstrap-median', title='A bootstrap interval for the median', subject='statistics', level='Intermediate',
        minutes=35,
        summary='Estimate a confidence interval for a median delivery time by resampling.',
        problem=['''A cooperative recorded 15 delivery times in hours and wants an interval for the median that does not rely on
                    a formula. Implement the percentile bootstrap exactly as specified, so that results are reproducible: draw
                    all resampling indices at once with rng.integers(0, n, size=(n_boot, n)) from
                    np.random.default_rng(seed), take the median of each resample, and return the (1 - level) / 2 and
                    1 - (1 - level) / 2 percentiles of those medians.'''],
        input='values: a list of numbers; n_boot (default 2000); level (default 0.95); seed (default 0).',
        output='A tuple (lower, upper) of floats rounded to 3 decimals.',
        examples=[('bootstrap_ci(times)', '(3.0, 4.4)')],
        starter=r'''
            import numpy as np


            def bootstrap_ci(values, n_boot=2000, level=0.95, seed=0):
                # your code here
                return (0.0, 0.0)
        ''',
        tests=r'''
            import numpy as np

            times = [2.5, 3.1, 4.8, 3.9, 2.2, 6.4, 3.3, 5.0, 4.1, 2.9, 3.6, 7.2, 3.0, 4.4, 3.8]
            lower, upper = bootstrap_ci(times)
            assert (lower, upper) == (3.0, 4.4), (lower, upper)
            assert lower <= np.median(times) <= upper
            assert bootstrap_ci(times, seed=1) == (3.1, 4.4), "the seed must control the resampling"
            assert bootstrap_ci(times, level=0.8) == (3.3, 4.1), "a lower level gives a narrower interval"
            assert bootstrap_ci([4.0] * 5) == (4.0, 4.0), "constant data has no uncertainty"
            assert bootstrap_ci(times) == bootstrap_ci(times), "the same seed gives the same result"
            print("all tests passed")
        ''',
        hints=['Convert the values to a NumPy array; x[idx] with an (n_boot, n) index array gives all resamples at once.',
               'np.median(..., axis=1) computes one median per resample.',
               'For level 0.95 the percentiles are 2.5 and 97.5: tail = (1 - level) / 2 * 100.'],
        edge_cases=['Constant data.', 'A different seed.', 'A different confidence level.',
                    'Small samples, where bootstrap medians can only take a few values.'],
        solution=r'''
            import numpy as np


            def bootstrap_ci(values, n_boot=2000, level=0.95, seed=0):
                x = np.asarray(values, dtype=float)
                rng = np.random.default_rng(seed)
                idx = rng.integers(0, len(x), size=(n_boot, len(x)))
                medians = np.median(x[idx], axis=1)
                tail = (1 - level) / 2 * 100
                lower, upper = np.percentile(medians, [tail, 100 - tail])
                return round(float(lower), 3), round(float(upper), 3)
        ''',
        explanation=['''Each resample treats the observed data as a stand-in for the population; the spread of the medians
                        across resamples estimates how much the median would vary between samples.''',
                     '''With 15 observations a resampled median is always one of the data values, which is why the interval
                        ends fall on observed times and why small changes of seed move them by a whole step. The percentile
                        bootstrap is simple but can be inaccurate for small samples; scipy.stats.bootstrap offers the BCa
                        method, which corrects for bias and skew.'''],
        references=[('scipy-bootstrap', 'scipy.stats.bootstrap'), ('isl', 'Section 5.2: the bootstrap')],
        courses=['statistical-inference'], requires=['Python 3.10 or newer', 'NumPy'],
    ),
    challenge(
        id='st-two-proportions', title='Did the SMS reminder work?', subject='statistics', level='Advanced', minutes=40,
        summary='Implement the two-proportion z-test for an A/B test of vaccination reminders.',
        problem=['''A health district sent an SMS reminder to 400 parents and none to another 400 chosen at random; 150 of the
                    reminded and 120 of the others brought their child for vaccination on time. Implement the pooled
                    two-proportion z-test: the difference p2 - p1, the z statistic computed with the pooled proportion, and the
                    two-sided p-value from the standard normal distribution, using only the math module.'''],
        input='s1, n1, s2, n2: successes and trials of group 1 (control) and group 2 (treatment), integers.',
        output='''A tuple (difference, z, p_value), each rounded to 4 decimals. Invalid counts (trials below 1, successes
                  negative or above trials) raise ValueError, and so does a pooled proportion of exactly 0 or 1, where the
                  test is undefined.''',
        examples=[('two_proportion_test(120, 400, 150, 400)', '(0.075, 2.2431, 0.0249)')],
        starter=r'''
            import math


            def two_proportion_test(s1, n1, s2, n2):
                # your code here
                return (0.0, 0.0, 1.0)
        ''',
        tests=r'''
            assert two_proportion_test(120, 400, 150, 400) == (0.075, 2.2431, 0.0249)
            assert two_proportion_test(45, 300, 30, 300) == (-0.05, -1.8516, 0.0641), "a negative effect keeps its sign"
            assert two_proportion_test(30, 100, 30, 100) == (0.0, 0.0, 1.0)
            for bad in [(5, 0, 1, 10), (11, 10, 1, 10), (-1, 10, 1, 10), (0, 10, 0, 10), (10, 10, 20, 20)]:
                try:
                    two_proportion_test(*bad)
                except ValueError:
                    pass
                else:
                    raise AssertionError(f"{bad} must raise ValueError")
            print("all tests passed")
        ''',
        hints=['The pooled proportion is (s1 + s2) / (n1 + n2); the standard error is sqrt(p(1 - p)(1/n1 + 1/n2)).',
               'z = (p2 - p1) / standard error.',
               '''For a standard normal Z, P(|Z| >= |z|) = erfc(|z| / sqrt(2)): math.erfc gives the two-sided p-value
                  without SciPy.'''],
        edge_cases=['A negative difference.', 'No difference at all.', 'A pooled proportion of 0 or 1.',
                    'Impossible counts such as more successes than trials.'],
        solution=r'''
            import math


            def two_proportion_test(s1, n1, s2, n2):
                for s, n in ((s1, n1), (s2, n2)):
                    if n < 1 or not 0 <= s <= n:
                        raise ValueError(f"invalid counts: {s} successes out of {n}")
                p1, p2 = s1 / n1, s2 / n2
                pooled = (s1 + s2) / (n1 + n2)
                if pooled in (0.0, 1.0):
                    raise ValueError("the test is undefined when every outcome is the same")
                se = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
                z = (p2 - p1) / se
                p_value = math.erfc(abs(z) / math.sqrt(2))
                return round(p2 - p1, 4), round(z, 4), round(p_value, 4)
        ''',
        explanation=['''Under the null hypothesis both groups share one success rate, which the pooled proportion estimates;
                        the standard error of the difference uses it. erfc(|z| / sqrt(2)) equals twice the upper tail of the
                        standard normal.''',
                     '''With p = 0.0249 the result is unlikely under no effect, but the p-value is not the probability that
                        the reminder works, and an effect of 7.5 percentage points carries its own uncertainty: report a
                        confidence interval for the difference as well. The randomised assignment is what allows a causal
                        reading at all.'''],
        references=[('openintro-ims', 'Inference for comparing two proportions'), ('asa-pvalues', 'Statement on p-values')],
        courses=['statistical-inference'], requires=['Python 3.10 or newer'],
    ),
]
