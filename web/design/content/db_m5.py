"""Databases and Data Modeling, module 5: transactions, analytical databases and choosing a store."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, lesson, quiz

M = ('db-m5', 'Transactions and Choosing a Store')

BANK5 = '''
CREATE TABLE account (
    account_id INTEGER PRIMARY KEY,
    owner      TEXT NOT NULL,
    balance    INTEGER NOT NULL CHECK (balance >= 0)
) STRICT;
CREATE TABLE payment (
    payment_id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES account (account_id),
    amount     INTEGER NOT NULL CHECK (amount > 0)
) STRICT;
INSERT INTO account VALUES (10, 'Mariem', 12500), (11, 'Sidi', 3000), (12, 'Vatma', 800);
'''

STAR = '''
CREATE TABLE dim_district (district_key INTEGER PRIMARY KEY, district VARCHAR NOT NULL, wilaya VARCHAR NOT NULL);
INSERT INTO dim_district VALUES (1, 'Ksar', 'Nouakchott-Ouest'), (2, 'Tevragh Zeina', 'Nouakchott-Ouest'),
    (3, 'Arafat', 'Nouakchott-Sud'), (4, 'Riyad', 'Nouakchott-Sud');
CREATE TABLE dim_date AS
    SELECT CAST(d AS DATE) AS date_key, month(d) AS month, quarter(d) AS quarter, dayname(d) AS weekday
    FROM range(TIMESTAMP '2026-01-01', TIMESTAMP '2026-07-01', INTERVAL 1 DAY) AS t(d);
CREATE TABLE fact_txn AS
    SELECT i AS txn_id,
           CAST(DATE '2026-01-01' + CAST((i * 37) % 181 AS INTEGER) AS DATE) AS date_key,
           1 + i % 4 AS district_key,
           CASE WHEN i % 5 = 0 THEN 'withdrawal' ELSE 'deposit' END AS kind,
           100 + (i * 7919) % 20000 AS amount
    FROM range(1, 20001) AS t(i);
'''

DOCS = '''
CREATE TABLE profile (
    client_id INTEGER PRIMARY KEY,
    doc       TEXT NOT NULL CHECK (json_valid(doc))
) STRICT;
INSERT INTO profile VALUES
    (1, '{"name": "Mariem Ba", "phones": ["22123456", "36123456"], "kyc": {"level": 2, "verified_on": "2025-11-03"},
          "devices": [{"os": "android", "app": "4.2"}]}'),
    (2, '{"name": "Sidi Ould Ahmed", "phones": ["46123456"], "kyc": {"level": 1},
          "devices": [{"os": "android", "app": "4.1"}, {"os": "ios", "app": "4.2"}]}'),
    (3, '{"name": "Vatma Mint Ely", "phones": [], "kyc": {"level": 3, "verified_on": "2026-02-10"}, "devices": [],
          "merchant": {"shop": "Boutique Teyarett", "category": "grocery"}}');
'''

DBS = {'bank5': BANK5, 'star': STAR, 'docs': DOCS}

L9 = lesson(
    'db-l9', 'Transactions and Concurrency', 'db-m5',
    objectives=[
        'Explain atomicity, consistency, isolation and durability with concrete failures each one prevents',
        'Group changes into transactions in SQL and Python, and recover from errors with ROLLBACK and savepoints',
        'Recognise concurrency anomalies such as lost updates, and the isolation levels that prevent them',
        'Prevent lost updates with atomic statements, write locks or optimistic version checks',
    ],
    prerequisites=['Lessons 1 to 8 of this course', 'Writing Real Python: exceptions and context managers'],
    references=[
        ('sqlite-transaction', 'BEGIN, COMMIT, ROLLBACK and transaction types'),
        ('sqlite-savepoint', 'SAVEPOINT, RELEASE and ROLLBACK TO'),
        ('sqlite-isolation', 'Isolation in SQLite and WAL mode'),
        ('pg-isolation', 'Transaction isolation levels and phenomena'),
        ('ddia', 'Chapter 7: transactions'),
    ],
    blocks=[
        P('''A transfer of 2,000 ouguiyas from one account to another is two changes: subtract from the source, add to the
           target. If the program crashes between them, or the second change is refused, money has either vanished or been
           created. If two transfers touch the same account at the same moment, one can silently overwrite the other.
           Transactions are the database's answer to both problems. They are the reason banks, mobile-money operators and
           every system that must not lose data rely on relational databases, and understanding them separates code that
           works in a demonstration from code that is safe in production.'''),
        H('ACID'),
        P('''The guarantees of a transaction are summarised by the acronym ACID. Each letter names a different protection,
           and it helps to know what failure each one prevents.'''),
        TABLE(['Property', 'Guarantee', 'Failure it prevents'], [
            ['Atomicity', 'all of the transaction\'s changes happen, or none do', 'half a transfer after an error or crash'],
            ['Consistency', 'constraints hold before and after every transaction', 'a negative balance or an orphaned payment'],
            ['Isolation', 'concurrent transactions do not see each other\'s partial work', 'two transfers overwriting each other'],
            ['Durability', 'once committed, changes survive crashes and power loss', 'a confirmed payment that disappears on restart'],
        ]),
        P('''Consistency is partly the application's job: the database enforces the constraints it has been given, such as
           CHECK (balance >= 0), and the transaction ensures they hold at every commit, but only the application knows that a
           transfer must debit exactly what it credits. Durability is why commits are slow on disk, as the previous module
           measured: the database must know the data is safely stored before reporting success.'''),
        H('A transfer without a transaction'),
        P('''The bank database has three accounts. Vatma has 800 and asks to send 2,000 to Sidi. The program credits Sidi
           first, then debits Vatma, which the CHECK constraint refuses. Running the statements one by one, each committed
           on its own, shows what happens.'''),
        CODE('sql', '''
            UPDATE account SET balance = balance + 2000 WHERE account_id = 11;
            UPDATE account SET balance = balance - 2000 WHERE account_id = 12;
            SELECT account_id, owner, balance FROM account ORDER BY account_id;
            SELECT sum(balance) AS total FROM account;
            ''', result='''
            IntegrityError: CHECK constraint failed: balance >= 0
            account_id | owner | balance
            10 | Mariem | 12500
            11 | Sidi | 5000
            12 | Vatma | 800

            total
            18300
            ''', run=True, db='bank5'),
        P('''The debit was refused, but the credit had already been committed. Sidi gained 2,000 that nobody paid, and the
           bank's total grew from 16,300 to 18,300. Every individual statement respected the constraints; the combination did
           not. Reordering the statements would not fix the problem in general, because any step can fail: the program
           might crash, the network might drop, or the server might restart between the two.'''),
        H('BEGIN, COMMIT and ROLLBACK'),
        P('''BEGIN starts a transaction. Changes made inside it are invisible to other connections and provisional until
           COMMIT makes them permanent, all at once. ROLLBACK discards every change since BEGIN. The application's job is to
           roll back when any step fails.'''),
        CODE('sql', '''
            BEGIN;
            UPDATE account SET balance = balance + 2000 WHERE account_id = 11;
            UPDATE account SET balance = balance - 2000 WHERE account_id = 12;
            ROLLBACK;
            SELECT account_id, owner, balance FROM account ORDER BY account_id;
            SELECT sum(balance) AS total FROM account;
            ''', result='''
            IntegrityError: CHECK constraint failed: balance >= 0
            account_id | owner | balance
            10 | Mariem | 12500
            11 | Sidi | 3000
            12 | Vatma | 800

            total
            16300
            ''', run=True, db='bank5'),
        P('''After the failed debit, ROLLBACK undid the credit as well, and the total is back to 16,300. Note a subtle point:
           in SQLite, a failed statement is undone on its own, but the transaction stays open with the earlier credit still
           in it. If the program had sent COMMIT instead of ROLLBACK, the credit would have been committed. PostgreSQL is
           stricter: after any error, the transaction is marked as failed and refuses every further statement until it is
           rolled back. Either way, the rule for applications is the same: on any error inside a transaction, roll back.'''),
        H('Transactions in Python'),
        P('''Python's sqlite3 connection is a context manager for exactly this purpose: inside with con:, a successful block
           is committed and a block that raises an exception is rolled back, after which the exception continues to the
           caller. A transfer function can then validate as it goes and simply raise when something is wrong.'''),
        CODE('python', '''
import sqlite3

con = sqlite3.connect(":memory:")
con.executescript("""
    CREATE TABLE account (account_id INTEGER PRIMARY KEY, owner TEXT NOT NULL,
                          balance INTEGER NOT NULL CHECK (balance >= 0)) STRICT;
    INSERT INTO account VALUES (10, 'Mariem', 12500), (11, 'Sidi', 3000), (12, 'Vatma', 800);
""")

def transfer(con, source, target, amount):
    """Move amount from source to target completely, or not at all."""
    with con:
        credited = con.execute("UPDATE account SET balance = balance + ? WHERE account_id = ?", (amount, target))
        if credited.rowcount != 1:
            raise ValueError(f"no account {target}")
        con.execute("UPDATE account SET balance = balance - ? WHERE account_id = ?", (amount, source))

transfer(con, 10, 11, 2000)
for source, target, amount in [(12, 11, 2000), (10, 99, 500)]:
    try:
        transfer(con, source, target, amount)
    except (sqlite3.IntegrityError, ValueError) as error:
        print(f"refused {source} -> {target}: {error}")
print(con.execute("SELECT account_id, balance FROM account ORDER BY account_id").fetchall())
print(con.execute("SELECT sum(balance) FROM account").fetchone()[0])
''', result='''
            refused 12 -> 11: CHECK constraint failed: balance >= 0
            refused 10 -> 99: no account 99
            [(10, 10500), (11, 5000), (12, 800)]
            16300
            ''', run=True),
        P('''The first transfer succeeds. The second fails on the CHECK constraint, and the third on the application's own
           rule that the target must exist: an UPDATE matching no rows is not an error in SQL, so the code checks rowcount
           and raises. In both cases the with block rolls back the credit, and the bank's total stays 16,300. The function
           contains no explicit commit or rollback at all, which is the point: the structure of the code guarantees them.'''),
        H('Savepoints'),
        P('''Sometimes a long transaction should survive the failure of one part. A batch of payments, for example, should
           record every valid payment and skip the invalid ones, without starting over. Savepoints are named markers inside a
           transaction: ROLLBACK TO name undoes the changes since the marker while keeping the transaction and the earlier
           work, and RELEASE name forgets the marker once its part succeeded. In the script below, the application would
           issue ROLLBACK TO p2 after seeing the second payment's error.'''),
        CODE('sql', '''
            BEGIN;
            SAVEPOINT p1;
            INSERT INTO payment VALUES (1, 10, 500);
            UPDATE account SET balance = balance - 500 WHERE account_id = 10;
            RELEASE p1;
            SAVEPOINT p2;
            INSERT INTO payment VALUES (2, 12, 1500);
            UPDATE account SET balance = balance - 1500 WHERE account_id = 12;
            ROLLBACK TO p2;
            RELEASE p2;
            SAVEPOINT p3;
            INSERT INTO payment VALUES (3, 11, 700);
            UPDATE account SET balance = balance - 700 WHERE account_id = 11;
            RELEASE p3;
            COMMIT;
            SELECT * FROM payment;
            SELECT account_id, balance FROM account ORDER BY account_id;
            ''', result='''
            IntegrityError: CHECK constraint failed: balance >= 0
            payment_id | account_id | amount
            1 | 10 | 500
            3 | 11 | 700

            account_id | balance
            10 | 12000
            11 | 2300
            12 | 800
            ''', run=True, db='bank5'),
        P('''Payment 2 would overdraw Vatma's account. Rolling back to p2 removed its payment row as well as the failed debit,
           so the payment table never records a payment whose money did not move, while payments 1 and 3 were kept and
           committed together. ORMs use savepoints for nested transactions; SQLAlchemy's begin_nested is one example.'''),
        H('Concurrency and isolation'),
        P('''Isolation concerns transactions running at the same time on different connections, as in any web application
           with several users. Perfect isolation, called serializability, means the result is the same as if the
           transactions had run one after another in some order. It is expensive, so the SQL standard defines weaker
           isolation levels that allow certain anomalies in exchange for more concurrency.'''),
        TABLE(['Anomaly', 'What happens', 'Prevented from'], [
            ['dirty read', 'reading another transaction\'s uncommitted changes', 'read committed'],
            ['non-repeatable read', 'reading the same row twice and getting different values', 'repeatable read'],
            ['phantom read', 'rerunning a query and getting new rows that match', 'serializable in the standard'],
            ['lost update', 'two read-modify-write cycles, the second overwriting the first', 'depends on the system; see below'],
        ]),
        P('''PostgreSQL defaults to read committed, where each statement sees data committed before it began, and offers
           repeatable read and serializable. SQLite allows only one writer at a time, which makes its transactions
           serializable, and in its write-ahead log mode readers keep a consistent snapshot while a writer works. None of this
           protects application code that reads a value, computes in Python, and writes the result back, as the next example
           shows.'''),
        H('The lost update'),
        P('''Two cashiers credit the same account at almost the same moment: one deposit of 500, one of 2,000. Each program
           reads the balance, adds its amount and writes the sum back. The example uses two connections to the same database
           file and interleaves their steps in the unlucky order, which in production happens by chance under load.'''),
        CODE('python', '''
import os
import sqlite3
import tempfile

path = os.path.join(tempfile.mkdtemp(), "bank.db")
with sqlite3.connect(path) as setup:
    setup.execute("CREATE TABLE account (account_id INTEGER PRIMARY KEY, "
                  "balance INTEGER NOT NULL CHECK (balance >= 0), version INTEGER NOT NULL DEFAULT 0)")
    setup.execute("INSERT INTO account (account_id, balance) VALUES (1, 10000)")
setup.close()

a = sqlite3.connect(path, timeout=0, autocommit=True)
b = sqlite3.connect(path, timeout=0, autocommit=True)

def balance(con):
    return con.execute("SELECT balance FROM account WHERE account_id = 1").fetchone()[0]

seen_by_a = balance(a)
seen_by_b = balance(b)
a.execute("UPDATE account SET balance = ? WHERE account_id = 1", (seen_by_a + 500,))
b.execute("UPDATE account SET balance = ? WHERE account_id = 1", (seen_by_b + 2000,))
print("after two deposits:", balance(a))
''', result='''
            after two deposits: 12000
            ''', run=True, chain=True),
        P('''The balance should be 12,500. Both programs read 10,000; the first wrote 10,500, and the second, unaware, wrote
           12,000 over it. The 500 deposit is lost, with no error anywhere. With autocommit=True, each statement here is its
           own transaction, so isolation could not help: the bug lies in the gap between reading and writing, in Python.'''),
        H('Three ways to prevent lost updates'),
        P('''The simplest fix is to let the database do the arithmetic in one statement, balance = balance + 500, which reads
           and writes atomically. When the computation cannot be written in SQL, the program can take the write lock before
           reading: in SQLite, BEGIN IMMEDIATE acquires it at once, so a second writer is refused or waits, rather than
           reading a value that is about to change. PostgreSQL offers SELECT ... FOR UPDATE, which locks the selected rows
           until the transaction ends.'''),
        CODE('python', '''
a.execute("UPDATE account SET balance = 10000 WHERE account_id = 1")
a.execute("UPDATE account SET balance = balance + 500 WHERE account_id = 1")
b.execute("UPDATE account SET balance = balance + 2000 WHERE account_id = 1")
print("atomic updates:", balance(a))

a.execute("UPDATE account SET balance = 10000 WHERE account_id = 1")
a.execute("BEGIN IMMEDIATE")
seen_by_a = balance(a)
try:
    b.execute("BEGIN IMMEDIATE")
except sqlite3.OperationalError as error:
    print("second writer:", error)
a.execute("UPDATE account SET balance = ? WHERE account_id = 1", (seen_by_a + 500,))
a.execute("COMMIT")
print("after locked update:", balance(a))
''', result='''
            atomic updates: 12500
            second writer: database is locked
            after locked update: 10500
            ''', run=True, chain=True),
        P('''With atomic statements, both deposits count. With BEGIN IMMEDIATE, the second writer is told immediately that
           the database is locked, because the example set timeout=0; with the default timeout of five seconds, it would wait
           for the first transaction to finish and then proceed with fresh data. Locks must be held briefly: a transaction
           that waits for a user to click something while holding a lock blocks everyone else.'''),
        P('''The third approach, optimistic concurrency control, takes no lock at all. Each row carries a version number. A
           program reads the row with its version, computes, and writes back only if the version is unchanged, incrementing
           it at the same time. If another program got there first, the UPDATE matches no rows, and the program knows to
           re-read and retry. Web applications favour this pattern because a user may keep a form open for minutes, far too
           long to hold a lock.'''),
        CODE('python', '''
a.execute("UPDATE account SET balance = 10000, version = 0 WHERE account_id = 1")
read_a = a.execute("SELECT balance, version FROM account WHERE account_id = 1").fetchone()
read_b = b.execute("SELECT balance, version FROM account WHERE account_id = 1").fetchone()

def save(con, new_balance, expected_version):
    cur = con.execute("UPDATE account SET balance = ?, version = version + 1 "
                      "WHERE account_id = 1 AND version = ?", (new_balance, expected_version))
    return cur.rowcount == 1

print("A saved:", save(a, read_a[0] + 500, read_a[1]))
print("B saved:", save(b, read_b[0] + 2000, read_b[1]))
fresh = b.execute("SELECT balance, version FROM account WHERE account_id = 1").fetchone()
print("B retried:", save(b, fresh[0] + 2000, fresh[1]))
print(a.execute("SELECT balance, version FROM account WHERE account_id = 1").fetchone())
''', result='''
            A saved: True
            B saved: False
            B retried: True
            (12500, 2)
            ''', run=True, chain=True),
        P('''B's first attempt fails because A changed the version from 0 to 1; B re-reads, retries and succeeds. Both deposits
           count, and the version records that the row was changed twice, which also makes the history of edits
           auditable. The retry loop is the price of not locking, worth
           paying when conflicts are rare.'''),
        WARN('''Two transactions that each hold a lock the other needs wait for each other forever, a deadlock. PostgreSQL
           detects deadlocks and aborts one of the transactions with an error, which the application should retry. Keeping
           transactions short and touching rows in a consistent order, for example by ascending account_id, makes deadlocks
           rare. Retrying is safe only if the transaction can be repeated from the start, which is another reason to keep
           side effects such as sending messages outside it.'''),
        H('Common mistakes'),
        LIST(
            'Running multi-step changes without a transaction, so a failure leaves half the work done.',
            'Committing after an error inside a transaction instead of rolling back.',
            'Read-modify-write in application code without an atomic statement, lock or version check.',
            'Holding transactions open while waiting for users or slow network calls.',
            'Ignoring rowcount, so updates that matched nothing pass silently.',
        ),
        EX('ex1', 'Write a safe transfer in SQL',
           'Group two updates into one transaction.',
           '''In the bank5 database, transfer 4,000 from Mariem (account 10) to Vatma (account 12) inside a transaction that
              commits, then select account_id and balance for all accounts ordered by account_id, followed by the total of
              all balances as total.''',
           solution='''
            BEGIN;
            UPDATE account SET balance = balance - 4000 WHERE account_id = 10;
            UPDATE account SET balance = balance + 4000 WHERE account_id = 12;
            COMMIT;
            SELECT account_id, balance FROM account ORDER BY account_id;
            SELECT sum(balance) AS total FROM account;
            ''',
           expected='''
            account_id | balance
            10 | 8500
            11 | 3000
            12 | 4800

            total
            16300
            ''',
           hint='BEGIN; two UPDATE statements; COMMIT;',
           hints=['The total must be unchanged by a transfer: 16,300.'],
           checks=['BEGIN', 'COMMIT', 'balance - 4000', 'balance + 4000'],
           lang='sql', db='bank5',
           starter='''
            SELECT account_id, balance FROM account ORDER BY account_id;
            ''',
           explanation='''Both updates commit together. Had either failed, a ROLLBACK would have left both accounts
              untouched.'''),
        EX('ex2', 'Optimistic update',
           'Detect a concurrent change with a version column.',
           '''Write a function save(con, account_id, new_balance, expected_version) that updates the balance and increments
              version only when the stored version equals expected_version, returning True if a row was updated and False
              otherwise. The starter creates an in-memory account 1 with balance 1000 and version 0. Call save(con, 1, 1500,
              0), then save(con, 1, 1800, 0) to simulate a stale write, print both results, then print the stored balance and
              version.''',
           solution='''
def save(con, account_id, new_balance, expected_version):
    cur = con.execute("UPDATE account SET balance = ?, version = version + 1 WHERE account_id = ? AND version = ?",
                      (new_balance, account_id, expected_version))
    return cur.rowcount == 1

print(save(con, 1, 1500, 0), save(con, 1, 1800, 0))
print(con.execute("SELECT balance, version FROM account WHERE account_id = 1").fetchone())
''',
           expected='''
            True False
            (1500, 1)
            ''',
           hint='Put AND version = ? in the WHERE clause and increment version in the SET clause.',
           hints=['cursor.rowcount tells you how many rows the UPDATE changed.'],
           checks=['version = version + 1', 'AND version = ?', 'rowcount'],
           setup='''
import sqlite3
con = sqlite3.connect(":memory:", autocommit=True)
con.execute("CREATE TABLE account (account_id INTEGER PRIMARY KEY, balance INTEGER NOT NULL, version INTEGER NOT NULL)")
con.execute("INSERT INTO account VALUES (1, 1000, 0)")
''',
           starter='''
import sqlite3
con = sqlite3.connect(":memory:", autocommit=True)
con.execute("CREATE TABLE account (account_id INTEGER PRIMARY KEY, balance INTEGER NOT NULL, version INTEGER NOT NULL)")
con.execute("INSERT INTO account VALUES (1, 1000, 0)")

def save(con, account_id, new_balance, expected_version):
    ...
''',
           explanation='''The second call carries the stale version 0, so its WHERE clause matches nothing and the 1,500
              written by the first call is preserved.'''),
        SUMMARY(
            'ACID: changes happen completely or not at all, constraints hold, transactions are isolated, commits are durable.',
            'Wrap multi-step changes in BEGIN and COMMIT, and roll back on any error; in Python, use with con:.',
            'Savepoints undo part of a transaction while keeping the rest.',
            'Isolation levels trade anomalies for concurrency; read-modify-write in application code can still lose updates.',
            'Prevent lost updates with atomic SQL, write locks (BEGIN IMMEDIATE, SELECT ... FOR UPDATE) or version checks.',
        ),
    ])

L10 = lesson(
    'db-l10', 'Analytical Databases: OLTP, OLAP and DuckDB', 'db-m5',
    objectives=[
        'Distinguish transactional (OLTP) from analytical (OLAP) workloads and the systems built for each',
        'Explain why column-oriented storage and compression make aggregations fast',
        'Query CSV and Parquet files directly with DuckDB, and convert between them',
        'Write analytical queries on a star schema with ROLLUP, PIVOT and QUALIFY',
    ],
    prerequisites=['Lessons 1 to 9 of this course'],
    references=[
        ('duckdb-sql-intro', 'SQL introduction'),
        ('duckdb-csv', 'Reading CSV files'),
        ('duckdb-parquet', 'Reading and writing Parquet files'),
        ('duckdb-grouping-sets', 'GROUPING SETS, ROLLUP and CUBE'),
        ('parquet-docs', 'File format overview'),
        ('kimball-techniques', 'Star schemas'),
    ],
    blocks=[
        P('''The databases in this course so far serve applications: a mobile-money app records each transaction as it happens,
           looks up one customer's balance, updates one account. A regional manager asks different questions: total
           deposits per district per month for the last two years, the share of withdrawals by weekday, the growth of each
           agent. The first kind of work is online transaction processing, OLTP; the second is online analytical processing,
           OLAP. They stress a database in opposite ways, and modern data platforms use different systems for each, joined
           by the pipelines of the Building Data Pipelines and Data Platforms courses.'''),
        TABLE(['', 'OLTP', 'OLAP'], [
            ['typical query', 'read or change a few rows by key', 'aggregate millions of rows over a few columns'],
            ['writes', 'many small, concurrent transactions', 'large batch loads, rarely updates'],
            ['users', 'applications serving customers', 'analysts, dashboards, data scientists'],
            ['schema', 'normalised, third normal form', 'star schemas, wide denormalised tables'],
            ['storage layout', 'row-oriented', 'column-oriented, compressed'],
            ['examples', 'PostgreSQL, MySQL, SQLite', 'DuckDB, ClickHouse, BigQuery, Snowflake, Redshift'],
        ]),
        H('Rows versus columns'),
        P('''A row-oriented database stores each row's values together: transaction 1's day, district, agent, kind and
           amount, then transaction 2's, and so on. Fetching or updating one transaction reads one place, ideal for OLTP. But
           summing amounts by district needs only two of six columns, and a row store must still read every byte of every
           row. A column-oriented database stores each column contiguously: all the days, then all the districts, then all
           the amounts. An aggregation reads only the columns it uses. Values in one column are similar, so they compress
           well: a district column with six distinct names becomes a short dictionary and small codes. And the engine can
           process a column in batches of thousands of values with tight loops that modern processors execute very
           efficiently, a technique called vectorised execution. The cost is that inserting or updating one row touches
           every column file, which is why column stores prefer batch loads.'''),
        H('DuckDB: an analytical database in a library'),
        P('''DuckDB is a column-oriented analytical database that runs inside the calling program, like SQLite, with no server
           to install or pay for. It speaks a rich SQL dialect close to PostgreSQL's and reads CSV and Parquet files directly,
           which makes it the analytical counterpart of SQLite for local work, notebooks and pipelines. The example generates
           200,000 synthetic transactions from six districts of Nouakchott over the first half of 2026, writes them to a CSV
           file, and queries the file without loading it into a table first.'''),
        CODE('python', '''
import csv
import os
import random
import tempfile
from datetime import date, timedelta

import duckdb

random.seed(3)
folder = tempfile.mkdtemp()
csv_path = os.path.join(folder, "txn.csv")
districts = ["Ksar", "Arafat", "Riyad", "Teyarett", "Sebkha", "Toujounine"]
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["txn_id", "day", "district", "agent_id", "kind", "amount"])
    for i in range(1, 200001):
        writer.writerow([i, (date(2026, 1, 1) + timedelta(days=random.randrange(181))).isoformat(),
                         random.choice(districts), random.randint(1, 600),
                         random.choice(["deposit", "deposit", "withdrawal", "transfer"]), random.randint(100, 50000)])

con = duckdb.connect()
for name, column_type, *_ in con.execute(f"DESCRIBE SELECT * FROM '{csv_path}'").fetchall():
    print(f"{name:9} {column_type}")
print(con.execute(f"SELECT count(*), sum(amount), min(day), max(day) FROM '{csv_path}'").fetchone())
''', result='''
            txn_id    BIGINT
            day       DATE
            district  VARCHAR
            agent_id  BIGINT
            kind      VARCHAR
            amount    BIGINT
            (200000, 5007034045, datetime.date(2026, 1, 1), datetime.date(2026, 6, 30))
            ''', run=True, chain=True),
        P('''DuckDB sampled the file and detected each column's type, including the dates. A file path in the FROM clause is
           read as a table. Detection is convenient for exploration; in pipelines, state the expected column types
           explicitly with read_csv and its columns parameter, so that a malformed file fails loudly instead of being read
           with different types.'''),
        H('Parquet'),
        P('''CSV is text: every number is stored as characters, every query must parse the whole file, and nothing records the
           types. Parquet, the standard columnar file format of the data world, stores typed, compressed columns in row
           groups, with statistics such as each column's minimum and maximum per group. A query reading Parquet can skip
           columns it does not need and skip row groups whose statistics rule them out, called projection and filter
           pushdown. Converting is one statement in DuckDB.'''),
        CODE('python', '''
parquet_path = os.path.join(folder, "txn.parquet")
con.execute(f"COPY (SELECT * FROM '{csv_path}') TO '{parquet_path}' (FORMAT parquet)")
print(f"CSV:     {os.path.getsize(csv_path):>9,} bytes")
print(f"Parquet: {os.path.getsize(parquet_path):>9,} bytes")
print(con.execute(f"SELECT month(day) AS month, count(*) AS n FROM '{parquet_path}' GROUP BY month ORDER BY month").fetchall())
''', result='''
            CSV:     8,909,034 bytes
            Parquet: 2,235,240 bytes
            [(1, 34073), (2, 31001), (3, 34327), (4, 33070), (5, 34201), (6, 33328)]
            ''', run=True, chain=True),
        P('''The Parquet file is a quarter of the CSV's size, with the column types preserved, and the monthly counts come from
           reading just the day column. February has fewer transactions simply because it has fewer days. These sizes come
           from DuckDB 2.0's default Parquet settings; other writers and compression settings give somewhat different
           sizes.'''),
        H('Partitioned datasets'),
        P('''Large analytical datasets are rarely one file. They are split into folders by a column that queries often filter
           on, such as date or region, with the value in the folder name: district=Arafat/, district=Ksar/. This layout,
           called Hive-style partitioning after the system that popularised it, lets a query that filters on the partition
           column skip whole folders without opening them. DuckDB writes and reads it directly.'''),
        CODE('python', '''
partitioned = os.path.join(folder, "txn_by_district")
con.execute(f"COPY (SELECT * FROM '{parquet_path}') TO '{partitioned}' (FORMAT parquet, PARTITION_BY (district))")
for root, _, files in sorted(os.walk(partitioned)):
    for name in sorted(files):
        print(os.path.relpath(os.path.join(root, name), partitioned).replace(os.sep, "/"))
print(con.execute(f"SELECT count(*), sum(amount) FROM read_parquet('{partitioned}/*/*.parquet', hive_partitioning = true) "
                  "WHERE district = 'Arafat'").fetchone())
''', result='''
            district=Arafat/data_0.parquet
            district=Ksar/data_0.parquet
            district=Riyad/data_0.parquet
            district=Sebkha/data_0.parquet
            district=Teyarett/data_0.parquet
            district=Toujounine/data_0.parquet
            (33732, 845729391)
            ''', run=True, chain=True),
        P('''Each district's transactions went to its own folder, and the district column itself is recovered from the folder
           names when reading. A query for Arafat needs only the Arafat folder, whose 33,732 transactions match the Arafat
           count of the unpartitioned file. Data lakes and lakehouses organise tables of
           billions of rows this way, typically partitioned by date, and table formats such as Delta Lake and Apache Iceberg,
           covered in the Data Platforms course, add transactions and schema evolution on top of such Parquet files. Choose
           partition columns with care: too many small partitions, for example by customer, produce thousands of tiny files
           that are slower to query than a few large ones.'''),
        H('Designing analytical tables'),
        P('''Star schemas follow a few design rules that are worth knowing before building one. The first is the grain: a
           precise statement of what one fact row represents, such as one transaction, or one agent's totals for one day.
           Every measure in the fact table must be true at that grain, and mixing grains in one table, for example daily
           rows and monthly adjustment rows, is a reliable source of double counting. The second concerns measures.
           Additive measures, such as amounts and counts, can be summed along every dimension. Semi-additive measures, such
           as account balances, can be summed across accounts but not over time: the balance for March is the balance on 31
           March, not the sum of thirty-one daily balances. Ratios, such as an average ticket size, are non-additive and must
           be recomputed from their components rather than summed or averaged.'''),
        TABLE(['Measure', 'Kind', 'Correct aggregation over time'], [
            ['transaction amount', 'additive', 'sum'],
            ['number of transactions', 'additive', 'sum'],
            ['account balance', 'semi-additive', 'last value of the period'],
            ['average amount per transaction', 'non-additive', 'total amount divided by total count'],
        ]),
        P('''Dimensions change too: an agent moves from Ksar to Arafat, a district is renamed. Overwriting the dimension row,
           called a type 1 change, rewrites history, so last year's totals would suddenly appear under Arafat. Adding a new
           row with validity dates and a new surrogate key, a type 2 change, keeps history: old facts keep pointing to the
           old row. Choosing per attribute between the two is part of dimensional design, and tools such as dbt provide
           snapshots that implement type 2 changes automatically.'''),
        H('A star schema in DuckDB'),
        P('''The second database of this lesson is a small star schema, built directly in DuckDB: a fact table of 20,000
           transactions with foreign keys to a district dimension and a date dimension. The date dimension, one row per day
           with its month, quarter and weekday, is generated by DuckDB's range function, a common technique in warehouses so
           that every report shares one definition of the calendar. The data is synthetic and generated by formulas, so the
           totals are evenly spread; the queries, not the figures, are the point.'''),
        CODE('sql', '''
            SELECT d.wilaya, d.district, sum(f.amount) AS total
            FROM fact_txn AS f
            JOIN dim_district AS d USING (district_key)
            JOIN dim_date AS t USING (date_key)
            WHERE t.quarter = 2
            GROUP BY ROLLUP (d.wilaya, d.district)
            ORDER BY d.wilaya NULLS LAST, d.district NULLS LAST;
            ''', result='''
            wilaya | district | total
            Nouakchott-Ouest | Ksar | 25436324
            Nouakchott-Ouest | Tevragh Zeina | 25409334
            Nouakchott-Ouest | NULL | 50845658
            Nouakchott-Sud | Arafat | 25367368
            Nouakchott-Sud | Riyad | 25352177
            Nouakchott-Sud | NULL | 50719545
            NULL | NULL | 101565203
            ''', run=True, db='star', engine='duckdb'),
        P('''GROUP BY ROLLUP (wilaya, district) computes the groups (wilaya, district), then (wilaya) alone, then the grand
           total, in one pass. Subtotal rows show NULL in the rolled-up columns; when a real NULL could also occur, the
           GROUPING() function tells them apart. GROUPING SETS lists arbitrary combinations, and CUBE computes all of them.
           PostgreSQL supports the same syntax.'''),
        H('PIVOT and QUALIFY'),
        P('''DuckDB adds conveniences for analytical work. PIVOT turns the values of a column into columns, the reshaping done
           with CASE in module 3, without listing the values by hand. QUALIFY filters on window functions directly, removing
           the CTE that top-N-per-group queries otherwise need.'''),
        CODE('sql', '''
            PIVOT (
                SELECT d.district, t.quarter, f.amount
                FROM fact_txn AS f
                JOIN dim_district AS d USING (district_key)
                JOIN dim_date AS t USING (date_key)
            ) ON quarter USING sum(amount)
            ORDER BY district;

            SELECT t.month, d.district, sum(f.amount) AS total
            FROM fact_txn AS f
            JOIN dim_district AS d USING (district_key)
            JOIN dim_date AS t USING (date_key)
            GROUP BY t.month, d.district
            QUALIFY row_number() OVER (PARTITION BY t.month ORDER BY total DESC) = 1
            ORDER BY t.month;
            ''', result='''
            district | 1 | 2
            Arafat | 25132632 | 25367368
            Ksar | 25053676 | 25436324
            Riyad | 25142823 | 25352177
            Tevragh Zeina | 25095666 | 25409334

            month | district | total
            1 | Riyad | 8615805
            2 | Arafat | 7928458
            3 | Tevragh Zeina | 8622575
            4 | Tevragh Zeina | 8352594
            5 | Tevragh Zeina | 8633616
            6 | Ksar | 8463492
            ''', run=True, db='star', engine='duckdb'),
        P('''The pivot produced one column per quarter, named after the quarter values. The second query keeps each month's
           leading district: QUALIFY is evaluated after the window function, which is exactly what WHERE could not do in
           lesson 5. These extensions are not standard SQL, so queries meant to run on several systems should keep to the
           portable forms.'''),
        H('Comparing engines yourself'),
        P('''How much faster is a column store for aggregations? It depends on the data, the query and the hardware, so the
           honest answer is to measure. The script below loads the same synthetic transactions into SQLite and DuckDB and
           times one grouped aggregation in each. Run it locally; no fixed output is shown because timings vary between
           machines and runs.'''),
        CODE('python', '''
# Run locally: timings depend on your machine, so no fixed output is shown.
import random
import sqlite3
import time

import duckdb

random.seed(3)
rows = [(i, random.choice(["Ksar", "Arafat", "Riyad"]), random.randint(100, 50000)) for i in range(2_000_000)]
query = "SELECT district, count(*), sum(amount) FROM txn GROUP BY district ORDER BY district"

lite = sqlite3.connect(":memory:")
lite.execute("CREATE TABLE txn (txn_id INTEGER, district TEXT, amount INTEGER)")
lite.executemany("INSERT INTO txn VALUES (?, ?, ?)", rows)

duck = duckdb.connect()
duck.execute("CREATE TABLE txn (txn_id INTEGER, district VARCHAR, amount INTEGER)")
duck.executemany("INSERT INTO txn VALUES (?, ?, ?)", rows[:1000])   # executemany is slow in DuckDB...
duck.execute("DELETE FROM txn")
import pandas as pd                                                  # ...so load through a DataFrame instead
frame = pd.DataFrame(rows, columns=["txn_id", "district", "amount"])
duck.execute("INSERT INTO txn SELECT * FROM frame")

for name, con in [("SQLite", lite), ("DuckDB", duck)]:
    start = time.perf_counter()
    result = con.execute(query).fetchall()
    print(f"{name}: {time.perf_counter() - start:.3f} s", result[0])
'''),
        P('''The script also illustrates the write side of the trade-off: inserting row by row is slow in DuckDB, which is
           built for bulk loads from files and data frames, while SQLite handles it well. Choosing an engine means matching
           its strengths to the workload, not declaring one faster in general.'''),
        H('Where analytical databases fit'),
        P('''In a typical platform, transactional databases record events as they happen; pipelines extract their data on a
           schedule, transform it into star schemas or wide tables and load it into an analytical store, where dashboards and
           analysts query it. At small and medium scale, DuckDB on Parquet files is free and remarkably capable. At larger
           scale, organisations use distributed warehouses and lakehouses that store Parquet-based tables on cloud object
           storage; the Data Platforms course covers them, and every skill in this lesson transfers. This course needs no
           paid service: SQLite, DuckDB and Parquet files run on any laptop.'''),
        H('Common mistakes'),
        LIST(
            'Running heavy analytical queries on the production transactional database, slowing it for customers.',
            'Using a column store for many small, concurrent updates.',
            'Relying on automatic type detection for CSV files in production pipelines.',
            'Keeping analytical data as CSV when Parquet would be smaller, typed and faster to query.',
            'Using non-standard SQL extensions in queries that must run on several systems.',
        ),
        EX('ex1', 'Subtotals with ROLLUP',
           'Compute totals with subtotals in one query.',
           '''In the star database (DuckDB), compute the total amount per wilaya and kind for the first quarter, with a
              subtotal per wilaya and a grand total, using GROUP BY ROLLUP (d.wilaya, f.kind). Order by wilaya and kind with
              NULLS LAST.''',
           solution='''
            SELECT d.wilaya, f.kind, sum(f.amount) AS total
            FROM fact_txn AS f
            JOIN dim_district AS d USING (district_key)
            JOIN dim_date AS t USING (date_key)
            WHERE t.quarter = 1
            GROUP BY ROLLUP (d.wilaya, f.kind)
            ORDER BY d.wilaya NULLS LAST, f.kind NULLS LAST;
            ''',
           expected='''
            wilaya | kind | total
            Nouakchott-Ouest | deposit | 40008197
            Nouakchott-Ouest | withdrawal | 10141145
            Nouakchott-Ouest | NULL | 50149342
            Nouakchott-Sud | deposit | 40148595
            Nouakchott-Sud | withdrawal | 10126860
            Nouakchott-Sud | NULL | 50275455
            NULL | NULL | 100424797
            ''',
           hint='GROUP BY ROLLUP (d.wilaya, f.kind) adds the subtotal and grand total rows.',
           hints=['Filter the quarter in WHERE through the date dimension.'],
           checks=['ROLLUP (d.wilaya, f.kind)', 't.quarter = 1'],
           lang='sql', db='star', engine='duckdb',
           starter='''
            SELECT d.wilaya, f.kind, sum(f.amount) AS total
            FROM fact_txn AS f
            JOIN dim_district AS d USING (district_key)
            GROUP BY d.wilaya, f.kind;
            ''',
           explanation='''ROLLUP produces the detailed groups, one subtotal row per wilaya with kind NULL, and a final row
              with both NULL.'''),
        EX('ex2', 'Top month per district with QUALIFY',
           'Filter on a window function directly.',
           '''In the star database, find for each district the month with the largest total of withdrawals, returning
              district, month and total, using QUALIFY with row_number(). Order by district.''',
           solution='''
            SELECT d.district, t.month, sum(f.amount) AS total
            FROM fact_txn AS f
            JOIN dim_district AS d USING (district_key)
            JOIN dim_date AS t USING (date_key)
            WHERE f.kind = 'withdrawal'
            GROUP BY d.district, t.month
            QUALIFY row_number() OVER (PARTITION BY d.district ORDER BY total DESC) = 1
            ORDER BY d.district;
            ''',
           expected='''
            district | month | total
            Arafat | 3 | 1754030
            Ksar | 3 | 1767680
            Riyad | 3 | 1778320
            Tevragh Zeina | 3 | 1757845
            ''',
           hint='Group by district and month, then QUALIFY row_number() OVER (PARTITION BY d.district ORDER BY total DESC) = 1.',
           hints=["Filter kind = 'withdrawal' in WHERE, before grouping."],
           checks=['QUALIFY row_number() OVER (PARTITION BY d.district', "f.kind = 'withdrawal'"],
           lang='sql', db='star', engine='duckdb',
           starter='''
            SELECT d.district, t.month, sum(f.amount) AS total
            FROM fact_txn AS f
            JOIN dim_district AS d USING (district_key)
            JOIN dim_date AS t USING (date_key)
            GROUP BY d.district, t.month;
            ''',
           explanation='''QUALIFY keeps the first-ranked month in each district partition without a CTE. March leads
              everywhere in this synthetic data because it has 31 days; with real data, comparing totals across months of
              different lengths would call for daily averages instead.'''),
        SUMMARY(
            'OLTP serves many small transactions; OLAP aggregates large volumes; they need different storage designs.',
            'Column stores read only the needed columns, compress well and process data in vectorised batches.',
            'DuckDB is an in-process analytical database that queries CSV and Parquet files directly.',
            'Parquet stores typed, compressed columns with statistics, enabling projection and filter pushdown.',
            'ROLLUP, GROUPING SETS, PIVOT and QUALIFY make analytical queries on star schemas concise.',
        ),
    ])

L11 = lesson(
    'db-l11', 'Beyond Relational: NoSQL and Choosing a Store', 'db-m5',
    objectives=[
        'Describe document, key-value, wide-column, graph, search and vector stores and the workloads each suits',
        'Model documents with embedding and referencing, and query JSON inside a relational database',
        'Explain replication, partitioning and the consistency trade-offs of distributed databases',
        'Choose a storage technology for a workload and justify the choice',
    ],
    prerequisites=['Lessons 1 to 10 of this course'],
    references=[
        ('sqlite-json', 'JSON functions and operators'),
        ('pg-json', 'JSON types in PostgreSQL'),
        ('mongodb-modeling', 'Data modeling: embedding and references'),
        ('redis-types', 'Redis data types'),
        ('ddia', 'Chapters 2, 5, 6 and 9: data models, replication, partitioning and consistency'),
    ],
    blocks=[
        P('''Relational databases are the right default for most applications, and the skills of this course carry over to
           nearly every data system. But they are not the only kind. NoSQL, a loose label meaning roughly "not only SQL",
           covers families of databases designed around other data models or other priorities: flexible documents, extreme
           write volumes, single-digit-millisecond lookups, relationships many levels deep. This lesson surveys them, shows
           the document model in practice with the JSON support built into SQLite, and ends with a method for choosing a
           store. The non-relational systems themselves are not installed in this course; where their syntax is shown, it is
           labelled as not executed.'''),
        H('The families'),
        TABLE(['Family', 'Data model', 'Strengths', 'Examples'], [
            ['document', 'JSON-like documents, nested', 'flexible schemas, whole-object reads', 'MongoDB, Couchbase'],
            ['key-value', 'a value per key', 'very fast lookups, caching, sessions', 'Redis, Valkey, DynamoDB'],
            ['wide-column', 'rows of many sparse columns, partitioned', 'huge write volumes across many servers', 'Cassandra, ScyllaDB'],
            ['graph', 'nodes and relationships', 'deep relationship queries, networks', 'Neo4j, Memgraph'],
            ['search engine', 'inverted indexes over text', 'full-text search, relevance ranking', 'OpenSearch, Elasticsearch'],
            ['time series', 'timestamped measurements', 'high-rate ingestion, time windows', 'TimescaleDB, InfluxDB'],
            ['vector', 'embedding vectors', 'similarity search for AI applications', 'pgvector, Qdrant, Milvus'],
        ]),
        P('''The boundaries blur. PostgreSQL stores and indexes JSON documents, runs full-text search, and with extensions
           handles time series and vector similarity. Many document databases now support transactions and joins. The
           question is less "SQL or NoSQL" than which data model and which guarantees a workload needs, and whether one
           well-understood system can provide them before adding another.'''),
        H('Documents'),
        P('''A document database stores each record as a self-contained document, typically JSON, with nested objects and
           arrays. A customer profile in a mobile-money app is a natural document: a name, a list of phone numbers, a KYC
           section that grows as identity checks are completed, a list of devices, and for merchants an extra shop section.
           Different customers have different fields, and the application reads the whole profile at once. SQLite's JSON
           functions let us work with such documents directly; the profile table stores one JSON document per client, with a
           CHECK that the text is valid JSON.'''),
        CODE('sql', '''
            SELECT client_id,
                   doc ->> '$.name' AS name,
                   doc ->> '$.kyc.level' AS kyc_level,
                   doc ->> '$.kyc.verified_on' AS verified_on,
                   json_array_length(doc, '$.phones') AS phones
            FROM profile
            ORDER BY client_id;
            ''', result='''
            client_id | name | kyc_level | verified_on | phones
            1 | Mariem Ba | 2 | 2025-11-03 | 2
            2 | Sidi Ould Ahmed | 1 | NULL | 1
            3 | Vatma Mint Ely | 3 | 2026-02-10 | 0
            ''', run=True, db='docs'),
        P('''The ->> operator extracts a value from a JSON document by path, returning SQL text, numbers or NULL; $ is the
           document's root and dots descend into nested objects. Sidi has no verification date yet, and the missing field
           simply comes back as NULL. That flexibility is the document model's appeal and its risk: nothing stops one
           program writing verified_on and another verifiedOn, and the database will not notice. Documents shift schema
           enforcement from the database to the application, unless validation rules are added.'''),
        H('Arrays inside documents'),
        P('''Nested arrays are queried by expanding them into rows. In SQLite, the table-valued function json_each turns an
           array into one row per element, which can then be joined, filtered and grouped like any table. Document
           databases provide the same operation, called unwind in MongoDB's aggregation pipeline.'''),
        CODE('sql', '''
            SELECT dev.value ->> '$.os' AS os, count(*) AS devices
            FROM profile, json_each(profile.doc, '$.devices') AS dev
            GROUP BY os
            ORDER BY os;

            SELECT client_id, doc ->> '$.merchant.shop' AS shop
            FROM profile
            WHERE doc ->> '$.merchant.category' = 'grocery';

            INSERT INTO profile VALUES (4, '{"name": "broken"');
            ''', result='''
            os | devices
            android | 2
            ios | 1

            client_id | shop
            3 | Boutique Teyarett
            IntegrityError: CHECK constraint failed: json_valid(doc)
            ''', run=True, db='docs'),
        P('''The first query counts devices by operating system across all profiles. The second finds merchants by a field
           only merchants have. The third shows the CHECK constraint refusing malformed JSON, the minimum validation any
           JSON column deserves. For comparison, the device count in MongoDB's query language would look like the snippet
           below, shown for reading only and not executed in this course.'''),
        CODE('javascript', '''
// MongoDB shell, for comparison only (not executed in this course)
db.profiles.aggregate([
  { $unwind: "$devices" },
  { $group: { _id: "$devices.os", devices: { $sum: 1 } } },
  { $sort: { _id: 1 } }
])
'''),
        H('Indexing fields inside documents'),
        P('''Searching documents by a field means reading every document, unless that field is indexed. Document databases
           index fields by path. In SQLite, a generated column exposes a JSON field as an ordinary column, which can be
           indexed and queried like any other; PostgreSQL offers expression indexes on JSON paths and GIN indexes on whole
           jsonb documents. This is the pragmatic pattern from module 2: keep the flexible document, and promote the fields
           that queries depend on.'''),
        CODE('sql', '''
            ALTER TABLE profile ADD COLUMN kyc_level INTEGER GENERATED ALWAYS AS (doc ->> '$.kyc.level') VIRTUAL;
            CREATE INDEX idx_profile_kyc ON profile (kyc_level);
            SELECT client_id, doc ->> '$.name' AS name, kyc_level
            FROM profile
            WHERE kyc_level >= 2
            ORDER BY client_id;
            ''', result='''
            client_id | name | kyc_level
            1 | Mariem Ba | 2
            3 | Vatma Mint Ely | 3
            ''', run=True, db='docs'),
        P('''The generated column is computed from the document whenever it is read, so it can never disagree with it, and
           because the table is STRICT, a KYC level that is not an integer would be refused. The index makes compliance
           queries on KYC level searches instead of scans.'''),
        H('Embedding or referencing'),
        P('''Document modelling revolves around one decision: embed related data inside the document, or store it separately
           and refer to it by identifier. Embedding suits data that belongs to one parent, is read with it and stays
           bounded, such as a client's phone numbers or devices. Referencing suits data that is shared, grows without limit
           or is queried on its own, such as transactions: a client may make thousands, and embedding them would produce
           ever-growing documents that are slow to read and update. That is the same reasoning as normalisation, applied
           with different defaults.'''),
        TABLE(['Embed when', 'Reference when'], [
            ['the data is read together with its parent', 'the data is queried independently'],
            ['it belongs to one parent only', 'it is shared between parents'],
            ['it is small and bounded', 'it grows without limit, such as transactions'],
            ['it changes together with the parent', 'it changes often on its own'],
        ]),
        H('Key-value stores and caches'),
        P('''A key-value store maps keys to values and does little else, extremely fast. Redis, the best known, keeps data in
           memory and adds data structures such as lists, sets, sorted sets and hashes, with optional expiry per key. Typical
           uses are caches of expensive results, user sessions, rate limiters and queues. The commands below show a cached
           district total that expires after five minutes; they are for reading only.'''),
        CODE('text', '''
# Redis commands, for illustration only (not executed in this course)
SET totals:2026-06:Arafat 495000 EX 300     # store the value with a 300-second expiry
GET totals:2026-06:Arafat                   # read it back while it is fresh
INCR rate:client:42                         # count requests, e.g. for rate limiting
EXPIRE rate:client:42 60
'''),
        P('''Because a cache holds copies, it raises the question every copy raises: what happens when the source changes?
           Expiry times bound how stale a value can be; explicit invalidation removes it when the source is updated. A cache
           is an optimisation added after measuring, never the system of record: if it is lost, the data must still exist in
           the database.'''),
        H('Graphs, search and vectors'),
        P('''Three more families are worth recognising. Graph databases store nodes and relationships as first-class objects
           and answer questions such as "which accounts are connected to this flagged account within three transfers?",
           queries that need many self-joins or a recursive CTE in SQL; fraud detection in mobile money is a classic use.
           Search engines build inverted indexes, mapping each word to the documents containing it, and rank results by
           relevance, which LIKE '%word%' cannot do efficiently. Vector databases store embeddings, lists of numbers that
           machine-learning models produce to represent the meaning of text or images, and find the nearest ones to a query
           vector; they power the retrieval step of the assistants built in the Deep Learning course. In each case,
           PostgreSQL extensions cover modest needs before a dedicated system is justified.'''),
        H('Distribution: replication, partitioning and consistency'),
        P('''Many NoSQL systems were designed to spread data across many servers. Replication keeps copies of the same data on
           several machines, for availability and read capacity. Partitioning, also called sharding, splits the data so that
           each machine holds a part, for write capacity and size. Both bring trade-offs. When the network between replicas
           fails, a system must choose between refusing some requests to stay consistent or answering them with possibly
           stale data to stay available; this is the CAP theorem's practical meaning. Many distributed stores offer eventual
           consistency, where replicas converge if writes stop, and let applications choose stronger guarantees per query
           at the cost of latency. Relational databases replicate too, typically with one primary accepting writes and
           replicas serving reads that may lag slightly behind. Martin Kleppmann's Designing Data-Intensive Applications
           treats these trade-offs in depth and is the natural next read after this course.'''),
        H('Choosing a store'),
        P('''Choosing well starts from the workload, not the technology. Write down the main reads and writes with their volumes,
           the consistency each needs, the shape of the data, and the team's experience. Then pick the simplest option that
           satisfies them. For most new applications that means one relational database, often PostgreSQL, used well, with
           JSON columns for the flexible parts, and DuckDB or a warehouse for analytics. Add a specialised store when a
           measured need appears that the existing one cannot meet. Each additional system brings operational work:
           backups, monitoring, upgrades, security and the pipelines that keep copies in step.'''),
        TABLE(['Workload', 'Reasonable first choice', 'Why'], [
            ['mobile-money ledger', 'PostgreSQL', 'transactions, constraints and auditability are essential'],
            ['customer profiles with varying fields', 'PostgreSQL jsonb, or a document store', 'flexible schema, read as a whole'],
            ['monthly reporting on millions of rows', 'DuckDB on Parquet, or a warehouse', 'columnar aggregation'],
            ['sessions and cached totals', 'Redis or Valkey', 'in-memory speed with expiry'],
            ['full-text search of support tickets', 'PostgreSQL full-text, then OpenSearch at scale', 'inverted indexes, relevance'],
            ['semantic search over documents for an assistant', 'pgvector, or a vector database at scale', 'nearest-neighbour search on embeddings'],
            ['sensor readings from irrigation pumps', 'TimescaleDB or a column store', 'time-ordered, high-rate inserts'],
        ]),
        P('''Using several stores for different needs is called polyglot persistence. It is common and legitimate in large
           systems, but it is a destination reached by measurement, not a starting point. The engineer who can explain why the
           ledger needs ACID transactions, why the dashboard needs a column store, and why the cache can lose data without
           harm is making exactly the judgements this course was designed to teach.'''),
        H('Common mistakes'),
        LIST(
            'Choosing a database by popularity rather than by the workload\'s reads, writes and consistency needs.',
            'Treating a document store as schema-free, then discovering inconsistent fields years later.',
            'Embedding unbounded lists, such as transactions, in documents.',
            'Using a cache as the only copy of important data.',
            'Adding new data stores before measuring whether the existing one can do the job.',
        ),
        EX('ex1', 'Filter documents by nested fields',
           'Extract values from JSON documents.',
           '''In the docs database, list the client_id, name and KYC verification date of clients whose KYC level is at
              least 2, using the ->> operator on the doc column. Order by client_id.''',
           solution='''
            SELECT client_id, doc ->> '$.name' AS name, doc ->> '$.kyc.verified_on' AS verified_on
            FROM profile
            WHERE doc ->> '$.kyc.level' >= 2
            ORDER BY client_id;
            ''',
           expected='''
            client_id | name | verified_on
            1 | Mariem Ba | 2025-11-03
            3 | Vatma Mint Ely | 2026-02-10
            ''',
           hint="doc ->> '$.kyc.level' extracts the level as a number.",
           hints=["The verification date is at '$.kyc.verified_on'."],
           checks=["doc ->> '$.kyc.level'", "doc ->> '$.kyc.verified_on'"],
           lang='sql', db='docs',
           starter='''
            SELECT client_id, doc
            FROM profile;
            ''',
           explanation='''Paths descend through nested objects; comparing the extracted level with 2 works because ->>
              returns a number for JSON numbers.'''),
        EX('ex2', 'Count array elements with json_each',
           'Expand an array into rows, keeping documents with empty arrays.',
           '''In the docs database, count the phone numbers of each client by expanding '$.phones' with json_each. Use a LEFT
              JOIN so that a client with no phones appears with 0. Return client_id and phones, ordered by client_id.''',
           solution='''
            SELECT p.client_id, count(ph.value) AS phones
            FROM profile AS p
            LEFT JOIN json_each(p.doc, '$.phones') AS ph
            GROUP BY p.client_id
            ORDER BY p.client_id;
            ''',
           expected='''
            client_id | phones
            1 | 2
            2 | 1
            3 | 0
            ''',
           hint="LEFT JOIN json_each(p.doc, '$.phones') AS ph keeps clients whose array is empty.",
           hints=['count(ph.value) counts only matched elements, so an empty array gives 0.'],
           checks=['LEFT JOIN json_each', 'count(ph.value)'],
           lang='sql', db='docs',
           starter='''
            SELECT p.client_id
            FROM profile AS p;
            ''',
           explanation='''An inner join with json_each would drop Vatma, whose phones array is empty; the LEFT JOIN keeps
              her with a count of 0, the same lesson as optional relationships in module 2.'''),
        SUMMARY(
            'NoSQL families trade the relational model for other data models or priorities: documents, keys, graphs, search, vectors.',
            'Documents suit flexible, whole-object data; validate them and index the fields queries depend on.',
            'Embed bounded data read with its parent; reference shared or unbounded data.',
            'Replication and partitioning bring consistency trade-offs that applications must understand.',
            'Choose stores from the workload, start simple, and add specialised systems only for measured needs.',
        ),
    ])

LESSONS = [L9, L10, L11]

QUIZ = quiz('db-m5-quiz', 'Module 5 quiz: Transactions and choosing a store', 'db-m5', difficulty='Intermediate', minutes=12, questions=[
    Q('mcq', 'Which ACID property ensures that half of a transfer is never left in the database?',
      ['Atomicity', 'Consistency', 'Isolation', 'Durability'], 0,
      '''Atomicity means all of a transaction's changes happen or none do.''',
      ('ddia', 'Chapter 7: atomicity')),
    Q('find-the-bug', 'In SQLite, the second UPDATE fails a CHECK constraint. What is wrong with the script?',
      ['BEGIN is not needed', 'It commits after the error, keeping the credit; it should roll back', 'UPDATE cannot be used in transactions', 'The CHECK constraint is invalid'], 1,
      '''A failed statement is undone alone; the transaction stays open, and COMMIT would keep the earlier credit.''',
      ('sqlite-transaction', 'Response to errors within a transaction'),
      code='''
        BEGIN;
        UPDATE account SET balance = balance + 2000 WHERE account_id = 11;
        UPDATE account SET balance = balance - 2000 WHERE account_id = 12;  -- fails
        COMMIT;
        ''', lang='sql'),
    Q('mcq', 'What does ROLLBACK TO a savepoint do?',
      ['Ends the transaction', 'Undoes changes made since the savepoint, keeping the transaction and earlier work', 'Commits the work so far', 'Deletes the savepoint and all data'], 1,
      '''RELEASE then forgets the savepoint; COMMIT ends the transaction.''',
      ('sqlite-savepoint', 'ROLLBACK TO')),
    Q('scenario', 'Two programs each read a balance of 10,000, add their deposit in Python and write the result back. What is the risk?',
      ['A dirty read', 'A lost update: the second write overwrites the first', 'A deadlock is guaranteed', 'Nothing, each statement is atomic'], 1,
      '''Use balance = balance + ? in SQL, a write lock, or a version check.''',
      ('pg-isolation', 'Transaction isolation')),
    Q('true-false', 'True or false: in optimistic concurrency control, an UPDATE that matches no rows signals that another program changed the row first.',
      ['True', 'False'], 0,
      '''The WHERE clause includes the expected version; zero rows updated means a conflict to retry.''',
      ('ddia', 'Preventing lost updates')),
    Q('mcq', 'Why are column-oriented databases fast for aggregations?',
      ['They keep all data in memory', 'They read only the needed columns, compress them well and process them in batches', 'They do not support updates', 'They use more indexes'], 1,
      '''Row stores must read whole rows even when a query uses two columns.''',
      ('parquet-docs', 'Columnar storage')),
    Q('mcq', 'What does GROUP BY ROLLUP (wilaya, district) produce?',
      ['Only wilaya totals', 'Groups by wilaya and district, subtotals per wilaya, and a grand total', 'All combinations including district alone', 'A pivot table'], 1,
      '''CUBE would add district-only groups as well.''',
      ('duckdb-grouping-sets', 'ROLLUP')),
    Q('scenario', 'A client may make thousands of transactions. In a document model, how should they relate to the client profile?',
      ['Embed them in the profile', 'Reference them: store transactions separately with the client identifier', 'Store them in a cache', 'Drop old transactions'], 1,
      '''Unbounded, independently queried data should be referenced, not embedded.''',
      ('mongodb-modeling', 'Embedding versus references')),
    Q('code-output', "What does this query return for a document without a verified_on field inside kyc?",
      ['An error', 'NULL', 'An empty string', '0'], 1,
      '''A missing path extracts as NULL.''',
      ('sqlite-json', 'The -> and ->> operators'),
      code='''
        SELECT doc ->> '$.kyc.verified_on' FROM profile WHERE client_id = 2;
        ''', lang='sql'),
    Q('multiple-answer', '''Which are sound reasons to add Redis next to PostgreSQL? (1) Caching an expensive, rarely
       changing result (2) Storing user sessions with expiry (3) Replacing the ledger to make it faster (4) Rate limiting
       requests per client''',
      ['1, 2 and 4', '1 and 3', '3 and 4', 'All four'], 0,
      '''A cache must never be the only copy of important data such as a ledger.''',
      ('redis-types', 'Data types')),
])

FINAL = quiz('db-final', 'Final quiz: Databases and Data Modeling', 'db-m5', difficulty='Intermediate', minutes=25, questions=[
    Q('mcq', 'Which constraint prevents a payment from referring to an account that does not exist?',
      ['CHECK', 'UNIQUE', 'FOREIGN KEY', 'NOT NULL'], 2,
      '''In SQLite, foreign keys are enforced only when PRAGMA foreign_keys = ON.''',
      ('sqlite-fk', 'Enabling foreign key support')),
    Q('scenario', 'A loose (non-STRICT) SQLite table accepts the text "trois cents" in an INTEGER column. What prevents this?',
      ['An index', 'Declaring the table STRICT, or a CHECK on typeof', 'A view', 'A trigger on SELECT'], 1,
      '''STRICT tables refuse values that do not match the declared type.''',
      ('sqlite-strict', 'STRICT tables')),
    Q('find-the-bug', 'This code is vulnerable. Why?',
      ['It uses execute', 'It builds SQL by string formatting; a crafted name can change the query. Use ? placeholders', 'It lacks a commit', 'The table name is wrong'], 1,
      '''Parameters are sent separately from the SQL text and cannot alter its structure.''',
      ('owasp-sqli', 'Parameterized queries'),
      code='''
        con.execute(f"SELECT * FROM client WHERE full_name = '{name}'")
        ''', lang='python'),
    Q('mcq', 'What does INSERT ... ON CONFLICT (key) DO UPDATE implement?',
      ['A soft delete', 'An upsert: insert, or update the existing row with the same key', 'A transaction', 'A view'], 1,
      '''It replaces a fragile check-then-insert sequence.''',
      ('sqlite-upsert', 'UPSERT')),
    Q('scenario', 'Harvests belong to a plot, a crop and a season together. Which design is correct?',
      ['A harvest column on the plot table', 'A planting table keyed by plot, crop and season holding the harvest', 'A comma-separated crop list on plots', 'One table per crop'], 1,
      '''Relationships that carry data become junction tables with composite keys.''',
      ('ddia', 'Many-to-many relationships')),
    Q('mcq', 'A farmer table stores the cooperative and the cooperative\'s wilaya. Which normal form is violated?',
      ['First', 'Second', 'Third', 'None'], 2,
      '''wilaya depends on the cooperative, a non-key column.''',
      ('ddia', 'Normalisation')),
    Q('code-output', 'Deposits are 120, 135, 150 for January to March. What is the running total for March?',
      ['150', '405', '135', '255'], 1,
      '''120 + 135 + 150 = 405.''',
      ('sqlite-window', 'Aggregate window functions'),
      code='''
        SELECT month, sum(deposits) OVER (ORDER BY month) AS running_total FROM monthly WHERE agent_id = 1;
        ''', lang='sql'),
    Q('mcq', 'Why must the top row per group be filtered outside the query that computes row_number()?',
      ['row_number is slow', 'WHERE is evaluated before window functions', 'Window functions cannot be aliased', 'It is a style rule only'], 1,
      '''Use a CTE, a subquery, or QUALIFY where available.''',
      ('sqlite-window', 'Window functions')),
    Q('scenario', 'An average of daily totals ignores days without transactions. How is this fixed?',
      ['Use median instead', 'Generate a calendar with a recursive CTE and LEFT JOIN the totals, treating missing days as 0', 'Delete empty days', 'Use DISTINCT'], 1,
      '''Days without events have no rows until a calendar provides them.''',
      ('sqlite-view', 'Views and CTEs')),
    Q('mcq', 'An index exists on (agent_id, day). Which condition can search it?',
      ["day = '2026-03-14'", 'agent_id = 7', 'amount > 100', "substr(day, 1, 7) = '2026-03'"], 1,
      '''The leftmost-prefix rule: searches start from the first indexed column.''',
      ('sqlite-planner', 'Multi-column indexes')),
    Q('find-the-bug', 'This query scans although day is indexed. How should it be written?',
      ["WHERE day >= '2026-03-01' AND day < '2026-04-01'", 'WHERE day LIKE "2026-03%" without an index', 'Add DISTINCT', 'Use ORDER BY day'], 0,
      '''A range on the column itself lets the planner search the index.''',
      ('sqlite-index', 'Indexes'),
      code='''
        SELECT count(*) FROM txn WHERE strftime('%m', day) = '03';
        ''', lang='sql'),
    Q('true-false', 'True or false: OFFSET-based pagination does the same work for page 2,000 as for page 1.',
      ['True', 'False'], 1,
      '''OFFSET reads and discards every skipped row; keyset pagination seeks directly.''',
      ('sqlite-planner', 'LIMIT and OFFSET')),
    Q('mcq', 'In Python\'s sqlite3, what happens when an exception is raised inside with con:?',
      ['The changes are committed', 'The transaction is rolled back and the exception propagates', 'The connection closes', 'Nothing'], 1,
      '''A successful block commits; a failing one rolls back.''',
      ('py-sqlite3', 'Using the connection as a context manager')),
    Q('scenario', 'A web form stays open for minutes before the user saves. How should concurrent edits be handled?',
      ['Hold a row lock while the form is open', 'Optimistic concurrency: save only if the version is unchanged, otherwise ask the user to reload', 'Disable concurrent users', 'Ignore conflicts'], 1,
      '''Long-held locks block other users; version checks detect conflicts instead.''',
      ('ddia', 'Preventing lost updates')),
    Q('mcq', 'Which file format stores typed, compressed columns with per-group statistics?',
      ['CSV', 'JSON Lines', 'Parquet', 'Plain text'], 2,
      '''Parquet enables projection and filter pushdown.''',
      ('duckdb-parquet', 'Reading and writing Parquet files')),
    Q('multiple-answer', '''Which workloads fit a relational database such as PostgreSQL well as a first choice? (1) A
       mobile-money ledger (2) Customer profiles with a few varying fields stored as jsonb (3) Sub-millisecond session lookups
       with expiry at very high volume (4) An application's orders, items and customers''',
      ['1, 2 and 4', '1 and 3', '3 and 4', 'All four'], 0,
      '''High-volume session caching with expiry is the classic key-value store workload.''',
      ('redis-types', 'Use cases')),
])
