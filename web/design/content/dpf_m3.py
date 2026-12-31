"""Data Platforms, module 3: transformations with dbt, and distributed processing with Spark.

dbt examples run in the DBT environment (dbt-core with dbt-duckdb); Spark examples in the SPARK
environment (PySpark in local mode, with Java). The harness picks them with DEMLX_PY_DBT and
DEMLX_PY_SPARK."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, lesson, quiz

M = ('dpf-m3', 'Transformations: dbt and Spark')

PROJECT_YML = '''
name: coop
version: '1.0'
profile: coop
'''

PROFILES_YML = '''
coop:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: coop.duckdb
      threads: 1
'''

DELIVERIES_CSV = '''
delivery_id,farmer_id,crop,kg,delivered_on
1,10,rice,1200,2026-01-05
2,11,rice,800,2026-01-06
3,10,sorghum,300,2026-01-09
4,12,RICE,950,2026-01-12
5,13,rice,,2026-01-15
6,11,rice,1100,2026-01-20
'''

BAD_DELIVERIES_CSV = DELIVERIES_CSV.rstrip() + '''
7,99,maize,400,2026-01-21
'''

FARMERS_CSV = '''
farmer_id,name,village
10,Aminata,Rosso
11,Moussa,Kaedi
12,Fatimetou,Rosso
13,Oumar,Boghe
'''

STG_DELIVERIES = '''
-- one row per delivery with a known weight; crop names normalised to lower case
select
    delivery_id,
    farmer_id,
    lower(crop) as crop,
    kg,
    cast(delivered_on as date) as delivered_on
from {{ ref('raw_deliveries') }}
where kg is not null
'''

STG_FARMERS = '''
select farmer_id, name, village
from {{ ref('raw_farmers') }}
'''

VILLAGE_RICE = '''
{{ config(materialized='table') }}

select
    f.village,
    sum(d.kg) as rice_kg,
    count(*) as deliveries
from {{ ref('stg_deliveries') }} as d
join {{ ref('stg_farmers') }} as f using (farmer_id)
where d.crop = 'rice'
group by f.village
'''

SCHEMA_YML = '''
version: 2

models:
  - name: stg_deliveries
    description: One row per delivery with a recorded weight.
    columns:
      - name: delivery_id
        data_tests: [unique, not_null]
      - name: crop
        data_tests:
          - accepted_values:
              arguments:
                values: ['rice', 'sorghum', 'millet']
      - name: farmer_id
        data_tests:
          - relationships:
              arguments:
                to: ref('stg_farmers')
                field: farmer_id
'''

POSITIVE_KG_TEST = '''
-- a singular test: it passes when this query returns no rows
select *
from {{ ref('stg_deliveries') }}
where kg <= 0
'''


def project(deliveries=DELIVERIES_CSV):
    return {
        'coop/dbt_project.yml': PROJECT_YML,
        'coop/profiles.yml': PROFILES_YML,
        'coop/seeds/raw_deliveries.csv': deliveries,
        'coop/seeds/raw_farmers.csv': FARMERS_CSV,
        'coop/models/staging/stg_deliveries.sql': STG_DELIVERIES,
        'coop/models/staging/stg_farmers.sql': STG_FARMERS,
        'coop/models/marts/village_rice.sql': VILLAGE_RICE,
        'coop/models/schema.yml': SCHEMA_YML,
        'coop/tests/assert_positive_kg.sql': POSITIVE_KG_TEST,
    }


SOURCES_YML = '''
sources:
  - name: ledger
    schema: bronze
    tables:
      - name: deliveries
        config:
          loaded_at_field: ingested_at
          freshness:
            warn_after: {count: 6, period: hour}
            error_after: {count: 24, period: hour}
      - name: farmers
        config:
          loaded_at_field: ingested_at
          freshness:
            warn_after: {count: 6, period: hour}
            error_after: {count: 24, period: hour}
'''

SOURCE_PROJECT = {
    'coop/dbt_project.yml': PROJECT_YML,
    'coop/profiles.yml': PROFILES_YML,
    'coop/models/sources.yml': SOURCES_YML,
    'coop/models/stg_deliveries.sql': "select * from {{ source('ledger', 'deliveries') }}",
}

RUN_BUILD = '''
from dbt.cli.main import dbtRunner

dbt = dbtRunner()
ARGS = ["--project-dir", "coop", "--profiles-dir", "coop", "--log-level", "none"]
result = dbt.invoke(["build"] + ARGS)
print("success:", result.success)
for r in sorted(result.result, key=lambda r: (r.node.resource_type, r.node.name)):
    print(f"{str(r.status):8} {r.node.resource_type:8} {r.node.name}")
'''

SPARK = '''
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = (SparkSession.builder
         .master("local[2]")                                  # two worker threads on this machine
         .appName("course")
         .config("spark.sql.shuffle.partitions", "4")        # the default of 200 suits clusters, not laptops
         .config("spark.ui.enabled", "false")
         .config("spark.ui.showConsoleProgress", "false")
         .getOrCreate())
spark.sparkContext.setLogLevel("ERROR")

DISTRICTS = ["Ksar", "Arafat", "Riyad", "Teyarett", "Sebkha"]
txn = (spark.range(0, 200_000)
       .withColumn("district", F.element_at(F.array(*[F.lit(d) for d in DISTRICTS]), (F.col("id") % 5 + 1).cast("int")))
       .withColumn("agent_id", F.col("id") * 7 % 40 + 1)
       .withColumn("amount", (F.col("id") * 7919 % 10_000 + 100).cast("int")))
'''

SHOW_PLAN = '''
import contextlib
import io
import re


def show_plan(df):
    """Print df.explain() without the internal ids, which change from run to run."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        df.explain()
    for line in buffer.getvalue().splitlines():
        line = re.sub(r"#\\d+L?|,? ?\\[plan_id=\\d+\\]", "", line).rstrip()
        if line:
            print(line)
'''

L6 = lesson(
    'dpf-l6', 'Transformations with dbt', 'dpf-m3',
    objectives=[
        'Organise SQL transformations as dbt models connected by ref(), from sources and seeds to marts',
        'Choose materialisations: view, table, incremental and ephemeral',
        'Protect models with generic and singular tests, and read what dbt does when a test fails',
        'Run dbt from Python, inspect compiled SQL and lineage, and keep history with snapshots',
    ],
    prerequisites=['Lessons 1 to 5 of this course', 'Databases and Data Modelling'],
    references=[
        ('dbt-models', 'About dbt models'),
        ('dbt-data-tests', 'Generic and singular data tests'),
        ('dbt-sources', 'Sources and source freshness'),
        ('dbt-snapshots', 'Snapshot configuration'),
        ('dbt-programmatic', 'Programmatic invocations with dbtRunner'),
        ('dbt-duckdb', 'Profiles for DuckDB'),
    ],
    blocks=[
        P('''In an ELT platform, most transformation logic is SQL that runs inside the warehouse. Without structure it becomes a
           folder of scripts that must be run in the right order, by hand, with nobody sure which tables depend on which. dbt,
           the data build tool, brings software engineering to that SQL. Each model is a SELECT statement in its own file;
           models refer to each other with ref(), from which dbt works out the order to build them; tests declared next to
           the models check the results; and the whole project lives in version control, reviewed like code. dbt does not move
           data between systems: it compiles models to SQL and runs that SQL in the warehouse, here DuckDB through the dbt-duckdb
           adapter.'''),
        P('''The example is a rice cooperative in the Senegal River valley that records deliveries from its member farmers. The
           data is synthetic and small, so that every step can be read in full.'''),
        H('A project'),
        TABLE(['File', 'Purpose'], [
            ['dbt_project.yml', 'names the project and the profile to use'],
            ['profiles.yml', 'connection settings: here a DuckDB file; usually kept outside the repository'],
            ['seeds/*.csv', 'small reference files that dbt loads as tables'],
            ['models/staging/*.sql', 'one model per source table: rename, cast, clean'],
            ['models/marts/*.sql', 'business-level tables built from staging models'],
            ['models/schema.yml', 'descriptions and tests for models and columns'],
            ['tests/*.sql', 'singular tests: queries that must return no rows'],
        ]),
        CODE('yaml', PROFILES_YML),
        P('''The profile tells dbt where to run SQL. In a real project, profiles.yml lives in the user's home directory or is
           generated in deployment, because it holds credentials for remote warehouses; for a local DuckDB file there is
           nothing secret, so it sits in the project for convenience. Seeds are CSV files loaded as tables, suitable for small
           reference data such as a list of crops; here they stand in for raw tables that an ingestion job would load.'''),
        H('Models and ref()'),
        CODE('sql', STG_DELIVERIES),
        CODE('sql', VILLAGE_RICE),
        P('''A staging model does the cleaning every consumer would otherwise repeat: it normalises crop names to lower case, casts
           the date and drops deliveries without a weight. The mart builds on it. Neither model names a physical table: each
           writes {{ ref('stg_deliveries') }}, and dbt replaces that with the right schema and table name when it compiles,
           records that village_rice depends on stg_deliveries, and builds them in that order. The config line asks for this
           model to be materialised as a table; models are views by default.'''),
        TABLE(['Materialisation', 'What dbt creates', 'Use when'], [
            ['view', 'a view; the query runs at read time', 'light staging models; always fresh'],
            ['table', 'a table rebuilt on every run', 'marts read often; heavier transformations'],
            ['incremental', 'a table to which each run adds or updates only new rows', 'large fact tables where rebuilding is slow'],
            ['ephemeral', 'nothing; inlined as a CTE into models that use it', 'small reusable steps'],
        ]),
        H('Tests'),
        CODE('yaml', SCHEMA_YML),
        P('''Generic tests are declared on columns: unique and not_null on the key, accepted_values on the crop, and relationships,
           which checks that every farmer_id in deliveries exists in the farmers model, a foreign key the warehouse does not
           enforce. A singular test is a SQL file in tests/ that selects rows violating a rule; it passes when it returns
           nothing.'''),
        CODE('sql', POSITIVE_KG_TEST),
        H('Building and testing'),
        P('''dbt build loads seeds, builds models and runs tests in dependency order, testing each model before building anything
           that depends on it. It is usually run from the command line, as dbt build. The examples here call the same command
           from Python through dbtRunner, dbt's documented programmatic interface, so that the results can be printed and
           checked; with logging turned off, the printed lines are only the ones the code writes.'''),
        CODE('python', RUN_BUILD + '''
import duckdb

print(duckdb.connect("coop.duckdb").execute("SELECT * FROM village_rice ORDER BY village").fetchall())
''', result='''
            success: True
            success  model    stg_deliveries
            success  model    stg_farmers
            success  model    village_rice
            success  seed     raw_deliveries
            success  seed     raw_farmers
            pass     test     accepted_values_stg_deliveries_crop__rice__sorghum__millet
            pass     test     assert_positive_kg
            pass     test     not_null_stg_deliveries_delivery_id
            pass     test     relationships_stg_deliveries_farmer_id__farmer_id__ref_stg_farmers_
            pass     test     unique_stg_deliveries_delivery_id
            [('Kaedi', 1900, 2), ('Rosso', 2150, 2)]
            ''', run=True, files=project(), env='DBT'),
        P('''Two seeds, three models and five tests, all successful. The mart shows Rosso's rice total combining Aminata's 1,200
           kilograms with Fatimetou's 950, whose crop arrived in capitals as "RICE" and was normalised by the staging model; Kaedi's
           1,900 are Moussa's two deliveries; Oumar's delivery without a weight was excluded, so Boghe does not appear. Every number in the mart can be traced to a model and every
           model to its sources.'''),
        H('Sources and their freshness'),
        P('''The seeds above stand in for raw tables. In a real project, raw tables are loaded by ingestion jobs, like those of
           module 1, and declared to dbt as sources. Models then read them with source() instead of ref(), which puts the raw
           tables into the lineage graph, and each source can carry a freshness rule: how old its newest row may be before dbt
           warns or fails. The example creates two bronze tables directly in DuckDB, one loaded two hours ago and one thirty hours
           ago, and runs dbt source freshness.'''),
        CODE('yaml', SOURCES_YML),
        CODE('python', '''
import duckdb
from dbt.cli.main import dbtRunner

con = duckdb.connect("coop.duckdb")
con.execute("CREATE SCHEMA bronze")
con.execute("CREATE TABLE bronze.deliveries AS SELECT 1 AS delivery_id, "
            "(now() AT TIME ZONE 'UTC') - INTERVAL 2 HOUR AS ingested_at")
con.execute("CREATE TABLE bronze.farmers AS SELECT 10 AS farmer_id, "
            "(now() AT TIME ZONE 'UTC') - INTERVAL 30 HOUR AS ingested_at")
con.close()                                  # dbt opens the database file itself

result = dbtRunner().invoke(["source", "freshness", "--project-dir", "coop", "--profiles-dir", "coop", "--log-level", "none"])
print("success:", result.success)
for r in sorted(result.result.results, key=lambda r: r.node.name):
    print(r.node.source_name, r.node.name, r.status, "age", round(r.age / 3600, 1), "hours")
''', result='''
            success: False
            ledger deliveries pass age 2.0 hours
            ledger farmers error age 30.0 hours
            ''', run=True, files=SOURCE_PROJECT, env='DBT'),
        P('''The deliveries are two hours old, inside the six-hour warning threshold; the farmers table is thirty hours old, past the
           24-hour error threshold, so the command fails. Run before dbt build in a scheduled pipeline, that failure stops models
           from being rebuilt on stale inputs and tells the team which source to chase. Lesson 10 returns to freshness as one of
           the signals of a healthy platform.'''),
        H('Compiled SQL and lineage'),
        P('''After a run, dbt writes the compiled SQL of every model, with ref() resolved, to the target folder, and a manifest
           describing the whole project graph. The compiled SQL is what actually ran; reading it is the first step in debugging
           a model. The manifest's parent map is the lineage: which models each model reads.'''),
        CODE('python', RUN_BUILD + '''
import json
import pathlib

target = pathlib.Path("coop/target")
print((target / "compiled/coop/models/marts/village_rice.sql").read_text().strip())
manifest = json.loads((target / "manifest.json").read_text())
print(manifest["parent_map"]["model.coop.village_rice"])
''', result='''
            success: True
            success  model    stg_deliveries
            success  model    stg_farmers
            success  model    village_rice
            success  seed     raw_deliveries
            success  seed     raw_farmers
            pass     test     accepted_values_stg_deliveries_crop__rice__sorghum__millet
            pass     test     assert_positive_kg
            pass     test     not_null_stg_deliveries_delivery_id
            pass     test     relationships_stg_deliveries_farmer_id__farmer_id__ref_stg_farmers_
            pass     test     unique_stg_deliveries_delivery_id
            select
                f.village,
                sum(d.kg) as rice_kg,
                count(*) as deliveries
            from "coop"."main"."stg_deliveries" as d
            join "coop"."main"."stg_farmers" as f using (farmer_id)
            where d.crop = 'rice'
            group by f.village
            ['model.coop.stg_deliveries', 'model.coop.stg_farmers']
            ''', run=True, files=project(), env='DBT'),
        P('''The ref() calls became fully qualified table names in the coop database's main schema. The parent map lists the two
           staging models village_rice depends on; following parents recursively reaches the seeds, and following children
           shows what a change would affect. dbt docs generate turns the manifest into a browsable site with this graph drawn,
           which is lineage the team gets for free from writing ref() instead of table names.'''),
        H('When a test fails'),
        P('''The next run receives a delivery from farmer 99, who is not a member, of maize, which the cooperative does not
           handle. Two tests should fail.'''),
        CODE('python', RUN_BUILD, result='''
            success: False
            success  model    stg_deliveries
            success  model    stg_farmers
            skipped  model    village_rice
            success  seed     raw_deliveries
            success  seed     raw_farmers
            fail     test     accepted_values_stg_deliveries_crop__rice__sorghum__millet
            pass     test     assert_positive_kg
            pass     test     not_null_stg_deliveries_delivery_id
            fail     test     relationships_stg_deliveries_farmer_id__farmer_id__ref_stg_farmers_
            pass     test     unique_stg_deliveries_delivery_id
            ''', run=True, files=project(BAD_DELIVERIES_CSV), env='DBT'),
        P('''The accepted_values and relationships tests each found one failing row, and the run as a whole failed. Crucially,
           village_rice was skipped: dbt build does not build models downstream of a failed test, so the mart keeps its last
           good contents rather than being rebuilt from data known to be wrong. The failure is visible, specific and harmless,
           which is exactly what tests are for. Whether a test should block the pipeline or merely warn is configurable per test
           with its severity, a decision for the data's owners.'''),
        H('Incremental models'),
        P('''Rebuilding a fact table of a billion rows on every run is wasteful when only yesterday's rows are new. An incremental
           model builds the full table on its first run, then on later runs selects only new rows and merges them in. The
           is_incremental() macro is true on those later runs, and {{ this }} refers to the existing table. With a unique_key,
           rows that arrive again replace their earlier versions, the upsert pattern of module 1.'''),
        CODE('sql', '''
{{ config(materialized='incremental', unique_key='delivery_id') }}

select delivery_id, farmer_id, crop, kg, delivered_on
from {{ ref('stg_deliveries') }}
{% if is_incremental() %}
  -- on later runs, only deliveries on or after the latest one already loaded
  where delivered_on >= (select max(delivered_on) from {{ this }})
{% endif %}
'''),
        P('''The filter re-reads the latest day already loaded, the same deliberate overlap as the API watermark, and the unique
           key makes the overlap harmless. Incremental models need care: a change to the model's logic does not rewrite old
           rows, so after such changes the table must be rebuilt with dbt build --full-refresh.'''),
        H('Snapshots: history without writing the merge'),
        P('''Module 2 wrote the type 2 merge by hand. dbt snapshots generate it. A snapshot is declared on a model with a unique
           key and a strategy: check compares chosen columns, timestamp uses an updated_at column. Each run closes changed rows
           and inserts new versions, with dbt_valid_from and dbt_valid_to columns. The run below builds the project, changes
           Fatimetou's village from Rosso to Kaedi, adds a new member, and builds again.'''),
        CODE('yaml', '''
snapshots:
  - name: farmers_snapshot
    relation: ref('stg_farmers')
    config:
      unique_key: farmer_id
      strategy: check
      check_cols: [village]
'''),
        CODE('python', '''
import pathlib

import duckdb
from dbt.cli.main import dbtRunner

snapshot_yml = """snapshots:
  - name: farmers_snapshot
    relation: ref('stg_farmers')
    config:
      unique_key: farmer_id
      strategy: check
      check_cols: [village]
"""
pathlib.Path("coop/snapshots").mkdir(parents=True, exist_ok=True)
pathlib.Path("coop/snapshots/farmers_snapshot.yml").write_text(snapshot_yml)

dbt = dbtRunner()
ARGS = ["--project-dir", "coop", "--profiles-dir", "coop", "--log-level", "none"]
print(dbt.invoke(["build"] + ARGS).success)
pathlib.Path("coop/seeds/raw_farmers.csv").write_text(
    "farmer_id,name,village\\n10,Aminata,Rosso\\n11,Moussa,Kaedi\\n12,Fatimetou,Kaedi\\n13,Oumar,Boghe\\n14,Khadija,Rosso\\n")
print(dbt.invoke(["build"] + ARGS).success)
rows = duckdb.connect("coop.duckdb").execute("""
    SELECT farmer_id, village, dbt_valid_to IS NULL AS is_current
    FROM farmers_snapshot ORDER BY farmer_id, dbt_valid_from
""").fetchall()
for row in rows:
    print(row)
''', result='''
            True
            True
            (10, 'Rosso', True)
            (11, 'Kaedi', True)
            (12, 'Rosso', False)
            (12, 'Kaedi', True)
            (13, 'Boghe', True)
            (14, 'Rosso', True)
            ''', run=True, files=project(), env='DBT'),
        P('''Fatimetou now has two versions, the Rosso one closed and the Kaedi one current; Khadija, the new member, has one; the
           others were unchanged and kept their single version. This is the dimension of module 2's lesson 5, produced by a
           few lines of configuration and maintained on every run. Snapshots should run on a schedule frequent enough to catch
           every change that matters: a village that changes twice between runs records only the second change.'''),
        H('Running dbt in a pipeline'),
        P('''In production, dbt runs from an orchestrator, as lesson 9 shows, against a production target defined in profiles.yml
           alongside the development one, selected with --target prod. Selection syntax limits a run to part of the graph:
           dbt build --select stg_deliveries+ builds that model and everything downstream of it, which is how a fix to one staging
           model is rolled forward without rebuilding the whole project. In continuous integration, each pull request builds and
           tests only the models it changed and their children, with --select state:modified+ and --state pointing at the
           manifest of the last production run, so that reviews are fast and nothing reaches production untested.'''),
        H('Jinja and macros'),
        P('''dbt models are Jinja templates, rendered before the SQL runs. ref() and config() are Jinja functions; loops and
           conditions generate repetitive SQL, and macros package reusable snippets as functions. Use them for genuinely
           repetitive SQL, such as one column per crop, and keep models readable: a model whose logic can only be understood
           by mentally executing Jinja has traded one maintenance problem for another.'''),
        H('Common mistakes'),
        LIST(
            'Writing physical table names instead of ref(), which breaks ordering and lineage.',
            'Business logic duplicated across marts instead of placed once in staging or intermediate models.',
            'Marts without tests on keys and relationships.',
            'Incremental models whose logic changed without a full refresh.',
            'Credentials committed in profiles.yml.',
        ),
        EX('ex1', 'Generate SQL with Jinja',
           'Render a templated model the way dbt does.',
           '''dbt renders models with Jinja. Using jinja2 (installed with dbt), render the template in the starter with
              crops=["rice", "sorghum", "millet"], print the rendered SQL with blank lines removed, then run it with DuckDB on
              the deliveries table in the starter and print the result with fetchall().''',
           solution='''
import duckdb
from jinja2 import Template

template = Template("""
select farmer_id,
{%- for crop in crops %}
    sum(case when crop = '{{ crop }}' then kg else 0 end) as {{ crop }}_kg{{ "," if not loop.last }}
{%- endfor %}
from deliveries
group by farmer_id
order by farmer_id
""")
con = duckdb.connect()
con.execute("CREATE TABLE deliveries AS SELECT * FROM (VALUES (10, 'rice', 1200), (10, 'sorghum', 300), "
            "(11, 'rice', 800), (11, 'millet', 150)) AS t(farmer_id, crop, kg)")
sql = template.render(crops=["rice", "sorghum", "millet"])
print("\\n".join(line for line in sql.splitlines() if line.strip()))
print(con.execute(sql).fetchall())
''',
           expected='''
            select farmer_id,
                sum(case when crop = 'rice' then kg else 0 end) as rice_kg,
                sum(case when crop = 'sorghum' then kg else 0 end) as sorghum_kg,
                sum(case when crop = 'millet' then kg else 0 end) as millet_kg
            from deliveries
            group by farmer_id
            order by farmer_id
            [(10, 1200, 300, 0), (11, 800, 0, 150)]
            ''',
           hint='template.render(crops=[...]) returns the SQL as a string.',
           hints=['Filter out empty lines with a generator expression over sql.splitlines().',
                  'con.execute(sql).fetchall() runs the rendered query.'],
           checks=['template.render(crops=', 'con.execute(sql)'],
           starter='''
import duckdb
from jinja2 import Template

template = Template("""
select farmer_id,
{%- for crop in crops %}
    sum(case when crop = '{{ crop }}' then kg else 0 end) as {{ crop }}_kg{{ "," if not loop.last }}
{%- endfor %}
from deliveries
group by farmer_id
order by farmer_id
""")
con = duckdb.connect()
con.execute("CREATE TABLE deliveries AS SELECT * FROM (VALUES (10, 'rice', 1200), (10, 'sorghum', 300), "
            "(11, 'rice', 800), (11, 'millet', 150)) AS t(farmer_id, crop, kg)")
''',
           explanation='''The loop writes one column per crop, and loop.last omits the trailing comma: the kind of
              repetitive SQL that macros exist to generate.''',
           env='DBT'),
        EX('ex2', 'A singular test',
           'Write the query a singular test runs.',
           '''A dbt singular test passes when its query returns no rows. The starter creates a deliveries table in DuckDB. Write a
              query that selects deliveries whose kg is not between 1 and 5,000 or whose delivered_on is after 2026-12-31, then
              print the number of failing rows and their delivery_id values in order.''',
           solution='''
import duckdb

con = duckdb.connect()
con.execute("""
    CREATE TABLE deliveries AS SELECT * FROM (VALUES
        (1, 1200, DATE '2026-01-05'), (2, 0, DATE '2026-01-06'), (3, 300, DATE '2027-01-09'),
        (4, 950, DATE '2026-01-12'), (5, 12000, DATE '2026-01-15')
    ) AS t(delivery_id, kg, delivered_on)
""")
failures = con.execute("""
    SELECT delivery_id FROM deliveries
    WHERE kg NOT BETWEEN 1 AND 5000 OR delivered_on > DATE '2026-12-31'
    ORDER BY delivery_id
""").fetchall()
print(len(failures), [row[0] for row in failures])
''',
           expected='''
            3 [2, 3, 5]
            ''',
           hint='A test query selects the rows that break the rule.',
           hints=['kg NOT BETWEEN 1 AND 5000 catches both zero and implausibly large weights.'],
           checks=['NOT BETWEEN 1 AND 5000', "delivered_on > DATE '2026-12-31'"],
           starter='''
import duckdb

con = duckdb.connect()
con.execute("""
    CREATE TABLE deliveries AS SELECT * FROM (VALUES
        (1, 1200, DATE '2026-01-05'), (2, 0, DATE '2026-01-06'), (3, 300, DATE '2027-01-09'),
        (4, 950, DATE '2026-01-12'), (5, 12000, DATE '2026-01-15')
    ) AS t(delivery_id, kg, delivered_on)
""")
''',
           explanation='''Three rows break the rule, so as a dbt test this would fail with "Got 3 results", and the
              delivery ids tell the data owner exactly what to fix.'''),
        SUMMARY(
            'dbt models are SELECT statements connected by ref(); dbt derives the build order and lineage.',
            'Choose view, table, incremental or ephemeral materialisation by size and read pattern.',
            'Declare generic tests on keys, values and relationships, and singular tests for business rules.',
            'dbt build skips models downstream of a failed test, so marts keep their last good state.',
            'Snapshots maintain type 2 history; incremental models need a full refresh after logic changes.',
        ),
    ])

L7 = lesson(
    'dpf-l7', 'Distributed Processing with Spark', 'dpf-m3',
    objectives=[
        'Explain Spark\'s model: a driver, executors, partitions, lazy transformations and actions',
        'Read a physical plan and find the shuffles, and tell narrow from wide transformations',
        'Express the same computation with the DataFrame API and with Spark SQL, including joins and windows',
        'Decide when a workload needs Spark at all, and tune partitions and joins for it',
    ],
    prerequisites=['Lessons 1 to 6 of this course', 'Data Analysis: grouping and joins'],
    references=[
        ('pyspark-quickstart', 'DataFrame basics'),
        ('spark-sql-guide', 'Spark SQL and DataFrames'),
        ('spark-tuning', 'Join strategy hints and adaptive query execution'),
        ('hadoop-windows', 'Running Hadoop components on Windows'),
    ],
    blocks=[
        P('''When data no longer fits on one machine, or one machine takes too long, the work must be split across many. Apache
           Spark is the most widely used engine for that: it splits data into partitions, processes them in parallel on
           executors spread across a cluster, and coordinates everything from a driver program. The same code runs on a laptop
           in local mode, where the executors are threads, and on a cluster of hundreds of machines. This lesson runs Spark
           locally with PySpark, so the concepts and the code are real, while the data stays small enough to run in
           seconds.'''),
        WARN('''Spark needs Java and starts a JVM, so each example below takes tens of seconds to start, longer than it takes to
           run. On Windows, writing files from Spark also needs Hadoop's winutils helper; the examples therefore keep data in
           memory, and the one example that writes files is marked to run on Linux, macOS or WSL. Install PySpark in its own
           virtual environment.'''),
        H('Driver, executors and partitions'),
        P('''A Spark application has one driver, the Python program you write, which plans the work, and executors, which do it.
           Data is divided into partitions, and each task processes one partition on one executor core. Parallelism therefore
           comes from partitions: a dataset in two partitions can use at most two cores. Every example creates a session in
           local mode with two worker threads and builds 200,000 synthetic transactions from a range of numbers, with
           deterministic districts, agents and amounts.'''),
        CODE('python', SPARK + '''
txn.printSchema()
print(txn.rdd.getNumPartitions(), "partitions")
print(txn.count(), "rows")
spark.stop()
''', result='''
            root
             |-- id: long (nullable = false)
             |-- district: string (nullable = false)
             |-- agent_id: long (nullable = true)
             |-- amount: integer (nullable = true)

            2 partitions
            200000 rows
            ''', run=True, env='SPARK'),
        P('''The DataFrame has a schema like a table, and it is split into two partitions, one per worker thread. Each example ends
           with spark.stop(), which shuts the JVM down cleanly.'''),
        H('Lazy transformations, actions and plans'),
        P('''Transformations such as filter, withColumn, groupBy and join do not compute anything: they add steps to a plan. Only
           an action, such as count, show, collect or write, makes Spark optimise the whole plan and run it. Laziness lets the
           optimiser rearrange work, for instance pushing a filter before an expensive step. explain() prints the physical plan
           that an action would execute. The helper show_plan removes internal ids that change from run to run.'''),
        CODE('python', SPARK + SHOW_PLAN + '''
large = txn.filter(F.col("amount") > 5000)
per_district = large.groupBy("district").agg(F.count("*").alias("n"), F.sum("amount").alias("total"))
print(type(per_district).__name__, "- nothing has been computed yet")
show_plan(per_district)
per_district.orderBy("district").show()
spark.stop()
''', result='''
            DataFrame - nothing has been computed yet
            == Physical Plan ==
            AdaptiveSparkPlan isFinalPlan=false
            +- HashAggregate(keys=[district], functions=[count(1), sum(amount)])
               +- Exchange hashpartitioning(district, 4), ENSURE_REQUIREMENTS
                  +- HashAggregate(keys=[district], functions=[partial_count(1), partial_sum(amount)])
                     +- Project [element_at([Ksar,Arafat,Riyad,Teyarett,Sebkha], cast(((id % 5) + 1) as int), None, true) AS district, cast((((id * 7919) % 10000) + 100) as int) AS amount]
                        +- Filter (cast((((id * 7919) % 10000) + 100) as int) > 5000)
                           +- Range (0, 200000, step=1, splits=2)
            +--------+-----+---------+
            |district|    n|    total|
            +--------+-----+---------+
            |  Arafat|20400|154050600|
            |    Ksar|20380|153869000|
            |   Riyad|20400|154030200|
            |  Sebkha|20400|153989400|
            |Teyarett|20400|154009800|
            +--------+-----+---------+
            ''', run=True, env='SPARK'),
        P('''Read the plan from the bottom up. Range generates the rows; Filter keeps large amounts; Project computes the columns;
           the first HashAggregate computes partial counts and sums within each partition; Exchange hashpartitioning(district)
           is a shuffle, moving rows across the network so that all rows of a district reach the same partition; and the final
           HashAggregate combines the partial results. Spark aggregated before shuffling, so only a handful of partial rows
           per partition crossed the network rather than 200,000 transactions. AdaptiveSparkPlan means adaptive query execution
           may still revise the plan at run time using real statistics.'''),
        H('Narrow and wide transformations'),
        TABLE(['Kind', 'Examples', 'Data movement'], [
            ['narrow', 'filter, select, withColumn, map', 'none: each output partition depends on one input partition'],
            ['wide', 'groupBy, join, distinct, orderBy, repartition', 'a shuffle: rows move between partitions over the network'],
        ]),
        P('''Shuffles are the expensive part of almost every Spark job: data is serialised, written to disk, sent over the network
           and read back. Spark divides a job into stages at shuffle boundaries. Performance work in Spark is mostly about
           shuffling less: filtering and selecting columns early, aggregating before joining, and avoiding unnecessary orderBy
           and distinct calls. The spark.sql.shuffle.partitions setting controls how many partitions a shuffle produces; its
           default of 200 suits clusters, and on a laptop it creates 200 tiny tasks, which is why the session sets 4.'''),
        H('Joins and broadcasting'),
        P('''Joining two large tables requires shuffling both by the join key so matching rows meet, a sort-merge join. When one
           side is small, such as a table of 40 agents, Spark can instead send a copy of it to every executor and join locally
           without shuffling the large side: a broadcast hash join. Spark broadcasts automatically below a size threshold when
           it can estimate sizes; the broadcast() hint states the intention explicitly.'''),
        CODE('python', SPARK + SHOW_PLAN + '''
agents = spark.createDataFrame([(i, "pro" if i % 4 == 0 else "standard") for i in range(1, 41)], ["agent_id", "tier"])
by_tier = txn.join(F.broadcast(agents), "agent_id").groupBy("tier").agg(F.count("*").alias("n"))
show_plan(by_tier)
by_tier.orderBy("tier").show()
spark.stop()
''', result='''
            == Physical Plan ==
            AdaptiveSparkPlan isFinalPlan=false
            +- HashAggregate(keys=[tier], functions=[count(1)])
               +- Exchange hashpartitioning(tier, 4), ENSURE_REQUIREMENTS
                  +- HashAggregate(keys=[tier], functions=[partial_count(1)])
                     +- Project [tier]
                        +- BroadcastHashJoin [agent_id], [agent_id], Inner, BuildRight, false, false
                           :- Project [(((id * 7) % 40) + 1) AS agent_id]
                           :  +- Filter isnotnull((((id * 7) % 40) + 1))
                           :     +- Range (0, 200000, step=1, splits=2)
                           +- BroadcastExchange HashedRelationBroadcastMode(List(input[0, bigint, false]),false)
                              +- Filter isnotnull(agent_id)
                                 +- Scan ExistingRDD[agent_id,tier]
            +--------+------+
            |    tier|     n|
            +--------+------+
            |     pro| 50000|
            |standard|150000|
            +--------+------+
            ''', run=True, env='SPARK'),
        P('''The plan shows a BroadcastHashJoin with BuildRight: the agents table, on the right, is broadcast, and the 200,000
           transactions are joined where they are, with no shuffle of the large side. The only Exchange left is the one for the
           final aggregation by tier. A quarter of the agents are "pro", and they account for a quarter of the transactions,
           as the deterministic data was constructed to do. Broadcasting a table that is not small enough can exhaust executor
           memory, so the hint is for tables known to be small.'''),
        H('Spark SQL and window functions'),
        P('''Every DataFrame can be registered as a temporary view and queried with SQL; both routes compile to the same plans, so
           teams choose whichever reads better for each step. Window functions work as in SQL databases, with the same caveat
           as any wide operation: partitioning a window by a key shuffles the data by that key.'''),
        CODE('python', SPARK + '''
from pyspark.sql import Window

txn.createOrReplaceTempView("txn")
spark.sql("""
    SELECT district, count(*) AS n
    FROM txn WHERE amount > 5000
    GROUP BY district ORDER BY district
""").show()

totals = txn.groupBy("district", "agent_id").agg(F.sum("amount").alias("total"))
ranked = totals.withColumn("rank", F.rank().over(Window.partitionBy("district").orderBy(F.desc("total"))))
ranked.filter("rank = 1").orderBy("district").show()
spark.stop()
''', result='''
            +--------+-----+
            |district|    n|
            +--------+-----+
            |  Arafat|20400|
            |    Ksar|20380|
            |   Riyad|20400|
            |  Sebkha|20400|
            |Teyarett|20400|
            +--------+-----+

            +--------+--------+--------+----+
            |district|agent_id|   total|rank|
            +--------+--------+--------+----+
            |  Arafat|       8|25595000|   1|
            |    Ksar|      36|25575000|   1|
            |   Riyad|      15|25590000|   1|
            |  Sebkha|      29|25580000|   1|
            |Teyarett|      22|25585000|   1|
            +--------+--------+--------+----+
            ''', run=True, env='SPARK'),
        P('''The SQL query returns the same counts as the DataFrame version earlier. The window ranks each agent's total within its
           district and keeps the top agent per district, the top-N-per-group pattern of the databases course, distributed. Note
           that every district has its own set of agents here, because the synthetic agent ids repeat in a cycle that lines up
           with the district cycle; real data rarely aligns so neatly, which is a reminder to check results for patterns that
           come from how test data was generated.'''),
        H('Skew'),
        P('''Shuffling by a key sends every row with the same key to the same partition. When one key dominates, its partition
           is far larger than the rest, one task runs long after the others have finished, and adding machines does not help.
           In the data below, 80% of transactions come from Ksar. The helper counts the rows in each of the four partitions after
           repartitioning, including empty ones.'''),
        CODE('python', SPARK + '''
skewed = (spark.range(0, 100_000)
          .withColumn("district", F.when(F.col("id") % 10 < 8, "Ksar")
                      .otherwise(F.element_at(F.array(F.lit("Arafat"), F.lit("Riyad")), (F.col("id") % 2 + 1).cast("int"))))
          .withColumn("amount", (F.col("id") * 7919 % 10_000 + 100).cast("int")))


def partition_sizes(df, n=4):
    counts = dict(df.groupBy(F.spark_partition_id().alias("p")).count().collect())
    return [counts.get(p, 0) for p in range(n)]


print("by district:         ", partition_sizes(skewed.repartition(4, "district")))
salted = skewed.withColumn("salt", F.col("id") % 4)
print("by district and salt:", partition_sizes(salted.repartition(4, "district", "salt")))

partial = salted.groupBy("district", "salt").agg(F.sum("amount").alias("part"))       # aggregate per salt first
partial.groupBy("district").agg(F.sum("part").alias("total")).orderBy("district").show()
spark.stop()
''', result='''
            by district:          [10000, 0, 80000, 10000]
            by district and salt: [20000, 30000, 45000, 5000]
            +--------+---------+
            |district|    total|
            +--------+---------+
            |  Arafat| 50970000|
            |    Ksar|408020000|
            |   Riyad| 50960000|
            +--------+---------+
            ''', run=True, env='SPARK'),
        P('''Repartitioning by district put 80,000 of the 100,000 rows in one partition, left another empty, and gave the
           remaining two 10,000 each: one task would do eight times the work of its neighbours. Salting adds a small random-like
           key, here the id modulo 4, and partitions by district and salt together, so Ksar's rows are split four ways. The
           largest partition fell to 45,000 rows. That is better but not even, because twelve district and salt combinations
           hashed into four partitions do not land evenly; more salt values or more partitions spread the load further. The
           aggregation then runs in two steps, per district and salt and then per district, and gives the same totals as an
           unsalted one. Adaptive query execution can also split skewed partitions in joins automatically, which is worth
           checking in the Spark UI before salting by hand.'''),
        H('Caching'),
        P('''Because transformations are lazy, a DataFrame used by two actions is computed twice, from the source, each time.
           When an expensive intermediate result feeds several outputs, df.cache() keeps it in executor memory after the first
           action, and later actions reuse it. Cache deliberately: memory spent on a cached DataFrame is unavailable for shuffles,
           so call unpersist() when it is no longer needed, and do not cache something used only once.'''),
        H('Writing partitioned output'),
        P('''Spark jobs usually end by writing Parquet, partitioned by a column queries filter on, often into a lakehouse table.
           The block below does that; it is not run here, because on Windows it needs Hadoop's winutils helper. On Linux, macOS
           or WSL it runs as shown.'''),
        CODE('python', '''
# Run on Linux, macOS or WSL (on Windows, Spark's file output needs Hadoop's winutils).
(txn.write
    .mode("overwrite")
    .partitionBy("district")
    .parquet("output/transactions"))
back = spark.read.parquet("output/transactions")
print(back.filter(F.col("district") == "Ksar").count())   # reads only the district=Ksar folder
'''),
        P('''mode("overwrite") replaces the output, which with dynamic partition overwrite enabled
           (spark.sql.sources.partitionOverwriteMode set to dynamic) replaces only the partitions present in the data being
           written: the idempotent partition load of lesson 1 at cluster scale. The number of files written equals the number
           of partitions holding each district, so repartitioning by the partition column before writing avoids many small
           files.'''),
        H('When to use Spark'),
        P('''Spark is powerful and expensive in complexity: clusters to run, JVM memory to tune, shuffles to understand, and start-up
           times measured in seconds even for tiny jobs. Lesson 1 sized the operator's data at under 10 gigabytes a year, which
           DuckDB or pandas on one machine handles faster than Spark, because there is no coordination overhead. Reach for Spark
           when data is in the hundreds of gigabytes or more, when processing must scale out across machines, when the
           organisation already runs it, or when a lakehouse ecosystem built around it is in place. Below that, single-machine
           engines are simpler and usually faster.'''),
        P('''Two parts of Spark reach beyond this lesson. Structured Streaming runs the same DataFrame operations incrementally over
           a stream, for instance from Kafka, with the event-time windows and watermarks that lesson 8 explains. The pandas API on
           Spark, in pyspark.pandas, offers familiar pandas methods on distributed data, which eases migration of existing code,
           although its performance still depends on understanding the partitions and shuffles underneath.'''),
        TIP('''The Spark web UI, disabled here to keep output quiet, shows every job, stage and task with timings and shuffle sizes.
           On your own machine, leave spark.ui.enabled at its default and open http://localhost:4040 while a job runs; it is the
           best tool for finding which stage is slow.'''),
        H('Common mistakes'),
        LIST(
            'Using Spark for data that fits comfortably in memory on one machine.',
            'Calling collect() or toPandas() on large DataFrames, pulling everything into the driver.',
            'Leaving shuffle partitions at 200 for small data, or at 200 for terabytes.',
            'Joining two tables without checking whether the smaller one could be broadcast.',
            'Repeating expensive actions on the same DataFrame without caching it.',
        ),
        EX('ex1', 'Aggregate with the DataFrame API',
           'Filter and aggregate a Spark DataFrame.',
           '''The starter creates the Spark session and the synthetic transactions of this lesson. Keep transactions with amount
              above 9,000, compute per district the number of rows as n and the average amount rounded to 1 decimal as avg_amount,
              show the result ordered by district, and stop the session.''',
           solution=SPARK + '''
result = (txn.filter(F.col("amount") > 9000)
          .groupBy("district")
          .agg(F.count("*").alias("n"), F.round(F.avg("amount"), 1).alias("avg_amount"))
          .orderBy("district"))
result.show()
spark.stop()
''',
           expected='''
            +--------+----+----------+
            |district|   n|avg_amount|
            +--------+----+----------+
            |  Arafat|4400|    9551.5|
            |    Ksar|4380|    9550.0|
            |   Riyad|4400|    9550.5|
            |  Sebkha|4400|    9548.5|
            |Teyarett|4400|    9549.5|
            +--------+----+----------+
            ''',
           hint='Chain filter, groupBy and agg, then orderBy and show.',
           hints=['F.round(F.avg("amount"), 1).alias("avg_amount") computes the rounded average.'],
           checks=['.groupBy("district")', 'F.avg("amount")', 'spark.stop()'],
           starter=SPARK,
           explanation='''filter is narrow and runs before the shuffle that groupBy needs, so only the large transactions
              are aggregated and moved.''',
           env='SPARK'),
        EX('ex2', 'Find the shuffle',
           'Inspect a physical plan.',
           '''Using the starter's session, transactions and show_plan helper, build a DataFrame that counts transactions per
              agent_id, then capture its plan as text with contextlib.redirect_stdout around .explain(). Print whether the plan
              contains "Exchange hashpartitioning(agent_id", the number of distinct agents, and stop the session.''',
           solution=SPARK + SHOW_PLAN + '''
per_agent = txn.groupBy("agent_id").count()
buffer = io.StringIO()
with contextlib.redirect_stdout(buffer):
    per_agent.explain()
print("Exchange hashpartitioning(agent_id" in buffer.getvalue(), per_agent.count())
spark.stop()
''',
           expected='''
            True 40
            ''',
           hint='groupBy("agent_id").count() is a wide transformation.',
           hints=['Wrap per_agent.explain() in with contextlib.redirect_stdout(buffer): and read buffer.getvalue().'],
           checks=['groupBy("agent_id")', 'redirect_stdout', 'Exchange hashpartitioning(agent_id'],
           starter=SPARK + SHOW_PLAN,
           explanation='''Grouping by agent requires all of an agent's rows in one partition, so the plan contains a hash
              shuffle on agent_id.''',
           env='SPARK'),
        SUMMARY(
            'A driver plans; executors run tasks, one per partition; parallelism comes from partitions.',
            'Transformations are lazy; actions trigger optimisation and execution of the whole plan.',
            'Wide transformations shuffle data across partitions; shuffles dominate cost and define stages.',
            'Broadcast small tables to avoid shuffling large ones; tune shuffle partitions to the data size.',
            'Use Spark when data or organisation demands it; single-machine engines win below that scale.',
        ),
    ])

LESSONS = [L6, L7]

QUIZ = quiz('dpf-m3-quiz', 'Module 3 quiz: dbt and Spark', 'dpf-m3', difficulty='Intermediate', minutes=10, questions=[
    Q('mcq', 'Why do dbt models use {{ ref(\'stg_deliveries\') }} instead of a table name?',
      ['It is faster', 'dbt resolves the name, orders the build by dependencies and records lineage', 'It encrypts the query', 'Table names are not allowed in SQL'], 1,
      '''ref() is how dbt learns the dependency graph.''',
      ('dbt-models', 'Building dependencies with ref')),
    Q('scenario', 'A relationships test on a staging model fails during dbt build. What happens to the mart built on that model?',
      ['It is rebuilt with the bad data', 'It is skipped, keeping its last good contents', 'It is deleted', 'It is rebuilt and then tested'], 1,
      '''dbt build skips nodes downstream of a failure.''',
      ('dbt-data-tests', 'Tests in dbt build')),
    Q('mcq', 'When does a dbt singular test pass?',
      ['When it returns at least one row', 'When its query returns no rows', 'When the model compiles', 'When the table exists'], 1,
      '''A test selects the rows that violate a rule.''',
      ('dbt-data-tests', 'Singular data tests')),
    Q('scenario', 'A billion-row fact table takes hours to rebuild, though only yesterday\'s rows are new. Which materialisation fits?',
      ['view', 'ephemeral', 'incremental with a unique_key', 'seed'], 2,
      '''Incremental models process only new rows and upsert by key.''',
      ('dbt-models', 'Materializations')),
    Q('mcq', 'What does a dbt snapshot with strategy check produce?',
      ['A copy of the table', 'A type 2 history with dbt_valid_from and dbt_valid_to', 'A test report', 'A backup file'], 1,
      '''Snapshots implement slowly changing dimensions.''',
      ('dbt-snapshots', 'Snapshot meta-fields')),
    Q('mcq', 'In Spark, what triggers computation?',
      ['A transformation such as filter', 'An action such as count or write', 'Creating the session', 'Importing functions'], 1,
      '''Transformations only extend the plan.''',
      ('pyspark-quickstart', 'Lazy evaluation')),
    Q('code-output', 'Which line of this plan is a shuffle?',
      ['HashAggregate', 'Exchange hashpartitioning(district, 4)', 'Filter', 'Range'], 1,
      '''Exchange moves rows between partitions by key.''',
      ('spark-tuning', 'Shuffle partitions'),
      code='''
        +- HashAggregate(keys=[district], ...)
           +- Exchange hashpartitioning(district, 4)
              +- HashAggregate(keys=[district], partial ...)
                 +- Filter (amount > 5000)
                    +- Range (0, 200000)
        ''', lang='text'),
    Q('scenario', 'A 500 GB transaction table is joined to a 40-row agent table. What should Spark do?',
      ['Sort-merge join, shuffling both sides', 'Broadcast the agent table and avoid shuffling the large one', 'Collect both to the driver', 'Convert both to pandas'], 1,
      '''A broadcast hash join ships the small table to every executor.''',
      ('spark-tuning', 'Join strategy hints')),
    Q('true-false', 'True or false: for 5 GB of data a year, Spark is usually faster than DuckDB on one machine.',
      ['True', 'False'], 1,
      '''Coordination overhead dominates at small scale; single-machine engines win.''',
      ('spark-sql-guide', 'Overview')),
    Q('multiple-answer', '''Which reduce shuffle cost in Spark? (1) Filtering and selecting columns early (2) Broadcasting small
       tables (3) Aggregating before joining when possible (4) Adding orderBy after every step''',
      ['1, 2 and 3', '1 and 4', '2 and 4', 'All four'], 0,
      '''orderBy is itself a wide transformation that shuffles.''',
      ('spark-tuning', 'Performance tuning')),
])
