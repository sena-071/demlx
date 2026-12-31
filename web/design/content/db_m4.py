"""Databases and Data Modeling, module 4: indexes, query plans and performance in practice."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, lesson, quiz

M = ('db-m4', 'Performance and Indexes')

SETUP = '''
import random
import sqlite3
from datetime import date, timedelta

random.seed(11)
con = sqlite3.connect(":memory:")
con.execute("""
    CREATE TABLE txn (
        txn_id   INTEGER PRIMARY KEY,
        agent_id INTEGER NOT NULL,
        day      TEXT NOT NULL,
        kind     TEXT NOT NULL,
        amount   INTEGER NOT NULL
    )""")
start = date(2026, 1, 1)
rows = [(i, random.randint(1, 400), (start + timedelta(days=random.randrange(90))).isoformat(),
         random.choice(["deposit", "deposit", "deposit", "withdrawal"]), random.randint(100, 20000))
        for i in range(1, 50001)]
with con:
    con.executemany("INSERT INTO txn VALUES (?, ?, ?, ?, ?)", rows)
'''

EX_SETUP = '''
import sqlite3
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE txn (txn_id INTEGER PRIMARY KEY, agent_id INTEGER NOT NULL, day TEXT NOT NULL, amount INTEGER NOT NULL)")
con.executemany("INSERT INTO txn VALUES (?, ?, ?, ?)",
                [(i, i % 50 + 1, f"2026-03-{i % 28 + 1:02d}", 100 * (i % 17 + 1)) for i in range(1, 2001)])

def plan(sql, params=()):
    for row in con.execute("EXPLAIN QUERY PLAN " + sql, params):
        print("plan:", row[3])
'''

L7 = lesson(
    'db-l7', 'Indexes and Query Plans', 'db-m4',
    objectives=[
        'Explain how a B-tree index lets a database find rows without reading the whole table',
        'Read SQLite query plans and recognise scans, index searches, covering indexes and temporary sorts',
        'Design composite, expression and partial indexes, and write conditions that can use them',
        'Weigh the benefit of an index against its cost in storage and write speed',
    ],
    prerequisites=['Lessons 1 to 6 of this course', 'Writing Real Python: functions and context managers'],
    references=[
        ('sqlite-eqp', 'EXPLAIN QUERY PLAN'),
        ('sqlite-index', 'CREATE INDEX, expression and partial indexes'),
        ('sqlite-planner', 'The query optimizer overview'),
        ('pg-indexes', 'Indexes: types, multicolumn, expression and partial indexes'),
    ],
    blocks=[
        P('''A query that answers in a few milliseconds on a thousand rows can take seconds on ten million. The SQL has not
           changed; the amount of data the database must read has. Indexes are the main tool for keeping lookups fast as
           tables grow, and query plans are how the database explains what it intends to do. This lesson builds a table of
           50,000 mobile-money transactions, enough to make the differences visible, and measures what each index changes.
           The transactions are generated with a fixed random seed, so every number below is reproducible.'''),
        H('Measuring work honestly'),
        P('''Timing queries is the obvious measurement, but timings vary from machine to machine and run to run, so they
           cannot be printed as fixed results in a lesson. SQLite offers a deterministic alternative. It executes every query
           as a program for its internal virtual machine, and a progress handler can be called every N instructions. Counting
           those calls measures how much work a query did, in the same units on every computer. Below, one work unit is 100
           virtual machine instructions. The measure is not a replacement for timing real workloads, especially on disk,
           where reading pages dominates, but it shows clearly how much less work an index makes.'''),
        CODE('python', SETUP + '''
def plan(sql):
    """Print the query plan, one line per step."""
    for row in con.execute("EXPLAIN QUERY PLAN " + sql):
        print("plan:", row[3])

def work(sql, params=()):
    """Run a query; return its rows and the work done, in units of 100 VM instructions."""
    ticks = 0
    def tick():
        nonlocal ticks
        ticks += 1
        return 0
    con.set_progress_handler(tick, 100)
    result = con.execute(sql, params).fetchall()
    con.set_progress_handler(None, 0)
    return result, ticks

print(con.execute("SELECT count(*), min(day), max(day), count(DISTINCT agent_id) FROM txn").fetchone())
''', result='''
            (50000, '2026-01-01', '2026-03-31', 400)
            ''', run=True, chain=True),
        P('''The table holds 50,000 transactions by 400 agents over the first quarter of 2026. plan prints what EXPLAIN QUERY
           PLAN reports; work runs a query and returns its rows together with the work done. Both helpers are reused in
           every example of this lesson.'''),
        H('How tables and indexes are stored'),
        P('''SQLite stores each table as a B-tree ordered by its rowid, which for this table is txn_id. A B-tree is a balanced
           tree of pages: finding one key means descending from the root through a few levels, a handful of page reads even
           for millions of rows. Looking up a transaction by txn_id is therefore fast. Looking up all transactions of agent
           42 is not, because the table is not ordered by agent: every row must be read and checked, a full table scan. An
           index is a second B-tree, ordered by the indexed columns, whose entries point back to the table rows. Most
           relational databases, PostgreSQL included, use B-tree indexes by default for the same reason.'''),
        CODE('python', '''
q = "SELECT count(*), sum(amount) FROM txn WHERE agent_id = 42"
plan(q)
print(work(q))

con.execute("CREATE INDEX idx_txn_agent ON txn (agent_id)")
plan(q)
print(work(q))
''', result='''
            plan: SCAN txn
            ([(125, 1119492)], 1503)
            plan: SEARCH txn USING INDEX idx_txn_agent (agent_id=?)
            ([(125, 1119492)], 8)
            ''', run=True, chain=True),
        P('''Without an index, the plan says SCAN txn: all 50,000 rows are read to find agent 42's 125 transactions, about
           1,500 work units. With the index, the plan says SEARCH ... USING INDEX: the database descends the index to the
           first entry for agent 42, reads the 125 matching entries, and fetches only those rows, for 8 work units, nearly
           two hundred times less work. The answer is identical. The gap grows with the table: a scan's work is proportional
           to the number of rows, while an index search grows only with the logarithm of the table size plus the number of
           matches.'''),
        TABLE(['Plan line', 'Meaning'], [
            ['SCAN t', 'reads every row of the table'],
            ['SEARCH t USING INDEX i (col=?)', 'descends index i to the matching entries, then fetches table rows'],
            ['USING COVERING INDEX i', 'answers from the index alone, never touching the table'],
            ['SEARCH t USING INTEGER PRIMARY KEY (rowid=?)', 'looks up rows directly by rowid'],
            ['USE TEMP B-TREE FOR ORDER BY', 'sorts the result in a temporary structure after finding it'],
        ]),
        H('Composite indexes and column order'),
        P('''An index can cover several columns. A composite index on (agent_id, day) is ordered by agent first and, within
           each agent, by day, like a telephone directory ordered by surname and then first name. That order serves queries
           that filter on agent_id, and queries that filter on agent_id and then sort or filter by day. It does not help a
           query that filters on day alone, just as a directory ordered by surname cannot find everyone named Mariem. This
           is the leftmost-prefix rule: an index can be searched by its first column, its first two columns, and so on, but
           not by a later column alone.'''),
        CODE('python', '''
q = "SELECT day, amount FROM txn WHERE agent_id = 42 ORDER BY day"
plan(q)

con.execute("CREATE INDEX idx_txn_agent_day ON txn (agent_id, day)")
plan(q)

con.execute("DROP INDEX idx_txn_agent")
plan("SELECT count(*), sum(amount) FROM txn WHERE agent_id = 42")
plan("SELECT count(*) FROM txn WHERE day = '2026-02-14'")
''', result='''
            plan: SEARCH txn USING INDEX idx_txn_agent (agent_id=?)
            plan: USE TEMP B-TREE FOR ORDER BY
            plan: SEARCH txn USING INDEX idx_txn_agent_day (agent_id=?)
            plan: SEARCH txn USING INDEX idx_txn_agent_day (agent_id=?)
            plan: SCAN txn USING COVERING INDEX idx_txn_agent_day
            ''', run=True, chain=True),
        P('''With the single-column index, the database finds agent 42's rows but must then sort them by day in a temporary
           B-tree. With the composite index, the entries are already in day order within agent 42, and the sort disappears
           from the plan. Because (agent_id, day) starts with agent_id, it also serves the agent-only query, so the old
           single-column index became redundant and was dropped; keeping both would only slow down writes. The last plan
           shows the rule's limit: filtering on day alone cannot search the composite index. SQLite still uses it, scanning
           every entry because the index is smaller than the table, but it is a scan, not a search.'''),
        H('Covering indexes'),
        P('''An index entry contains the indexed columns and the rowid. When a query needs only those columns, the database can
           answer from the index without visiting the table at all, and the plan says COVERING INDEX. Adding a column to an
           index to make an important query covering is a common optimisation; on disk, avoiding the extra table reads can
           matter a great deal. PostgreSQL offers the INCLUDE clause to add columns to an index without making them part of
           its order.'''),
        CODE('python', '''
plan("SELECT day FROM txn WHERE agent_id = 42")
plan("SELECT day, amount FROM txn WHERE agent_id = 42")
''', result='''
            plan: SEARCH txn USING COVERING INDEX idx_txn_agent_day (agent_id=?)
            plan: SEARCH txn USING INDEX idx_txn_agent_day (agent_id=?)
            ''', run=True, chain=True),
        P('''Asking only for day lets the index answer alone; asking for amount as well forces a visit to the table for each of
           the 125 rows. This is one practical reason to avoid SELECT * in performance-sensitive queries: requesting columns
           that are not needed can turn a covering index search into one that must read the table.'''),
        H('Conditions that cannot use an index'),
        P('''An index on day is ordered by the value of day. A condition that wraps the column in a function, such as
           substr(day, 1, 7) = '2026-02', asks about a different value, the month string, which the index is not ordered by,
           so the database must compute the function for every entry. Rewriting the condition as a range on the column
           itself, day >= '2026-02-01' AND day < '2026-03-01', asks the same question in a form the index can search. The
           same applies to arithmetic on columns, implicit type conversions and, in most databases, case-insensitive
           comparisons.'''),
        CODE('python', '''
con.execute("CREATE INDEX idx_txn_day ON txn (day)")
by_function = "SELECT count(*) FROM txn WHERE substr(day, 1, 7) = '2026-02'"
by_range = "SELECT count(*) FROM txn WHERE day >= '2026-02-01' AND day < '2026-03-01'"
for q in (by_function, by_range):
    plan(q)
    print(work(q))
''', result='''
            plan: SCAN txn USING COVERING INDEX idx_txn_day
            ([(15557,)], 2155)
            plan: SEARCH txn USING COVERING INDEX idx_txn_day (day>? AND day<?)
            ([(15557,)], 466)
            ''', run=True, chain=True),
        P('''Both queries count the 15,557 February transactions. The function version scans all 50,000 index entries and
           computes substr for each; the range version jumps to the first February entry and stops at the first March one,
           doing less than a quarter of the work. Range conditions on ISO dates are one of the most valuable habits in
           analytical SQL, for exactly this reason.'''),
        H('Expression and partial indexes'),
        P('''When a query must use an expression, an index can be built on the expression itself; the query must then use
           exactly the same expression. A partial index includes only the rows matching a WHERE clause, which keeps it small
           when queries focus on a minority of rows, such as large withdrawals that compliance staff review. The planner
           uses a partial index only when it can prove that the query's conditions imply the index's condition.'''),
        CODE('python', '''
con.execute("CREATE INDEX idx_txn_month ON txn (substr(day, 1, 7))")
plan(by_function)
print(work(by_function))

con.execute("CREATE INDEX idx_big_withdrawal ON txn (day) WHERE kind = 'withdrawal' AND amount >= 15000")
review = "SELECT count(*) FROM txn WHERE kind = 'withdrawal' AND amount >= 15000 AND day >= '2026-03-01'"
plan(review)
print(work(review))
plan("SELECT count(*) FROM txn WHERE kind = 'withdrawal' AND amount >= 10000 AND day >= '2026-03-01'")
''', result='''
            plan: SEARCH txn USING COVERING INDEX idx_txn_month (<expr>=?)
            ([(15557,)], 623)
            plan: SEARCH txn USING INDEX idx_big_withdrawal (day>?)
            ([(1057,)], 31)
            plan: SEARCH txn USING INDEX idx_txn_day (day>?)
            ''', run=True, chain=True),
        P('''The expression index turns the substr query into a search. The partial index holds only large withdrawals, about
           3,100 of the 50,000 rows, and answers the review query in 31 work units. A query asking for withdrawals of 10,000
           or more cannot use it, because the index does not contain withdrawals between 10,000 and 15,000; the planner
           correctly falls back to the day index.'''),
        H('Selectivity and the cost of indexes'),
        P('''An index pays off when a condition selects a small fraction of rows, when it is selective. agent_id = 42 selects
           0.25 percent of the table, and the index cut the work two hundredfold. A condition on a column with two values,
           such as kind, selects a large share of rows whatever the value, and an index helps much less, because most of the
           table must be fetched anyway. Indexes also have costs. Every index is updated on every insert, update and delete
           that touches its columns, and every index takes storage.'''),
        CODE('python', '''
con.execute("CREATE INDEX idx_txn_kind ON txn (kind)")
deposits = "SELECT count(*), sum(amount) FROM txn WHERE kind = 'deposit'"
print(work(deposits))
print(work(deposits.replace("FROM txn", "FROM txn NOT INDEXED")))

def load_cost(index_statements):
    """Work and pages needed to load the same 50,000 rows into a table with the given indexes."""
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE txn (txn_id INTEGER PRIMARY KEY, agent_id INTEGER NOT NULL, day TEXT NOT NULL, "
              "kind TEXT NOT NULL, amount INTEGER NOT NULL)")
    for statement in index_statements:
        c.execute(statement)
    ticks = 0
    def tick():
        nonlocal ticks
        ticks += 1
        return 0
    c.set_progress_handler(tick, 100)
    with c:
        c.executemany("INSERT INTO txn VALUES (?, ?, ?, ?, ?)", rows)
    c.set_progress_handler(None, 0)
    return ticks, c.execute("PRAGMA page_count").fetchone()[0]

print("no indexes:   ", load_cost([]))
print("three indexes:", load_cost(["CREATE INDEX a ON txn (agent_id, day)", "CREATE INDEX b ON txn (day)",
                                   "CREATE INDEX c ON txn (kind)"]))
''', result='''
            ([(37562, 378112589)], 2253)
            ([(37562, 378112589)], 2626)
            no indexes:    (10000, 409)
            three indexes: (18500, 1171)
            ''', run=True, chain=True),
        P('''Deposits are three quarters of the table, so the kind index saves only about 15 percent of the work compared with
           a scan forced by NOT INDEXED, against two hundredfold for agent_id. On disk, where an index search reads table
           pages in a scattered order while a scan reads them sequentially, such a low-selectivity index can even be slower
           than the scan. The second measurement shows the other side of the ledger: three indexes made loading the same
           50,000 rows 85 percent more expensive and nearly tripled the storage, from 409 to 1,171 pages. Indexes are worth
           it for the queries that run often and select few rows; an index nobody's queries use is pure cost.'''),
        H('Choosing indexes'),
        LIST(
            '''Start from the queries, not the tables. List the frequent and important queries and the columns in their WHERE,
               JOIN and ORDER BY clauses.''',
            '''Index foreign keys that are used in joins or that protect deletes, since SQLite and PostgreSQL do not index
               them automatically. Primary keys and UNIQUE constraints are indexed automatically.''',
            '''Order composite index columns with equality conditions first and range or sort columns after:
               (agent_id, day) serves agent_id = ? AND day >= ?, while (day, agent_id) would not search on agent alone.''',
            '''Check every new index with EXPLAIN QUERY PLAN on the real queries, and remove indexes that a longer composite
               index makes redundant.''',
            '''Measure write-heavy tables before adding indexes, and prefer partial indexes when queries target a minority
               of rows.''',
        ),
        WARN('''Query plans depend on the data, the indexes and the statistics available to the planner, and they differ between
           database systems and versions. The plans in this lesson come from SQLite 3.50. Always read the plan on the
           database you deploy to, with realistic data volumes; a plan obtained on a ten-row development table says little
           about production.'''),
        H('Common mistakes'),
        LIST(
            'Adding indexes without reading the query plan to see whether they are used.',
            'Wrapping indexed columns in functions or arithmetic in WHERE clauses.',
            'Creating composite indexes with the columns in an order the queries cannot use.',
            'Indexing low-selectivity columns such as booleans or two-value statuses on their own.',
            'Keeping redundant indexes that slow down every write and use storage for nothing.',
        ),
        EX('ex1', 'Turn a scan into a search',
           'Create an index and confirm it in the plan.',
           '''The starter code creates a table txn of 2,000 transactions and a helper plan(sql, params) that prints the query plan.
              The query SELECT sum(amount) FROM txn WHERE agent_id = ? scans the whole table. Create an index named
              idx_txn_agent that lets it search instead, then print the plan for the query with the parameter (7,) and print
              the query's result.''',
           solution='''
q = "SELECT sum(amount) FROM txn WHERE agent_id = ?"
con.execute("CREATE INDEX idx_txn_agent ON txn (agent_id)")
plan(q, (7,))
print(con.execute(q, (7,)).fetchone()[0])
''',
           expected='''
            plan: SEARCH txn USING INDEX idx_txn_agent (agent_id=?)
            33300
            ''',
           hint='CREATE INDEX idx_txn_agent ON txn (agent_id).',
           hints=['Pass the parameters to plan as well, since the query contains a placeholder.'],
           checks=['CREATE INDEX idx_txn_agent ON txn (agent_id)', 'plan(q, (7,))'],
           setup=EX_SETUP,
           starter=EX_SETUP + '''
q = "SELECT sum(amount) FROM txn WHERE agent_id = ?"
plan(q, (7,))
''',
           explanation='''After the index exists, the plan changes from SCAN txn to SEARCH using the index, and only agent
              7's 40 rows are read.'''),
        EX('ex2', 'Rewrite a condition so an index can use it',
           'Replace a function on a column with a range.',
           '''Use the same setup code as the previous exercise, which the starter includes. Create idx_txn_day on txn (day). The query SELECT
              count(*) FROM txn WHERE substr(day, 9, 2) >= '15' counts transactions from the 15th of March onwards but cannot
              search the index. Rewrite it as a range on day that returns the same count, print its plan and print the
              count.''',
           solution='''
con.execute("CREATE INDEX idx_txn_day ON txn (day)")
q = "SELECT count(*) FROM txn WHERE day >= '2026-03-15' AND day < '2026-04-01'"
plan(q)
print(con.execute(q).fetchone()[0])
''',
           expected='''
            plan: SEARCH txn USING COVERING INDEX idx_txn_day (day>? AND day<?)
            994
            ''',
           hint="All dates in the table are in March 2026, so the 15th onwards is day >= '2026-03-15'.",
           hints=["Add day < '2026-04-01' to state the end of the range explicitly."],
           checks=["day >= '2026-03-15'", "day < '2026-04-01'", 'CREATE INDEX idx_txn_day'],
           setup=EX_SETUP,
           starter=EX_SETUP + '''
q = "SELECT count(*) FROM txn WHERE substr(day, 9, 2) >= '15'"
plan(q)
print(con.execute(q).fetchone()[0])
''',
           explanation='''The range compares day itself, so the planner can descend the index to 15 March and read
              forward; the count needs only the index, which makes it covering.'''),
        SUMMARY(
            'Without a usable index, a query scans every row; a B-tree index finds matches in a few page reads.',
            'EXPLAIN QUERY PLAN shows SCAN, SEARCH, COVERING INDEX and temporary sorts; read it for every important query.',
            'Composite indexes follow the leftmost-prefix rule; put equality columns first and range or sort columns after.',
            'Functions on indexed columns prevent searches; rewrite as ranges or build an expression index.',
            'Indexes cost writes and storage, and help most for selective conditions; measure before and after.',
        ),
    ])

L8 = lesson(
    'db-l8', 'Performance in Practice', 'db-m4',
    objectives=[
        'Recognise and fix the N+1 query pattern in application code',
        'Batch writes into transactions and explain why per-row commits are slow on disk',
        'Paginate large results with keyset pagination instead of large offsets',
        'Use planner statistics and a measure-first method to diagnose slow queries',
    ],
    prerequisites=['Lesson 7 of this course'],
    references=[
        ('sqlite-planner', 'The query optimizer and ANALYZE'),
        ('sqlite-transaction', 'Transactions'),
        ('pg-explain', 'Using EXPLAIN'),
        ('py-sqlite3', 'sqlite3: trace callbacks, progress handlers and executemany'),
        ('ddia', 'Chapter 3: storage and retrieval'),
    ],
    blocks=[
        P('''Indexes fix slow queries. In practice, much slow database code is slow for other reasons: the application sends
           hundreds of small queries where one would do, commits after every row, or asks for page 2,000 of a result by
           skipping 40,000 rows. These problems are invisible on a developer's laptop with a small database and become
           severe in production. This lesson measures each pattern and its fix on the same 50,000 transactions as the
           previous lesson, counting both statements sent and work done.'''),
        CODE('python', SETUP + '''
con.execute("CREATE INDEX idx_txn_agent_day ON txn (agent_id, day)")

class Meter:
    """Count the statements a block sends and the work they do, in units of 100 VM instructions."""
    def __init__(self, con):
        self.con, self.statements, self.ticks = con, 0, 0
    def __enter__(self):
        self.con.set_trace_callback(self._count)
        self.con.set_progress_handler(self._tick, 100)
        return self
    def __exit__(self, *exc):
        self.con.set_trace_callback(None)
        self.con.set_progress_handler(None, 0)
    def _count(self, sql):
        self.statements += 1
    def _tick(self):
        self.ticks += 1
        return 0
    def __str__(self):
        return f"{self.statements} statements, {self.ticks} work units"

print(con.execute("SELECT count(*) FROM txn").fetchone()[0])
''', result='''
            50000
            ''', run=True, chain=True),
        P('''Meter is a context manager, as in Writing Real Python: on entry it installs a trace callback, which SQLite calls
           for every statement executed, and a progress handler; on exit it removes both. Everything inside a with Meter(con)
           block is counted. The same idea, instrumenting the connection, is how database profilers and ORM debugging
           tools report the queries a page sends.'''),
        H('The N+1 query problem'),
        P('''A report needs each agent's total deposits. A natural first version fetches the list of agents, then loops over
           them and runs one query per agent: one query for the list plus N for the agents, hence the name N+1. Object-
           relational mappers produce the same pattern silently when code accesses a related object inside a loop. The fix is
           to let the database do the grouping in a single query.'''),
        CODE('python', '''
with Meter(con) as m:
    agents = [r[0] for r in con.execute("SELECT DISTINCT agent_id FROM txn ORDER BY agent_id")]
    totals = {}
    for agent in agents:
        totals[agent] = con.execute("SELECT sum(amount) FROM txn WHERE agent_id = ?", (agent,)).fetchone()[0]
print("N+1:      ", m, totals[42])

with Meter(con) as m:
    grouped = dict(con.execute("SELECT agent_id, sum(amount) FROM txn GROUP BY agent_id"))
print("one query:", m, grouped[42], grouped == totals)
''', result='''
            N+1:       401 statements, 5603 work units 1119492
            one query: 1 statements, 4556 work units 1119492 True
            ''', run=True, chain=True),
        P('''Both versions produce identical totals. Inside SQLite, which runs in the same process as Python, the difference in
           work is modest: 5,603 against 4,556 units. The real cost of N+1 is the 401 statements. With a client-server
           database such as PostgreSQL, every statement is a round trip over the network, and each round trip costs time
           whatever the query does. At one millisecond per round trip, a common figure inside a data centre, the loop spends
           about 0.4 seconds just waiting, and it grows linearly with the number of agents; the single query costs one
           round trip regardless. When the per-item query is complex, the loop also forgoes the database's ability to plan
           the whole job at once.'''),
        TIP('''When application code needs related rows for many parents, fetch them in one query with a join, a GROUP BY or a
           WHERE parent_id IN (...) list, then group them in Python. ORMs offer this as eager loading, for example
           selectinload in SQLAlchemy and prefetch_related in Django.'''),
        H('Batching writes'),
        P('''Every transaction ends with a commit, and on a real disk a commit must wait until the data is durably stored, which
           involves flushing to the storage device. That wait dominates the cost of small writes. Committing after each row
           pays it once per row; wrapping many rows in one transaction pays it once. The trace callback shows the difference
           in what is sent to the database.'''),
        CODE('python', '''
demo = sqlite3.connect(":memory:")
demo.execute("CREATE TABLE t (x INTEGER)")
log = []
demo.set_trace_callback(log.append)

for i in range(3):
    demo.execute("INSERT INTO t VALUES (?)", (i,))
    demo.commit()
print("per row:", log)

log.clear()
with demo:
    demo.executemany("INSERT INTO t VALUES (?)", [(i,) for i in range(3)])
print("batched:", log)
''', result='''
            per row: ['BEGIN ', 'INSERT INTO t VALUES (0)', 'COMMIT', 'BEGIN ', 'INSERT INTO t VALUES (1)', 'COMMIT', 'BEGIN ', 'INSERT INTO t VALUES (2)', 'COMMIT']
            batched: ['BEGIN ', 'INSERT INTO t VALUES (0)', 'INSERT INTO t VALUES (1)', 'INSERT INTO t VALUES (2)', 'COMMIT']
            ''', run=True, chain=True),
        P('''Python's sqlite3 module opens a transaction implicitly before the first INSERT, and commit ends it. The first loop
           issues three commits for three rows; the batched version issues one. For a thousand rows, that is a thousand
           durable flushes against one. The size of the effect depends heavily on the storage hardware and operating system,
           so it cannot be shown as a fixed result here; the script below measures it on your own machine, using a real file
           rather than an in-memory database.'''),
        CODE('python', '''
# Run locally: timings depend on your disk and operating system, so no fixed output is shown.
import os
import sqlite3
import tempfile
import time

path = os.path.join(tempfile.mkdtemp(), "bench.db")
con = sqlite3.connect(path)
con.execute("CREATE TABLE t (x INTEGER)")

start = time.perf_counter()
for i in range(1000):
    con.execute("INSERT INTO t VALUES (?)", (i,))
    con.commit()
per_row = time.perf_counter() - start

start = time.perf_counter()
with con:
    con.executemany("INSERT INTO t VALUES (?)", [(i,) for i in range(1000)])
batched = time.perf_counter() - start

print(f"1,000 commits: {per_row:.3f} s   one transaction: {batched:.3f} s")
'''),
        P('''On typical laptop storage, expect the per-row version to be many times slower; run it and see. Batching has limits
           too: a transaction holding millions of uncommitted rows uses memory and, in many databases, blocks other writers
           for its whole duration. Large loads are usually committed in chunks of a few thousand to a few hundred thousand
           rows, which keeps the commit overhead negligible while bounding the size of each transaction.'''),
        H('Pagination: offsets versus keys'),
        P('''Applications show long lists in pages. The obvious query, ORDER BY txn_id LIMIT 20 OFFSET n, makes the database
           produce and discard n rows before returning the page, so page 2,000 costs two thousand times more than page 1.
           Keyset pagination, also called seek pagination, remembers the last key of the previous page and asks for rows
           after it: WHERE txn_id > last_seen ORDER BY txn_id LIMIT 20. With an index on the ordering column, here the
           primary key, the database jumps straight to the right place.'''),
        CODE('python', '''
with Meter(con) as m:
    page = con.execute("SELECT txn_id, amount FROM txn ORDER BY txn_id LIMIT 3 OFFSET 39980").fetchall()
print("offset:", page, m)

with Meter(con) as m:
    page = con.execute("SELECT txn_id, amount FROM txn WHERE txn_id > ? ORDER BY txn_id LIMIT 3", (39980,)).fetchall()
print("keyset:", page, m)
''', result='''
            offset: [(39981, 1640), (39982, 18488), (39983, 1500)] 1 statements, 799 work units
            keyset: [(39981, 1640), (39982, 18488), (39983, 1500)] 1 statements, 0 work units
            ''', run=True, chain=True),
        P('''The pages are identical. The offset query stepped through 39,980 rows to discard them, 799 work units; the keyset
           query did fewer than 100 instructions in all, so the counter never ticked. Keyset pagination also behaves better
           when rows are inserted while a user pages through the list, since offsets shift and show rows twice or skip them.
           Its limitation is that it cannot jump to an arbitrary page number, which few interfaces truly need. When the sort
           column is not unique, such as a date, the key must include a tie-breaker: WHERE (day, txn_id) > (?, ?) ORDER BY
           day, txn_id, a row-value comparison supported by SQLite and PostgreSQL.'''),
        H('Fetching only what you need'),
        P('''Every row and column a query returns must be read, converted and, with a client-server database, sent over the
           network. Three habits keep that traffic proportional to what the application actually uses. Select named
           columns rather than SELECT *, which also keeps covering indexes usable and protects code from columns added
           later. Filter and aggregate in SQL rather than in Python: summing 50,000 amounts in the database returns one
           number, while fetching the rows to sum them in a loop transfers 50,000. And when a large result really is
           needed, process it as a stream: iterating over the cursor, or calling fetchmany in chunks, holds a few rows in
           memory at a time, where fetchall builds a list of every row first.'''),
        P('''Connections deserve the same care. Opening a connection to PostgreSQL involves a network handshake,
           authentication and a new server process, which is expensive compared with running a small query. Web applications
           therefore keep a pool of open connections and lend them to requests, through libraries such as SQLAlchemy's
           connection pool or a separate pooler like PgBouncer. A script that opens a new connection for every query, a
           cousin of the N+1 problem, can spend most of its time connecting. SQLite connections are cheap to open, because
           the database is a local file, but reusing one connection for a batch of work is still simpler and faster.'''),
        H('Statistics and the planner'),
        P('''When several indexes could serve a query, the planner estimates how many rows each would produce and chooses the
           cheapest. Without information about the data, it relies on fixed assumptions, for example that an equality
           condition is more selective than a range. ANALYZE gathers statistics into the sqlite_stat1 table, chiefly the
           number of rows and the average number of rows per distinct value of each index, and the planner uses them from
           then on. PostgreSQL runs a similar ANALYZE automatically in the background.'''),
        CODE('python', '''
con.execute("CREATE INDEX idx_txn_kind ON txn (kind)")
con.execute("CREATE INDEX idx_txn_day ON txn (day)")
last_week = "SELECT count(*) FROM txn WHERE kind = 'withdrawal' AND day >= '2026-03-25'"
almost_all = "SELECT count(*) FROM txn WHERE kind = 'withdrawal' AND day >= '2026-01-02'"

def show(q):
    detail = [row[3] for row in con.execute("EXPLAIN QUERY PLAN " + q)]
    with Meter(con) as m:
        count = con.execute(q).fetchone()[0]
    print(detail, count, m.ticks)

show(last_week)
show(almost_all)
con.execute("ANALYZE")
print("after ANALYZE")
show(last_week)
show(almost_all)
for row in con.execute("SELECT idx, stat FROM sqlite_stat1 ORDER BY idx"):
    print(row)
''', result='''
            ['SEARCH txn USING INDEX idx_txn_kind (kind=?)'] 972 631
            ['SEARCH txn USING INDEX idx_txn_kind (kind=?)'] 12303 745
            after ANALYZE
            ['SEARCH txn USING INDEX idx_txn_day (day>?)'] 972 167
            ['SEARCH txn USING INDEX idx_txn_day (day>?)'] 12303 2103
            ('idx_txn_agent_day', '50000 125 2')
            ('idx_txn_day', '50000 556')
            ('idx_txn_kind', '50000 25000')
            ''', run=True, chain=True),
        P('''Before ANALYZE, the planner prefers the equality on kind for both queries. After ANALYZE, it knows that each kind
           value matches about 25,000 rows on average, while each day matches about 556, and switches to the day index. For
           the last week of March, that is a clear improvement, from 631 to 167 work units. For a range covering almost the
           whole quarter, it is a mistake, from 745 to 2,103, because sqlite_stat1 records averages, not how much of the
           table a particular range covers, so the planner still has to guess the fraction a range selects. Builds of SQLite
           compiled with the optional STAT4 feature, and PostgreSQL by default, keep histograms of the data that improve such
           estimates. The lesson is twofold: run ANALYZE, or PRAGMA optimize, after large loads, and still read the plans of
           important queries, because statistics make estimates better, not perfect.'''),
        H('A method for slow queries'),
        LIST(
            'Measure first. Find which queries actually consume time, with logs or tools such as pg_stat_statements in PostgreSQL, instead of guessing.',
            'Read the plan. Look for scans of large tables, temporary sorts and estimates far from the real row counts; PostgreSQL\'s EXPLAIN ANALYZE shows both estimated and actual rows.',
            'Change one thing: add or reorder an index, rewrite a condition as a range, remove an N+1 loop, batch writes.',
            'Measure again with realistic data, and keep the change only if it helps the queries that matter without hurting writes too much.',
            'Record what was done and why, so the next person does not remove an index that protects an important query.',
        ),
        P('''Two further levers come up often. Connection settings: SQLite's write-ahead log, enabled with PRAGMA journal_mode =
           WAL, lets readers continue while a writer commits, which helps applications with concurrent users. And caching: a
           result that is expensive and changes rarely, such as yesterday's district totals, can be stored in a summary
           table refreshed by a scheduled job, the pattern behind materialised views and the data pipelines of the Data
           Platforms course. Both are applied after measuring, not before. Hardware is the last lever: a faster disk or
           more memory helps every query, but it rarely rescues a scan that an index or a rewrite would have
           avoided.'''),
        H('Common mistakes'),
        LIST(
            'Querying inside a loop over rows, sending hundreds of statements where one would do.',
            'Committing after every row in a bulk load.',
            'Paginating deep into large tables with OFFSET.',
            'Never running ANALYZE after loading data, or trusting the planner without reading plans.',
            'Optimising by intuition instead of measuring which queries are slow and why.',
        ),
        EX('ex1', 'Remove an N+1 loop',
           'Replace a query per item with one grouped query.',
           '''The starter code creates the same 2,000-row txn table and computes each agent's number of transactions with one
              query per agent. Replace the loop with a single GROUP BY query that builds the same dictionary counts, then
              print the number of agents, counts[1] and counts[50].''',
           solution='''
counts = dict(con.execute("SELECT agent_id, count(*) FROM txn GROUP BY agent_id"))
print(len(counts), counts[1], counts[50])
''',
           expected='''
            50 40 40
            ''',
           hint='dict() accepts the rows of a two-column query directly.',
           hints=['GROUP BY agent_id returns one row per agent with its count.'],
           checks=['GROUP BY agent_id', 'dict(con.execute('],
           setup=EX_SETUP,
           starter=EX_SETUP + '''
counts = {}
for (agent,) in con.execute("SELECT DISTINCT agent_id FROM txn").fetchall():
    counts[agent] = con.execute("SELECT count(*) FROM txn WHERE agent_id = ?", (agent,)).fetchone()[0]
print(len(counts), counts[1], counts[50])
''',
           explanation='''One statement replaces 51, and the database does the grouping in a single pass.'''),
        EX('ex2', 'Keyset pagination',
           'Fetch pages by remembering the last key.',
           '''Write a function next_page(after_id, size) that returns the next size rows of (txn_id, amount) with txn_id
              greater than after_id, ordered by txn_id. Fetch three pages of two rows starting from after_id = 0, each page
              continuing after the last txn_id of the previous one, and print each page.''',
           solution='''
def next_page(after_id, size):
    return con.execute("SELECT txn_id, amount FROM txn WHERE txn_id > ? ORDER BY txn_id LIMIT ?",
                       (after_id, size)).fetchall()

last = 0
for _ in range(3):
    page = next_page(last, 2)
    print(page)
    last = page[-1][0]
''',
           expected='''
            [(1, 200), (2, 300)]
            [(3, 400), (4, 500)]
            [(5, 600), (6, 700)]
            ''',
           hint='WHERE txn_id > ? ORDER BY txn_id LIMIT ? with parameters (after_id, size).',
           hints=['After printing a page, remember page[-1][0] as the key to continue from.'],
           checks=['txn_id > ?', 'ORDER BY txn_id LIMIT ?'],
           setup=EX_SETUP,
           starter=EX_SETUP + '''
def next_page(after_id, size):
    return con.execute("SELECT txn_id, amount FROM txn ORDER BY txn_id LIMIT ? OFFSET ?", (size, after_id)).fetchall()
''',
           explanation='''Each page starts where the last one ended, so the database seeks directly to it via the primary
              key instead of counting past earlier rows.'''),
        SUMMARY(
            'N+1 loops send one statement per item; replace them with joins, GROUP BY or IN lists.',
            'Each commit forces a durable flush; batch rows into transactions, in bounded chunks for large loads.',
            'Keyset pagination seeks to the last key; OFFSET reads and discards every skipped row.',
            'ANALYZE gives the planner statistics, which improve but do not perfect its estimates.',
            'Measure, read the plan, change one thing and measure again.',
        ),
    ])

LESSONS = [L7, L8]

QUIZ = quiz('db-m4-quiz', 'Module 4 quiz: Performance and indexes', 'db-m4', difficulty='Intermediate', minutes=10, questions=[
    Q('mcq', 'What does SCAN txn in a SQLite query plan mean?',
      ['The query uses an index', 'Every row of txn is read', 'The result is sorted', 'The table is locked'], 1,
      '''A scan reads the whole table; SEARCH means an index or key narrows the rows.''',
      ('sqlite-eqp', 'EXPLAIN QUERY PLAN')),
    Q('scenario', 'An index exists on (agent_id, day). Which query cannot search it?',
      ['WHERE agent_id = 7', "WHERE agent_id = 7 AND day >= '2026-03-01'", "WHERE day = '2026-03-14'", 'WHERE agent_id = 7 ORDER BY day'], 2,
      '''By the leftmost-prefix rule, a composite index is searched from its first column.''',
      ('sqlite-planner', 'Multi-column indexes')),
    Q('find-the-bug', 'There is an index on day, but this query scans. Why?',
      ['count(*) cannot use indexes', 'strftime on the column hides it from the index; use a date range on day', 'The index needs to be UNIQUE', 'Dates cannot be indexed'], 1,
      '''Rewrite as day >= '2026-03-01' AND day < '2026-04-01'.''',
      ('sqlite-index', 'Indexes on expressions'),
      code='''
        SELECT count(*) FROM txn WHERE strftime('%Y-%m', day) = '2026-03';
        ''', lang='sql'),
    Q('mcq', 'What makes an index covering for a query?',
      ['It is UNIQUE', 'It contains every column the query needs, so the table is never read', 'It covers the whole table', 'It is partial'], 1,
      '''The plan then shows USING COVERING INDEX.''',
      ('sqlite-eqp', 'Covering indexes')),
    Q('true-false', 'True or false: adding indexes makes inserts and updates on the table cheaper.',
      ['True', 'False'], 1,
      '''Every index must be updated on writes, and it takes storage.''',
      ('pg-indexes', 'Introduction')),
    Q('scenario', 'A script loops over 400 agents and runs one query per agent against a PostgreSQL server. What is the main cost?',
      ['The GROUP BY', '401 network round trips; one grouped query would need one', 'Too many indexes', 'Integer overflow'], 1,
      '''This is the N+1 pattern; the round trips dominate.''',
      ('ddia', 'Query patterns')),
    Q('mcq', 'Why is committing after each inserted row slow on disk?',
      ['Commits re-create indexes', 'Each commit waits for a durable flush to storage', 'SQLite limits commits per second by design', 'Commits copy the whole table'], 1,
      '''Batching many rows into one transaction pays the flush once.''',
      ('sqlite-transaction', 'Transactions')),
    Q('code-output', 'A table has 50,000 rows with txn_id 1 to 50,000. Which page query does the least work?',
      ['ORDER BY txn_id LIMIT 20 OFFSET 40000', 'WHERE txn_id > 40000 ORDER BY txn_id LIMIT 20', 'Both do the same work', 'Neither returns rows'], 1,
      '''Keyset pagination seeks to the key; OFFSET reads and discards 40,000 rows.''',
      ('sqlite-planner', 'Rowid lookups'),
      code='''
        SELECT txn_id, amount FROM txn ORDER BY txn_id LIMIT 20 OFFSET 40000;
        SELECT txn_id, amount FROM txn WHERE txn_id > 40000 ORDER BY txn_id LIMIT 20;
        ''', lang='sql'),
    Q('mcq', 'What does ANALYZE do in SQLite?',
      ['Rebuilds every index', 'Gathers statistics that the planner uses to choose between plans', 'Checks foreign keys', 'Compresses the database'], 1,
      '''Statistics improve estimates; plans should still be checked.''',
      ('sqlite-planner', 'ANALYZE')),
    Q('multiple-answer', '''Which are good reasons to add an index? (1) A frequent query filters on a column that selects
       few rows (2) A foreign key is used in joins (3) A boolean column is filtered on, selecting half the table (4) A
       query sorts by a column after an equality filter on another''',
      ['1, 2 and 4', '1 and 3', '2 and 3', 'All four'], 0,
      '''Low-selectivity columns gain little from an index on their own.''',
      ('pg-indexes', 'Multicolumn indexes')),
])
