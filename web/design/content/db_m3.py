"""Databases and Data Modeling, module 3: analytical SQL with window functions, CTEs, views and dates."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, lesson, quiz

M = ('db-m3', 'Analytical SQL')

AGENTS = '''
CREATE TABLE agent (
    agent_id INTEGER PRIMARY KEY,
    name     TEXT NOT NULL,
    district TEXT NOT NULL
) STRICT;
CREATE TABLE monthly (
    agent_id INTEGER NOT NULL REFERENCES agent (agent_id),
    month    TEXT NOT NULL,
    deposits INTEGER NOT NULL,
    PRIMARY KEY (agent_id, month)
) STRICT;
INSERT INTO agent VALUES (1, 'Mariem', 'Ksar'), (2, 'Ahmed', 'Ksar'), (3, 'Vatma', 'Arafat'),
    (4, 'Oumar', 'Arafat'), (5, 'Khadi', 'Arafat');
INSERT INTO monthly VALUES
    (1, '2026-01', 120), (1, '2026-02', 135), (1, '2026-03', 150), (1, '2026-04', 150), (1, '2026-05', 170), (1, '2026-06', 165),
    (2, '2026-01', 90),  (2, '2026-02', 85),  (2, '2026-03', 110), (2, '2026-04', 95),  (2, '2026-05', 100), (2, '2026-06', 165),
    (3, '2026-01', 200), (3, '2026-02', 210), (3, '2026-03', 190), (3, '2026-04', 220), (3, '2026-05', 240), (3, '2026-06', 235),
    (4, '2026-01', 60),  (4, '2026-02', 75),  (4, '2026-03', 70),  (4, '2026-04', 80),  (4, '2026-05', 85),  (4, '2026-06', 90),
    (5, '2026-01', 150), (5, '2026-02', 150), (5, '2026-03', 160), (5, '2026-04', 155), (5, '2026-05', 150), (5, '2026-06', 170);
'''

DAILY = '''
CREATE TABLE txn (
    txn_id   INTEGER PRIMARY KEY,
    day      TEXT NOT NULL,
    district TEXT NOT NULL,
    amount   INTEGER NOT NULL
) STRICT;
INSERT INTO txn (day, district, amount) VALUES
    ('2026-03-01', 'Ksar', 500), ('2026-03-01', 'Arafat', 1200), ('2026-03-02', 'Ksar', 300),
    ('2026-03-04', 'Arafat', 800), ('2026-03-04', 'Ksar', 700), ('2026-03-04', 'Ksar', 250),
    ('2026-03-05', 'Arafat', 400), ('2026-03-07', 'Ksar', 900), ('2026-03-07', 'Arafat', 600);
CREATE TABLE area (
    area_id   INTEGER PRIMARY KEY,
    name      TEXT NOT NULL,
    parent_id INTEGER REFERENCES area (area_id)
) STRICT;
INSERT INTO area VALUES (1, 'Mauritania', NULL), (2, 'Nouakchott-Ouest', 1), (3, 'Nouakchott-Sud', 1),
    (4, 'Trarza', 1), (5, 'Ksar', 2), (6, 'Tevragh Zeina', 2), (7, 'Arafat', 3), (8, 'Riyad', 3), (9, 'Rosso', 4);
'''

DBS = {'agents': AGENTS, 'daily': DAILY}

L5 = lesson(
    'db-l5', 'Window Functions', 'db-m3',
    objectives=[
        'Explain how window functions differ from GROUP BY: they compute over related rows without collapsing them',
        'Rank rows within groups with ROW_NUMBER, RANK and DENSE_RANK, and pick the top rows per group',
        'Compare each row with earlier rows using LAG and LEAD, and accumulate with running totals',
        'Control the rows a function sees with PARTITION BY, ORDER BY and frame clauses',
    ],
    prerequisites=['Lessons 1 to 4 of this course', 'SQL Fundamentals: GROUP BY and aggregates'],
    references=[
        ('sqlite-window', 'Window functions, frames and built-in window functions'),
        ('pg-window-tutorial', 'Window functions tutorial'),
    ],
    blocks=[
        P('''GROUP BY answers questions about groups: total deposits per district, the average per month. It does so by
           collapsing each group into one row, so the individual rows disappear. Many analytical questions need both at
           once: each agent's deposits next to the district total, each month next to the previous month, each agent's
           rank among colleagues. Window functions answer these. They compute a value over a set of rows related to the
           current row, its window, and attach the result to every row without collapsing anything. They are among the
           most useful tools in analytical SQL and are supported by SQLite, PostgreSQL, DuckDB and every major
           warehouse.'''),
        P('''The examples use monthly deposits, in thousands of ouguiyas, collected by five mobile-money agents in two
           districts of Nouakchott during the first half of 2026. The figures are invented for teaching.'''),
        H('The OVER clause'),
        P('''A window function is written as a function followed by OVER (...). Inside the parentheses, PARTITION BY divides
           the rows into groups, like GROUP BY but without collapsing them, and ORDER BY sorts the rows within each
           partition for functions that care about order. Any aggregate, such as sum, avg or count, can be used as a window
           function. The query below shows each agent's June deposits beside the district total and the agent's share of
           it.'''),
        CODE('sql', '''
            SELECT a.district, a.name, m.deposits,
                   sum(m.deposits) OVER (PARTITION BY a.district) AS district_total,
                   round(100.0 * m.deposits / sum(m.deposits) OVER (PARTITION BY a.district), 1) AS share_pct
            FROM monthly AS m JOIN agent AS a USING (agent_id)
            WHERE m.month = '2026-06'
            ORDER BY a.district, m.deposits DESC;
            ''', result='''
            district | name | deposits | district_total | share_pct
            Arafat | Vatma | 235 | 495 | 47.5
            Arafat | Khadi | 170 | 495 | 34.3
            Arafat | Oumar | 90 | 495 | 18.2
            Ksar | Mariem | 165 | 330 | 50.0
            Ksar | Ahmed | 165 | 330 | 50.0
            ''', run=True, db='agents'),
        P('''Every row survives, and each carries its district's total, computed over the rows of its partition. With GROUP BY,
           getting the share would have needed a subquery joined back to the detail rows. Note 100.0 rather than 100:
           in SQLite, as in many databases, dividing two integers gives an integer, so 100 * 165 / 330 would be computed in
           integer arithmetic. Multiplying by a REAL first makes the division exact.'''),
        H('Ranking'),
        P('''Three functions number the rows of each partition in ORDER BY order, and differ only in how they treat ties.
           ROW_NUMBER gives every row a distinct number, breaking ties arbitrarily unless ORDER BY breaks them. RANK gives
           tied rows the same rank and skips the following ranks, like a sports table: two agents in first place, then
           third. DENSE_RANK gives ties the same rank without gaps: first, first, second.'''),
        CODE('sql', '''
            SELECT a.name, m.deposits,
                   row_number() OVER (ORDER BY m.deposits DESC, a.name) AS row_num,
                   rank()       OVER (ORDER BY m.deposits DESC) AS rank,
                   dense_rank() OVER (ORDER BY m.deposits DESC) AS dense_rank
            FROM monthly AS m JOIN agent AS a USING (agent_id)
            WHERE m.month = '2026-06'
            ORDER BY row_num;
            ''', result='''
            name | deposits | row_num | rank | dense_rank
            Vatma | 235 | 1 | 1 | 1
            Khadi | 170 | 2 | 2 | 2
            Ahmed | 165 | 3 | 3 | 3
            Mariem | 165 | 4 | 3 | 3
            Oumar | 90 | 5 | 5 | 4
            ''', run=True, db='agents'),
        P('''Ahmed and Mariem tie at 165. ROW_NUMBER still separates them, using the name as a tie-breaker so that the result
           is deterministic; without it, which of the two came third could change between runs. RANK gives both 3 and
           then jumps to 5 for Oumar; DENSE_RANK gives both 3 and then 4. Which one is right depends on the question: a
           prize for the top three agents needs a stated rule for ties, and the choice of function is that rule.'''),
        H('Top rows per group'),
        P('''A classic task is to keep the best row of each group, such as each district's best agent in each month. Window
           functions cannot appear in WHERE, because WHERE is evaluated before windows are computed, so the ranking is done
           in a common table expression and filtered outside it.'''),
        CODE('sql', '''
            WITH ranked AS (
                SELECT m.month, a.district, a.name, m.deposits,
                       row_number() OVER (PARTITION BY m.month, a.district ORDER BY m.deposits DESC, a.name) AS pos
                FROM monthly AS m JOIN agent AS a USING (agent_id)
            )
            SELECT month, district, name, deposits
            FROM ranked
            WHERE pos = 1 AND month >= '2026-04'
            ORDER BY month, district;
            ''', result='''
            month | district | name | deposits
            2026-04 | Arafat | Vatma | 220
            2026-04 | Ksar | Mariem | 150
            2026-05 | Arafat | Vatma | 240
            2026-05 | Ksar | Mariem | 170
            2026-06 | Arafat | Vatma | 235
            2026-06 | Ksar | Ahmed | 165
            ''', run=True, db='agents'),
        P('''Partitioning by month and district gives one ranking per district per month, and pos = 1 keeps the leader of each.
           In June, Ahmed and Mariem tie, and the tie-breaker on name makes Ahmed the leader; with RANK instead of
           ROW_NUMBER, both would be kept, which might be the fairer answer. Some databases, including DuckDB, offer a
           QUALIFY clause that filters on window results directly; the CTE form works everywhere.'''),
        H('Comparing with earlier rows: LAG and LEAD'),
        P('''LAG(column, n) returns the value of a column n rows before the current row within its partition, in ORDER BY
           order, and LEAD looks ahead. They turn questions about change, such as month-over-month growth, into simple
           arithmetic. The first row of each partition has no previous row, so LAG returns NULL there, or a default given as
           a third argument.'''),
        CODE('sql', '''
            SELECT month, deposits,
                   lag(deposits) OVER w AS previous,
                   deposits - lag(deposits) OVER w AS change,
                   round(100.0 * (deposits - lag(deposits) OVER w) / lag(deposits) OVER w, 1) AS change_pct
            FROM monthly
            WHERE agent_id = 2
            WINDOW w AS (ORDER BY month)
            ORDER BY month;
            ''', result='''
            month | deposits | previous | change | change_pct
            2026-01 | 90 | NULL | NULL | NULL
            2026-02 | 85 | 90 | -5 | -5.6
            2026-03 | 110 | 85 | 25 | 29.4
            2026-04 | 95 | 110 | -15 | -13.6
            2026-05 | 100 | 95 | 5 | 5.3
            2026-06 | 165 | 100 | 65 | 65.0
            ''', run=True, db='agents'),
        P('''The WINDOW clause names a window definition once, so the four uses of LAG share it instead of repeating
           (ORDER BY month). Ahmed's June jump of 65 percent stands out immediately, a figure worth investigating before
           celebrating: a data error, a one-off event or a real change. LAG assumes the rows are consecutive; if a month
           were missing from the table, the previous row would be two months earlier, and the change would silently cover
           two months. The next lesson shows how to fill such gaps with a calendar.'''),
        H('Running totals and frames'),
        P('''With ORDER BY inside OVER, an aggregate becomes cumulative: sum(deposits) OVER (PARTITION BY agent_id ORDER BY
           month) adds up each agent's deposits from the first month to the current one. What the function sees is called
           the frame. By default, with ORDER BY, the frame runs from the start of the partition to the current row. A frame
           clause changes it: ROWS BETWEEN 2 PRECEDING AND CURRENT ROW gives a three-month moving window.'''),
        CODE('sql', '''
            SELECT month, deposits,
                   sum(deposits) OVER (ORDER BY month) AS running_total,
                   round(avg(deposits) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1) AS moving_avg_3,
                   count(*) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS months_in_avg
            FROM monthly
            WHERE agent_id = 3
            ORDER BY month;
            ''', result='''
            month | deposits | running_total | moving_avg_3 | months_in_avg
            2026-01 | 200 | 200 | 200.0 | 1
            2026-02 | 210 | 410 | 205.0 | 2
            2026-03 | 190 | 600 | 200.0 | 3
            2026-04 | 220 | 820 | 206.7 | 3
            2026-05 | 240 | 1060 | 216.7 | 3
            2026-06 | 235 | 1295 | 231.7 | 3
            ''', run=True, db='agents'),
        P('''The running total reaches 1,295 by June. The moving average smooths month-to-month noise and shows Vatma's upward
           trend from about 200 to about 232. The months_in_avg column exposes a detail that reports often hide: the first two
           averages cover fewer than three months, because there is nothing before January. Whether to show them, mark
           them or drop them is a decision to make deliberately.'''),
        WARN('''With ORDER BY and no frame clause, the default frame is RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW,
           which includes every row that ties with the current row in the ORDER BY. If two rows share a month, both get the
           same running total, the sum including both. When the ORDER BY column is not unique, say ROWS explicitly or add a
           tie-breaker, so that running totals advance one row at a time.'''),
        TABLE(['Function', 'Returns', 'Typical use'], [
            ['row_number()', 'position in the partition', 'top N per group, deduplication'],
            ['rank(), dense_rank()', 'position with ties', 'league tables'],
            ['ntile(n)', 'bucket number from 1 to n', 'quartiles, deciles of customers'],
            ['lag(x, n), lead(x, n)', 'value n rows before or after', 'change over time, next event'],
            ['first_value(x), last_value(x)', 'first or last value in the frame', 'compare with the start of a period'],
            ['sum, avg, count, min, max', 'aggregate over the frame', 'running totals, moving averages, shares'],
        ]),
        H('Buckets, percentiles and comparisons with a baseline'),
        P('''ntile(n) splits the ordered rows of a partition into n buckets of nearly equal size, numbered from 1, which is how
           customers are divided into quartiles or deciles for targeting. percent_rank gives each row's relative position
           from 0 for the first to 1 for the last, and cume_dist the fraction of rows at or before it. first_value returns the
           first value of the window, which makes comparisons with a baseline, such as growth since January, a single
           expression.'''),
        CODE('sql', '''
            WITH totals AS (
                SELECT a.name, sum(m.deposits) AS h1_total
                FROM monthly AS m JOIN agent AS a USING (agent_id)
                GROUP BY a.agent_id
            )
            SELECT name, h1_total,
                   ntile(2) OVER (ORDER BY h1_total DESC) AS half,
                   percent_rank() OVER (ORDER BY h1_total DESC) AS pct_rank,
                   cume_dist() OVER (ORDER BY h1_total DESC) AS cume_dist
            FROM totals
            ORDER BY h1_total DESC;

            SELECT month, deposits,
                   first_value(deposits) OVER (ORDER BY month) AS january,
                   round(100.0 * (deposits - first_value(deposits) OVER (ORDER BY month))
                         / first_value(deposits) OVER (ORDER BY month), 1) AS growth_pct
            FROM monthly
            WHERE agent_id = 4
            ORDER BY month;
            ''', result='''
            name | h1_total | half | pct_rank | cume_dist
            Vatma | 1295 | 1 | 0.0 | 0.2
            Khadi | 935 | 1 | 0.25 | 0.4
            Mariem | 890 | 1 | 0.5 | 0.6
            Ahmed | 645 | 2 | 0.75 | 0.8
            Oumar | 460 | 2 | 1.0 | 1.0

            month | deposits | january | growth_pct
            2026-01 | 60 | 60 | 0.0
            2026-02 | 75 | 60 | 25.0
            2026-03 | 70 | 60 | 16.7
            2026-04 | 80 | 60 | 33.3
            2026-05 | 85 | 60 | 41.7
            2026-06 | 90 | 60 | 50.0
            ''', run=True, db='agents'),
        P('''Five agents do not split evenly into two halves, so ntile puts the extra row in the first bucket: three agents in
           the top half, two in the bottom. Documenting that rule matters when buckets drive decisions, such as which agents
           receive extra float. Oumar has the smallest totals but has grown by half since January, a different story from
           the one the ranking tells; good analysis looks at both levels and changes. Window functions with aggregation in
           a CTE, as in the first query, are a common pairing: aggregate first, then rank the aggregates.'''),
        H('Windows and performance'),
        P('''Each distinct window definition requires the rows to be sorted by its PARTITION BY and ORDER BY columns, which
           costs time on large tables. Queries that reuse one named WINDOW for several functions sort once. An index on the
           partition and order columns, such as (agent_id, month), can let the database read rows already in order, a topic
           for module 4. On analytical databases such as DuckDB, window functions over tens of millions of rows run in
           seconds, which is one reason they are the tool of choice for this kind of work.'''),
        H('The same ideas in pandas'),
        P('''Window functions have direct equivalents in pandas, covered in the Data Analysis course, and knowing both helps
           when moving logic between a database and a notebook. PARTITION BY corresponds to groupby; rank() and
           row_number() to groupby(...).rank() with method='min' or method='first'; LAG to groupby(...).shift(1); running
           sums to groupby(...).cumsum(); and moving windows to groupby(...).rolling(3).mean(). The concepts, partition,
           order and frame, are identical. The practical difference is where the work happens: SQL computes next to the
           data and sends back only the result, while pandas first loads every row into memory.'''),
        H('Deduplicating with ROW_NUMBER'),
        P('''Duplicate records are a daily problem in data engineering: a file loaded twice, an event sent twice by a phone
           with a poor connection. ROW_NUMBER over the columns that define a duplicate, ordered so that the preferred copy
           comes first, numbers each copy; keeping row number 1 keeps exactly one copy per group. The same pattern keeps
           the latest version of each record in a table that receives updates as new rows.'''),
        CODE('sql', '''
            CREATE TABLE event (event_id TEXT, agent_id INTEGER, amount INTEGER, received_at TEXT);
            INSERT INTO event VALUES ('E1', 1, 500, '2026-06-01 09:00'), ('E1', 1, 500, '2026-06-01 09:02'),
                ('E2', 3, 800, '2026-06-01 09:05'), ('E3', 3, 120, '2026-06-01 09:07'), ('E3', 3, 120, '2026-06-01 09:30');
            WITH numbered AS (
                SELECT *, row_number() OVER (PARTITION BY event_id ORDER BY received_at) AS copy
                FROM event
            )
            SELECT event_id, agent_id, amount, received_at FROM numbered WHERE copy = 1 ORDER BY event_id;
            ''', result='''
            event_id | agent_id | amount | received_at
            E1 | 1 | 500 | 2026-06-01 09:00
            E2 | 3 | 800 | 2026-06-01 09:05
            E3 | 3 | 120 | 2026-06-01 09:07
            ''', run=True, db='agents'),
        P('''Five received events reduce to three real ones, keeping the earliest arrival of each. Because the deduplication is
           a query, the raw table keeps every copy for audit, and the rule for which copy wins is explicit in the ORDER BY.
           A unique constraint on event_id in the destination table, combined with the UPSERT of lesson 2, prevents the
           duplicates from being stored in the first place.'''),
        H('Common mistakes'),
        LIST(
            'Trying to filter on a window function in WHERE instead of in an outer query or QUALIFY.',
            'Ranking without a tie-breaker, so results change between runs.',
            'Dividing integers and getting truncated shares; multiply by 100.0 first.',
            'Using LAG over a series with missing periods, so changes silently span several periods.',
            'Relying on the default RANGE frame when the ORDER BY column has ties.',
        ),
        EX('ex1', 'Rank within each district',
           'Use PARTITION BY with RANK.',
           '''For May 2026, list each agent's district, name, deposits and rank within their district by deposits, highest
              first, using rank(). Order by district and rank.''',
           solution='''
            SELECT a.district, a.name, m.deposits,
                   rank() OVER (PARTITION BY a.district ORDER BY m.deposits DESC) AS district_rank
            FROM monthly AS m JOIN agent AS a USING (agent_id)
            WHERE m.month = '2026-05'
            ORDER BY a.district, district_rank;
            ''',
           expected='''
            district | name | deposits | district_rank
            Arafat | Vatma | 240 | 1
            Arafat | Khadi | 150 | 2
            Arafat | Oumar | 85 | 3
            Ksar | Mariem | 170 | 1
            Ksar | Ahmed | 100 | 2
            ''',
           hint='PARTITION BY a.district restarts the ranking in each district.',
           hints=['Filter the month in WHERE; the window is computed over the remaining rows.'],
           checks=['PARTITION BY a.district', 'rank()'],
           lang='sql', db='agents',
           starter='''
            SELECT a.district, a.name, m.deposits
            FROM monthly AS m JOIN agent AS a USING (agent_id)
            WHERE m.month = '2026-05';
            ''',
           explanation='''Each district has its own ranking. WHERE runs before the window, so only May rows are ranked.'''),
        EX('ex2', 'Cumulative deposits per agent',
           'Write a running total partitioned by agent.',
           '''For the agents of Ksar, list name, month, deposits and the running total of each agent's deposits from
              January, for the months 2026-01 to 2026-03 only. Order by name and month.''',
           solution='''
            SELECT a.name, m.month, m.deposits,
                   sum(m.deposits) OVER (PARTITION BY m.agent_id ORDER BY m.month) AS running_total
            FROM monthly AS m JOIN agent AS a USING (agent_id)
            WHERE a.district = 'Ksar' AND m.month <= '2026-03'
            ORDER BY a.name, m.month;
            ''',
           expected='''
            name | month | deposits | running_total
            Ahmed | 2026-01 | 90 | 90
            Ahmed | 2026-02 | 85 | 175
            Ahmed | 2026-03 | 110 | 285
            Mariem | 2026-01 | 120 | 120
            Mariem | 2026-02 | 135 | 255
            Mariem | 2026-03 | 150 | 405
            ''',
           hint='sum(...) OVER (PARTITION BY m.agent_id ORDER BY m.month) accumulates within each agent.',
           hints=['Months are unique per agent here, so the default frame advances one row at a time.'],
           checks=['PARTITION BY m.agent_id ORDER BY m.month', 'sum(m.deposits) OVER'],
           lang='sql', db='agents',
           starter='''
            SELECT a.name, m.month, m.deposits
            FROM monthly AS m JOIN agent AS a USING (agent_id)
            WHERE a.district = 'Ksar' AND m.month <= '2026-03';
            ''',
           explanation='''The partition restarts the total for each agent, and ORDER BY makes it cumulative. Filtering to
              the first quarter in WHERE happens before the window is computed.'''),
        SUMMARY(
            'Window functions compute over related rows and keep every row; GROUP BY collapses groups.',
            'PARTITION BY groups rows, ORDER BY orders them, and a frame clause limits which rows the function sees.',
            'ROW_NUMBER, RANK and DENSE_RANK differ in ties; add tie-breakers for deterministic results.',
            'LAG and LEAD compare with neighbouring rows; ordered aggregates give running totals and moving averages.',
            'Filter on window results in an outer query; ROW_NUMBER also deduplicates and keeps latest versions.',
        ),
    ])

L6 = lesson(
    'db-l6', 'CTEs, Recursive Queries, Views and Dates', 'db-m3',
    objectives=[
        'Structure complex queries as a sequence of named steps with common table expressions',
        'Write recursive CTEs to generate calendars and walk hierarchies',
        'Create views to give consistent names to common queries, and pivot rows into columns with CASE',
        'Work correctly with dates stored as ISO text: truncation, differences and gap filling',
    ],
    prerequisites=['Lesson 5 of this course'],
    references=[
        ('sqlite-view', 'CREATE VIEW'),
        ('pg-createview', 'CREATE VIEW in PostgreSQL'),
        ('sqlite-window', 'Window functions'),
        ('ddia', 'Chapter 2: graph-like data and recursive queries'),
    ],
    blocks=[
        P('''Analytical questions grow long. "For each district, which days had no transactions, and what was the running
           total including those empty days?" is one sentence, but the SQL needs several steps: build a list of days,
           combine it with districts, attach the transactions, then accumulate. Writing that as one nested query produces
           something nobody can read. This lesson covers the tools that keep such queries manageable: common table
           expressions for naming steps, recursion for calendars and hierarchies, views for reusing logic, CASE for
           reshaping results, and the date functions that analytical work depends on.'''),
        H('Common table expressions'),
        P('''A common table expression, introduced by WITH, defines a named temporary result that the rest of the query can use
           like a table. Several CTEs can follow each other, each building on the earlier ones, so a query reads top to
           bottom as a series of steps. CTEs replace deeply nested subqueries, and each step can be run on its own while
           debugging. The example uses daily transactions in two districts during the first week of March 2026.'''),
        CODE('sql', '''
            WITH daily AS (
                SELECT day, district, sum(amount) AS total, count(*) AS n
                FROM txn
                GROUP BY day, district
            ),
            district_avg AS (
                SELECT district, avg(total) AS avg_day
                FROM daily
                GROUP BY district
            )
            SELECT d.day, d.district, d.total, d.n, round(a.avg_day, 1) AS avg_day,
                   d.total > a.avg_day AS above_avg
            FROM daily AS d JOIN district_avg AS a USING (district)
            ORDER BY d.district, d.day;
            ''', result='''
            day | district | total | n | avg_day | above_avg
            2026-03-01 | Arafat | 1200 | 1 | 750.0 | 1
            2026-03-04 | Arafat | 800 | 1 | 750.0 | 1
            2026-03-05 | Arafat | 400 | 1 | 750.0 | 0
            2026-03-07 | Arafat | 600 | 1 | 750.0 | 0
            2026-03-01 | Ksar | 500 | 1 | 662.5 | 0
            2026-03-02 | Ksar | 300 | 1 | 662.5 | 0
            2026-03-04 | Ksar | 950 | 2 | 662.5 | 1
            2026-03-07 | Ksar | 900 | 1 | 662.5 | 1
            ''', run=True, db='daily'),
        P('''The first step totals each district's days, the second averages those daily totals, and the final query compares
           them. Each step has a name that says what it holds. But the averages are misleading, and the CTE structure makes
           it easy to see why: they cover only days with transactions. Arafat had no transactions on 2 and 3 March, and
           neither district had any on 6 March, so those days are missing from daily, and the averages ignore them.'''),
        H('Recursive CTEs: generating a calendar'),
        P('''A recursive CTE refers to itself. It has two parts joined by UNION ALL: an anchor query that produces the first
           rows, and a recursive query that produces new rows from the previous ones, repeated until it returns nothing.
           The commonest practical use is generating a series, such as every day of a period, which a table of events can
           never provide because it has no rows for days without events.'''),
        CODE('sql', '''
            WITH RECURSIVE calendar (day) AS (
                SELECT '2026-03-01'
                UNION ALL
                SELECT date(day, '+1 day') FROM calendar WHERE day < '2026-03-07'
            ),
            grid AS (
                SELECT c.day, d.district
                FROM calendar AS c CROSS JOIN (SELECT DISTINCT district FROM txn) AS d
            ),
            filled AS (
                SELECT g.day, g.district, coalesce(sum(t.amount), 0) AS total
                FROM grid AS g LEFT JOIN txn AS t ON t.day = g.day AND t.district = g.district
                GROUP BY g.day, g.district
            )
            SELECT district, count(*) AS days, sum(total = 0) AS empty_days, round(avg(total), 1) AS avg_day
            FROM filled
            GROUP BY district
            ORDER BY district;
            ''', result='''
            district | days | empty_days | avg_day
            Arafat | 7 | 3 | 428.6
            Ksar | 7 | 3 | 378.6
            ''', run=True, db='daily'),
        P('''The calendar CTE starts at 1 March and adds one day at a time until 7 March, giving seven rows. Crossing it with
           the districts gives a grid of every district on every day, and a LEFT JOIN to the transactions with coalesce
           turns missing days into zeros. The honest averages, 428.6 and 378.6, are much lower than the earlier ones,
           because each district had three days without any transaction. The WHERE condition in the recursive part is
           essential: without it, the recursion would never stop.'''),
        WARN('''A recursive CTE without a terminating condition runs until it exhausts memory or hits a limit. Always include
           a WHERE clause that eventually becomes false, and while developing, add a LIMIT to the outer query as a safety
           net.'''),
        H('Recursive CTEs: walking a hierarchy'),
        P('''The second classic use is a hierarchy stored with a self-referencing foreign key, as in the previous module. The
           anchor selects the starting node, and the recursive part joins children to the rows found so far. A depth
           column records how many levels down each row is, and a path column built by concatenation shows the route from
           the top. The example walks Mauritania's administrative areas, simplified to a few wilayas and moughataas.'''),
        CODE('sql', '''
            WITH RECURSIVE tree (area_id, name, depth, path) AS (
                SELECT area_id, name, 0, name FROM area WHERE parent_id IS NULL
                UNION ALL
                SELECT a.area_id, a.name, t.depth + 1, t.path || ' > ' || a.name
                FROM area AS a JOIN tree AS t ON a.parent_id = t.area_id
            )
            SELECT depth, name, path FROM tree WHERE depth = 2 ORDER BY path;
            ''', result='''
            depth | name | path
            2 | Ksar | Mauritania > Nouakchott-Ouest > Ksar
            2 | Tevragh Zeina | Mauritania > Nouakchott-Ouest > Tevragh Zeina
            2 | Arafat | Mauritania > Nouakchott-Sud > Arafat
            2 | Riyad | Mauritania > Nouakchott-Sud > Riyad
            2 | Rosso | Mauritania > Trarza > Rosso
            ''', run=True, db='daily'),
        P('''The query finds every area two levels below the country, however the tree is shaped, and shows the full path of
           each. Ordering by path groups areas under their parents. The same query with a different anchor, WHERE name =
           'Nouakchott-Sud', returns only that subtree, which is how a report can total transactions for a wilaya and
           everything inside it. The data shows only some moughataas of each wilaya, for brevity.'''),
        H('Gaps and islands'),
        P('''A frequent analytical question asks for runs of consecutive activity: streaks of days on which an agent made
           sales, periods during which a sensor reported continuously. The classic solution, known as gaps and islands,
           combines a window function with a grouping trick. Number the active days of each district in order with
           ROW_NUMBER, and subtract that number from the date. Within a run of consecutive days, the date and the row
           number both increase by one each day, so the difference stays constant; when a gap occurs, the date jumps and the
           difference changes. Grouping by the difference gives one group per island.'''),
        CODE('sql', '''
            WITH days AS (
                SELECT DISTINCT district, day FROM txn
            ),
            numbered AS (
                SELECT district, day,
                       julianday(day) - row_number() OVER (PARTITION BY district ORDER BY day) AS island
                FROM days
            )
            SELECT district, min(day) AS first_day, max(day) AS last_day, count(*) AS days
            FROM numbered
            GROUP BY district, island
            ORDER BY district, first_day;
            ''', result='''
            district | first_day | last_day | days
            Arafat | 2026-03-01 | 2026-03-01 | 1
            Arafat | 2026-03-04 | 2026-03-05 | 2
            Arafat | 2026-03-07 | 2026-03-07 | 1
            Ksar | 2026-03-01 | 2026-03-02 | 2
            Ksar | 2026-03-04 | 2026-03-04 | 1
            Ksar | 2026-03-07 | 2026-03-07 | 1
            ''', run=True, db='daily'),
        P('''Ksar was active on 1 and 2 March, then on the 4th, then on the 7th: three islands, the longest two days. The
           DISTINCT in the first step matters, because Ksar had two transactions on 4 March, and counting that day twice
           would break the arithmetic. The same pattern finds outages in sensor feeds, absences in attendance records and
           sessions in web logs.'''),
        TIP('''Databases treat CTEs differently. Some inline them into the main query so that the optimiser can see through
           them, others compute them once and store the result. SQLite and PostgreSQL accept AS MATERIALIZED or AS NOT
           MATERIALIZED after the CTE name to choose explicitly. For readability, use CTEs freely; for performance, look at
           the query plan, as module 4 shows, before deciding anything.'''),
        H('Views'),
        P('''A view is a named, stored query. Selecting from it runs the query, so the view always reflects the current data
           and stores no rows of its own. Views give consistent definitions to concepts that many queries need, such as
           active clients or daily totals including empty days, so that every report uses the same rule. They can also
           restrict what a user sees, exposing some columns or rows of a table and not others. Some databases, such as
           PostgreSQL, also offer materialised views, which store the result and are refreshed on demand, trading
           freshness for speed.'''),
        CODE('sql', '''
            CREATE VIEW daily_district_total AS
            WITH RECURSIVE calendar (day) AS (
                SELECT min(day) FROM txn
                UNION ALL
                SELECT date(day, '+1 day') FROM calendar WHERE day < (SELECT max(day) FROM txn)
            )
            SELECT c.day, d.district, coalesce(sum(t.amount), 0) AS total
            FROM calendar AS c
            CROSS JOIN (SELECT DISTINCT district FROM txn) AS d
            LEFT JOIN txn AS t ON t.day = c.day AND t.district = d.district
            GROUP BY c.day, d.district;

            SELECT day, district, total,
                   sum(total) OVER (PARTITION BY district ORDER BY day) AS running_total
            FROM daily_district_total
            WHERE district = 'Arafat'
            ORDER BY day;
            ''', result='''
            day | district | total | running_total
            2026-03-01 | Arafat | 1200 | 1200
            2026-03-02 | Arafat | 0 | 1200
            2026-03-03 | Arafat | 0 | 1200
            2026-03-04 | Arafat | 800 | 2000
            2026-03-05 | Arafat | 400 | 2400
            2026-03-06 | Arafat | 0 | 2400
            2026-03-07 | Arafat | 600 | 3000
            ''', run=True, db='daily', chain=True),
        P('''The view finds the first and last days in the data itself, so it adapts as new transactions arrive. The query on
           top of it is now short, and the running total correctly stays flat on empty days. Because every day is present,
           a LAG over this view really compares consecutive days, fixing the problem noted in the previous lesson.'''),
        H('Pivoting with CASE'),
        P('''Reports often want categories as columns: one row per district with a column per day, or one row per agent with a
           column per month. SQL produces rows, so pivoting uses conditional aggregation: sum(CASE WHEN condition THEN value
           END) for each desired column, or, in SQLite and PostgreSQL, the FILTER clause, sum(value) FILTER (WHERE
           condition). DuckDB and some warehouses also have a PIVOT statement. The column list must be written out, which
           is fine for a fixed set such as the days of a week.'''),
        CODE('sql', '''
            SELECT district,
                   sum(CASE WHEN strftime('%w', day) = '0' THEN total END) AS sun,
                   sum(CASE WHEN strftime('%w', day) = '1' THEN total END) AS mon,
                   sum(total) FILTER (WHERE strftime('%w', day) = '3') AS wed,
                   sum(total) FILTER (WHERE strftime('%w', day) = '6') AS sat,
                   sum(total) AS week
            FROM daily_district_total
            GROUP BY district
            ORDER BY district;
            ''', result='''
            district | sun | mon | wed | sat | week
            Arafat | 1200 | 0 | 800 | 600 | 3000
            Ksar | 500 | 300 | 950 | 900 | 2650
            ''', run=True, db='daily', chain=True),
        P('''strftime('%w', day) returns the day of the week as text from '0' for Sunday to '6' for Saturday; 1 March 2026 was
           a Sunday. The CASE and FILTER forms are equivalent; FILTER is shorter where it is supported. Only four day
           columns are shown to keep the output narrow; a full report would list all seven, and the week column confirms
           that nothing was lost in the pivot.'''),
        H('Dates stored as text'),
        P('''SQLite has no date type; dates are stored as ISO 8601 text, which sorts and compares correctly, and date functions
           interpret it. Other databases have real DATE and TIMESTAMP types with similar functions under different names.
           Four operations cover most needs: truncating to a period, with strftime('%Y-%m', day) for months; shifting, with
           date(day, '+7 days') or date(day, 'start of month'); measuring differences, with julianday(b) - julianday(a) in
           days; and extracting parts, such as the day of the week. Always state whether a range includes its end: day <
           '2026-04-01' is clearer and safer than day <= '2026-03-31' once times of day are involved.'''),
        CODE('sql', '''
            SELECT strftime('%Y-%m', '2026-03-07') AS month,
                   date('2026-03-07', 'start of month') AS month_start,
                   date('2026-03-07', 'start of month', '+1 month', '-1 day') AS month_end,
                   julianday('2026-03-07') - julianday('2026-02-26') AS days_between,
                   date('2026-02-26', '+3 days') AS plus_three;
            ''', result='''
            month | month_start | month_end | days_between | plus_three
            2026-03 | 2026-03-01 | 2026-03-31 | 9.0 | 2026-03-01
            ''', run=True, db='daily'),
        P('''Adding three days to 26 February gives 1 March, because 2026 is not a leap year; the date functions handle month
           lengths and leap years, which hand-written arithmetic on day numbers gets wrong. Time zones are the other trap:
           store timestamps in UTC, as text ending in Z or in a TIMESTAMP WITH TIME ZONE column, and convert to local time
           only for display. Mauritania uses UTC all year, which makes local and universal time coincide there, but data
           from partners in other countries will not.'''),
        H('Checking analytical queries'),
        P('''Analytical queries fail quietly: a wrong join or a missing day produces plausible numbers, not errors. Three habits
           catch most problems. Reconcile totals: the sum over a pivot, a view or a CTE chain should equal the sum over the
           raw table, as the week column did above. Count rows at each step: running a CTE on its own and checking its row
           count against expectations, seven days times two districts makes fourteen rows, exposes fan-out and lost rows
           immediately. Test edge cases on purpose: a district with no transactions at all, a month with a single day, a
           tie in a ranking. Writing these checks as queries that should return nothing, like the EXCEPT check of module 2,
           lets them run automatically in a pipeline, which is exactly what data quality tests in tools such as dbt
           do.'''),
        H('Common mistakes'),
        LIST(
            'Writing one deeply nested query instead of named CTE steps.',
            'Averaging over days with events only, forgetting days with none; generate a calendar.',
            'Recursive CTEs without a terminating condition.',
            'Defining the same business rule differently in many queries instead of once in a view.',
            'Doing date arithmetic by hand, ignoring month lengths, leap years and time zones.',
        ),
        EX('ex1', 'Generate a calendar',
           'Write a recursive CTE that lists dates.',
           '''Write a recursive CTE named calendar that produces every day from 2026-02-26 to 2026-03-02 inclusive, and
              select each day with its day of the week as a number from strftime('%w', day).''',
           solution='''
            WITH RECURSIVE calendar (day) AS (
                SELECT '2026-02-26'
                UNION ALL
                SELECT date(day, '+1 day') FROM calendar WHERE day < '2026-03-02'
            )
            SELECT day, strftime('%w', day) AS weekday FROM calendar;
            ''',
           expected='''
            day | weekday
            2026-02-26 | 4
            2026-02-27 | 5
            2026-02-28 | 6
            2026-03-01 | 0
            2026-03-02 | 1
            ''',
           hint='The anchor selects the first day; the recursive part adds one day while the day is before the last.',
           hints=["date(day, '+1 day') handles the end of February correctly."],
           checks=['WITH RECURSIVE', "date(day, '+1 day')"],
           lang='sql', db='daily',
           starter='''
            WITH RECURSIVE calendar (day) AS (
                SELECT '2026-02-26'
            )
            SELECT day FROM calendar;
            ''',
           explanation='''The recursion stops when the last generated day reaches 2 March. The date function moves from 28
              February to 1 March, since 2026 is not a leap year.'''),
        EX('ex2', 'Count empty days per district',
           'Combine a calendar with a LEFT JOIN.',
           '''Using the txn table, list each district with the number of days between 2026-03-01 and 2026-03-07 on which it
              had no transactions. Generate the calendar, cross join it with the districts, LEFT JOIN the transactions and
              count the days with no match. Order by district.''',
           solution='''
            WITH RECURSIVE calendar (day) AS (
                SELECT '2026-03-01'
                UNION ALL
                SELECT date(day, '+1 day') FROM calendar WHERE day < '2026-03-07'
            )
            SELECT d.district, count(*) AS empty_days
            FROM calendar AS c
            CROSS JOIN (SELECT DISTINCT district FROM txn) AS d
            LEFT JOIN txn AS t ON t.day = c.day AND t.district = d.district
            WHERE t.txn_id IS NULL
            GROUP BY d.district
            ORDER BY d.district;
            ''',
           expected='''
            district | empty_days
            Arafat | 3
            Ksar | 3
            ''',
           hint='After a LEFT JOIN, rows without a match have NULL in every column of the right-hand table.',
           hints=['Filter on t.txn_id IS NULL to keep only the days without a transaction.'],
           checks=['LEFT JOIN txn', 'IS NULL', 'WITH RECURSIVE'],
           lang='sql', db='daily',
           starter='''
            SELECT DISTINCT district FROM txn;
            ''',
           explanation='''Ksar had no transactions on 3, 5 and 6 March, and Arafat none on 2, 3 and 6 March. Counting
              rows of txn alone could never find these days, because they have no rows.'''),
        SUMMARY(
            'CTEs name the steps of a query, making long queries readable and debuggable.',
            'Recursive CTEs generate series such as calendars and walk hierarchies; always include a stopping condition.',
            'Fill gaps with a calendar and a LEFT JOIN, so averages and LAG treat missing days correctly.',
            'Views store a query under a name, so every report shares one definition; pivot with CASE or FILTER.',
            'Store dates as ISO text or real date types, use date functions for arithmetic, and keep timestamps in UTC.',
        ),
    ])

LESSONS = [L5, L6]

QUIZ = quiz('db-m3-quiz', 'Module 3 quiz: Analytical SQL', 'db-m3', difficulty='Intermediate', minutes=10, questions=[
    Q('mcq', 'What is the key difference between a window function and GROUP BY?',
      ['Window functions are faster', 'Window functions compute over related rows but keep every row; GROUP BY collapses groups', 'GROUP BY cannot use sum', 'Window functions only work on dates'], 1,
      '''A window function attaches its result to each row of the partition.''',
      ('sqlite-window', 'Introduction to window functions')),
    Q('code-output', 'Scores are 90, 80, 80 and 70. What does rank() OVER (ORDER BY score DESC) return for the four rows?',
      ['1, 2, 2, 4', '1, 2, 2, 3', '1, 2, 3, 4', '1, 1, 2, 3'], 0,
      '''rank leaves a gap after ties; dense_rank would give 1, 2, 2, 3.''',
      ('sqlite-window', 'Built-in window functions'),
      code='''
        SELECT score, rank() OVER (ORDER BY score DESC) FROM scores;
        ''', lang='sql'),
    Q('find-the-bug', 'This query should keep each district\'s top agent. Why does it fail?',
      ['row_number needs an argument', 'Window functions cannot be used in WHERE; rank in a CTE and filter outside it', 'PARTITION BY must come after ORDER BY', 'The table needs an index'], 1,
      '''WHERE is evaluated before window functions are computed.''',
      ('sqlite-window', 'Window functions'),
      code='''
        SELECT district, name, deposits
        FROM monthly_view
        WHERE row_number() OVER (PARTITION BY district ORDER BY deposits DESC) = 1;
        ''', lang='sql'),
    Q('mcq', 'What does lag(deposits) OVER (ORDER BY month) return for the first month?',
      ['0', 'NULL, unless a default is given', 'The first month\'s deposits', 'An error'], 1,
      '''There is no earlier row; the optional third argument supplies a default.''',
      ('sqlite-window', 'lag and lead')),
    Q('scenario', 'A table has no rows for days without transactions. A LAG-based day-over-day change looks wrong. Why?',
      ['LAG is unreliable', 'The previous row may be several days earlier; generate a calendar and LEFT JOIN to fill gaps', 'The ORDER BY should be DESC', 'Dates must be integers'], 1,
      '''LAG compares neighbouring rows, not neighbouring days.''',
      ('pg-window-tutorial', 'Window functions')),
    Q('mcq', 'Which frame gives a three-row moving average ending at the current row?',
      ['ROWS BETWEEN 2 PRECEDING AND CURRENT ROW', 'ROWS BETWEEN 3 PRECEDING AND CURRENT ROW', 'RANGE UNBOUNDED PRECEDING', 'ROWS BETWEEN CURRENT ROW AND 2 FOLLOWING'], 0,
      '''Two preceding rows plus the current row make three.''',
      ('sqlite-window', 'Frame specifications')),
    Q('true-false', 'True or false: a recursive CTE needs a condition that eventually stops producing new rows.',
      ['True', 'False'], 0,
      '''Without one, the recursion never ends.''',
      ('ddia', 'Recursive queries')),
    Q('mcq', 'What does a (non-materialised) view store?',
      ['A copy of the result rows', 'The query definition, run each time the view is selected', 'An index', 'A backup of the base tables'], 1,
      '''Materialised views, where available, store results and must be refreshed.''',
      ('sqlite-view', 'CREATE VIEW')),
    Q('code-output', "What does date('2026-02-26', '+3 days') return?",
      ['2026-03-01', '2026-02-29', '2026-03-02', 'NULL'], 0,
      '''February 2026 has 28 days, so three days after the 26th is 1 March.''',
      ('sqlite-view', 'Date functions in queries'),
      code='''
        SELECT date('2026-02-26', '+3 days');
        ''', lang='sql'),
    Q('multiple-answer', '''Which pivot the rows of a daily table into day-of-week columns in SQLite? (1) sum(CASE WHEN
       strftime('%w', day) = '1' THEN total END) (2) sum(total) FILTER (WHERE strftime('%w', day) = '1') (3) GROUP BY
       strftime('%w', day) alone (4) count(*) OVER ()''',
      ['1 and 2', '1 and 3', '2 and 4', 'All four'], 0,
      '''GROUP BY by weekday produces rows, not columns; conditional aggregation produces columns.''',
      ('pg-createview', 'Queries and views')),
])
