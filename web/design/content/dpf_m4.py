"""Data Platforms, module 4: streams, orchestration and operations.

Lesson 8 lives in dpf_m4_l8.py and lesson 10 in dpf_m4_l10.py, to keep files readable. Airflow
examples run in the AIRFLOW environment (Apache Airflow 3), picked with DEMLX_PY_AIRFLOW. Airflow
defines and inspects DAGs on any system, but runs them only on POSIX systems (Linux, macOS, WSL)."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, lesson, quiz
from dpf_m4_l8 import L8
from dpf_m4_l10 import L10

M = ('dpf-m4', 'Streams, Orchestration and Operations')

AIRFLOW_HOME = '''
import os
import warnings

os.environ.setdefault("AIRFLOW_HOME", os.path.abspath("airflow_home"))   # keep Airflow's files here, not in ~/airflow
warnings.filterwarnings("ignore")                                          # quiet the platform notice on Windows
'''

LEDGER_DAG = '''
import pendulum
from airflow.sdk import dag, task


@dag(
    schedule="0 6 * * *",                                  # every day at 06:00 UTC
    start_date=pendulum.datetime(2026, 3, 1, tz="UTC"),
    catchup=False,
    tags=["ledger"],
    default_args={"retries": 3, "retry_delay": pendulum.duration(minutes=5), "retry_exponential_backoff": 2.0},
)
def daily_ledger():
    @task
    def extract():
        return [{"agent": 1, "amount": 500}, {"agent": 2, "amount": 900}, {"agent": 1, "amount": 300}]

    @task
    def transform(rows):
        totals = {}
        for row in rows:
            totals[row["agent"]] = totals.get(row["agent"], 0) + row["amount"]
        return totals

    @task
    def load(totals):
        print("loading", totals)
        return len(totals)

    load(transform(extract()))


ledger = daily_ledger()
'''

L9 = lesson(
    'dpf-l9', 'Orchestration with Apache Airflow', 'dpf-m4',
    objectives=[
        'Express a pipeline as an Airflow DAG of tasks with the TaskFlow API, and inspect its structure',
        'Explain logical dates, data intervals and the timetables that produce them in Airflow 3',
        'Configure retries, backfills, dynamic task mapping and asset-driven scheduling',
        'Write idempotent tasks and test DAGs before they reach the scheduler',
    ],
    prerequisites=['Lessons 1 to 8 of this course'],
    references=[
        ('airflow-taskflow', 'The TaskFlow API'),
        ('airflow-best-practices', 'Writing a DAG: top-level code, testing'),
        ('airflow-timetables', 'Differences between trigger and data interval timetables'),
        ('airflow-assets', 'Asset definitions'),
        ('airflow-mapping', 'Dynamic task mapping'),
    ],
    blocks=[
        P('''A platform runs dozens of jobs a day: ingestion from the ledger API, Parquet compaction, dbt builds, freshness checks,
           exports for the regulator. Each depends on others, and each can fail. A list of cron entries can start jobs at fixed
           times, but it does not know that the dbt build must wait for ingestion, it does not retry a job that failed on a
           network error, it cannot rerun last Tuesday on request, and nobody can see at a glance what ran and what did not. An
           orchestrator does all of that. Apache Airflow is the most widely used open-source orchestrator, and its ideas,
           dependency graphs, schedules, retries and backfills, carry over to alternatives such as Dagster and Prefect.'''),
        WARN('''Airflow 3 defines and inspects DAGs on any operating system, which is what the examples below do. Running them, with
           the scheduler or with dag.test(), requires Linux, macOS, or Windows Subsystem for Linux; the examples that only work
           there are marked and not run. Install Airflow in its own virtual environment with the constraints file its
           documentation provides.'''),
        H('DAGs and tasks'),
        P('''A pipeline in Airflow is a DAG, a directed acyclic graph of tasks: directed because dependencies have a direction,
           acyclic because a task can never wait for itself. With the TaskFlow API, each task is a Python function decorated
           with @task, and calling one task with another's result declares the dependency and passes the value. The DAG below
           extracts, transforms and loads daily totals; the code after it inspects the structure Airflow built.'''),
        CODE('python', AIRFLOW_HOME + LEDGER_DAG + '''
print(ledger.dag_id, sorted(ledger.task_ids))
for task_id in ["extract", "transform", "load"]:
    print(task_id, "->", sorted(ledger.get_task(task_id).downstream_task_ids))
''', result='''
            daily_ledger ['extract', 'load', 'transform']
            extract -> ['transform']
            transform -> ['load']
            load -> []
            ''', run=True, env='AIRFLOW'),
        P('''Defining the DAG ran no task: it only built the graph, which the scheduler reads. Each task will run as a separate
           process, possibly on a different machine, so values passed between tasks, such as rows and totals here, travel
           through XCom, a small store in Airflow's metadata database. XCom is for small values: a file path, a row count, a
           date. Large data belongs in storage, with tasks passing references to it.'''),
        H('Logical dates, data intervals and timetables'),
        P('''Every run of a scheduled DAG has a logical date, which identifies the run and which tasks use to decide what data to
           process. How the logical date relates to the time the run starts depends on the DAG's timetable, and Airflow 3 changed
           the default. A cron schedule now uses CronTriggerTimetable, which behaves like cron: the run at 06:00 on 1 March has
           the logical date 06:00 on 1 March. CronTriggerTimetable with an interval, or the older CronDataIntervalTimetable,
           instead give each run a data interval covering the preceding period, and the run starts when the interval ends. The
           code asks each timetable for its first two runs.'''),
        CODE('python', AIRFLOW_HOME + '''
import pendulum
from airflow.timetables.base import TimeRestriction
from airflow.timetables.interval import CronDataIntervalTimetable
from airflow.timetables.trigger import CronTriggerTimetable

start = pendulum.datetime(2026, 3, 1, tz="UTC")
restriction = TimeRestriction(earliest=start, latest=None, catchup=True)
timetables = {
    "trigger": CronTriggerTimetable("0 6 * * *", timezone="UTC"),
    "trigger + 1 day interval": CronTriggerTimetable("0 6 * * *", timezone="UTC", interval=pendulum.duration(days=1)),
    "data interval": CronDataIntervalTimetable("0 6 * * *", timezone="UTC"),
}
fmt = "MM-DD HH:mm"
for name, timetable in timetables.items():
    last = None
    for _ in range(2):
        info = timetable.next_dagrun_info(last_automated_data_interval=last, restriction=restriction)
        interval = info.data_interval
        print(f"{name:25} logical {info.logical_date.format(fmt)}  interval {interval.start.format(fmt)} to "
              f"{interval.end.format(fmt)}  runs at {info.run_after.format(fmt)}")
        last = interval
''', result='''
            trigger                   logical 03-01 06:00  interval 03-01 06:00 to 03-01 06:00  runs at 03-01 06:00
            trigger                   logical 03-02 06:00  interval 03-02 06:00 to 03-02 06:00  runs at 03-02 06:00
            trigger + 1 day interval  logical 02-28 06:00  interval 02-28 06:00 to 03-01 06:00  runs at 03-01 06:00
            trigger + 1 day interval  logical 03-01 06:00  interval 03-01 06:00 to 03-02 06:00  runs at 03-02 06:00
            data interval             logical 03-01 06:00  interval 03-01 06:00 to 03-02 06:00  runs at 03-02 06:00
            data interval             logical 03-02 06:00  interval 03-02 06:00 to 03-03 06:00  runs at 03-03 06:00
            ''', run=True, env='AIRFLOW'),
        P('''With the default trigger timetable, the interval is a single instant: the run knows when it happened, not which period
           of data it covers, so a daily job that processes the previous day must compute that day itself. The two interval
           timetables state it explicitly: the run that starts at 06:00 on 2 March covers 06:00 on 1 March to 06:00 on 2 March.
           They differ only in which end of the interval they call the logical date. For batch jobs that process a period of
           data, an explicit interval is the clearer choice, because a rerun of any past run then processes exactly the same
           period.'''),
        H('Idempotent tasks'),
        P('''Lesson 1 built loads that can run twice without changing the result, by overwriting a whole partition. Airflow relies
           on that property: retries rerun tasks, and a backfill reruns whole DAGs for past dates. A task is idempotent when it
           derives everything from its data interval, never from the current time, and replaces its output rather than appending
           to it. Keeping the logic in plain functions, called from thin tasks, also makes it testable without Airflow. A
           decorated task keeps the original function in its function attribute.'''),
        CODE('python', AIRFLOW_HOME + '''
from airflow.sdk import task


@task
def partition_for(interval_start: str) -> str:
    """The lake partition a run writes: derived from its data interval, never from the clock."""
    return f"silver/transactions/day={interval_start[:10]}"


print(partition_for.function("2026-03-01T06:00:00+00:00"))
print(partition_for.function("2026-03-01T06:00:00+00:00") == partition_for.function("2026-03-01T06:00:00+00:00"))
''', result='''
            silver/transactions/day=2026-03-01
            True
            ''', run=True, env='AIRFLOW'),
        H('Retries, catchup and backfills'),
        P('''The DAG's default_args give every task three retries, the first after five minutes. In Airflow 3,
           retry_exponential_backoff is a multiplier: 2.0 doubles the delay each time, so retries come after 5, 10 and 20 minutes,
           and max_retry_delay can cap it, the same backoff as the API client of lesson 2. Retries suit transient failures, such as
           a timeout; a task that fails on bad data will fail again, and should alert someone instead.'''),
        P('''When a DAG is enabled with a start date in the past, catchup decides whether Airflow creates runs for every missed
           interval or only the latest. Airflow 3 defaults to no catchup, which avoids accidentally launching hundreds of runs.
           To process history deliberately, a backfill creates runs for a chosen date range, from the user interface or the
           command line, for instance airflow backfill create --dag-id daily_ledger --from-date 2026-03-01 --to-date 2026-03-07.
           Backfills are safe only because tasks are idempotent. Run them at a modest pace, with a limit on active runs, so that
           reprocessing history does not starve the daily runs of the same pools.'''),
        H('Dynamic task mapping'),
        P('''Sometimes the number of tasks is known only at run time: one load per district found in today's files, one model per
           partner. Dynamic task mapping creates one task instance per element of a list produced upstream, with .expand().'''),
        CODE('python', AIRFLOW_HOME + '''
import pendulum
from airflow.sdk import dag, task


@dag(schedule=None, start_date=pendulum.datetime(2026, 3, 1, tz="UTC"))
def per_district():
    @task
    def districts():
        return ["Ksar", "Arafat", "Riyad"]

    @task
    def load(district):
        return f"loaded {district}"

    load.expand(district=districts())


mapped = per_district()
print({task_id: type(mapped.get_task(task_id)).__name__ for task_id in sorted(mapped.task_ids)})
''', result='''
            {'districts': '_PythonDecoratedOperator', 'load': 'DecoratedMappedOperator'}
            ''', run=True, env='AIRFLOW'),
        P('''The load task is a mapped operator: at run time, Airflow creates one instance for each district returned upstream,
           runs them in parallel within the limits of its pools, and retries each independently. A failure in Riyad does not
           force Ksar to run again.'''),
        H('Scheduling on data: assets'),
        P('''Time-based schedules guess when upstream data will be ready. Asset-aware scheduling, called datasets before Airflow 3,
           starts a DAG when the data it reads has been updated: a task declares that it produces an asset, and a downstream DAG
           schedules on that asset instead of on a time.'''),
        CODE('python', AIRFLOW_HOME + '''
import pendulum
from airflow.sdk import Asset, dag, task

silver_transactions = Asset("lake://silver/transactions")


@dag(schedule=[silver_transactions], start_date=pendulum.datetime(2026, 3, 1, tz="UTC"))
def district_report():
    @task
    def build():
        return "report built"

    build()


print(type(district_report().timetable).__name__)
''', result='''
            AssetTriggeredTimetable
            ''', run=True, env='AIRFLOW'),
        P('''The report runs whenever a task that lists silver_transactions among its outlets completes successfully, whether that
           happens at 06:00 or, after a delay upstream, at 09:30. The asset graph also documents which DAGs feed which, a first
           layer of the lineage that lesson 10 develops.'''),
        H('Waiting and limiting'),
        P('''Some tasks must wait for something outside Airflow: a partner's file to land, a table to be updated. Sensors check a
           condition repeatedly until it holds or a timeout expires. A sensor that sleeps in a worker slot wastes it; in reschedule
           mode, or as a deferrable operator, it frees the slot between checks and hands the waiting to Airflow's triggerer
           process, so hundreds of waits cost almost nothing. Limits work in the other direction: a pool caps how many tasks
           across all DAGs may use a fragile resource at once, such as the ledger API with its rate limit, and max_active_runs
           stops a DAG's backfill from starting many runs in parallel.'''),
        H('Testing DAGs'),
        P('''A DAG file that fails to import breaks silently from the author's point of view: the scheduler logs an import error
           and the DAG disappears from the interface. Teams therefore test DAG files in continuous integration before deploying
           them: every file imports without error, every DAG has an owner tag and retries, and task logic passes its unit tests.
           Airflow's DagBag loads a folder of DAG files and collects import errors; it needs a POSIX system, so the test below
           is shown for a Linux CI runner and not run here.'''),
        CODE('python', '''
# test_dags.py, run with pytest on Linux, macOS or WSL
from airflow.dag_processing.dagbag import DagBag


def test_dags_import_and_follow_conventions():
    bag = DagBag(dag_folder="dags", include_examples=False)
    assert bag.import_errors == {}, bag.import_errors
    for dag_id, dag in bag.dags.items():
        assert dag.tags, f"{dag_id} has no tags"
        assert all(task.retries >= 1 for task in dag.tasks), f"{dag_id} has a task without retries"
'''),
        P('''To run a whole DAG once in a single process, without a scheduler, call dag.test() at the bottom of the file and run it
           with Python on a POSIX system: every task executes in order, with logs in the terminal, which is the fastest way to
           debug. For a full local installation, airflow standalone starts the scheduler, the API server and the user interface
           with a local database; the official Docker Compose file starts a setup closer to production.'''),
        H('Good practice'),
        TABLE(['Practice', 'Why'], [
            ['Keep top-level code light: no queries or API calls outside tasks', 'DAG files are parsed repeatedly, every few seconds or minutes'],
            ['Small tasks with one responsibility', 'a failure reruns only the part that failed'],
            ['Tasks derive inputs from their data interval', 'reruns and backfills reproduce the same result'],
            ['Pass references through XCom, not data', 'the metadata database is not a data store'],
            ['Credentials in connections or a secrets backend', 'never in DAG files or the repository'],
            ['Heavy processing in the engine (DuckDB, Spark, dbt), not the worker', 'Airflow orchestrates; it is not a compute engine'],
        ]),
        TABLE(['Tool', 'Strength', 'Consider when'], [
            ['cron', 'already everywhere, nothing to run', 'a few independent jobs with no dependencies'],
            ['Apache Airflow', 'mature, huge provider ecosystem, wide adoption', 'many interdependent pipelines and teams'],
            ['Dagster', 'models data assets first, strong local testing', 'asset-centred platforms built from scratch'],
            ['Prefect', 'plain Python flows, light to start', 'Python-heavy teams wanting little infrastructure'],
        ]),
        H('Common mistakes'),
        LIST(
            'Using the current time inside tasks instead of the run\'s data interval, so reruns process the wrong data.',
            'Appending instead of overwriting, so retries and backfills duplicate rows.',
            'Passing large data through XCom.',
            'Database queries or API calls at the top level of DAG files.',
            'Assuming the Airflow 2 timetable defaults after upgrading to Airflow 3.',
        ),
        EX('ex1', 'Data intervals by hand',
           'Compute the runs a data-interval timetable creates.',
           '''A DAG runs daily at 06:00 UTC with a data-interval timetable and a start date of 2026-03-01 06:00. Without Airflow,
              print the first three runs, one per line, as the logical date, the interval end, and the time the run starts, each
              formatted with strftime("%m-%d %H:%M").''',
           solution='''
from datetime import datetime, timedelta

start = datetime(2026, 3, 1, 6, 0)
for n in range(3):
    interval_start = start + timedelta(days=n)
    interval_end = interval_start + timedelta(days=1)
    logical_date, runs_at = interval_start, interval_end
    print(logical_date.strftime("%m-%d %H:%M"), interval_end.strftime("%m-%d %H:%M"), runs_at.strftime("%m-%d %H:%M"))
''',
           expected='''
            03-01 06:00 03-02 06:00 03-02 06:00
            03-02 06:00 03-03 06:00 03-03 06:00
            03-03 06:00 03-04 06:00 03-04 06:00
            ''',
           hint='With a data interval, the logical date is the start of the interval and the run starts when it ends.',
           hints=['Each interval starts start + timedelta(days=n) and lasts one day.'],
           checks=['timedelta(days=n)', 'logical_date, runs_at = interval_start, interval_end'],
           starter='''
from datetime import datetime, timedelta

start = datetime(2026, 3, 1, 6, 0)
''',
           explanation='''The first run, for the interval starting 1 March, cannot start until that interval is complete, at 06:00
              on 2 March: a run always processes a period that has already ended.'''),
        EX('ex2', 'Order tasks and catch cycles',
           'Resolve dependencies the way an orchestrator does.',
           '''The starter maps each task to the tasks it depends on. Use graphlib.TopologicalSorter to print one valid execution
              order as a list, using static_order(). Then add a dependency of extract on report, try again, and print the name of
              the exception raised.''',
           solution='''
from graphlib import CycleError, TopologicalSorter

depends_on = {
    "extract": set(),
    "quality_checks": {"extract"},
    "dbt_build": {"quality_checks"},
    "freshness": {"extract"},
    "report": {"dbt_build", "freshness"},
}
print(list(TopologicalSorter(depends_on).static_order()))
depends_on["extract"] = {"report"}
try:
    list(TopologicalSorter(depends_on).static_order())
except CycleError as error:
    print(type(error).__name__)
''',
           expected='''
            ['extract', 'quality_checks', 'freshness', 'dbt_build', 'report']
            CycleError
            ''',
           hint='TopologicalSorter takes a mapping from each node to its predecessors.',
           hints=['static_order() returns an iterator; wrap it in list().',
                  'A cycle raises graphlib.CycleError when the order is computed.'],
           checks=['TopologicalSorter(depends_on).static_order()', 'except CycleError'],
           starter='''
from graphlib import CycleError, TopologicalSorter

depends_on = {
    "extract": set(),
    "quality_checks": {"extract"},
    "dbt_build": {"quality_checks"},
    "freshness": {"extract"},
    "report": {"dbt_build", "freshness"},
}
''',
           explanation='''Every order the sorter returns runs each task after its dependencies; adding the reverse dependency
              creates a cycle, which no order can satisfy, and which Airflow likewise rejects when the DAG is parsed.'''),
        SUMMARY(
            'A DAG is a graph of tasks; TaskFlow declares dependencies by passing results; XCom carries small values only.',
            'Airflow 3 cron schedules default to trigger timetables; use an explicit data interval for period-based batch jobs.',
            'Idempotent tasks derived from the data interval make retries, catchup and backfills safe.',
            'Dynamic task mapping fans out at run time; assets schedule DAGs on data updates instead of the clock.',
            'Test DAG imports and conventions in CI; keep top-level code light and heavy work in the engines.',
        ),
    ])

LESSONS = [L8, L9, L10]

QUIZ = quiz('dpf-m4-quiz', 'Module 4 quiz: streams, orchestration and operations', 'dpf-m4', difficulty='Intermediate',
            minutes=10, questions=[
    Q('mcq', 'In Kafka, which events are guaranteed to be read in the order they were written?',
      ['All events of a topic', 'Events within the same partition', 'Events with the same timestamp', 'None'], 1,
      '''Ordering is per partition; the key decides the partition.''',
      ('kafka-intro', 'Topics and partitions')),
    Q('scenario', 'A topic has 6 partitions and a consumer group runs 8 consumers. What happens?',
      ['All 8 share every partition', '6 consumers each read one partition; 2 sit idle', 'Kafka creates 2 more partitions', 'The group fails to start'], 1,
      '''Each partition goes to one consumer of the group, capping parallelism at the partition count.''',
      ('kafka-intro', 'Consumer groups')),
    Q('scenario', 'A consumer commits offsets after processing, and crashes between processing and committing. What follows?',
      ['Events are lost', 'Events since the last commit are processed again', 'Kafka deletes the events', 'Nothing'], 1,
      '''Commit-after-processing is at-least-once delivery; consumers must be idempotent.''',
      ('confluent-python', 'Committing offsets')),
    Q('mcq', 'What does a watermark decide in stream processing?',
      ['The partition of an event', 'When an event-time window is considered complete', 'The order of partitions', 'The size of a message'], 1,
      '''Events arriving for windows that end before the watermark are late.''',
      ('ddia', 'Chapter 11: reasoning about time')),
    Q('code-output', 'This DAG runs with Airflow 3\'s default cron timetable. What is the logical date of the run that starts at 06:00 on 2 March?',
      ['06:00 on 1 March', '06:00 on 2 March', 'Midnight on 2 March', 'It has no logical date'], 1,
      '''CronTriggerTimetable behaves like cron: the logical date is the time the run is scheduled.''',
      ('airflow-timetables', 'Trigger and data interval timetables'),
      code='''
        @dag(schedule="0 6 * * *", start_date=pendulum.datetime(2026, 3, 1, tz="UTC"))
        def daily_ledger(): ...
        ''', lang='python'),
    Q('scenario', 'A task writes datetime.now().date() into its output path. Why does a backfill of last week go wrong?',
      ['Backfills are not allowed', 'Every rerun writes to today\'s partition instead of its own interval', 'XCom fills up', 'Retries are disabled'], 1,
      '''Tasks must derive dates from their data interval to be idempotent.''',
      ('airflow-best-practices', 'Writing a DAG')),
    Q('mcq', 'What belongs in XCom?',
      ['A 2 GB DataFrame', 'A file path or a row count', 'Database passwords', 'The DAG file'], 1,
      '''XCom lives in the metadata database; pass references, not data.''',
      ('airflow-taskflow', 'Passing data between tasks')),
    Q('true-false', 'True or false: dbt source freshness fails when the newest row of a source is older than its error_after threshold.',
      ['True', 'False'], 0,
      '''warn_after produces a warning; error_after a failure that can stop the pipeline.''',
      ('dbt-sources', 'Source freshness')),
    Q('mcq', 'A dashboard shows wrong numbers. Which lineage direction lists the datasets that could be responsible?',
      ['Downstream', 'Upstream', 'Neither', 'Both, always'], 1,
      '''Upstream traversal gives everything the dashboard is built from.''',
      ('openlineage', 'Datasets and jobs')),
    Q('multiple-answer', '''Which make an erasure request complete in a Parquet lake? (1) Rewriting every file holding the person's
       rows (2) Expiring old table versions kept for time travel (3) Deleting the catalog entry (4) Removing the rows from
       copies and exports''',
      ['1, 2 and 4', '1 and 3', '3 only', 'All four'], 0,
      '''Removing metadata does not remove data; all copies and versions must go.''',
      ('gdpr', 'Article 17')),
])

FINAL = quiz('dpf-final', 'Course assessment: Data Platforms', 'dpf-m4', difficulty='Intermediate', minutes=25, questions=[
    Q('scenario', 'An operator processes 8 GB of transactions a year and needs daily reports. Which architecture fits?',
      ['A Spark cluster with Kafka streaming', 'Batch ELT into Parquet with DuckDB and dbt, orchestrated daily', 'A Lambda architecture', 'Real-time stream processing only'], 1,
      '''Small, daily needs call for simple batch tools; distribution adds cost without benefit.''',
      ('ddia', 'Chapter 10: batch processing')),
    Q('mcq', 'Why load a whole partition with overwrite rather than appending rows?',
      ['It is faster to write', 'Reruns produce the same result instead of duplicates', 'Parquet cannot append', 'It compresses better'], 1,
      '''Idempotent loads make retries and backfills safe.''',
      ('ddia', 'Chapter 11: idempotence')),
    Q('scenario', 'Paging through an API by offset while new records arrive returns duplicates and skips. What fixes it?',
      ['Larger pages', 'Cursor pagination on a stable sort key', 'More retries', 'Parallel requests'], 1,
      '''A cursor resumes after the last seen key, unaffected by inserts.''',
      ('github-pagination', 'The before and after parameters')),
    Q('mcq', 'Which retry policy avoids many clients retrying at the same moment after an outage?',
      ['Immediate retries', 'Fixed one-second delays', 'Exponential backoff with full jitter', 'No retries'], 2,
      '''Jitter spreads retries in time.''',
      ('aws-backoff-jitter', 'Full jitter')),
    Q('mcq', 'Why does Parquet usually beat CSV for analytical queries?',
      ['It is human-readable', 'Columnar storage, compression, types and statistics let readers skip data', 'It supports more rows', 'It needs no schema'], 1,
      '''Readers fetch only needed columns and skip row groups by their statistics.''',
      ('parquet-docs', 'File format')),
    Q('scenario', 'Two writers commit to the same lakehouse table at the same time. What does optimistic concurrency do?',
      ['Both overwrite each other', 'One commits; the other detects the conflict and retries on the new version', 'Both fail', 'The table locks for a day'], 1,
      '''The commit is an atomic step on the log; losers retry.''',
      ('delta-paper', 'Optimistic concurrency')),
    Q('mcq', 'In a type 2 slowly changing dimension, how do you find an agent\'s district at the time of a transaction?',
      ['Join on the current row', 'Join on the key with the transaction date between valid_from and valid_to', 'Use the first row', 'Average the rows'], 1,
      '''Point-in-time joins use validity ranges.''',
      ('kimball-techniques', 'Type 2: add new row')),
    Q('mcq', 'What does dbt do when a test fails on a staging model during dbt build?',
      ['Rebuilds everything anyway', 'Skips models downstream of the failure', 'Deletes the model', 'Ignores the test'], 1,
      '''Downstream marts keep their last good state.''',
      ('dbt-data-tests', 'Tests in dbt build')),
    Q('scenario', 'Late deliveries keep arriving for older dates in a billion-row dbt fact table. How should the incremental filter treat them?',
      ['Ignore anything older than the latest date', 'Re-read a window of recent dates and upsert on a unique key', 'Rebuild the table every hour', 'Append without a key'], 1,
      '''An overlap window plus a unique key catches late rows without duplicates.''',
      ('dbt-models', 'Incremental models')),
    Q('mcq', 'What is a shuffle in Spark?',
      ['Random sampling', 'Redistribution of rows across partitions by key, over the network', 'Sorting within one partition', 'Caching a DataFrame'], 1,
      '''Wide transformations such as groupBy and join shuffle.''',
      ('spark-tuning', 'Shuffle')),
    Q('scenario', '80% of rows share one join key, and one Spark task runs ten times longer than the rest. What helps?',
      ['More shuffle partitions only', 'Salting the key, or letting adaptive execution split skewed partitions', 'collect() to the driver', 'Disabling broadcast'], 1,
      '''Salting spreads a hot key over several partitions.''',
      ('spark-tuning', 'Adaptive query execution')),
    Q('mcq', 'Why does Kafka send all events with the same key to the same partition?',
      ['To compress them', 'To preserve their order for consumers', 'To encrypt them', 'To balance load perfectly'], 1,
      '''Per-key ordering matters for balances and state.''',
      ('kafka-intro', 'Partitions')),
    Q('scenario', 'Mobile transactions reach the processor minutes late. How should per-minute totals be computed?',
      ['By arrival time', 'By event time, with a watermark allowing some lateness', 'By offset', 'By partition'], 1,
      '''Event-time windows make results independent of network delays.''',
      ('ddia', 'Chapter 11: event time')),
    Q('mcq', 'In Airflow 3, which change makes a daily DAG\'s runs each cover the previous day explicitly?',
      ['catchup=True', 'A timetable with a data interval, such as CronTriggerTimetable with interval=1 day', 'More retries', 'Dynamic task mapping'], 1,
      '''The default trigger timetable has a zero-length interval.''',
      ('airflow-timetables', 'Trigger and data interval timetables')),
    Q('scenario', 'A gold table is 25 hours old against a 24-hour service level, while its inputs are fresh. Where do you look first?',
      ['The source system', 'The gold table\'s own job', 'The dashboard', 'The catalog'], 1,
      '''Fresh inputs and a stale output point at the job between them.''',
      ('openlineage', 'Jobs and runs')),
    Q('multiple-answer', '''Which give analysts safe access to customer data? (1) A role granted SELECT on a masking view (2) Personal
       grants on base tables (3) Pseudonymous keys for joins (4) A shared superuser password''',
      ['1 and 3', '2 and 4', '1, 2 and 3', 'All four'], 0,
      '''Least privilege: roles, views and pseudonyms; never shared or personal broad grants.''',
      ('postgres-rls', 'Row security policies')),
])
