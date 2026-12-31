"""Data Platforms, lesson 10 (module 4): operating the platform. Imported by dpf_m4."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, lesson

LOADS = '''
import numpy as np
import pandas as pd

rng = np.random.default_rng(10)
days = pd.date_range("2026-03-01", periods=28, freq="D")
rows = (20_000 + 3_000 * (days.dayofweek == 4) - 6_000 * (days.dayofweek == 6)   # busy Fridays, quiet Sundays
        + rng.normal(0, 600, len(days))).round().astype(int)
rows[20] = 9_800                                       # 21 March: a partial load, half the files missing
loads = pd.DataFrame({"day": days, "rows": rows, "weekday": days.day_name().str[:3]})
'''

EDGES = '''
EDGES = {
    "bronze.transactions": ["silver.transactions"],
    "bronze.agents": ["silver.agents"],
    "silver.transactions": ["gold.daily_district", "gold.agent_float"],
    "silver.agents": ["gold.agent_float"],
    "gold.agent_float": ["dash.float_alerts", "ml.float_forecast"],
    "gold.daily_district": ["dash.district_report"],
}


def downstream(node):
    """Everything that reads node, directly or indirectly."""
    found, stack = set(), [node]
    while stack:
        for child in EDGES.get(stack.pop(), []):
            if child not in found:
                found.add(child)
                stack.append(child)
    return sorted(found)


def upstream(node):
    """Everything node is built from, directly or indirectly."""
    parents = {}
    for parent, children in EDGES.items():
        for child in children:
            parents.setdefault(child, []).append(parent)
    found, stack = set(), [node]
    while stack:
        for parent in parents.get(stack.pop(), []):
            if parent not in found:
                found.add(parent)
                stack.append(parent)
    return sorted(found)
'''

L10 = lesson(
    'dpf-l10', 'Operating the Platform: Observability, Lineage and Governance', 'dpf-m4',
    objectives=[
        'Monitor tables for freshness, volume, schema and distribution, against explicit service levels',
        'Record lineage as OpenLineage-style events and use the graph for impact and root-cause analysis',
        'Govern data with owners, a catalog, least-privilege access and masking views',
        'Delete personal data from immutable lake files, and keep retention and cost under control',
    ],
    prerequisites=['Lessons 1 to 9 of this course', 'MLOps: privacy and pseudonymisation'],
    references=[
        ('openlineage', 'The run event: jobs, runs and datasets'),
        ('openlineage-spec', 'The OpenLineage object model'),
        ('gdpr', 'Article 5 (storage limitation) and Article 17 (erasure)'),
        ('duckdb-parquet', 'Partitioned writes and the filename option'),
        ('postgres-rls', 'Row security policies'),
    ],
    blocks=[
        P('''A platform that is built is not a platform that works. Pipelines fail in ways that raise no error: an upstream system
           sends half a day's file, a column changes type, a job succeeds on yesterday's data because today's never arrived. The
           first sign is often a phone call from someone whose report looks wrong, by which time decisions may already rest on
           bad numbers. Operating a platform means finding such problems before users do, tracing them to their cause, and
           controlling who can see what. This final lesson covers the practices that make that possible, with the operator's
           platform as the running example.'''),
        H('Signals of data health'),
        TABLE(['Signal', 'Question', 'Typical check'], [
            ['freshness', 'Has the table been updated as often as promised?', 'age of the latest load against a service level'],
            ['volume', 'Did the expected amount of data arrive?', 'row count against a seasonal baseline'],
            ['schema', 'Did the structure change?', 'columns and types against the contract'],
            ['distribution', 'Do the values look as they usually do?', 'null rates, distinct counts, quantiles against history'],
            ['lineage', 'What feeds this table, and what does it feed?', 'a graph of jobs and datasets'],
        ]),
        P('''The first four describe a table; the fifth connects tables, which is what turns an alert into a diagnosis. All of them
           need a baseline: a check means nothing until someone has said what normal looks like, and how far from normal is
           worth waking someone for.'''),
        H('Freshness against service levels'),
        P('''A service level agreement for data states how fresh a table will be, for instance gold tables refreshed by 07:00 each
           day. Monitoring compares each table's last successful load with its allowed age. The check runs on its own schedule,
           separately from the pipelines, because a pipeline that never started cannot report that it is late.'''),
        CODE('python', '''
import pandas as pd

now = pd.Timestamp("2026-03-29 08:00")
tables = pd.DataFrame({
    "table": ["bronze.transactions", "silver.transactions", "gold.daily_district", "gold.agent_float"],
    "last_loaded": pd.to_datetime(["2026-03-29 07:55", "2026-03-29 06:10", "2026-03-28 06:30", "2026-03-29 07:00"]),
    "sla_hours": [1, 3, 24, 2],
})
tables["age_hours"] = ((now - tables["last_loaded"]).dt.total_seconds() / 3600).round(1)
tables["stale"] = tables["age_hours"] > tables["sla_hours"]
print(tables.to_string(index=False))
''', result='''
                          table         last_loaded  sla_hours  age_hours  stale
            bronze.transactions 2026-03-29 07:55:00          1        0.1  False
            silver.transactions 2026-03-29 06:10:00          3        1.8  False
            gold.daily_district 2026-03-28 06:30:00         24       25.5   True
               gold.agent_float 2026-03-29 07:00:00          2        1.0  False
            ''', run=True),
        P('''The daily district table was last loaded 25.5 hours ago against a 24-hour promise, so it is stale, although its inputs
           are fresh: the problem lies in its own job, not upstream. That one comparison already narrows the search. Service
           levels should be agreed with the people who use each table, not set by engineers alone, and a table nobody depends on
           needs no alert at all.'''),
        H('Volume against a seasonal baseline'),
        P('''Row counts vary with the calendar: in this synthetic data Fridays are busy and Sundays quiet. Comparing today with
           yesterday would raise an alarm every Friday and Sunday. A better baseline compares each day with the median of the
           same weekday over the previous three weeks, and alerts when the ratio moves more than 20% from 1. The median resists
           the occasional bad day in the history, as module 3 of the data analysis course showed for outliers.'''),
        CODE('python', LOADS + '''
previous = loads.groupby("weekday")["rows"].transform(lambda s: s.shift(1).rolling(3, min_periods=2).median())
loads["expected"] = previous
loads["ratio"] = (loads["rows"] / loads["expected"]).round(2)
loads["alert"] = (loads["ratio"] - 1).abs() > 0.2
print(loads.tail(8).to_string(index=False))
print("alerts:", loads.loc[loads["alert"], "day"].dt.date.astype(str).tolist())
''', result='''
                   day  rows weekday  expected  ratio  alert
            2026-03-21  9800     Sat   20237.5   0.48   True
            2026-03-22 13332     Sun   13417.0   0.99  False
            2026-03-23 19544     Mon   19565.0   1.00  False
            2026-03-24 20389     Tue   19730.0   1.03  False
            2026-03-25 19922     Wed   19547.0   1.02  False
            2026-03-26 18878     Thu   19851.0   0.95  False
            2026-03-27 22746     Fri   23076.0   0.99  False
            2026-03-28 20608     Sat   19969.0   1.03  False
            alerts: ['2026-03-21']
            ''', run=True),
        P('''The partial load of 21 March, at 48% of the usual Saturday, is the only alert in the month, and quiet Sundays raise
           none because each is compared with earlier Sundays. The shift(1) matters: the baseline for a day uses only earlier
           weeks, never the day itself, which is the same discipline as avoiding leakage in a model. The 20% threshold is a
           choice; tighter catches more real problems and raises more false alarms, and the right setting is the one the team
           still respects after a month.'''),
        H('Schema drift'),
        P('''Lesson 1 described contracts between layers. Checking them means comparing the incoming structure with the agreed
           one before loading: columns that disappeared, columns that appeared, and columns whose type changed.'''),
        CODE('python', '''
contract = {"txn_id": "BIGINT", "day": "DATE", "agent_id": "INTEGER", "amount": "INTEGER", "kind": "VARCHAR"}
incoming = {"txn_id": "BIGINT", "day": "VARCHAR", "agent_id": "INTEGER", "amount": "INTEGER", "channel": "VARCHAR"}
drift = {
    "missing": sorted(contract.keys() - incoming.keys()),
    "unexpected": sorted(incoming.keys() - contract.keys()),
    "changed": sorted(c for c in contract.keys() & incoming.keys() if contract[c] != incoming[c]),
}
print(drift)
''', result='''
            {'missing': ['kind'], 'unexpected': ['channel'], 'changed': ['day']}
            ''', run=True),
        P('''Each kind of drift calls for a different response. A missing column breaks consumers, so the load should stop. A new
           column is usually harmless and can be logged for review. A changed type, here a date arriving as text, may load
           without error and then break every date filter downstream, so it should stop the load too. Writing these decisions
           down per table, block or warn, is part of the contract.'''),
        H('Distribution checks'),
        P('''A load can arrive on time, at the right volume and with the right schema, and still be wrong: every amount multiplied
           by 100 after a currency change, or a district column suddenly all null because a join key changed upstream. Distribution
           checks compare simple statistics with their history: the share of nulls in each column, the number of distinct values,
           the minimum, median and maximum of numeric columns, the share of each category. The robust methods of the data
           quality lesson apply directly: compare against medians and spreads that one bad day cannot distort. dbt tests from
           lesson 6 cover the rules that must always hold; distribution checks cover what is merely unusual.'''),
        H('Lineage: from alert to cause'),
        P('''Lineage records which jobs read which datasets and write which others. It answers two questions that come up in every
           incident. When a source breaks, what is affected downstream, and who must be told? When a dashboard looks wrong, which
           upstream tables could be responsible? Both are graph traversals. The graph below is the operator's platform; dbt
           produces the same structure from ref(), as lesson 6 showed.'''),
        CODE('python', EDGES + '''
print("silver.agents affects:", downstream("silver.agents"))
print("dash.float_alerts depends on:", upstream("dash.float_alerts"))
''', result='''
            silver.agents affects: ['dash.float_alerts', 'gold.agent_float', 'ml.float_forecast']
            dash.float_alerts depends on: ['bronze.agents', 'bronze.transactions', 'gold.agent_float', 'silver.agents', 'silver.transactions']
            ''', run=True),
        P('''A problem in the agents table reaches the float alerts dashboard and the forecasting model, so their owners need a
           warning, while the district report is unaffected and can be left alone. In the other direction, a wrong number in
           the float alerts can only come from five datasets, so the investigation starts there and with the freshness and
           volume checks on each.'''),
        P('''OpenLineage is an open standard for collecting this graph automatically. Each job run emits events naming the job, the
           run and the input and output datasets; integrations for Airflow, Spark and dbt emit them without code changes, and a
           server such as Marquez stores the graph. The event below has the shape of a completed run event. Real runs get a fresh
           unique run id; the example derives a stable one so that its output can be checked.'''),
        CODE('python', '''
import json
import uuid

event = {
    "eventType": "COMPLETE",
    "eventTime": "2026-03-29T07:00:00Z",
    "producer": "https://example.org/course-pipeline",
    "schemaURL": "https://openlineage.io/spec/2-0-2/OpenLineage.json#/$defs/RunEvent",
    "run": {"runId": str(uuid.uuid5(uuid.NAMESPACE_URL, "build_agent_float/2026-03-29"))},
    "job": {"namespace": "platform", "name": "build_agent_float"},
    "inputs": [{"namespace": "lake", "name": "silver.transactions"}, {"namespace": "lake", "name": "silver.agents"}],
    "outputs": [{"namespace": "lake", "name": "gold.agent_float"}],
}
print(event["run"]["runId"])
print([d["name"] for d in event["inputs"]], "->", [d["name"] for d in event["outputs"]])
print(len(json.dumps(event)), "bytes as JSON")
''', result='''
            4f55df7d-e940-5d96-b5e6-43805bc24b59
            ['silver.transactions', 'silver.agents'] -> ['gold.agent_float']
            495 bytes as JSON
            ''', run=True),
        H('Ownership and the catalog'),
        P('''Every dataset needs an owner: a named team that answers questions about it, approves changes, and is alerted when it
           breaks. A catalog is where that and everything else a consumer needs to know is recorded. It can be a dedicated tool,
           such as DataHub or OpenMetadata, or for a small platform the documentation dbt generates, provided it is kept
           current.'''),
        TABLE(['Catalog field', 'Example for gold.agent_float'], [
            ['description', 'end-of-day float per agent, one row per agent and day'],
            ['owner', 'agent network analytics team'],
            ['sensitivity', 'internal; contains no personal data'],
            ['freshness', 'by 07:00 daily, two-hour tolerance'],
            ['upstream and consumers', 'from lineage, generated automatically'],
            ['tests', 'unique (agent_id, day); float not null; float at least zero'],
        ]),
        H('Access control and masking'),
        P('''The principle of least privilege says each person and service gets the access their work needs and no more. In
           practice, access is granted to roles, such as analyst, engineer and finance, never to individuals directly, and
           sensitive columns are exposed through views that mask or omit them. DuckDB, a single-user engine, has no users or
           grants, but the view pattern is the same everywhere; PostgreSQL and cloud warehouses add GRANT statements on the views
           and row-level security policies that filter rows by role.'''),
        CODE('python', '''
import duckdb

con = duckdb.connect()
con.execute("""
    CREATE TABLE customers AS SELECT * FROM (VALUES
        (1, 'Aminata Sall', '+22236123456', 'Ksar'),
        (2, 'Moussa Ba', '+22246987654', 'Arafat'),
        (3, 'Fatimetou Mint Ahmed', '+22222334455', 'Riyad')
    ) AS t(customer_id, name, phone, district)
""")
con.execute("""
    CREATE VIEW customers_for_analysts AS
    SELECT customer_id, district, '*******' || right(phone, 4) AS phone_masked
    FROM customers
""")
for row in con.execute("SELECT * FROM customers_for_analysts ORDER BY customer_id").fetchall():
    print(row)
''', result='''
            (1, 'Ksar', '*******3456')
            (2, 'Arafat', '*******7654')
            (3, 'Riyad', '*******4455')
            ''', run=True),
        P('''Analysts see districts and the last four digits of each phone number, enough to confirm a customer on a support call,
           and never the full number or the name. In a multi-user database, analysts would be granted SELECT on the view and no
           privilege on the table. The names and numbers here are invented. For identifiers that must still be joinable without
           being readable, the keyed pseudonyms of the MLOps course are the right tool.'''),
        H('Retention and the right to erasure'),
        P('''Data protection law, such as the European Union's GDPR, which applies to many organisations serving Europeans and has
           inspired laws across Africa, requires that personal data be kept no longer than necessary and that people can ask for
           theirs to be erased. Lake files make that harder than in a database: Parquet files are immutable, so deleting one
           person's rows means rewriting every file that contains them. The example writes a small partitioned table, finds the
           files holding customer 17, and rewrites each without that customer.'''),
        CODE('python', '''
import pathlib

import duckdb

con = duckdb.connect()
con.execute("""
    CREATE TABLE txn AS
    SELECT i AS txn_id, DATE '2026-03-01' + CAST(i % 5 AS INTEGER) AS day,
           (i % 37) + 1 AS customer_id, (i * 37) % 5000 + 100 AS amount
    FROM range(2000) AS t(i)
""")
pathlib.Path("lake").mkdir(exist_ok=True)
con.execute("COPY txn TO 'lake/txn' (FORMAT parquet, PARTITION_BY (day))")

SOURCE = "read_parquet('lake/txn/*/*.parquet', filename = true, hive_partitioning = true)"
hits = con.execute(f"SELECT filename, count(*) FROM {SOURCE} WHERE customer_id = 17 GROUP BY filename ORDER BY filename").fetchall()
for name, n in hits:
    print(name, n)

for name, _ in hits:                                       # rewrite each affected file without the customer
    con.execute(f"COPY (SELECT * FROM read_parquet('{name}') WHERE customer_id <> 17) TO '{name}.tmp' (FORMAT parquet)")
    pathlib.Path(name + ".tmp").replace(name)

print(con.execute(f"SELECT count(*), count(*) FILTER (WHERE customer_id = 17) FROM {SOURCE}").fetchone())
''', result='''
            lake/txn/day=2026-03-01/data_0.parquet 11
            lake/txn/day=2026-03-02/data_0.parquet 11
            lake/txn/day=2026-03-03/data_0.parquet 11
            lake/txn/day=2026-03-04/data_0.parquet 11
            lake/txn/day=2026-03-05/data_0.parquet 10
            (1946, 0)
            ''', run=True),
        P('''The customer's 54 transactions were spread over all five partitions, so erasing one person rewrote every file, and on a
           real lake that can mean terabytes. Three practices keep this manageable. Keep personal data in few, clearly marked
           tables, and refer to people elsewhere by pseudonymous keys, so that most tables never need rewriting. Use a table format
           that supports deletes, such as Delta Lake or Iceberg, which records deletions without rewriting at once and compacts
           later. And remember time travel: old versions still hold the deleted rows until they are expired and vacuumed, so a
           deletion is complete only when the retention of old versions has passed. Retention itself is a policy written per
           table, such as raw API responses for 90 days and aggregated gold tables indefinitely, and enforced by scheduled jobs
           that drop expired partitions.'''),
        WARN('''This lesson describes engineering practice, not legal advice. Which law applies, what counts as personal data, and
           how long records must be kept, for instance for financial regulation, are questions for the organisation's legal and
           compliance staff.'''),
        H('Cost'),
        P('''Cloud platforms charge for storage, for compute and for data scanned or moved, and costs grow quietly. The habits that
           keep them down are the ones this course has taught for performance: columnar formats and partitioning so that queries
           read less, incremental models instead of full rebuilds, compaction of small files, retention policies that delete what
           nobody needs, and single-machine engines where data is small. Tag every job and table with its owner, so that costs, like
           alerts, reach the people who can act on them.'''),
        H('Common mistakes'),
        LIST(
            'Monitoring only whether jobs succeeded, not whether the data they produced is right.',
            'Volume checks that ignore weekly and seasonal patterns, producing alerts nobody reads.',
            'Datasets without owners, so alerts go to everyone and therefore to nobody.',
            'Granting access to individuals on base tables instead of roles on views.',
            'Treating a deletion as complete while time-travel versions still hold the data.',
        ),
        EX('ex1', 'A freshness monitor',
           'Flag tables that missed their service level.',
           '''The starter defines the time of the check and, for each table, its last successful load and allowed age in hours.
              Print the names of stale tables in alphabetical order, then the age in hours, rounded to 1 decimal, of the most
              overdue table relative to its service level.''',
           solution='''
from datetime import datetime

now = datetime(2026, 3, 29, 9, 0)
tables = {
    "gold.agent_float": (datetime(2026, 3, 29, 6, 30), 2),
    "gold.daily_district": (datetime(2026, 3, 28, 7, 0), 24),
    "silver.agents": (datetime(2026, 3, 27, 23, 0), 24),
    "silver.transactions": (datetime(2026, 3, 29, 8, 15), 3),
}
age = {name: (now - loaded).total_seconds() / 3600 for name, (loaded, _) in tables.items()}
stale = sorted(name for name, (_, sla) in tables.items() if age[name] > sla)
print(stale)
worst = max(stale, key=lambda name: age[name] - tables[name][1])
print(worst, round(age[worst], 1))
''',
           expected='''
            ['gold.agent_float', 'gold.daily_district', 'silver.agents']
            silver.agents 34.0
            ''',
           hint='Compute each age as (now - loaded).total_seconds() / 3600.',
           hints=['A table is stale when its age exceeds its service level.',
                  'The most overdue table has the largest age minus service level.'],
           checks=['total_seconds() / 3600', 'age[name] - tables[name][1]'],
           starter='''
from datetime import datetime

now = datetime(2026, 3, 29, 9, 0)
tables = {
    "gold.agent_float": (datetime(2026, 3, 29, 6, 30), 2),
    "gold.daily_district": (datetime(2026, 3, 28, 7, 0), 24),
    "silver.agents": (datetime(2026, 3, 27, 23, 0), 24),
    "silver.transactions": (datetime(2026, 3, 29, 8, 15), 3),
}
''',
           explanation='''Three tables are stale; silver.agents is 10 hours past its service level, the most overdue, and since
              gold.agent_float reads it, the agents load is the place to start.'''),
        EX('ex2', 'Impact analysis',
           'Find everything downstream of a broken dataset.',
           '''The starter defines the lineage graph of this lesson as a dictionary from each dataset to the datasets built from it.
              Write downstream(node), returning the sorted list of every dataset that depends on node directly or indirectly, and
              print the result for bronze.transactions and for gold.daily_district.''',
           solution=EDGES + '''
print(downstream("bronze.transactions"))
print(downstream("gold.daily_district"))
''',
           expected='''
            ['dash.district_report', 'dash.float_alerts', 'gold.agent_float', 'gold.daily_district', 'ml.float_forecast', 'silver.transactions']
            ['dash.district_report']
            ''',
           hint='Walk the graph with a stack, adding each child not seen before.',
           hints=['Start with stack = [node] and found = set().',
                  'Pop a node, push each of its children that is not yet in found.'],
           checks=['def downstream(node)', 'stack.pop()'],
           starter='''
EDGES = {
    "bronze.transactions": ["silver.transactions"],
    "bronze.agents": ["silver.agents"],
    "silver.transactions": ["gold.daily_district", "gold.agent_float"],
    "silver.agents": ["gold.agent_float"],
    "gold.agent_float": ["dash.float_alerts", "ml.float_forecast"],
    "gold.daily_district": ["dash.district_report"],
}
''',
           explanation='''A failure in the raw transactions reaches six datasets, including both dashboards and the model, while
              the district table feeds only its report: the graph tells whom to warn.'''),
        SUMMARY(
            'Monitor freshness, volume, schema and distribution against baselines and agreed service levels.',
            'Compare volume with the same weekday in earlier weeks, using only past data.',
            'Lineage turns alerts into diagnoses: downstream for impact, upstream for causes; OpenLineage collects it.',
            'Give every dataset an owner and a catalog entry; grant roles access to masking views, not base tables.',
            'Erasure in a lake means rewriting files and expiring old versions; set retention per table.',
        ),
    ])
