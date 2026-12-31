"""Databases and Data Modeling, module 1: building tables with constraints, and changing data safely."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, lesson, quiz

M = ('db-m1', 'Building Tables')

BANK = '''
CREATE TABLE district (
    district_id INTEGER PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,
    wilaya      TEXT NOT NULL
) STRICT;
CREATE TABLE client (
    client_id   INTEGER PRIMARY KEY,
    full_name   TEXT NOT NULL,
    phone       TEXT NOT NULL UNIQUE CHECK (length(phone) = 8),
    district_id INTEGER NOT NULL REFERENCES district (district_id),
    status      TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'closed'))
) STRICT;
CREATE TABLE account (
    account_id  INTEGER PRIMARY KEY,
    client_id   INTEGER NOT NULL REFERENCES client (client_id),
    kind        TEXT NOT NULL CHECK (kind IN ('wallet', 'savings')),
    balance     INTEGER NOT NULL DEFAULT 0 CHECK (balance >= 0)
) STRICT;
INSERT INTO district VALUES (1, 'Ksar', 'Nouakchott-Ouest'), (2, 'Arafat', 'Nouakchott-Sud'),
    (3, 'Teyarett', 'Nouakchott-Nord'), (4, 'Sebkha', 'Nouakchott-Ouest');
INSERT INTO client (client_id, full_name, phone, district_id) VALUES
    (1, 'Aicha mint Ahmed', '22123456', 1), (2, 'Sidi ould Baba', '36123456', 2),
    (3, 'Mariem mint Sidi', '46001122', 2), (4, 'Oumar Ba', '22987654', 3);
INSERT INTO account (account_id, client_id, kind, balance) VALUES
    (10, 1, 'wallet', 12500), (11, 1, 'savings', 40000), (12, 2, 'wallet', 3000),
    (13, 3, 'wallet', 0), (14, 4, 'wallet', 820);
'''

DBS = {'bank': BANK}

L1 = lesson(
    'db-l1', 'Creating Tables with Keys and Constraints', 'db-m1',
    objectives=[
        'Create tables with suitable column types, primary keys and foreign keys',
        'Use NOT NULL, UNIQUE, CHECK and DEFAULT constraints to make invalid data impossible to store',
        'Explain how SQLite\'s flexible typing differs from other databases, and use STRICT tables to close the gap',
        'Inspect a database\'s schema and read the errors that constraints raise',
    ],
    prerequisites=['SQL Fundamentals: SELECT, WHERE, JOIN and GROUP BY'],
    references=[
        ('sqlite-createtable', 'CREATE TABLE: column definitions and constraints'),
        ('sqlite-strict', 'STRICT tables'),
        ('sqlite-datatypes', 'Type affinity'),
        ('sqlite-fk', 'Enabling and using foreign keys'),
        ('pg-constraints', 'Constraints in PostgreSQL'),
    ],
    blocks=[
        P('''SQL Fundamentals taught you to query tables that already existed. In real projects, someone has to design and
           create those tables, and the decisions made at that moment decide how much bad data can ever get in. A table
           without constraints will accept a client with no name, a phone number with five digits, a balance of minus a
           million and an account that belongs to a client who does not exist. Every query written later must then defend
           against those possibilities, and some will forget. A table with the right constraints refuses them at the door,
           once, for every program that ever writes to it.'''),
        P('''This module uses SQLite, the database engine built into Python and into most phones and browsers. It needs no
           server and stores a whole database in one file, which makes it ideal for learning, for tests and for many small
           applications. The SQL in this course is standard and carries over to PostgreSQL, MySQL and other databases;
           where SQLite behaves differently, the lesson says so. The running example is a small mobile-money service with
           districts, clients and accounts.'''),
        H('Creating a table'),
        P('''CREATE TABLE names the table and lists its columns, each with a type and optional constraints, followed by
           constraints that involve several columns. Every table should have a primary key, a column or set of columns
           whose value identifies one row and is never null or repeated. An INTEGER PRIMARY KEY column in SQLite is filled
           automatically with a new number when an insert leaves it out. A foreign key, written with REFERENCES, says that
           a column's value must match the primary key of a row in another table.'''),
        CODE('sql', '''
            CREATE TABLE district (
                district_id INTEGER PRIMARY KEY,
                name        TEXT NOT NULL UNIQUE,
                wilaya      TEXT NOT NULL
            ) STRICT;

            CREATE TABLE client (
                client_id   INTEGER PRIMARY KEY,
                full_name   TEXT NOT NULL,
                phone       TEXT NOT NULL UNIQUE CHECK (length(phone) = 8),
                district_id INTEGER NOT NULL REFERENCES district (district_id),
                status      TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'closed'))
            ) STRICT;

            INSERT INTO district (name, wilaya) VALUES ('Ksar', 'Nouakchott-Ouest'), ('Arafat', 'Nouakchott-Sud');
            INSERT INTO client (full_name, phone, district_id) VALUES ('Aicha mint Ahmed', '22123456', 1);
            SELECT * FROM district;
            SELECT * FROM client;
            ''', result='''
            district_id | name | wilaya
            1 | Ksar | Nouakchott-Ouest
            2 | Arafat | Nouakchott-Sud

            client_id | full_name | phone | district_id | status
            1 | Aicha mint Ahmed | 22123456 | 1 | active
            ''', run=True, chain=True),
        P('''The inserts did not give district_id or client_id, so SQLite numbered the rows 1 and 2, and the client's status
           took its default value, active. Each constraint expresses a business rule. A district's name is required and
           unique. A client must have a name and a phone number of exactly eight characters that no other client uses,
           must live in a district that exists, and has one of two statuses. These are rules the business already has; the
           table makes them enforceable, for every program and every person that will ever write to it.'''),
        TABLE(['Constraint', 'Rule it enforces', 'Example'], [
            ['PRIMARY KEY', 'each row has a unique, non-null identifier', 'client_id INTEGER PRIMARY KEY'],
            ['NOT NULL', 'a value is required', 'full_name TEXT NOT NULL'],
            ['UNIQUE', 'no two rows share the value', 'phone TEXT UNIQUE'],
            ['CHECK', 'a condition every row must satisfy', 'CHECK (balance >= 0)'],
            ['DEFAULT', 'value used when an insert omits the column', "DEFAULT 'active'"],
            ['REFERENCES', 'the value must exist in another table', 'REFERENCES district (district_id)'],
        ]),
        H('Constraints refuse bad data'),
        P('''Each of the following inserts breaks one rule. The database rejects each one with an error naming the constraint,
           and none of them changes the table. In application code, these errors arrive as exceptions, sqlite3.IntegrityError
           in Python, which the program can catch and report, exactly like the quarantine pattern of Writing Real
           Python.'''),
        CODE('sql', '''
            INSERT INTO client (full_name, phone, district_id) VALUES (NULL, '36123456', 1);
            INSERT INTO client (full_name, phone, district_id) VALUES ('Sidi ould Baba', '22123456', 2);
            INSERT INTO client (full_name, phone, district_id) VALUES ('Sidi ould Baba', '3612345', 2);
            INSERT INTO client (full_name, phone, district_id) VALUES ('Sidi ould Baba', '36123456', 9);
            INSERT INTO client (full_name, phone, district_id, status) VALUES ('Sidi ould Baba', '36123456', 2, 'paused');
            SELECT count(*) AS clients FROM client;
            ''', result='''
            IntegrityError: NOT NULL constraint failed: client.full_name
            IntegrityError: UNIQUE constraint failed: client.phone
            IntegrityError: CHECK constraint failed: length(phone) = 8
            IntegrityError: FOREIGN KEY constraint failed
            IntegrityError: CHECK constraint failed: status IN ('active', 'closed')
            clients
            1
            ''', run=True, chain=True),
        P('''The missing name, the duplicated phone number, the seven-digit phone, the unknown district 9 and the invented
           status are all refused, and the table still holds one client. The messages name the table and column or show
           the failed condition, which is enough to explain the rejection to whoever sent the data. Giving a CHECK a name,
           as in CONSTRAINT phone_has_8_digits CHECK (length(phone) = 8), makes the message name the rule instead, which
           reads better in logs.'''),
        WARN('''SQLite checks foreign keys only when the connection enables them with PRAGMA foreign_keys = ON, for
           historical compatibility. The examples in this course run with it on, as every application should: run the
           pragma right after connecting. PostgreSQL and most other databases always enforce foreign keys.'''),
        H('Types, and why SQLite is different'),
        P('''Most databases use strict static typing: a column declared INTEGER accepts only integers, and inserting text is an
           error. SQLite traditionally uses type affinity instead: the declared type is a preference, and SQLite will store
           a text value in an INTEGER column if it cannot convert it. This flexibility surprises people coming from other
           databases and lets bad data in silently. Since version 3.37, the STRICT keyword at the end of CREATE TABLE makes
           SQLite enforce types like other databases, with a choice of INTEGER, REAL, TEXT, BLOB and ANY. Use STRICT for
           new tables.'''),
        CODE('sql', '''
            CREATE TABLE loose (amount INTEGER);
            CREATE TABLE strict_amounts (amount INTEGER) STRICT;
            INSERT INTO loose VALUES (1500), ('820'), ('trois cents');
            SELECT amount, typeof(amount) AS stored_as FROM loose;
            INSERT INTO strict_amounts VALUES ('820');
            INSERT INTO strict_amounts VALUES ('trois cents');
            SELECT amount, typeof(amount) AS stored_as FROM strict_amounts;
            ''', result='''
            amount | stored_as
            1500 | integer
            820 | integer
            trois cents | text
            IntegrityError: cannot store TEXT value in INTEGER column strict_amounts.amount

            amount | stored_as
            820 | integer
            ''', run=True),
        P('''The loose table converted the text '820' to an integer, which is convenient, but stored 'trois cents' as text in
           an INTEGER column, which is a silent data quality problem: any later SUM will treat that row as zero. The STRICT
           table still converts '820', because the conversion loses nothing, but refuses text that is not a number. typeof
           shows how each value is actually stored, a useful check when auditing an existing SQLite database.'''),
        TABLE(['Data', 'Recommended type', 'Notes'], [
            ['identifiers, counts', 'INTEGER', 'surrogate keys, quantities'],
            ['money', 'INTEGER in the smallest unit', 'never REAL, which cannot store most decimal fractions exactly'],
            ['measurements', 'REAL', 'rainfall, temperatures, scores'],
            ['names, codes, phone numbers', 'TEXT', 'phone numbers are labels, not quantities, and can start with 0'],
            ['dates and times', 'TEXT in ISO 8601', "'2026-03-02', '2026-03-02T14:30:00Z'; sorts correctly as text"],
            ['true or false', 'INTEGER 0 or 1 with a CHECK', 'SQLite has no separate boolean type'],
        ]),
        P('''Two rows of that table deserve emphasis. Money stored as REAL produces totals such as 1800.0000000000002, and
           different rounding in different reports; store whole units of the smallest denomination as INTEGER, or use a
           DECIMAL type in databases that have one. And phone numbers, postal codes and identifiers that happen to contain
           digits are TEXT: they are never added together, their leading zeros matter, and their length is a rule to
           check.'''),
        H('Natural and surrogate keys'),
        P('''A natural key is a value that already identifies something in the real world, such as a phone number, a national
           identity number or an ISO country code. A surrogate key is an identifier the database invents, usually an integer,
           with no meaning outside the system. Surrogate keys are the safer default for primary keys: natural keys change
           (people change phone numbers), get typed wrongly and sometimes turn out not to be unique after all. The natural
           key still deserves a UNIQUE constraint, as phone has here, so that the rule it represents is enforced, while
           other tables refer to the stable surrogate.'''),
        H('Constraints across columns'),
        P('''A table-level constraint can involve several columns. A composite UNIQUE constraint says that a combination must be
           unique, for example one savings account per client; a CHECK can compare columns, such as a loan's end date
           coming after its start date. Composite primary keys are common in junction tables, which the next module
           covers.'''),
        CODE('sql', '''
            CREATE TABLE account (
                account_id INTEGER PRIMARY KEY,
                client_id  INTEGER NOT NULL REFERENCES client (client_id),
                kind       TEXT NOT NULL CHECK (kind IN ('wallet', 'savings')),
                balance    INTEGER NOT NULL DEFAULT 0 CHECK (balance >= 0),
                opened_on  TEXT NOT NULL,
                closed_on  TEXT,
                UNIQUE (client_id, kind),
                CHECK (closed_on IS NULL OR closed_on >= opened_on)
            ) STRICT;
            INSERT INTO account (client_id, kind, opened_on) VALUES (1, 'wallet', '2026-01-05');
            INSERT INTO account (client_id, kind, opened_on) VALUES (1, 'wallet', '2026-02-01');
            INSERT INTO account (client_id, kind, opened_on, closed_on) VALUES (1, 'savings', '2026-03-01', '2026-02-01');
            INSERT INTO account (client_id, kind, balance, opened_on) VALUES (1, 'savings', -500, '2026-03-01');
            SELECT account_id, client_id, kind, balance, opened_on, closed_on FROM account;
            ''', result='''
            IntegrityError: UNIQUE constraint failed: account.client_id, account.kind
            IntegrityError: CHECK constraint failed: closed_on IS NULL OR closed_on >= opened_on
            IntegrityError: CHECK constraint failed: balance >= 0
            account_id | client_id | kind | balance | opened_on | closed_on
            1 | 1 | wallet | 0 | 2026-01-05 | NULL
            ''', run=True, chain=True),
        P('''A second wallet for the same client, an account closed before it opened and a negative balance are all refused.
           The date comparison works because ISO dates compare correctly as text: '2026-02-01' sorts before '2026-03-01'.
           That would not be true of dates written as 01/02/2026, one more reason to store dates in ISO form. A NULL
           closed_on means the account is still open; the CHECK allows it explicitly, because comparisons with NULL are
           neither true nor false.'''),
        H('Inspecting a schema'),
        P('''Databases describe themselves. SQLite stores every table's definition in the sqlite_schema table, and
           PRAGMA table_info lists a table's columns with their types, whether they are required, their defaults and
           whether they belong to the primary key. PostgreSQL, MySQL and SQL Server offer the same through the standard
           information_schema views.
           Reading the schema is the first thing to do with an unfamiliar database.'''),
        CODE('sql', '''
            SELECT name FROM sqlite_schema WHERE type = 'table' ORDER BY name;
            SELECT name, type, "notnull", dflt_value, pk FROM pragma_table_info('client');
            ''', result='''
            name
            account
            client
            district

            name | type | notnull | dflt_value | pk
            client_id | INTEGER | 0 | NULL | 1
            full_name | TEXT | 1 | NULL | 0
            phone | TEXT | 1 | NULL | 0
            district_id | INTEGER | 1 | NULL | 0
            status | TEXT | 1 | 'active' | 0
            ''', run=True, chain=True),
        P('''client_id shows notnull 0 although it is the primary key: in SQLite an INTEGER PRIMARY KEY is an alias for the
           internal row identifier, which can never be null anyway. The table-valued form pragma_table_info can be queried
           like a table, filtered and joined, which makes it handy for writing schema checks in tests, for example a test
           that fails if someone removes a NOT NULL constraint from an important column.'''),
        H('Changing a schema later'),
        P('''Tables evolve. ALTER TABLE can add a column, rename a column or a table, and in recent SQLite versions drop a
           column. A new NOT NULL column needs a default, since existing rows must get a value. Larger changes, such as
           adding a CHECK to an existing column, are done in SQLite by creating a new table with the desired definition,
           copying the data across, dropping the old table and renaming the new one, all inside a transaction. In team
           projects, each change is written as a numbered migration script kept in version control, so that every copy of
           the database can be brought to the same schema in the same order.'''),
        H('Common mistakes'),
        LIST(
            'Creating tables without a primary key, so duplicate rows cannot be prevented or identified.',
            'Storing money as REAL, and phone numbers or codes as INTEGER.',
            'Forgetting PRAGMA foreign_keys = ON in SQLite, so foreign keys are silently not enforced.',
            'Relying on SQLite\'s type affinity instead of STRICT tables, so text slips into numeric columns.',
            'Leaving rules to application code only, so a second program or a manual fix can break them.',
        ),
        EX('ex1', 'A table that refuses bad readings',
           'Write a CREATE TABLE statement with keys and CHECK constraints.',
           '''Create a STRICT table rain_reading with columns reading_id (integer primary key), station (text, required),
              day (text, required), rain_mm (real, required, at least 0) and a rule that each station has at most one
              reading per day. Insert ('Kiffa', '2026-08-14', 12.5), then try ('Kiffa', '2026-08-14', 3.0) and
              ('Atar', '2026-08-14', -1.0), and finally select station, day and rain_mm.''',
           solution='''
            CREATE TABLE rain_reading (
                reading_id INTEGER PRIMARY KEY,
                station    TEXT NOT NULL,
                day        TEXT NOT NULL,
                rain_mm    REAL NOT NULL CHECK (rain_mm >= 0),
                UNIQUE (station, day)
            ) STRICT;
            INSERT INTO rain_reading (station, day, rain_mm) VALUES ('Kiffa', '2026-08-14', 12.5);
            INSERT INTO rain_reading (station, day, rain_mm) VALUES ('Kiffa', '2026-08-14', 3.0);
            INSERT INTO rain_reading (station, day, rain_mm) VALUES ('Atar', '2026-08-14', -1.0);
            SELECT station, day, rain_mm FROM rain_reading;
            ''',
           expected='''
            IntegrityError: UNIQUE constraint failed: rain_reading.station, rain_reading.day
            IntegrityError: CHECK constraint failed: rain_mm >= 0
            station | day | rain_mm
            Kiffa | 2026-08-14 | 12.5
            ''',
           hint='A table-level UNIQUE (station, day) prevents two readings for one station on one day.',
           hints=['Put CHECK (rain_mm >= 0) on the rain_mm column.'],
           checks=['UNIQUE (station, day)', 'CHECK (rain_mm >= 0)', 'STRICT'],
           lang='sql',
           starter='''
            CREATE TABLE rain_reading (
                reading_id INTEGER PRIMARY KEY
            );
            ''',
           explanation='''The duplicate day and the negative rainfall are refused by the database itself, so no loading
              script can store them by mistake.'''),
        EX('ex2', 'Spot the silent type problem',
           'Use typeof to find values stored with the wrong type.',
           '''The database bank has a loose table imported from a spreadsheet. Run the setup in the starter, then write a
              query that lists the id and amount of every row whose amount is not stored as an integer, using typeof.''',
           solution='''
            CREATE TABLE import (id INTEGER, amount INTEGER);
            INSERT INTO import VALUES (1, 1500), (2, '820'), (3, '1 200'), (4, 99.5), (5, NULL);
            SELECT id, amount FROM import WHERE typeof(amount) <> 'integer';
            ''',
           expected='''
            id | amount
            3 | 1 200
            4 | 99.5
            5 | NULL
            ''',
           hint="typeof(amount) returns 'integer', 'real', 'text', 'blob' or 'null'.",
           hints=["Compare with <> 'integer' to keep every other type, including null."],
           checks=["typeof(amount) <> 'integer'"],
           lang='sql',
           starter='''
            CREATE TABLE import (id INTEGER, amount INTEGER);
            INSERT INTO import VALUES (1, 1500), (2, '820'), (3, '1 200'), (4, 99.5), (5, NULL);
            ''',
           explanation="""'820' was converted to an integer, but '1 200' with its space stayed text and 99.5 stayed real,
              because converting it would lose the fraction. The null is listed too, since typeof returns 'null'. A STRICT
              table would have refused the text at import time."""),
        SUMMARY(
            'Every table needs a primary key; surrogate integer keys are the safe default, with UNIQUE on natural keys.',
            'NOT NULL, UNIQUE, CHECK, DEFAULT and REFERENCES turn business rules into rules the database enforces.',
            'Constraint violations raise errors and change nothing, so bad data is reported instead of stored.',
            'Use STRICT tables in SQLite, store money as INTEGER, dates as ISO text, and enable foreign keys.',
            'Inspect schemas with sqlite_schema and pragma_table_info, and change them with versioned migrations.',
        ),
    ])

L2 = lesson(
    'db-l2', 'Changing Data Safely', 'db-m1',
    objectives=[
        'Insert, update and delete rows precisely, checking what will change before changing it',
        'Use UPSERT and RETURNING to write idempotent loads and see what a statement did',
        'Run parameterised queries from Python, and explain why string formatting causes SQL injection',
        'Choose between hard deletes, soft deletes and history tables when data must be kept',
    ],
    prerequisites=['Lesson 1 of this course', 'Writing Real Python: errors and exceptions'],
    references=[
        ('sqlite-insert', 'INSERT'),
        ('sqlite-update', 'UPDATE'),
        ('sqlite-delete', 'DELETE'),
        ('sqlite-upsert', 'UPSERT'),
        ('py-sqlite3', 'Placeholders and executemany'),
        ('owasp-sqli', 'Defence option 1: prepared statements'),
    ],
    blocks=[
        P('''Reading data cannot damage it; changing data can. An UPDATE without the right WHERE clause can overwrite every
           balance in a table in a fraction of a second, and a DELETE can remove a year of transactions. This lesson covers
           the statements that change data, INSERT, UPDATE and DELETE, together with the habits that make them safe:
           previewing the rows a change will touch, writing loads that can be repeated without creating duplicates, passing
           values as parameters rather than pasting them into SQL, and keeping history when the business needs it.'''),
        H('INSERT'),
        P('''INSERT adds rows. Always name the columns: INSERT INTO account (client_id, kind, balance) VALUES (...) keeps
           working when a column is added to the table, and makes the statement readable. Several rows can be inserted in
           one statement, and INSERT ... SELECT inserts the result of a query, which is how data is copied between tables.
           RETURNING, supported by SQLite since version 3.35 and by PostgreSQL, makes the statement report the rows it
           wrote, including generated keys and defaults.'''),
        CODE('sql', '''
            INSERT INTO client (full_name, phone, district_id)
            VALUES ('Vatma mint Ely', '27555111', 4), ('Moussa Diallo', '32444222', 1)
            RETURNING client_id, full_name, status;

            CREATE TABLE wallet_snapshot (account_id INTEGER PRIMARY KEY, balance INTEGER NOT NULL) STRICT;
            INSERT INTO wallet_snapshot (account_id, balance)
            SELECT account_id, balance FROM account WHERE kind = 'wallet' AND balance > 1000;
            SELECT * FROM wallet_snapshot;
            ''', result='''
            client_id | full_name | status
            5 | Vatma mint Ely | active
            6 | Moussa Diallo | active

            account_id | balance
            10 | 12500
            12 | 3000
            ''', run=True, db='bank', chain=True),
        P('''The new clients received the next free identifiers, 5 and 6, and the default status, and RETURNING showed both
           without a second query. The snapshot copied the two wallets holding more than 1,000 ouguiyas. INSERT ... SELECT
           runs entirely inside the database, so it copies millions of rows far faster than reading them into Python and
           writing them back.'''),
        H('UPDATE: preview, then change'),
        P('''UPDATE changes columns in the rows that match its WHERE clause, and in every row if there is no WHERE clause.
           The safe habit is to write the WHERE clause first as a SELECT, check that it returns exactly the rows you
           intend, and only then turn it into an UPDATE. Counting the rows changed, through RETURNING or the row count your
           driver reports, confirms the result.'''),
        CODE('sql', '''
            SELECT a.account_id, c.full_name, a.balance
            FROM account AS a JOIN client AS c USING (client_id)
            WHERE a.kind = 'wallet' AND c.district_id = 2;

            UPDATE account
            SET balance = balance + 500
            WHERE kind = 'wallet'
              AND client_id IN (SELECT client_id FROM client WHERE district_id = 2)
            RETURNING account_id, balance;
            ''', result='''
            account_id | full_name | balance
            12 | Sidi ould Baba | 3000
            13 | Mariem mint Sidi | 0

            account_id | balance
            12 | 3500
            13 | 500
            ''', run=True, db='bank', chain=True),
        P('''The preview listed two wallets in Arafat, and the update changed exactly those two, crediting a 500-ouguiya
           bonus. Expressions in SET can use the row's current values, as balance + 500 does, and a subquery in WHERE can
           select rows based on another table. Had the WHERE clause been forgotten, every account, savings included, would
           have been credited; constraints would not have stopped it, because every resulting balance is valid.'''),
        WARN('''Constraints protect against impossible data, not against wrong data that happens to be valid. An UPDATE
           without WHERE, or with the wrong one, produces valid but wrong rows. Preview with SELECT, run changes inside a
           transaction (module 5) so that a mistake can be rolled back, and keep backups.'''),
        H('DELETE'),
        P('''DELETE removes the rows matching its WHERE clause. Foreign keys protect related data: deleting a client who still
           has accounts fails, because the accounts would point to nothing. That default behaviour, called RESTRICT or NO
           ACTION, is usually right. A foreign key can instead be declared ON DELETE CASCADE, which deletes the dependent
           rows too, or ON DELETE SET NULL, which keeps them but clears the reference. Cascading deletes are convenient for
           data that has no meaning without its parent, such as the lines of an invoice, and dangerous for data with its
           own value, such as transactions.'''),
        CODE('sql', '''
            DELETE FROM client WHERE client_id = 4;
            DELETE FROM account WHERE client_id = 4 RETURNING account_id, balance;
            DELETE FROM client WHERE client_id = 4 RETURNING client_id, full_name;
            SELECT count(*) AS clients FROM client;
            ''', result='''
            IntegrityError: FOREIGN KEY constraint failed
            account_id | balance
            14 | 820

            client_id | full_name
            4 | Oumar Ba

            clients
            5
            ''', run=True, db='bank', chain=True),
        P('''The first delete failed because Oumar Ba still had an account. Deleting the account first, then the client,
           succeeded. That order is deliberate: whoever removes the client must decide what happens to the account and its
           balance of 820 ouguiyas, rather than the database silently discarding it. In a real financial system, neither
           row would be deleted at all, as the section on history explains.'''),
        H('UPSERT: loads you can repeat'),
        P('''Data pipelines rerun: a job fails halfway and is restarted, or yesterday's file is delivered again with
           corrections. A plain INSERT then fails on duplicate keys or, without a key, creates duplicates. An UPSERT, written
           INSERT ... ON CONFLICT, says what to do when a row with the same key already exists: DO NOTHING keeps the
           existing row, and DO UPDATE changes it, with the special table excluded holding the values that were proposed.
           A load written this way is idempotent: running it twice leaves the same result as running it once.'''),
        CODE('sql', '''
            CREATE TABLE daily_balance (
                account_id INTEGER NOT NULL REFERENCES account (account_id),
                day        TEXT NOT NULL,
                balance    INTEGER NOT NULL,
                PRIMARY KEY (account_id, day)
            ) STRICT;

            INSERT INTO daily_balance VALUES (10, '2026-03-01', 12500), (11, '2026-03-01', 40000)
            ON CONFLICT (account_id, day) DO UPDATE SET balance = excluded.balance;

            INSERT INTO daily_balance VALUES (10, '2026-03-01', 12000), (12, '2026-03-01', 3500)
            ON CONFLICT (account_id, day) DO UPDATE SET balance = excluded.balance;

            SELECT * FROM daily_balance ORDER BY account_id;
            ''', result='''
            account_id | day | balance
            10 | 2026-03-01 | 12000
            11 | 2026-03-01 | 40000
            12 | 2026-03-01 | 3500
            ''', run=True, db='bank', chain=True),
        P('''The second load included a corrected balance for account 10 and a new row for account 12. The correction replaced
           the old value instead of failing or duplicating it, and the new row was inserted. Running the second statement
           again would change nothing, which is exactly the property a restartable pipeline needs. The Production Pipelines
           course builds on this idea of idempotency in depth.'''),
        H('Loading many rows'),
        P('''Pipelines insert thousands or millions of rows at a time, and the way they do it matters. Inserting rows one
           statement at a time, each in its own transaction, forces the database to write to disk for every row and can be
           a hundred times slower than inserting the same rows in one transaction. Group inserts into batches inside a
           transaction, use multi-row VALUES lists or the driver's executemany, and prefer the database's bulk loader when
           one exists, such as PostgreSQL's COPY or DuckDB's read_csv. Load into a staging table first when the data needs
           checking: constraints and validation queries run against the staging table, and only clean rows move to the
           real table with INSERT ... SELECT. A failed batch then leaves the real table untouched, and the staging table
           holds the evidence of what went wrong.'''),
        TIP('''Disabling constraints to make a bulk load faster is occasionally done in large warehouses, but it moves the
           cost to later, when bad rows have to be found and removed by hand. On the data volumes of most projects,
           batching inside transactions already makes loads fast enough with every constraint left on.'''),
        H('Changing data from Python'),
        P('''Applications change data through a driver such as Python's sqlite3 module. The single most important rule is to
           pass values as parameters, never by formatting them into the SQL string. With parameters, the driver sends the
           SQL and the values separately, and a value can never be interpreted as SQL. With string formatting, a value
           containing a quote can change the meaning of the statement: this is SQL injection, one of the most exploited
           vulnerabilities in web applications, and the OWASP cheat sheet lists parameterised queries as the primary
           defence.'''),
        CODE('python', '''
            import sqlite3

            con = sqlite3.connect(":memory:")
            con.execute("PRAGMA foreign_keys = ON")
            con.execute("CREATE TABLE client (client_id INTEGER PRIMARY KEY, full_name TEXT NOT NULL, phone TEXT UNIQUE) STRICT")
            with con:
                con.executemany("INSERT INTO client (full_name, phone) VALUES (?, ?)",
                                [("Aicha mint Ahmed", "22123456"), ("Sidi ould Baba", "36123456")])

            name = "x' OR '1'='1"
            unsafe = f"SELECT count(*) FROM client WHERE full_name = '{name}'"
            print("formatted query matches", con.execute(unsafe).fetchone()[0], "rows")
            print("parameterised query matches",
                  con.execute("SELECT count(*) FROM client WHERE full_name = ?", (name,)).fetchone()[0], "rows")

            try:
                with con:
                    con.execute("INSERT INTO client (full_name, phone) VALUES (?, ?)", ("Mariem mint Sidi", "22123456"))
            except sqlite3.IntegrityError as err:
                print("rejected:", err)
            print(con.execute("SELECT full_name FROM client ORDER BY client_id").fetchall())
            ''', result='''
            formatted query matches 2 rows
            parameterised query matches 0 rows
            rejected: UNIQUE constraint failed: client.phone
            [('Aicha mint Ahmed',), ('Sidi ould Baba',)]
            ''', run=True),
        P('''The formatted query was meant to find a client by name, but the crafted name closed the quote and added OR
           '1'='1', a condition that is always true, so the query matched every client. With a placeholder, the same text is
           treated as a name, which no client has. In a login form or an API, that difference separates a working system
           from a data breach. executemany inserts many rows with one prepared statement, which is also much faster than a
           loop of separate inserts. Using the connection in a with block commits the change if the block succeeds and
           rolls it back if it raises, so the rejected insert left no trace.'''),
        H('Keeping history'),
        P('''Deleting or overwriting data destroys information that someone may need later: an auditor asking what a balance
           was last March, a client disputing a closure, an analyst studying churn. Three patterns keep history. A soft
           delete marks a row as removed, with a status or a closed_on date, instead of deleting it; queries then filter on
           that column, often through a view. An append-only table never updates rows at all: every change is a new row,
           as with transactions, from which balances are computed. And a history table receives a copy of each row before
           it changes, often through a trigger, so that past states can be reconstructed.'''),
        CODE('sql', '''
            UPDATE client SET status = 'closed' WHERE client_id = 6;
            CREATE VIEW active_client AS SELECT client_id, full_name, district_id FROM client WHERE status = 'active';
            SELECT count(*) AS all_clients, sum(status = 'active') AS active FROM client;
            SELECT * FROM active_client ORDER BY client_id;
            ''', result='''
            all_clients | active
            5 | 4

            client_id | full_name | district_id
            1 | Aicha mint Ahmed | 1
            2 | Sidi ould Baba | 2
            3 | Mariem mint Sidi | 2
            5 | Vatma mint Ely | 4
            ''', run=True, db='bank', chain=True),
        P('''Moussa Diallo's record is closed rather than deleted, so it still exists for audit, while the active_client view
           gives everyday queries the list they expect. In SQLite, a comparison such as status = 'active' evaluates to 1 or
           0, so sum counts the matching rows, a compact idiom; CASE WHEN ... THEN 1 ELSE 0 END is the portable form. Soft
           deletes have a cost: every query must remember the filter, and unique constraints may need to ignore closed
           rows. Personal data is a special case, where privacy law may require real deletion or anonymisation on
           request.'''),
        CODE('sql', '''
            CREATE TABLE balance_history (
                account_id  INTEGER NOT NULL,
                old_balance INTEGER NOT NULL,
                new_balance INTEGER NOT NULL
            ) STRICT;
            CREATE TRIGGER keep_balance_history AFTER UPDATE OF balance ON account
            BEGIN
                INSERT INTO balance_history VALUES (old.account_id, old.balance, new.balance);
            END;
            UPDATE account SET balance = balance - 1000 WHERE account_id = 10;
            UPDATE account SET balance = balance + 250 WHERE account_id = 10;
            SELECT * FROM balance_history;
            ''', result='''
            account_id | old_balance | new_balance
            10 | 12500 | 11500
            10 | 11500 | 11750
            ''', run=True, db='bank', chain=True),
        P('''The trigger runs inside the database after every change to a balance, so the history is complete whichever
           program made the change, including manual fixes. old and new refer to the row before and after the update. Real
           history tables also record when and by whom each change was made; the example omits the timestamp only so that
           its output is reproducible. Use triggers sparingly, because logic hidden in the database is easy to
           forget.'''),
        H('Common mistakes'),
        LIST(
            'Running UPDATE or DELETE without previewing the WHERE clause as a SELECT.',
            'Formatting values into SQL strings instead of using parameters.',
            'Writing loads that create duplicates or fail when they are run twice.',
            'Using ON DELETE CASCADE on data that has value of its own, such as transactions.',
            'Deleting or overwriting data that the business or the law requires you to keep.',
        ),
        EX('ex1', 'An idempotent load',
           'Write an UPSERT that corrects existing rows and adds new ones.',
           '''In the bank database, create a table district_target (district_id INTEGER PRIMARY KEY referencing district,
              target INTEGER NOT NULL), STRICT. Insert targets (1, 50000) and (2, 30000). Then load (2, 35000) and
              (3, 20000) with an UPSERT that replaces the target on conflict. Finally select all rows ordered by
              district_id.''',
           solution='''
            CREATE TABLE district_target (
                district_id INTEGER PRIMARY KEY REFERENCES district (district_id),
                target      INTEGER NOT NULL
            ) STRICT;
            INSERT INTO district_target VALUES (1, 50000), (2, 30000);
            INSERT INTO district_target VALUES (2, 35000), (3, 20000)
            ON CONFLICT (district_id) DO UPDATE SET target = excluded.target;
            SELECT * FROM district_target ORDER BY district_id;
            ''',
           expected='''
            district_id | target
            1 | 50000
            2 | 35000
            3 | 20000
            ''',
           hint='ON CONFLICT (district_id) DO UPDATE SET target = excluded.target.',
           hints=['excluded refers to the row that the INSERT tried to add.'],
           checks=['ON CONFLICT (district_id) DO UPDATE', 'excluded.target'],
           lang='sql', db='bank',
           starter='''
            CREATE TABLE district_target (
                district_id INTEGER PRIMARY KEY REFERENCES district (district_id),
                target      INTEGER NOT NULL
            ) STRICT;
            INSERT INTO district_target VALUES (1, 50000), (2, 30000);
            ''',
           explanation='''District 2 is corrected and district 3 is added; running the second insert again changes
              nothing, so the load is safe to repeat.'''),
        EX('ex2', 'A parameterised update from Python',
           'Change data from Python with placeholders and check the row count.',
           '''Using sqlite3 and an in-memory database, create account (account_id INTEGER PRIMARY KEY, balance INTEGER NOT
              NULL CHECK (balance >= 0)) and insert accounts 1 and 2 with balances 1000 and 50. Write a function
              withdraw(con, account_id, amount) that runs a parameterised UPDATE subtracting amount, inside with con:, and
              returns the cursor's rowcount. Call withdraw(con, 1, 300) and withdraw(con, 3, 10), print both results,
              then try withdraw(con, 2, 80) and print the error. Finally print the balances.''',
           solution='''
            import sqlite3

            con = sqlite3.connect(":memory:")
            con.execute("CREATE TABLE account (account_id INTEGER PRIMARY KEY, balance INTEGER NOT NULL CHECK (balance >= 0))")
            con.executemany("INSERT INTO account VALUES (?, ?)", [(1, 1000), (2, 50)])

            def withdraw(con, account_id, amount):
                with con:
                    cur = con.execute("UPDATE account SET balance = balance - ? WHERE account_id = ?", (amount, account_id))
                return cur.rowcount

            print(withdraw(con, 1, 300), withdraw(con, 3, 10))
            try:
                withdraw(con, 2, 80)
            except sqlite3.IntegrityError as err:
                print("rejected:", err)
            print(con.execute("SELECT account_id, balance FROM account").fetchall())
            ''',
           expected='''
            1 0
            rejected: CHECK constraint failed: balance >= 0
            [(1, 700), (2, 50)]
            ''',
           hint='Use ? placeholders and pass (amount, account_id) as the second argument to execute.',
           hints=['cursor.rowcount is the number of rows the UPDATE changed: 0 means no account matched.'],
           checks=['balance = balance - ?', 'rowcount'],
           starter='''
            import sqlite3
            ''',
           explanation='''A row count of 0 reveals that account 3 does not exist, which a silent update would hide. The CHECK
              constraint refuses the overdraft, and the with block rolls back the failed change.'''),
        SUMMARY(
            'Name columns in INSERT, copy with INSERT ... SELECT, and use RETURNING to see what a statement wrote.',
            'Preview every UPDATE and DELETE as a SELECT; constraints do not stop valid but wrong changes.',
            'Foreign keys restrict deletes by default; cascade only data that has no meaning without its parent.',
            'UPSERT with ON CONFLICT makes loads idempotent, so pipelines can be rerun safely.',
            'Always pass values as parameters to prevent SQL injection, and keep history with soft deletes or append-only tables.',
        ),
    ])

LESSONS = [L1, L2]

QUIZ = quiz('db-m1-quiz', 'Module 1 quiz: Building tables', 'db-m1', difficulty='Intermediate', minutes=10, questions=[
    Q('mcq', 'Which column type is the best choice for a phone number such as 22123456?',
      ['INTEGER', 'REAL', 'TEXT with a length CHECK', 'BLOB'], 2,
      '''Phone numbers are labels, not quantities: they are never added and their format is a rule to check.''',
      ('sqlite-datatypes', 'Storage classes')),
    Q('code-output', 'In a STRICT table with amount INTEGER, which of these inserts fails?',
      ["INSERT ... VALUES ('trois cents')", "INSERT ... VALUES ('820')", 'INSERT ... VALUES (820)', 'INSERT ... VALUES (NULL)'], 0,
      '''STRICT tables convert text that is a valid number, refuse text that is not, and allow NULL unless NOT NULL is set.''',
      ('sqlite-strict', 'STRICT tables'),
      code='''
        CREATE TABLE t (amount INTEGER) STRICT;
        ''', lang='sql'),
    Q('true-false', 'True or false: SQLite enforces foreign keys on every connection by default.',
      ['True', 'False'], 1,
      '''Foreign key enforcement must be enabled with PRAGMA foreign_keys = ON on each connection.''',
      ('sqlite-fk', 'Enabling foreign key support')),
    Q('mcq', 'Why are surrogate integer keys usually preferred over natural keys such as phone numbers for primary keys?',
      ['They use less disk space in every case', 'Natural keys can change, be mistyped or turn out not to be unique', 'Natural keys cannot be indexed', 'SQL forbids text primary keys'], 1,
      '''Keep a UNIQUE constraint on the natural key and let other tables reference the stable surrogate.''',
      ('sqlite-createtable', 'PRIMARY KEY')),
    Q('scenario', 'An analyst must give every wallet in Arafat a 500-ouguiya bonus. What should they do before running the UPDATE?',
      ['Drop the CHECK constraints', 'Run the WHERE clause as a SELECT to check exactly which rows will change', 'Export the table to a spreadsheet', 'Nothing; constraints will catch mistakes'], 1,
      '''Constraints do not catch valid but wrong changes, such as crediting the wrong accounts.''',
      ('sqlite-update', 'UPDATE')),
    Q('find-the-bug', 'This Python code looks up a client by a name typed into a form. What is the problem?',
      ['fetchall should be fetchone', 'Formatting the name into the SQL allows SQL injection; use a ? placeholder', 'The table name must be quoted', 'Nothing'], 1,
      '''Parameters keep values separate from SQL, so input can never change the statement.''',
      ('owasp-sqli', 'Prepared statements'),
      code='''
        rows = con.execute(f"SELECT * FROM client WHERE full_name = '{form_name}'").fetchall()
        '''),
    Q('mcq', 'What does INSERT ... ON CONFLICT (key) DO UPDATE SET value = excluded.value do when the key already exists?',
      ['Raises an error', 'Inserts a duplicate row', 'Updates the existing row with the proposed value', 'Deletes the existing row'], 2,
      '''excluded holds the values the insert proposed; the statement makes loads idempotent.''',
      ('sqlite-upsert', 'UPSERT')),
    Q('scenario', 'Deleting a client fails with FOREIGN KEY constraint failed. What does this mean?',
      ['The database is corrupted', 'Other rows, such as accounts, still reference the client', 'The client does not exist', 'Foreign keys are disabled'], 1,
      '''The default foreign key action restricts deletes that would leave dangling references.''',
      ('sqlite-fk', 'ON DELETE and ON UPDATE actions')),
    Q('code-output', 'What does this query return on the bank database, where 4 of 5 clients are active?',
      ['5 | 4', '4 | 4', '5 | 5', 'An error'], 0,
      '''In SQLite a comparison is 1 or 0, so summing it counts the matching rows.''',
      ('sqlite-view', 'Views and expressions'),
      code='''
        SELECT count(*) AS all_clients, sum(status = 'active') AS active FROM client;
        ''', lang='sql'),
    Q('multiple-answer', '''Which are good ways to keep history in a financial database? (1) Soft deletes with a status or
       closed date (2) Append-only transaction tables (3) ON DELETE CASCADE on transactions (4) History tables filled
       before each change''',
      ['1, 2 and 4', '1 and 3', '3 and 4', 'All four'], 0,
      '''Cascading deletes destroy the very records an audit needs.''',
      ('sqlite-delete', 'DELETE')),
])
