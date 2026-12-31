"""Data Platforms, module 1: architecture and ingestion."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, F, lesson, quiz

M = ('dpf-m1', 'Architecture and Ingestion')

LAND = '''
import json
import pathlib
import shutil

import duckdb
import numpy as np

root = pathlib.Path("platform")
shutil.rmtree(root, ignore_errors=True)


def land(day, n, seed):
    """Ingestion: write one day of raw events as JSON lines into the bronze layer."""
    rng = np.random.default_rng(seed)
    folder = root / "bronze" / f"day={day}"
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "events.jsonl", "w", encoding="utf-8") as f:
        for i in range(n):
            event = {"txn_id": f"{day}-{i:05d}", "agent_id": int(rng.integers(1, 6)),
                     "kind": str(rng.choice(["deposit", "withdrawal"], p=[0.6, 0.4])),
                     "amount": int(rng.lognormal(7.5, 0.8)) if rng.random() > 0.01 else -1}
            f.write(json.dumps(event) + "\\n")


for day, seed in [("2026-03-01", 1), ("2026-03-02", 2)]:
    land(day, 1_000, seed)
'''

API = '''
import random


class FakeLedgerAPI:
    """A stand-in for a paginated HTTP API, so the examples run without a network.
    get() returns what a real client would see: a status code, headers and a JSON body."""

    def __init__(self, n=95, fail_on=(), throttle_on=()):
        self.records = [{"id": i, "agent_id": 1 + i % 5, "amount": 250 * (1 + i % 17),
                         "updated_at": f"2026-03-{1 + i % 28:02d}T10:00:00"} for i in range(1, n + 1)]
        self.calls = 0
        self.fail_on, self.throttle_on = set(fail_on), set(throttle_on)

    def get(self, params):
        self.calls += 1
        if self.calls in self.throttle_on:
            return {"status": 429, "headers": {"Retry-After": "2"}, "body": None}
        if self.calls in self.fail_on:
            return {"status": 503, "headers": {}, "body": None}
        since = params.get("updated_since", "")
        matching = [r for r in self.records if r["updated_at"] >= since]
        after, limit = params.get("after", 0), min(params.get("limit", 20), 50)
        page = [r for r in matching if r["id"] > after][:limit]
        more = bool(page) and page[-1]["id"] < matching[-1]["id"]
        return {"status": 200, "headers": {},
                "body": {"data": page, "next_cursor": page[-1]["id"] if more else None}}
'''

L1 = lesson(
    'dpf-l1', 'Data Platform Architecture', 'dpf-m1',
    objectives=[
        'Name the layers of a data platform and the job each one does',
        'Derive architecture choices from requirements: latency, volume, freshness, consumers and compliance',
        'Explain batch, streaming, ETL, ELT and the bronze, silver and gold layers',
        'Make loads idempotent and size storage from measured bytes per row',
    ],
    prerequisites=['Python Craft', 'Databases and Data Modelling', 'Data Pipelines (course in this track)'],
    references=[
        ('ddia', 'Chapter 1: reliable, scalable and maintainable applications'),
        ('lakehouse-paper', 'Section 2: the motivation for lakehouses'),
        ('airflow-best-practices', 'Writing a DAG: idempotent tasks'),
        ('duckdb-parquet', 'Partitioned writes'),
    ],
    blocks=[
        P('''A data platform is the set of systems that moves data from where it is produced to where it is used, and keeps it
           trustworthy on the way. A mobile-money operator records millions of transactions in its operational database;
           finance needs daily reconciliations, the risk team needs fraud signals within seconds, analysts need a year of
           history to study agent behaviour, and the regulator needs reports that can be reproduced exactly. No single
           database serves all of them well. The platform is the arrangement of ingestion, storage, processing and serving
           components that does, and this course builds each of them on a laptop with free tools.'''),
        P('''The examples follow a fictional mobile-money operator in Nouakchott. Every dataset is synthetic, generated in code,
           so the course can show realistic volumes and problems without using anyone's real transactions.'''),
        H('The layers of a platform'),
        TABLE(['Layer', 'Job', 'Examples (local and free / managed)'], [
            ['sources', 'where data is created', 'operational databases, APIs, files from partners, event streams, sensors'],
            ['ingestion', 'copy data in, reliably and incrementally', 'Python scripts, Kafka Connect / managed connectors'],
            ['storage', 'keep raw and processed data durably and cheaply', 'local Parquet files, MinIO / object storage'],
            ['processing', 'clean, join and aggregate', 'DuckDB, dbt, Spark / warehouse compute'],
            ['serving', 'deliver data in the shape each consumer needs', 'tables, dashboards, APIs, feature stores'],
            ['orchestration', 'run steps in order, on schedule, with retries', 'Airflow, cron / managed Airflow'],
            ['governance and monitoring', 'know what data exists, who may use it, and whether it is healthy', 'data catalogues, lineage, tests, alerts'],
        ]),
        P('''The first five layers form the path data travels; the last two span all of them. A useful habit when meeting any
           platform is to trace one record end to end: where it is created, how it enters, where each copy lives, which jobs
           transform it, and who reads the result. Every box on an architecture diagram should correspond to a step on that
           path, and every step should have an owner.'''),
        H('Requirements come first'),
        P('''Architectures are often chosen by fashion: a company adopts a streaming platform because others have, then discovers
           that every consumer reads the data once a day. Start instead from requirements, stated as numbers where possible.
           How fresh must the data be when it is read: seconds, hours, a day? How much arrives per day, and how fast is it
           growing? Who reads it, with which tools, and how often? Which rules apply: retention periods, personal-data
           protection, audit trails? The answers rule out most options before any tool is named.'''),
        TABLE(['Requirement', 'If the answer is...', 'It suggests'], [
            ['freshness', 'next morning is fine', 'daily batch jobs; the simplest architecture'],
            ['freshness', 'within seconds', 'a stream (Kafka) and stream processing for that use case only'],
            ['volume', 'gigabytes per day', 'a single machine with DuckDB or a small warehouse'],
            ['volume', 'terabytes per day', 'distributed processing (Spark) and object storage'],
            ['consumers', 'analysts writing SQL', 'a warehouse or lakehouse with modelled tables'],
            ['consumers', 'an application making decisions', 'a low-latency serving store or API'],
            ['compliance', "reproduce last year's report", 'immutable raw data, versioned transformations, snapshots'],
        ]),
        H('Batch and streaming, ETL and ELT'),
        P('''Batch processing handles data in chunks on a schedule: every night, the day's transactions are loaded and
           aggregated. Streaming processes each event as it arrives. Batch is simpler to build, test, rerun and reason about;
           streaming is necessary only when decisions must be made within seconds, such as blocking a fraudulent
           transfer. Many platforms combine them, streaming the few signals that need it and batching the rest; the old
           Lambda architecture ran both paths over the same data, while the Kappa architecture treats everything as a stream
           and replays the log to recompute history. Most teams should start with batch and add streaming where a
           requirement demands it.'''),
        P('''ETL, extract, transform, load, cleaned and reshaped data before loading it into an expensive warehouse. ELT loads raw
           data first and transforms it inside the warehouse or lakehouse with SQL, which became practical once storage was
           cheap and compute could scale on demand. ELT keeps the raw data, so transformations can be fixed and rerun, and it
           lets analysts own transformations written in SQL, the approach dbt formalises in module 3.'''),
        H('Bronze, silver and gold'),
        P('''A common way to organise storage is in layers of increasing refinement, often called bronze, silver and gold, or raw,
           cleaned and curated. Bronze holds data exactly as received, never edited, so any later step can be rebuilt from it.
           Silver holds cleaned, typed and deduplicated records, with invalid rows removed or quarantined. Gold holds
           business-level tables: daily totals per agent, a star schema, features for a model. The example below builds all
           three for two days of synthetic transactions, using JSON lines for bronze, partitioned Parquet for silver and a
           DuckDB query for gold.'''),
        CODE('python', LAND + '''
print(sorted(str(p.relative_to(root)).replace("\\\\", "/") for p in root.rglob("*.jsonl")))
''', result='''
            ['bronze/day=2026-03-01/events.jsonl', 'bronze/day=2026-03-02/events.jsonl']
            ''', run=True, chain=True),
        P('''Each day's raw file sits in a folder named day=2026-03-01. This naming convention, called Hive-style partitioning,
           lets query engines read the partition value from the path and skip folders that a query does not need. About one
           event in a hundred carries an invalid amount of -1, the kind of defect real sources contain.'''),
        CODE('python', '''
con = duckdb.connect()
con.execute("""
    COPY (
        SELECT txn_id, agent_id, kind, amount, CAST(day AS DATE) AS day
        FROM read_json_auto('platform/bronze/*/*.jsonl', hive_partitioning = true)
        WHERE amount > 0
    ) TO 'platform/silver' (FORMAT parquet, PARTITION_BY (day), OVERWRITE_OR_IGNORE)
""")
print(sorted(str(p.relative_to(root)).replace("\\\\", "/") for p in root.rglob("*.parquet")))
gold = con.execute("""
    SELECT day, kind, count(*) AS n, CAST(sum(amount) AS BIGINT) AS total
    FROM read_parquet('platform/silver/*/*.parquet', hive_partitioning = true)
    GROUP BY day, kind ORDER BY day, kind
""").df()
print(gold)
''', result='''
            ['silver/day=2026-03-01/data_0.parquet', 'silver/day=2026-03-02/data_0.parquet']
                     day        kind    n    total
            0 2026-03-01     deposit  595  1489262
            1 2026-03-01  withdrawal  395   956162
            2 2026-03-02     deposit  578  1464948
            3 2026-03-02  withdrawal  415  1113287
            ''', run=True, chain=True),
        P('''One SQL statement read every bronze file, took the day from the folder names, dropped invalid amounts, and wrote
           typed Parquet partitioned by day: that is the silver layer. The gold query aggregates silver into daily totals by
           type. 990 of the first day's 1,000 events and 993 of the second's survived the amount rule; in a production
           pipeline, the rejected rows would go to a quarantine table with their reasons, as in the Data Analysis course,
           rather than vanish.'''),
        H('Idempotent loads'),
        P('''Jobs fail and are rerun; schedulers retry; someone reruns last Tuesday after fixing a bug. A load is idempotent when
           running it twice has the same effect as running it once. Appending is not idempotent: a retried append duplicates
           the day. Replacing the partition being loaded is: delete that day's rows and insert them again, inside one
           transaction so that readers never see the day half-loaded.'''),
        CODE('python', '''
con.execute("CREATE TABLE silver AS SELECT * FROM read_parquet('platform/silver/*/*.parquet', hive_partitioning = true)")
con.execute("CREATE TABLE appended AS SELECT * FROM silver WHERE false")
con.execute("CREATE TABLE replaced AS SELECT * FROM silver WHERE false")


def load_append(day):
    con.execute("INSERT INTO appended SELECT * FROM silver WHERE day = ?", [day])


def load_replace(day):
    con.execute("BEGIN")
    con.execute("DELETE FROM replaced WHERE day = ?", [day])
    con.execute("INSERT INTO replaced SELECT * FROM silver WHERE day = ?", [day])
    con.execute("COMMIT")


for attempt in range(2):          # the same day loaded twice, as after a retry
    load_append("2026-03-01")
    load_replace("2026-03-01")
print(con.execute("SELECT (SELECT count(*) FROM appended), (SELECT count(*) FROM replaced)").fetchone())
''', result='''
            (1980, 990)
            ''', run=True, chain=True),
        P('''After two runs, the appended table holds 1,980 rows, every transaction twice, and every total built on it is doubled;
           the replaced table holds the correct 990. The same principle applies at every layer: write each output to a
           location determined by its inputs, a partition, a dated folder, a key, and overwrite it on rerun. Airflow's own
           best-practice guide asks for exactly this, because its retries assume tasks can safely run again.'''),
        H('Sizing from measurement'),
        P('''How much storage will a year of data need? Guessing produces numbers off by orders of magnitude. Measuring bytes per
           row on a realistic sample and multiplying is quick and defensible. The sample here has only four columns, so the
           absolute numbers are small, but the method is general.'''),
        CODE('python', '''
raw = sum(p.stat().st_size for p in root.rglob("*.jsonl"))
parquet = sum(p.stat().st_size for p in root.rglob("*.parquet"))
rows = 2_000
print("bytes per row: JSON", round(raw / rows), "| Parquet", round(parquet / rows, 1))
per_day = 2_000_000
print("GB per year at 2 million rows a day: JSON", round(per_day * raw / rows * 365 / 1e9, 1),
      "| Parquet", round(per_day * parquet / rows * 365 / 1e9, 1))
''', result='''
            bytes per row: JSON 83 | Parquet 10.4
            GB per year at 2 million rows a day: JSON 60.6 | Parquet 7.6
            ''', run=True, chain=True),
        P('''Raw JSON lines take about 83 bytes per event; columnar, compressed Parquet about 10. At two million events a day, a
           year of bronze JSON is around 61 GB and a year of silver Parquet under 8 GB, both comfortably within one laptop
           disk. That single calculation removes the case for a distributed cluster at this scale. Real tables are wider, and
           ratios vary with the data, so measure on a sample of the real thing; module 2 explains why columnar formats
           compress so well.'''),
        TIP('''Keep units honest: 1e9 bytes is a gigabyte in the decimal sense that storage vendors use. Operating systems often
           report gibibytes, 2 to the power 30 bytes, about 7 percent larger. For capacity planning, the difference matters
           less than the habit of measuring.'''),
        H('Contracts between layers'),
        P('''Each boundary in the platform is an agreement between a producer and its consumers: the silver transactions table
           will have these columns with these types, one row per transaction, refreshed by 06:00 every day, owned by this team.
           Writing such agreements down, as data contracts, turns surprises into negotiations. When the source team wants to
           rename a column, the contract tells them who will break; when a consumer needs hourly freshness, the contract
           says that is a new requirement, not a bug. Contracts are enforced with the tests and monitoring of later modules:
           schema checks at ingestion, dbt tests on models, freshness alerts. A platform without them still has contracts,
           but they are implicit, discovered only when something breaks.'''),
        H('Choosing components without spending money'),
        P('''Everything in this course runs on one machine with open-source tools: Python and DuckDB for processing and as a local
           warehouse, Parquet files for storage, dbt for SQL transformations, Spark in local mode, Airflow for orchestration.
           Each has a managed cloud equivalent: object storage for the files, a cloud warehouse for DuckDB, a managed Spark
           service, managed Airflow. The concepts transfer directly; what changes is who operates the servers and how the bill
           grows. Cloud free tiers exist, but they change, and a forgotten resource can generate charges, so this course never
           requires a cloud account. When a lesson mentions a cloud service, it is to show where the local tool fits in a
           larger deployment.'''),
        H('Common mistakes'),
        LIST(
            'Choosing tools before writing down freshness, volume, consumer and compliance requirements.',
            'Building streaming pipelines for data that every consumer reads once a day.',
            'Editing or deleting raw data, so later steps cannot be rebuilt.',
            'Appending on every run, so retries and backfills duplicate data.',
            'Estimating storage without measuring bytes per row on realistic samples.',
        ),
        EX('ex1', 'Size a year of storage',
           'Estimate storage from measured bytes per row.',
           '''A partner sends 350,000 records a day. A sample of 5,000 records takes 2,100,000 bytes as CSV and 290,000 bytes as
              Parquet. Print the yearly storage in gigabytes (1e9 bytes) for each format, rounded to one decimal, CSV first,
              then the ratio of CSV to Parquet size rounded to one decimal.''',
           solution='''
per_day = 350_000
sample_rows, csv_bytes, parquet_bytes = 5_000, 2_100_000, 290_000
csv_year = per_day * csv_bytes / sample_rows * 365 / 1e9
parquet_year = per_day * parquet_bytes / sample_rows * 365 / 1e9
print(round(csv_year, 1), round(parquet_year, 1), round(csv_bytes / parquet_bytes, 1))
''',
           expected='''
            53.7 7.4 7.2
            ''',
           hint='Bytes per row times rows per day times 365 gives bytes per year.',
           hints=['Divide by 1e9 to convert bytes to gigabytes.'],
           checks=['/ sample_rows', '* 365', '/ 1e9'],
           starter='''
per_day = 350_000
sample_rows, csv_bytes, parquet_bytes = 5_000, 2_100_000, 290_000
''',
           explanation='''Measured bytes per row scale linearly with volume; the ratio shows how much a columnar format saves
              on this data.'''),
        EX('ex2', 'An idempotent partition load',
           'Make a load safe to rerun.',
           '''The starter creates a DuckDB table daily with rows for two days and a staging table with corrected rows for
              2026-03-02. Write load(day) that deletes the day's rows from daily and inserts the staging rows for that day,
              inside a transaction. Call it twice for 2026-03-02, then print the row count of daily and the total amount for
              2026-03-02.''',
           solution='''
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE daily (day DATE, agent_id INTEGER, amount INTEGER)")
con.execute("INSERT INTO daily VALUES ('2026-03-01', 1, 500), ('2026-03-01', 2, 700), ('2026-03-02', 1, 999)")
con.execute("CREATE TABLE staging (day DATE, agent_id INTEGER, amount INTEGER)")
con.execute("INSERT INTO staging VALUES ('2026-03-02', 1, 450), ('2026-03-02', 2, 650)")


def load(day):
    con.execute("BEGIN")
    con.execute("DELETE FROM daily WHERE day = ?", [day])
    con.execute("INSERT INTO daily SELECT * FROM staging WHERE day = ?", [day])
    con.execute("COMMIT")


load("2026-03-02")
load("2026-03-02")
print(con.execute("SELECT count(*) FROM daily").fetchone()[0],
      con.execute("SELECT sum(amount) FROM daily WHERE day = '2026-03-02'").fetchone()[0])
''',
           expected='''
            4 1100
            ''',
           hint='Delete the partition first, then insert it again, between BEGIN and COMMIT.',
           hints=["After two calls, daily should hold the first day's two rows and the second day's two corrected rows."],
           checks=['DELETE FROM daily WHERE day = ?', 'BEGIN', 'COMMIT'],
           starter='''
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE daily (day DATE, agent_id INTEGER, amount INTEGER)")
con.execute("INSERT INTO daily VALUES ('2026-03-01', 1, 500), ('2026-03-01', 2, 700), ('2026-03-02', 1, 999)")
con.execute("CREATE TABLE staging (day DATE, agent_id INTEGER, amount INTEGER)")
con.execute("INSERT INTO staging VALUES ('2026-03-02', 1, 450), ('2026-03-02', 2, 650)")
''',
           explanation='''Replacing the whole partition removes the stale row of 999 and gives the same result however many
              times the load runs.'''),
        SUMMARY(
            'A platform moves data through ingestion, storage, processing and serving, with orchestration and governance across.',
            'State freshness, volume, consumers and compliance as numbers before choosing any tool.',
            'Prefer batch unless a requirement needs seconds; ELT keeps raw data so transformations can be rerun.',
            'Organise storage in bronze, silver and gold layers, and never edit bronze.',
            'Make every load idempotent by replacing partitions, and size storage from measured bytes per row.',
        ),
    ])

L2 = lesson(
    'dpf-l2', 'Ingesting from APIs Reliably', 'dpf-m1',
    objectives=[
        'Read HTTP status codes and headers that matter for ingestion: 200, 4xx, 429 with Retry-After, 5xx',
        'Paginate with cursors, and explain why offset pagination loses or repeats records on changing data',
        'Retry transient failures with capped exponential backoff and jitter, and stop on permanent errors',
        'Load incrementally with a watermark, an overlap window and idempotent upserts',
    ],
    prerequisites=['Lesson 1 of this course'],
    references=[
        ('rfc-9110', 'Section 15: status codes; Section 10.2.3: Retry-After'),
        ('rfc-6585', 'Section 4: 429 Too Many Requests'),
        ('fowler-circuit', 'The circuit breaker pattern'),
        ('duckdb-sql-intro', 'Tables and inserts'),
    ],
    blocks=[
        P('''Much of the data a platform needs lives behind other organisations' APIs: payment processors, weather services,
           partner systems, government open-data portals. Calling an API once from a notebook is easy. Ingesting from it every
           hour for years, without losing records, duplicating them, overloading the provider or waking someone at 3 a.m.
           for a transient error, is engineering. This lesson covers the four problems every API ingestion job must solve:
           pagination, failures, rate limits and incremental loading.'''),
        P('''So that every example runs without a network connection or an account, the lesson uses FakeLedgerAPI, a small class
           that behaves like a paginated HTTP API: it returns a status code, headers and a JSON body, and can be told to fail or
           throttle on chosen calls. It is a simulation, clearly; the last section shows the same logic with the real
           requests library.'''),
        H('HTTP in one table'),
        TABLE(['Status', 'Meaning', 'What an ingestion job should do'], [
            ['200 OK', 'success', 'process the body'],
            ['400, 404, 422', 'the request is wrong', 'stop and alert: retrying the same request cannot help'],
            ['401, 403', 'not authenticated or not allowed', 'stop and alert; check the token'],
            ['429 Too Many Requests', 'rate limit exceeded', 'wait, for Retry-After seconds if given, then retry'],
            ['500, 502, 503, 504', 'server-side or gateway failure', 'retry with backoff; usually transient'],
        ]),
        P('''The distinction that matters is transient versus permanent. A 503 during the provider's deployment will succeed in a
           minute; a 404 for a misspelt endpoint will fail forever, and retrying it only wastes time and the provider's
           capacity. RFC 9110 defines the semantics of these codes, and RFC 6585 adds 429, which providers return with a
           Retry-After header saying how long to wait.'''),
        H('Pagination with cursors'),
        P('''APIs return large collections in pages. With cursor pagination, each response includes a token, here the last id
           returned, that the client sends back to get the next page; the server answers "everything after this point". The
           loop ends when the server returns no next cursor.'''),
        CODE('python', API + '''

api = FakeLedgerAPI()
first = api.get({"limit": 3})
print(first["status"], [r["id"] for r in first["body"]["data"]], first["body"]["next_cursor"])


def fetch_all(api, limit=20):
    rows, cursor = [], 0
    while True:
        resp = api.get({"after": cursor, "limit": limit})
        if resp["status"] != 200:
            raise RuntimeError(f"HTTP {resp['status']}")
        rows.extend(resp["body"]["data"])
        cursor = resp["body"]["next_cursor"]
        if cursor is None:
            return rows


rows = fetch_all(FakeLedgerAPI())
print(len(rows), rows[0]["id"], rows[-1]["id"])
''', result='''
            200 [1, 2, 3] 3
            95 1 95
            ''', run=True, chain=True),
        P('''All 95 records arrived in five pages of up to 20, in order and without gaps. The page size is a request; servers cap
           it, here at 50, and a robust client relies on the cursor rather than on receiving exactly the size it asked for.'''),
        H('Why offset pagination breaks on changing data'),
        P('''Older APIs page with offsets: skip the first 40 records, return the next 20. If records are inserted or deleted while
           the client is paging, the offsets shift. The simulation below pages through a feed sorted newest first, four at a
           time, while one new record arrives between the first and second requests.'''),
        CODE('python', '''
feed = [{"id": i} for i in range(10, 0, -1)]      # newest first


def offset_page(offset, limit=4):
    return [r["id"] for r in feed[offset:offset + limit]]


seen = offset_page(0)
feed.insert(0, {"id": 11})                         # a new record arrives between requests
seen += offset_page(4) + offset_page(8)
print(seen)
print(len(seen), "ids received,", len(set(seen)), "distinct")
''', result='''
            [10, 9, 8, 7, 7, 6, 5, 4, 3, 2, 1]
            11 ids received, 10 distinct
            ''', run=True, chain=True),
        P('''The insertion pushed record 7 from position 4 to position 5, so it was received twice, and record 11 was never
           received at all. Deletions cause the opposite: a record shifts into a page the client has already read and is
           skipped. Cursors anchored to a stable, unique sort key avoid both problems. When an API offers only offsets, sort by
           a stable key if possible, deduplicate by id after loading, and reconcile counts with the provider's totals.'''),
        H('Retries with backoff and jitter'),
        P('''When a request fails transiently, retry it, but not immediately and not forever. Exponential backoff doubles the
           maximum wait after each failure, capped at a ceiling. Jitter makes each actual wait a random fraction of that
           maximum, so that a thousand clients that failed at the same moment do not all retry at the same moment and knock the
           recovering server over again. The "full jitter" scheme draws each wait uniformly between zero and the capped
           exponential.'''),
        F(r'w_n \sim \mathrm{Uniform}\!\left(0,\ \min\!\left(c,\ b \cdot 2^{n}\right)\right)',
          (r'w_n', 'the wait before retry number n + 1, in seconds'),
          (r'n', 'the number of failures so far, starting at 0'),
          (r'b', 'the base delay, here 0.5 seconds'),
          (r'c', 'the cap, here 30 seconds')),
        CODE('python', '''
caps = [min(30.0, 0.5 * 2 ** n) for n in range(8)]
rng = random.Random(7)
waits = [round(rng.uniform(0, cap), 2) for cap in caps]
print(caps)
print(waits)
''', result='''
            [0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 30.0, 30.0]
            [0.16, 0.15, 1.3, 0.29, 4.29, 5.85, 1.74, 15.22]
            ''', run=True, chain=True),
        P('''The ceiling doubles from half a second to 16 seconds and then stops at 30; the actual waits are scattered below it.
           The seeded random generator makes this example reproducible; in production, use an unseeded one, so that different
           clients really do draw different waits.'''),
        P('''A retrying client combines these rules: return on success; on 429 with Retry-After, wait as instructed; on other
           transient codes, wait with backoff; on anything else, fail immediately; and after a maximum number of attempts, give
           up with a clear error rather than looping forever. Passing the sleep function as a parameter keeps the logic
           testable: the examples record the waits instead of actually sleeping.'''),
        CODE('python', '''
class TooManyFailures(Exception):
    pass


RETRYABLE = {429, 500, 502, 503, 504}


def get_with_retries(api, params, sleep, max_attempts=5, rng=random.Random(3)):
    for attempt in range(max_attempts):
        resp = api.get(params)
        if resp["status"] == 200:
            return resp
        if resp["status"] not in RETRYABLE:
            raise RuntimeError(f"HTTP {resp['status']}: not retryable")
        if "Retry-After" in resp["headers"]:
            delay = float(resp["headers"]["Retry-After"])
        else:
            delay = rng.uniform(0, min(30.0, 0.5 * 2 ** attempt))
        sleep(delay)
    raise TooManyFailures(f"gave up after {max_attempts} attempts")


waits = []
api = FakeLedgerAPI(fail_on={2, 3}, throttle_on={5})
rows, cursor = [], 0
while True:
    resp = get_with_retries(api, {"after": cursor, "limit": 20}, sleep=waits.append)
    rows.extend(resp["body"]["data"])
    cursor = resp["body"]["next_cursor"]
    if cursor is None:
        break
print(len(rows), "rows in", api.calls, "calls; waits:", [round(w, 2) for w in waits])

try:
    get_with_retries(FakeLedgerAPI(fail_on=range(1, 10)), {"limit": 5}, sleep=lambda s: None)
except TooManyFailures as error:
    print("TooManyFailures:", error)
''', result='''
            95 rows in 8 calls; waits: [0.12, 0.54, 2.0]
            TooManyFailures: gave up after 5 attempts
            ''', run=True, chain=True),
        P('''Two consecutive 503s and one 429 interrupted the run; the client waited 0.12 and 0.54 seconds of jittered backoff,
           then the 2 seconds the server asked for, and still collected all 95 rows in eight calls. Against a server that never
           recovers, it gave up after five attempts with an error that an orchestrator can report. A real job would also log
           each retry with its status code, so that a provider that degrades slowly shows up in monitoring before it fails
           outright.'''),
        TIP('''When a dependency fails for minutes at a time, a circuit breaker stops calling it altogether for a cooling-off period
           after repeated failures, then lets a trial request through. It protects both sides: the provider gets room to
           recover and the client fails fast instead of piling up waiting requests.'''),
        H('Incremental loads with a watermark'),
        P('''Downloading the full history every hour stops scaling quickly. Incremental loading asks only for what changed since
           the last run, using a watermark: the largest updated_at value already loaded, stored between runs. Two details make
           it correct. First, ask for records updated at or after the watermark, not strictly after, and accept the overlap:
           records updated in the same second as the watermark, or committed late by the source, would otherwise be lost.
           Second, because the overlap returns some records again, load with an upsert keyed on the record id, so that a record
           seen twice is stored once, in its latest version.'''),
        CODE('python', '''
import duckdb

con = duckdb.connect()
con.execute("""CREATE TABLE ledger (id INTEGER PRIMARY KEY, agent_id INTEGER, amount INTEGER,
                                    updated_at TIMESTAMP)""")


def upsert(records):
    con.executemany("INSERT OR REPLACE INTO ledger VALUES (?, ?, ?, ?)",
                    [(r["id"], r["agent_id"], r["amount"], r["updated_at"]) for r in records])


def fetch_since(api, since):
    rows, cursor = [], 0
    while True:
        resp = get_with_retries(api, {"updated_since": since, "after": cursor, "limit": 50}, sleep=lambda s: None)
        rows.extend(resp["body"]["data"])
        cursor = resp["body"]["next_cursor"]
        if cursor is None:
            return rows


source = FakeLedgerAPI()
upsert(fetch_since(source, ""))                    # first run: full load
watermark = con.execute("SELECT strftime(max(updated_at), '%Y-%m-%dT%H:%M:%S') FROM ledger").fetchone()[0]
print("after full load:", con.execute("SELECT count(*) FROM ledger").fetchone()[0], "rows; watermark", watermark)

source.records[30].update(amount=99_999, updated_at="2026-03-29T08:00:00")      # an existing record changes
source.records.append({"id": 96, "agent_id": 2, "amount": 4_000, "updated_at": "2026-03-29T09:30:00"})
for run in range(2):                               # the incremental run, then an accidental rerun
    changed = fetch_since(source, watermark)
    upsert(changed)
    print("incremental run fetched", len(changed), "->", con.execute("SELECT count(*) FROM ledger").fetchone()[0], "rows")
print(con.execute("SELECT id, amount FROM ledger WHERE id IN (31, 96) ORDER BY id").fetchall())
''', result='''
            after full load: 95 rows; watermark 2026-03-28T10:00:00
            incremental run fetched 5 -> 96 rows
            incremental run fetched 5 -> 96 rows
            [(31, 99999), (96, 4000)]
            ''', run=True, chain=True),
        P('''The full load stored 95 rows and a watermark of 28 March. The incremental run asked only for records updated since
           then and received five: the three records already stamped exactly at the watermark, which the overlap deliberately
           re-reads, the changed record 31 and the new record 96. The upsert replaced record 31 with its new amount and added 96,
           giving 96 rows. The accidental rerun fetched the same five records and left the table unchanged: the load is
           idempotent. In a real job, the new watermark would be saved only after the load commits, so that a crash between
           the two re-reads the window instead of skipping it.'''),
        WARN('''A watermark works only if the source sets updated_at reliably on every change. Hard deletes leave no updated record
           to fetch, so deleted rows silently remain in the copy. Ask providers how deletions are signalled, through a
           deleted flag, a deletions endpoint or periodic full snapshots to reconcile against.'''),
        H('Keep the raw responses'),
        P('''Parse later, store first. Writing each raw response body to the bronze layer, with the request parameters and the
           time it was fetched, before any parsing, makes the ingestion job replayable: when a parsing bug is found or a new
           field becomes interesting, the history can be reprocessed from bronze without asking the provider for months of
           data again, which many APIs do not allow. Raw responses also make schema drift visible. Providers add fields,
           change types and occasionally remove things; comparing the set of keys in today's responses with yesterday's, and
           alerting on differences, catches changes before they corrupt silver tables.'''),
        H('Authentication and secrets'),
        P('''APIs authenticate clients with static API keys or with OAuth tokens that expire after minutes or hours and must be
           refreshed. Either way, the secret belongs in an environment variable or a secrets manager, never in code, notebooks
           or version control, and never in logs: log the endpoint and status, not the headers. A job that runs for hours must
           handle expiry, typically by refreshing the token when a request returns 401 and retrying once. Use credentials
           scoped to the minimum the job needs, read-only where possible, and rotate them on a schedule and immediately if one
           is ever exposed.'''),
        H('The same logic with a real HTTP client'),
        P('''With the requests library, a Session reuses connections and holds headers, and urllib3's Retry class implements
           backoff, status-based retries and Retry-After. Timeouts are essential: without one, a request to a server that stops
           responding waits forever. The token comes from an environment variable, never from the code. This block is for your
           own machine, against an API you are allowed to use; it is not run here.'''),
        CODE('python', '''
import os

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()
session.headers.update({
    "Authorization": f"Bearer {os.environ['LEDGER_API_TOKEN']}",
    "User-Agent": "ledger-ingest/1.0 (data-team contact address here)",
})
retry = Retry(total=5, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504],
              allowed_methods=["GET"], respect_retry_after_header=True)
session.mount("https://", HTTPAdapter(max_retries=retry))

resp = session.get("https://api.example.com/v1/transactions",
                   params={"updated_since": "2026-03-28T10:00:00", "limit": 100},
                   timeout=(3.05, 30))       # seconds to connect, seconds to wait for data
resp.raise_for_status()
page = resp.json()
'''),
        P('''Being a good client is part of reliability. Respect published rate limits and terms of use, identify the job in the
           User-Agent so the provider can contact you, request only the fields and date ranges needed, and cache reference data
           that rarely changes. A provider that sees polite, predictable traffic is far less likely to block it, and far more
           likely to warn you well in advance before it changes the API.'''),
        H('Common mistakes'),
        LIST(
            'Retrying permanent errors such as 400 and 404, or retrying without backoff and jitter.',
            'Requests without timeouts, which can hang a job indefinitely.',
            'Offset pagination on changing data without deduplication or reconciliation.',
            'Watermarks compared with strictly-greater-than, losing records updated at the boundary.',
            'Saving the new watermark before the load commits, so a crash skips data.',
        ),
        EX('ex1', 'Capped exponential backoff',
           'Compute the backoff ceilings for a series of retries.',
           '''Write a function ceilings(attempts, base, cap) that returns the list of maximum waits min(cap, base * 2 ** n) for
              n from 0 to attempts - 1. Print ceilings(7, 1.0, 20.0), then the sum of that list.''',
           solution='''
def ceilings(attempts, base, cap):
    return [min(cap, base * 2 ** n) for n in range(attempts)]


waits = ceilings(7, 1.0, 20.0)
print(waits)
print(sum(waits))
''',
           expected='''
            [1.0, 2.0, 4.0, 8.0, 16.0, 20.0, 20.0]
            71.0
            ''',
           hint='Use a list comprehension over range(attempts).',
           hints=['min(cap, base * 2 ** n) applies the ceiling to each doubling.'],
           checks=['def ceilings(', 'min(cap, base * 2 ** n)', 'range(attempts)'],
           starter='''
def ceilings(attempts, base, cap):
    ...
''',
           explanation='''The sum is the worst case total wait before giving up, a useful number when setting an
              orchestrator's task timeout.'''),
        EX('ex2', 'Follow the cursor',
           'Collect every record from a cursor-paginated API.',
           '''The starter defines a get_page(after) function that simulates an API returning at most 7 ids after the given id,
              plus a next cursor (None on the last page). Write a loop that starts with after=0, collects every id, and stops
              when the cursor is None. Print the number of ids, the number of pages requested, and the last id.''',
           solution='''
IDS = list(range(1, 31))


def get_page(after):
    page = [i for i in IDS if i > after][:7]
    return {"data": page, "next_cursor": page[-1] if page and page[-1] < IDS[-1] else None}


collected, pages, cursor = [], 0, 0
while True:
    resp = get_page(cursor)
    pages += 1
    collected.extend(resp["data"])
    cursor = resp["next_cursor"]
    if cursor is None:
        break
print(len(collected), pages, collected[-1])
''',
           expected='''
            30 5 30
            ''',
           hint='Keep calling get_page with the last cursor until next_cursor is None.',
           hints=['Count a page on every call, including the last one.'],
           checks=['while True:', 'next_cursor', 'if cursor is None:'],
           starter='''
IDS = list(range(1, 31))


def get_page(after):
    page = [i for i in IDS if i > after][:7]
    return {"data": page, "next_cursor": page[-1] if page and page[-1] < IDS[-1] else None}
''',
           explanation='''Thirty ids in pages of seven need five requests; the loop ends because the server signals the last
              page, not because the client counted.'''),
        SUMMARY(
            'Separate transient failures (429, 5xx) from permanent ones (4xx), and only retry the former.',
            'Use cursor pagination on a stable key; offsets repeat or skip records when data changes.',
            'Retry with capped exponential backoff and full jitter, honour Retry-After, and give up with a clear error.',
            'Load incrementally from a watermark with an overlap, and upsert by key so reruns are idempotent.',
            'Always set timeouts, keep tokens in the environment, and be a polite client.',
        ),
    ])

LESSONS = [L1, L2]

QUIZ = quiz('dpf-m1-quiz', 'Module 1 quiz: Architecture and ingestion', 'dpf-m1', difficulty='Intermediate', minutes=10, questions=[
    Q('scenario', 'Every consumer of a dataset reads it once each morning. A colleague proposes a streaming platform. What is the best response?',
      ['Adopt streaming for future needs', 'Use a daily batch pipeline; add streaming only for a use case that needs seconds', 'Use both streaming and batch for everything', 'Avoid storing raw data'], 1,
      '''Requirements, not fashion, decide the architecture; batch is simpler to build and rerun.''',
      ('ddia', 'Batch and stream processing')),
    Q('mcq', 'What does the bronze layer hold?',
      ['Aggregated business tables', 'Data exactly as received, never edited', 'Only validated rows', 'Machine-learning features'], 1,
      '''Unedited raw data lets every later layer be rebuilt.''',
      ('lakehouse-paper', 'Raw data in open formats')),
    Q('code-output', 'A load appends a day\'s 500 rows and is retried once after a timeout. How many rows does the table hold for that day?',
      ['500', '1000', '0', '250'], 1,
      '''Appending is not idempotent; replace the partition instead.''',
      ('airflow-best-practices', 'Idempotent tasks'),
      code='''
        for attempt in range(2):
            con.execute("INSERT INTO daily SELECT * FROM staging WHERE day = ?", [day])
        ''', lang='python'),
    Q('mcq', 'An API answers 429 with Retry-After: 30. What should the client do?',
      ['Retry immediately', 'Wait 30 seconds, then retry', 'Treat it as a permanent failure', 'Switch to offset pagination'], 1,
      '''429 means the rate limit was exceeded; Retry-After says how long to wait.''',
      ('rfc-6585', '429 Too Many Requests')),
    Q('true-false', 'True or false: retrying a request that returned 404 Not Found with exponential backoff is good practice.',
      ['True', 'False'], 1,
      '''4xx errors other than 429 mean the request itself is wrong; retrying cannot fix it.''',
      ('rfc-9110', 'Client error status codes')),
    Q('mcq', 'Why add random jitter to exponential backoff?',
      ['To make retries faster', 'So that many clients that failed together do not retry at the same instant', 'To satisfy HTTP standards', 'To avoid timeouts'], 1,
      '''Synchronised retries can overwhelm a recovering server again.''',
      ('fowler-circuit', 'Protecting a failing dependency')),
    Q('scenario', 'A client pages through a newest-first feed with offsets while new records arrive. What can happen?',
      ['Nothing; offsets are stable', 'Some records are received twice and new ones are missed', 'The API returns 429', 'Records are sorted differently'], 1,
      '''Insertions shift every later offset; cursors on a stable key avoid this.''',
      ('rfc-9110', 'Resource representations')),
    Q('find-the-bug', 'This incremental fetch occasionally loses records. Why?',
      ['The limit is too small', 'Strictly-greater-than skips records updated at the watermark timestamp; use >= with an upsert', 'The watermark should be the minimum', 'Records should be sorted descending'], 1,
      '''Re-reading the boundary and deduplicating by key is safe; skipping it is not.''',
      ('duckdb-sql-intro', 'Inserts and keys'),
      code='''
        changed = [r for r in source if r["updated_at"] > watermark]
        ''', lang='python'),
    Q('mcq', 'Why must every HTTP request in an ingestion job set a timeout?',
      ['Servers require it', 'Without one, a request to an unresponsive server can wait forever and hang the job', 'It enables retries', 'It compresses the response'], 1,
      '''requests waits indefinitely by default.''',
      ('rfc-9110', 'Connection management')),
    Q('multiple-answer', '''Which make an incremental API load correct? (1) A watermark saved after the load commits (2) An
       overlap at the watermark boundary (3) Upserts keyed on record id (4) Appending every fetched record''',
      ['1, 2 and 3', '1 and 4', '2 and 4', 'All four'], 0,
      '''Appending would duplicate the overlapping records.''',
      ('airflow-best-practices', 'Idempotent tasks')),
])
