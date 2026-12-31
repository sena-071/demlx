"""Data Platforms, module 2: file formats, table formats and dimensional models."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, Q, lesson, quiz

M = ('dpf-m2', 'Storage: Formats, Lakehouses and Models')

BIG = '''
import os
import pathlib
import shutil

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq

work = pathlib.Path("formats")
shutil.rmtree(work, ignore_errors=True)
work.mkdir()
rng = np.random.default_rng(5)
n = 300_000
txn = pd.DataFrame({
    "txn_id": np.arange(n),
    "day": pd.Timestamp("2026-01-01") + pd.to_timedelta(np.sort(rng.integers(0, 90, n)), unit="D"),
    "district": rng.choice(["Ksar", "Arafat", "Riyad", "Teyarett", "Sebkha"], n),
    "kind": rng.choice(["deposit", "withdrawal", "transfer"], n, p=[0.5, 0.35, 0.15]),
    "amount": rng.lognormal(7.5, 0.9, n).round(-1).astype("int64"),
})
'''

TINY = '''
import json
import os
import pathlib
import shutil
import uuid

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq


class ConflictError(Exception):
    pass


class TinyTable:
    """A teaching model of a table format such as Delta Lake or Apache Iceberg: immutable Parquet
    data files, plus a log in which each commit lists the files that make up one version."""

    def __init__(self, path):
        self.path = pathlib.Path(path)
        (self.path / "data").mkdir(parents=True, exist_ok=True)
        (self.path / "log").mkdir(exist_ok=True)

    def latest(self):
        versions = [int(p.stem) for p in (self.path / "log").glob("*.json")]
        return max(versions, default=-1)

    def snapshot(self, version=None):
        version = self.latest() if version is None else version
        if version < 0:
            return {"version": -1, "operation": None, "files": []}
        return json.loads((self.path / "log" / f"{version:05d}.json").read_text())

    def _write_file(self, table):
        name = f"{uuid.uuid4().hex[:12]}.parquet"
        pq.write_table(table, self.path / "data" / name)
        return name

    def _commit(self, base_version, operation, files):
        target = self.path / "log" / f"{base_version + 1:05d}.json"
        tmp = self.path / "log" / f"{uuid.uuid4().hex}.tmp"
        tmp.write_text(json.dumps({"version": base_version + 1, "operation": operation, "files": files}))
        try:
            os.link(tmp, target)   # atomic, and fails if another writer already created this version
        except FileExistsError:
            raise ConflictError(f"version {base_version + 1} already exists")
        finally:
            tmp.unlink()
        return base_version + 1

    def append(self, table, base=None):
        snap = self.snapshot(base)
        return self._commit(snap["version"], "append", snap["files"] + [self._write_file(table)])

    def overwrite(self, table, base=None):
        snap = self.snapshot(base)
        return self._commit(snap["version"], "overwrite", [self._write_file(table)])

    def read(self, version=None):
        files = self.snapshot(version)["files"]
        return pa.concat_tables([pq.read_table(self.path / "data" / f) for f in files])


root = pathlib.Path("lake")
shutil.rmtree(root, ignore_errors=True)
'''

DIM = '''
import duckdb

con = duckdb.connect()
con.execute("""
    CREATE TABLE dim_agent (
        agent_key INTEGER PRIMARY KEY,      -- surrogate key: one per version of an agent
        agent_id INTEGER,                    -- natural key from the source system
        name VARCHAR, district VARCHAR,
        valid_from DATE, valid_to DATE, is_current BOOLEAN);
    CREATE SEQUENCE agent_key_seq START 1;
    INSERT INTO dim_agent
    SELECT nextval('agent_key_seq'), agent_id, name, district, DATE '2026-01-01', DATE '9999-12-31', true
    FROM (VALUES (1, 'Mariem', 'Ksar'), (2, 'Sidi', 'Arafat'), (3, 'Vatma', 'Ksar')) AS t(agent_id, name, district);
""")
'''

L3 = lesson(
    'dpf-l3', 'File Formats: CSV, JSON, Parquet and Avro', 'dpf-m2',
    objectives=[
        'Explain what each format preserves and loses: types, schema, nesting, compression',
        'Describe Parquet\'s layout of row groups, column chunks, encodings and statistics',
        'Use column projection and predicate pushdown to read only what a query needs',
        'Write Avro with a schema, and evolve the schema compatibly',
    ],
    prerequisites=['Lesson 1 of this course'],
    references=[
        ('parquet-docs', 'File format: row groups, column chunks and pages'),
        ('avro-spec', 'Schema resolution'),
        ('fastavro-docs', 'Writing, reading and validation'),
        ('py-csv', 'The csv module: dialects and quoting'),
    ],
    blocks=[
        P('''A file format is a contract between the program that writes data and every program that will read it, possibly years
           later. The choice decides how big the data is on disk, how fast it can be queried, whether types survive the journey,
           and whether the schema can change without breaking readers. Four formats cover most of data engineering: CSV and JSON,
           which are text and universal; Parquet, the columnar format of analytics; and Avro, the row format of data exchange and
           streaming. This lesson measures what each one keeps and loses on the same data.'''),
        H('What CSV forgets'),
        P('''CSV stores text and nothing else: no types, no schema, no agreed encoding, no standard for missing values or for
           commas inside values. Every reader guesses, and guesses differ. The round trip below writes a small agent register to
           CSV and reads it back.'''),
        CODE('python', '''
import pandas as pd

agents = pd.DataFrame({
    "agent_code": ["007", "012", "120"],
    "opened": pd.to_datetime(["2024-03-01", "2025-11-20", "2026-01-05"]),
    "float_limit": [200_000, 150_000, 100_000],
    "active": [True, False, True],
})
agents.to_csv("agents.csv", index=False)
print(open("agents.csv").read())
back = pd.read_csv("agents.csv")
print(back.dtypes)
print(back["agent_code"].tolist())
''', result='''
            agent_code,opened,float_limit,active
            007,2024-03-01,200000,True
            012,2025-11-20,150000,False
            120,2026-01-05,100000,True

            agent_code     int64
            opened           str
            float_limit    int64
            active          bool
            dtype: object
            [7, 12, 120]
            ''', run=True, chain=True),
        P('''The agent codes lost their leading zeros, becoming the integers 7, 12 and 120, and the opening dates came back as
           text. Both can be repaired with dtype and parse_dates arguments, but only by a reader who knows the intended types,
           which the file itself does not record. With hundreds of columns and several consuming teams, someone will forget.'''),
        CODE('python', '''
import pyarrow.parquet as pq

agents.to_parquet("agents.parquet", index=False)
back = pd.read_parquet("agents.parquet")
print(back.dtypes)
print(back["agent_code"].tolist())
print(pq.read_schema("agents.parquet").remove_metadata())
''', result='''
            agent_code                str
            opened         datetime64[us]
            float_limit             int64
            active                   bool
            dtype: object
            ['007', '012', '120']
            agent_code: large_string
            opened: timestamp[us]
            float_limit: int64
            active: bool
            ''', run=True, chain=True),
        P('''Parquet stores the schema inside the file, so codes stay strings, dates stay timestamps and booleans stay booleans,
           for every reader in every language. JSON sits between the two: it distinguishes numbers, strings, booleans and
           nulls, and it nests naturally, which suits API payloads and documents, but it has no date type, repeats every field
           name in every record and has no schema of its own.'''),
        H('Reading CSV defensively'),
        P('''CSV will not disappear: partners, spreadsheets and government portals produce it daily. Read it defensively. Declare
           the types of every column instead of letting the reader guess, parse dates explicitly, state the encoding, and treat
           identifiers as text. Names in Mauritania mix Arabic, French and Pulaar spellings, so the encoding matters: UTF-8 is the
           norm, but files exported from older spreadsheet software may arrive as Windows-1252 or with a byte-order mark, which
           encoding="utf-8-sig" removes. Check the row count against the source and keep the original file in bronze.'''),
        CODE('python', '''
fixed = pd.read_csv("agents.csv", dtype={"agent_code": "string"}, parse_dates=["opened"], encoding="utf-8")
print(fixed["agent_code"].tolist(), fixed["opened"].dt.year.tolist())
''', result='''
            ['007', '012', '120'] [2024, 2025, 2026]
            ''', run=True, chain=True),
        P('''With the types declared, the codes keep their zeros and the dates are real dates. Keeping these declarations in one
           place, a schema dictionary shared by every job that reads the file, means the knowledge lives in code rather than in
           one person's memory, and a change in the partner's file breaks loudly at the moment of reading instead of silently downstream.
           Tools such as pandera and Great Expectations formalise these schemas further, but a plain Python dictionary kept in version
           control is a good start.'''),
        H('Size and speed on realistic volumes'),
        P('''The difference grows with scale. The block below writes 300,000 synthetic transactions as CSV, as JSON lines, and as
           Parquet with four compression codecs, then compares file sizes.'''),
        CODE('python', BIG + '''
txn.to_csv(work / "txn.csv", index=False)
txn.to_json(work / "txn.jsonl", orient="records", lines=True, date_format="iso")
table = pa.Table.from_pandas(txn, preserve_index=False)
for codec in ["none", "snappy", "gzip", "zstd"]:
    pq.write_table(table, work / f"txn_{codec}.parquet", compression=codec, row_group_size=60_000)
for name in ["txn.csv", "txn.jsonl", "txn_none.parquet", "txn_snappy.parquet", "txn_gzip.parquet", "txn_zstd.parquet"]:
    print(f"{name:20} {os.path.getsize(work / name) / 1e6:5.1f} MB")
''', result='''
            txn.csv               11.8 MB
            txn.jsonl             30.4 MB
            txn_none.parquet       3.7 MB
            txn_snappy.parquet     2.4 MB
            txn_gzip.parquet       1.6 MB
            txn_zstd.parquet       1.5 MB
            ''', run=True, chain=True),
        P('''JSON lines is the largest, because every record repeats every field name. CSV is smaller but still text: the number
           2,470 takes four bytes as characters plus a separator. Uncompressed Parquet is already several times smaller than CSV,
           before any compression codec is applied, because of how it stores columns. Snappy, the common default, compresses
           quickly with moderate gains; gzip and zstd compress harder at more CPU cost, with zstd usually the best balance
           today. Exact ratios depend on the data, so measure on your own.'''),
        H('Inside a Parquet file'),
        P('''A Parquet file is split horizontally into row groups, here five of 60,000 rows, and within each row group, vertically
           into column chunks: all the day values of those rows together, then all the districts, and so on. Each column chunk
           is encoded for its content. A column with few distinct values is dictionary-encoded, storing each distinct value once
           and small integer codes for the rows; runs of repeated codes are then run-length encoded. The footer records the
           schema, the position of every chunk, and statistics such as the minimum and maximum of each column in each row
           group.'''),
        CODE('python', '''
meta = pq.ParquetFile(work / "txn_zstd.parquet").metadata
print(meta.num_rows, "rows in", meta.num_row_groups, "row groups of", meta.num_columns, "columns")
for i in range(meta.num_row_groups):
    stats = meta.row_group(i).column(1).statistics
    print(f"row group {i}: day from {stats.min.date()} to {stats.max.date()}")
first = meta.row_group(0)
for j in range(meta.num_columns):
    chunk = first.column(j)
    print(f"{chunk.path_in_schema:9} {chunk.total_compressed_size:7} bytes")
''', result='''
            300000 rows in 5 row groups of 5 columns
            row group 0: day from 2026-01-01 to 2026-01-19
            row group 1: day from 2026-01-19 to 2026-02-05
            row group 2: day from 2026-02-05 to 2026-02-24
            row group 3: day from 2026-02-24 to 2026-03-14
            row group 4: day from 2026-03-14 to 2026-03-31
            txn_id     175219 bytes
            day           451 bytes
            district    20607 bytes
            kind        11468 bytes
            amount      84490 bytes
            ''', run=True, chain=True),
        P('''Because the transactions were written in date order, each row group covers a distinct range of days, and the footer
           says so. The per-column sizes show where the bytes go. The sorted day column, a few dozen distinct values in long
           runs, compresses to almost nothing; the district and kind columns, with five and three distinct values, take little;
           the identifiers and amounts, nearly all distinct, take most of the space. Sorting data by a low-cardinality column
           before writing is one of the cheapest optimisations available.'''),
        H('Reading only what you need'),
        P('''Two features follow from this layout. Column projection reads only the column chunks a query mentions, skipping the
           rest of the file. Predicate pushdown uses the footer statistics to skip whole row groups that cannot contain matching
           rows: a filter on days from 15 March onwards need not read row groups whose maximum day is earlier. Query engines such
           as DuckDB, Spark and PyArrow apply both automatically when the filter is expressed in the query rather than applied
           after loading everything.'''),
        CODE('python', '''
cutoff = pd.Timestamp("2026-03-15")
fragment = next(iter(ds.dataset(work / "txn_zstd.parquet").get_fragments()))
kept = fragment.split_by_row_group(ds.field("day") >= cutoff)
print(len(kept), "of", meta.num_row_groups, "row groups need to be read")
late = ds.dataset(work / "txn_zstd.parquet").to_table(columns=["district", "amount"], filter=ds.field("day") >= cutoff)
print(late.num_rows, "rows,", late.column_names)
''', result='''
            1 of 5 row groups need to be read
            56695 rows, ['district', 'amount']
            ''', run=True, chain=True),
        P('''Only one of the five row groups can contain days from 15 March onwards, so only that one is read, and within it only
           the two requested columns. On a laptop the saving is milliseconds; on a terabyte in object storage, where every byte
           read costs time and often money, it is the difference between a query of seconds and one of hours. The same reasoning
           explains partitioned folders such as day=2026-03-15: the engine skips whole files using the path alone.'''),
        WARN('''Pushdown only helps when the data's layout matches the filter. Row groups of randomly ordered data each span the whole
           date range, so their statistics rule nothing out. Write data sorted, or partitioned, by the columns most queries filter
           on.'''),
        H('Nested data and partitioned datasets'),
        P('''Parquet is not limited to flat tables. It stores nested structures, lists and records inside a column, using an
           encoding described in Google's Dremel paper, so a transaction's list of fees or an API response's nested address can
           be kept as it is rather than flattened into many columns. Flatten when consumers query the nested fields constantly and separately;
           keep nesting when the structure is read as a whole.'''),
        P('''Large datasets are many Parquet files, usually partitioned into folders as in lesson 1. Two opposite mistakes are
           common. Too few, huge files limit parallelism. Too many, tiny files, typically from partitioning on a column with
           thousands of values, such as agent_id, make every query open thousands of files and spend more time on metadata than
           on data. Files of roughly 100 megabytes to 1 gigabyte, and partitions on low-cardinality columns that queries actually
           filter on, such as day or district, are good defaults.'''),
        H('Avro: rows with a schema'),
        P('''Avro is a row-oriented binary format in which every file carries the schema that wrote it. It is compact, fast to
           write one record at a time, and designed for schemas that change, which makes it the usual choice for messages on
           Kafka and for exchanging records between systems. Parquet suits reading many rows of a few columns; Avro suits writing
           and reading whole records. The fastavro library implements it in Python.'''),
        CODE('python', '''
import io

from fastavro import parse_schema, reader, writer
from fastavro.validation import validate

kind = {"type": "enum", "name": "Kind", "symbols": ["deposit", "withdrawal", "transfer"]}
v1 = parse_schema({"type": "record", "name": "Transaction", "namespace": "mm.ledger", "fields": [
    {"name": "txn_id", "type": "string"}, {"name": "agent_id", "type": "int"},
    {"name": "amount", "type": "long"}, {"name": "kind", "type": kind}]})
records = [{"txn_id": "t1", "agent_id": 3, "amount": 2500, "kind": "deposit"},
           {"txn_id": "t2", "agent_id": 1, "amount": 900, "kind": "withdrawal"}]
buffer = io.BytesIO()
writer(buffer, v1, records)
buffer.seek(0)
print(list(reader(buffer)))
try:
    validate({"txn_id": "t3", "agent_id": "seven", "amount": 100, "kind": "deposit"}, v1)
except Exception as error:
    print(type(error).__name__, str(error).split(chr(10))[1].strip())
''', result='''
            [{'txn_id': 't1', 'agent_id': 3, 'amount': 2500, 'kind': 'deposit'}, {'txn_id': 't2', 'agent_id': 1, 'amount': 900, 'kind': 'withdrawal'}]
            ValidationError "mm.ledger.Transaction.agent_id is <seven> of type <class 'str'> expected int"
            ''', run=True, chain=True),
        P('''Records that do not match the schema are rejected at write time, with a message naming the field, instead of being
           discovered by a consumer weeks later. The enum restricts kind to three values, so a typo such as "deposti" cannot
           enter the data at all.'''),
        H('Schema evolution'),
        P('''Schemas change: a new channel field records whether a transaction came through USSD or the smartphone app. Avro
           resolves the writer's schema, stored in the file, against the reader's schema, supplied by the consumer. A field the
           reader expects but the writer did not have is filled from its default; without a default, old data cannot be read
           with the new schema. That rule is the core of compatible evolution: add fields with defaults, never remove a field
           that has no default, and never change a field's type incompatibly.'''),
        CODE('python', '''
v2_fields = [{"name": "txn_id", "type": "string"}, {"name": "agent_id", "type": "int"},
             {"name": "amount", "type": "long"}, {"name": "kind", "type": kind}]
with_default = parse_schema({"type": "record", "name": "Transaction", "namespace": "mm.ledger",
                             "fields": v2_fields + [{"name": "channel", "type": "string", "default": "ussd"}]})
buffer.seek(0)
print(list(reader(buffer, reader_schema=with_default)))

no_default = parse_schema({"type": "record", "name": "Transaction", "namespace": "mm.ledger",
                           "fields": v2_fields + [{"name": "channel", "type": "string"}]})
buffer.seek(0)
try:
    list(reader(buffer, reader_schema=no_default))
except Exception as error:
    print(type(error).__name__ + ":", error)
''', result='''
            [{'txn_id': 't1', 'agent_id': 3, 'amount': 2500, 'kind': 'deposit', 'channel': 'ussd'}, {'txn_id': 't2', 'agent_id': 1, 'amount': 900, 'kind': 'withdrawal', 'channel': 'ussd'}]
            SchemaResolutionError: No default value for field channel in mm.ledger.Transaction
            ''', run=True, chain=True),
        P('''With a default, records written before the channel existed are read as channel "ussd", the only channel that
           existed then. Without one, reading fails, loudly, which is better than inventing values. Schema registries used
           with Kafka enforce such compatibility rules automatically, refusing to register a new schema that would break
           existing readers or writers.'''),
        H('Choosing a format'),
        TABLE(['Format', 'Strengths', 'Weaknesses', 'Typical use'], [
            ['CSV', 'universal, human-readable', 'no types or schema, ambiguous quoting, large', 'small exchanges with people and spreadsheets'],
            ['JSON lines', 'nested data, self-describing fields', 'large, no dates or schema', 'API payloads, logs, bronze copies of responses'],
            ['Parquet', 'typed, columnar, compressed, statistics', 'slow to write record by record, not human-readable', 'analytics storage: silver and gold layers'],
            ['Avro', 'typed, compact, schema evolution, fast row writes', 'slow for reading a few columns of many rows', 'streaming messages, record exchange'],
        ]),
        H('Common mistakes'),
        LIST(
            'Storing identifiers with leading zeros in CSV and reading them as numbers.',
            'Writing unsorted data, so Parquet statistics cannot skip anything.',
            'Loading whole files into memory and filtering afterwards, defeating projection and pushdown.',
            'Adding Avro fields without defaults, breaking readers of older data.',
            'Choosing a format by habit rather than by how the data will be written and read.',
        ),
        EX('ex1', 'Which row groups can be skipped?',
           'Use Parquet footer statistics to plan a query.',
           '''The starter writes 40,000 transactions sorted by amount into a Parquet file with row groups of 10,000 rows. Using
              pq.ParquetFile(...).metadata, count the row groups whose maximum amount (column index 1) is below 5,000, which a
              filter amount >= 5000 could skip entirely, and print that count and the total number of row groups.''',
           solution='''
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

rng = np.random.default_rng(1)
amounts = np.sort(rng.lognormal(7.5, 0.9, 40_000).round(-1).astype("int64"))
pq.write_table(pa.table({"txn_id": np.arange(40_000), "amount": amounts}), "sorted.parquet", row_group_size=10_000)
meta = pq.ParquetFile("sorted.parquet").metadata
skippable = sum(1 for i in range(meta.num_row_groups) if meta.row_group(i).column(1).statistics.max < 5_000)
print(skippable, meta.num_row_groups)
''',
           expected='''
            3 4
            ''',
           hint='meta.row_group(i).column(1).statistics.max is the largest amount in row group i.',
           hints=['Loop over range(meta.num_row_groups) and count the groups whose maximum is below 5,000.'],
           checks=['.metadata', '.statistics.max', 'num_row_groups'],
           starter='''
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

rng = np.random.default_rng(1)
amounts = np.sort(rng.lognormal(7.5, 0.9, 40_000).round(-1).astype("int64"))
pq.write_table(pa.table({"txn_id": np.arange(40_000), "amount": amounts}), "sorted.parquet", row_group_size=10_000)
''',
           explanation='''Because the file is sorted by amount, most row groups hold only small amounts, and their maximum
              proves that no row in them can pass the filter.'''),
        EX('ex2', 'Evolve an Avro schema',
           'Read old records with a newer schema.',
           '''The starter writes two records with a schema of txn_id and amount. Define a reader schema that adds a field currency
              of type string with default "MRU", read the records with it, and print the list of currencies.''',
           solution='''
import io

from fastavro import parse_schema, reader, writer

old = parse_schema({"type": "record", "name": "Payment", "fields": [
    {"name": "txn_id", "type": "string"}, {"name": "amount", "type": "long"}]})
buffer = io.BytesIO()
writer(buffer, old, [{"txn_id": "p1", "amount": 500}, {"txn_id": "p2", "amount": 750}])
new = parse_schema({"type": "record", "name": "Payment", "fields": [
    {"name": "txn_id", "type": "string"}, {"name": "amount", "type": "long"},
    {"name": "currency", "type": "string", "default": "MRU"}]})
buffer.seek(0)
print([r["currency"] for r in reader(buffer, reader_schema=new)])
''',
           expected='''
            ['MRU', 'MRU']
            ''',
           hint='Add {"name": "currency", "type": "string", "default": "MRU"} to the fields of a new schema.',
           hints=['Rewind the buffer with buffer.seek(0) and pass reader_schema=new to reader.'],
           checks=['"default": "MRU"', 'reader_schema='],
           starter='''
import io

from fastavro import parse_schema, reader, writer

old = parse_schema({"type": "record", "name": "Payment", "fields": [
    {"name": "txn_id", "type": "string"}, {"name": "amount", "type": "long"}]})
buffer = io.BytesIO()
writer(buffer, old, [{"txn_id": "p1", "amount": 500}, {"txn_id": "p2", "amount": 750}])
''',
           explanation='''The writer's schema travels with the data; the reader's default fills the field the writer never
              had.'''),
        SUMMARY(
            'CSV loses types and schema; JSON keeps basic types and nesting but is large; Parquet and Avro carry their schema.',
            'Parquet stores row groups of column chunks with encodings and min/max statistics in the footer.',
            'Projection reads only needed columns; pushdown skips row groups and partitions using statistics and paths.',
            'Sort or partition data by common filter columns so that pushdown has something to skip.',
            'Avro suits record-at-a-time exchange; evolve schemas by adding fields with defaults.',
        ),
    ])

L4 = lesson(
    'dpf-l4', 'Warehouses, Lakes and Lakehouses', 'dpf-m2',
    objectives=[
        'Compare warehouses, data lakes and lakehouses by storage, compute, governance and cost',
        'Explain how table formats such as Delta Lake and Apache Iceberg add transactions to files in object storage',
        'Demonstrate snapshots, time travel and optimistic concurrency with a working model',
        'Recognise the small-files problem and the role of compaction and vacuuming',
    ],
    prerequisites=['Lesson 3 of this course', 'Databases and Data Modelling: transactions'],
    references=[
        ('lakehouse-paper', 'Sections 3 and 4: the lakehouse design'),
        ('delta-paper', 'Section 3: the transaction log'),
        ('iceberg-spec', 'Snapshots and optimistic concurrency'),
        ('duckdb-parquet', 'Querying collections of Parquet files'),
    ],
    blocks=[
        P('''Where should analytical data live? For two decades the answer was a data warehouse: a database built for analytical
           SQL, with its own storage, strong guarantees and a price per terabyte to match. Then came data lakes: files, often
           Parquet, in cheap object storage, readable by any engine, but without transactions, so a job that failed halfway left
           half-written data, and two jobs writing at once could corrupt a table. The lakehouse combines the two: open files in
           object storage, plus a table format that brings transactions, snapshots and schema management to those files. This
           lesson explains the idea and then builds a working miniature of it, because the mechanism is simpler than its
           reputation.'''),
        H('Three architectures'),
        TABLE(['', 'Warehouse', 'Data lake', 'Lakehouse'], [
            ['storage', 'inside the database, proprietary', 'open files in object storage', 'open files plus a table format'],
            ['transactions', 'yes', 'no: partial writes are visible', 'yes, through the table log'],
            ['engines', "the warehouse's own", 'any engine that reads the files', 'any engine that understands the format'],
            ['schema', 'enforced', 'whatever was written', 'enforced and evolvable'],
            ['data types', 'tables', 'anything: tables, images, logs', 'tables, alongside other files'],
            ['cost profile', 'higher, simpler to operate', 'cheap storage, more engineering', 'cheap storage, moderate engineering'],
        ]),
        P('''None is universally best. A small team with gigabytes of data and SQL-literate analysts is well served by a single
           warehouse, or by DuckDB on files. A lake makes sense for raw and unstructured data that many engines read. A lakehouse
           suits organisations that want one copy of the data, in open formats, queried by SQL engines, Spark and machine-learning
           code alike, with the guarantees of a database.'''),
        H('What a table format adds'),
        P('''A folder of Parquet files is not a table. Nothing says which files belong to the current version, so a reader that
           lists the folder while a writer is adding files sees a mixture. Deleting rows means rewriting files, and a crash midway
           leaves the folder inconsistent. Table formats such as Delta Lake, Apache Iceberg and Apache Hudi solve this with the
           same core idea: data files are immutable, and a separate log or metadata tree records, for each version of the table,
           exactly which files it consists of. A commit writes new data files first, then atomically publishes a new version that
           references them. Readers read the files of one version and are never affected by later commits.'''),
        P('''The class TinyTable below implements that idea in about fifty lines: Parquet data files with random names, and a log
           folder in which version n is the JSON file n listing its data files. It is a model for learning, not a replacement for
           Delta Lake or Iceberg, which add schema enforcement, statistics, partition metadata, checkpoints and much more.'''),
        CODE('python', TINY + '''
table = TinyTable(root / "transactions")
day1 = pa.table({"txn_id": [1, 2, 3], "day": ["2026-03-01"] * 3, "amount": [2500, -1, 900]})
day2 = pa.table({"txn_id": [4, 5], "day": ["2026-03-02"] * 2, "amount": [4000, 1200]})
print("committed versions", table.append(day1), table.append(day2))

current = table.read()
cleaned = current.filter(pc.greater(current["amount"], 0))     # remove the invalid row
print("committed version", table.overwrite(cleaned))
for version in range(3):
    snap = table.snapshot(version)
    print(f"version {version}: {snap['operation']:9} {len(snap['files'])} file(s), {table.read(version).num_rows} rows")
print(sorted(p.name for p in (table.path / "log").iterdir()))
print(len(list((table.path / "data").iterdir())), "data files on disk")
''', result='''
            committed versions 0 1
            committed version 2
            version 0: append    1 file(s), 3 rows
            version 1: append    2 file(s), 5 rows
            version 2: overwrite 1 file(s), 4 rows
            ['00000.json', '00001.json', '00002.json']
            3 data files on disk
            ''', run=True, chain=True),
        P('''Three commits produced three versions. The first two appended a data file each; the third rewrote the table without
           the invalid row, as a new file, and published a version that lists only that file. All three data files still exist,
           because older versions refer to them, so reading version 0 or 1 returns the table exactly as it was. This is time
           travel, and it is how lakehouses answer "what did this table contain when last month's report was produced?" The
           bronze layer of lesson 1 keeps raw inputs; time travel keeps every intermediate table state as well, for as long as
           old files are retained.'''),
        H('Concurrent writers'),
        P('''Two jobs may try to write at once. Each reads the latest version, prepares its change, and tries to publish the next
           version number. The publish must be atomic and exclusive: exactly one writer can create each version. TinyTable uses
           os.link, which atomically creates the version file and fails if it already exists. The loser of the race gets a
           conflict, re-reads the new latest version and tries again. This is optimistic concurrency control: no locks are held
           while working, and conflicts are detected at commit time.'''),
        CODE('python', '''
base = table.latest()
late_a = pa.table({"txn_id": [6], "day": ["2026-03-03"], "amount": [700]})
late_b = pa.table({"txn_id": [7], "day": ["2026-03-03"], "amount": [300]})
print("writer A committed version", table.append(late_a, base=base))
try:
    table.append(late_b, base=base)          # writer B started from the same version as A
except ConflictError as error:
    print("writer B: ConflictError:", error)
    print("writer B retried and committed version", table.append(late_b))
print(sorted(table.read()["txn_id"].to_pylist()), "in version", table.latest())

reader_files = table.snapshot(1)["files"]     # a reader that started at version 1
print(pa.concat_tables([pq.read_table(table.path / "data" / f) for f in reader_files]).num_rows, "rows, unchanged")
''', result='''
            writer A committed version 3
            writer B: ConflictError: version 3 already exists
            writer B retried and committed version 4
            [1, 3, 4, 5, 6, 7] in version 4
            5 rows, unchanged
            ''', run=True, chain=True),
        P('''Writer B's first attempt failed because A had already published version 3 from the same base; B's retry built on
           version 3 and published version 4, so neither write was lost. A reader that began at version 1 still sees its five rows,
           untouched by the three commits since: the files it reads never change. Real table formats need the same atomic,
           exclusive publish on object storage, where it is provided by conditional writes ("create only if absent") or by a
           catalog service that holds the pointer to the current version. Concurrent appends rarely conflict in practice;
           formats also check whether two commits touched the same files before declaring a conflict.'''),
        H('Small files, compaction and vacuuming'),
        P('''Frequent small appends, such as a job writing every minute, produce thousands of tiny files. Each file costs a request
           to open, metadata to track and statistics to check, so queries slow down even though the data is small. Compaction
           rewrites many small files into a few large ones as a new version with the same rows. Old files remain for time travel
           until a vacuum operation deletes files that no retained version references; after that, versions older than the
           retention period can no longer be read.'''),
        CODE('python', '''
events = TinyTable(root / "events")
for i in range(20):
    events.append(pa.table({"id": [i], "value": [i * 10]}))
print(len(events.snapshot()["files"]), "files in the latest version before compaction")
events.overwrite(events.read())                  # compaction: same rows, one file
print(len(events.snapshot()["files"]), "file after compaction,", events.read().num_rows, "rows")
live = set(events.snapshot()["files"])
stale = [p.name for p in (events.path / "data").iterdir() if p.name not in live]
print(len(stale), "files only older versions need; a vacuum keeping just the latest version would delete them")
''', result='''
            20 files in the latest version before compaction
            1 file after compaction, 20 rows
            20 files only older versions need; a vacuum keeping just the latest version would delete them
            ''', run=True, chain=True),
        P('''Twenty single-row commits left twenty files; compaction published a version with one file holding the same twenty
           rows. Twenty stale files remain, needed only by versions 0 to 19. Production tables set a retention period, often a
           week, then vacuum: storage stays bounded, and time travel reaches back exactly as far as the retention allows. Both
           operations are routine maintenance that an orchestrator schedules, like backups in a database.'''),
        P('''Isolation follows from immutability rather than from locks, which is why lakehouse readers never block writers and
           writers never block readers. The cost is storage: every rewrite leaves old files behind until they are cleaned up, a
           trade-off that the compaction and vacuuming described above keep under control. Retention is therefore a policy
           decision, balancing storage cost against how far back audits and debugging really need to look.'''),
        H('Catalogs'),
        P('''With hundreds of tables in object storage, something must record which tables exist, where their current metadata
           lives and who may read them. That is a catalog. The Hive metastore played this role for data lakes; lakehouses use
           catalogs that understand table formats, such as an Iceberg REST catalog, or open-source services such as Apache Polaris
           and Unity Catalog. Engines ask the catalog for a table by name and receive the location of its current version, so
           the catalog is also the natural place to enforce access control and to record ownership and descriptions. Locally,
           a single DuckDB database file or a folder convention plays the same role on a smaller scale.'''),
        H('Beyond the model'),
        P('''Real table formats add what TinyTable leaves out. They store the schema in the metadata and reject writes that do not
           match it, while allowing compatible evolution such as adding columns. They keep per-file statistics in the metadata, so
           a query can skip files without opening them. Iceberg tracks partitions in metadata rather than folder names, so the
           partitioning of a table can change without rewriting it. They support row-level deletes and updates, either by
           rewriting affected files or by writing small delete files that readers apply. And they periodically checkpoint the
           log, so that reading the current version does not require replaying thousands of commits. DuckDB, Spark, Trino and
           others can read these formats; DuckDB's extensions for Delta and Iceberg let the course's local tools query real
           lakehouse tables when you meet them.'''),
        TIP('''Object storage such as Amazon S3, Google Cloud Storage or Azure Blob Storage is the usual home of lakehouse files.
           MinIO is an open-source server with the same API that runs on a laptop, which makes it possible to practise the full
           architecture locally without a cloud account.'''),
        H('Choosing for the operator'),
        P('''For the operator of this course, lesson 1 measured about 8 gigabytes of Parquet per year at two million transactions a
           day. That fits comfortably in DuckDB on one machine, and a warehouse-like setup of Parquet files and DuckDB, with dbt
           for transformations, meets every stated requirement at no licence cost. A lakehouse table format becomes worthwhile
           when several teams and engines write the same tables concurrently, when row-level corrections and audit-grade time
           travel are required, or when volumes outgrow one machine. Reaching for it earlier adds catalog, compaction and vacuum
           operations that someone must run, for benefits nobody yet needs. Starting simple, with data in open formats, keeps the
           later move cheap: Parquet files can be registered into a table format without rewriting them.'''),
        H('Costs that are easy to miss'),
        P('''Object storage is cheap per gigabyte stored, but providers also charge per request and for data transferred out of
           their network. Thousands of tiny files multiply request charges; queries from another region or another cloud pay
           egress on every byte. Compaction, partition pruning and keeping compute close to storage reduce all three. Local
           practice with MinIO costs nothing, which is why this course uses files on disk.'''),
        H('Common mistakes'),
        LIST(
            'Treating a folder of files as a table, so readers see half-finished writes.',
            'Modifying or deleting data files in place instead of committing new versions.',
            'Running many tiny appends without scheduled compaction.',
            'Vacuuming with a retention shorter than the longest-running query or the audit requirement.',
            'Adopting a lakehouse for a few gigabytes that a single warehouse or DuckDB would handle more simply.',
        ),
        EX('ex1', 'Time travel',
           'Read earlier versions of a table.',
           '''The starter defines TinyTable. Create a table at root / "loans", append three batches of 2, 3 and 4 rows, then
              overwrite it with only the rows whose amount is at least 1,000. Print the row count of every version from 0 to the
              latest, as a list.''',
           solution=TINY + '''
loans = TinyTable(root / "loans")
loans.append(pa.table({"loan_id": [1, 2], "amount": [500, 1500]}))
loans.append(pa.table({"loan_id": [3, 4, 5], "amount": [2000, 800, 1200]}))
loans.append(pa.table({"loan_id": [6, 7, 8, 9], "amount": [300, 4000, 950, 1000]}))
current = loans.read()
loans.overwrite(current.filter(pc.greater_equal(current["amount"], 1000)))
print([loans.read(v).num_rows for v in range(loans.latest() + 1)])
''',
           expected='''
            [2, 5, 9, 5]
            ''',
           hint='Each append creates a version; the overwrite creates a fourth.',
           hints=['pc.greater_equal(current["amount"], 1000) builds the filter mask.',
                  'loans.read(v) reads version v; loop v over range(loans.latest() + 1).'],
           checks=['.overwrite(', 'greater_equal', 'range(loans.latest() + 1)'],
           starter=TINY,
           explanation='''Earlier versions remain readable because their files are never modified; the overwrite only
              publishes a new list of files.'''),
        EX('ex2', 'Resolve a write conflict',
           'Retry a commit after losing a race.',
           '''Using TinyTable, create a table at root / "agents" and append one row. Record base = table.latest(). Append a row with
              base=base (writer A), then try to append another with the same base (writer B), catching ConflictError and
              retrying without a base. Print the latest version and the total number of rows.''',
           solution=TINY + '''
agents = TinyTable(root / "agents")
agents.append(pa.table({"agent_id": [1]}))
base = agents.latest()
agents.append(pa.table({"agent_id": [2]}), base=base)
try:
    agents.append(pa.table({"agent_id": [3]}), base=base)
except ConflictError:
    agents.append(pa.table({"agent_id": [3]}))
print(agents.latest(), agents.read().num_rows)
''',
           expected='''
            2 3
            ''',
           hint="Wrap writer B's append in try/except ConflictError.",
           hints=['In the except branch, append again without base, so it builds on the newest version.'],
           checks=['except ConflictError', 'base=base'],
           starter=TINY,
           explanation='''Writer B's first commit fails because version 1 already exists; the retry builds on version 1 and
              publishes version 2, so all three rows survive.'''),
        SUMMARY(
            'Warehouses bundle storage and compute with guarantees; lakes store open files cheaply without transactions.',
            "Lakehouse table formats keep data files immutable and record each version's files in a log or metadata tree.",
            'Atomic, exclusive publishing gives transactions and optimistic concurrency; readers see one consistent version.',
            'Old versions enable time travel until vacuuming removes their files after a retention period.',
            'Schedule compaction against small files, and choose the simplest architecture that meets the requirements.',
        ),
    ])

L5 = lesson(
    'dpf-l5', 'Dimensional Modelling and History', 'dpf-m2',
    objectives=[
        'Design a dimensional model with Kimball\'s four steps: process, grain, dimensions, facts',
        'Choose between transaction, periodic snapshot and accumulating snapshot fact tables',
        'Implement a type 2 slowly changing dimension with surrogate keys and validity dates',
        'Join facts to the version of a dimension that was valid at the time, and aggregate semi-additive measures correctly',
    ],
    prerequisites=['Databases and Data Modelling: star schemas', 'Lesson 4 of this course'],
    references=[
        ('kimball-techniques', 'Four-step design process; slowly changing dimension techniques'),
        ('duckdb-sql-intro', 'Joins and updates'),
        ('ddia', 'Chapter 3: data warehousing and star schemas'),
    ],
    blocks=[
        P('''The databases course introduced the star schema: a fact table of measurements surrounded by dimension tables that
           describe them. This lesson goes further, into the decisions that make a dimensional model correct over time. Agents
           move between districts, customers change tiers, prices change. If the model simply overwrites the old value, every
           historical report silently changes; if it keeps history, reports can be produced as they were or as the organisation
           looks today. Ralph Kimball's methods, developed in the 1990s and still the basis of most warehouse design, give names
           and patterns to these decisions.'''),
        H('Four steps'),
        TABLE(['Step', 'Decision', 'Example'], [
            ['1. business process', 'which activity is measured', 'mobile-money transactions at agents'],
            ['2. grain', 'what exactly one fact row represents', 'one transaction'],
            ['3. dimensions', 'the context that describes each fact', 'date, agent, district, transaction type, customer tier'],
            ['4. facts', 'the numeric measurements at that grain', 'amount, fee'],
        ]),
        P('''The grain is the decision that everything else follows from, and it should be the most detailed available, here one
           row per transaction: aggregates can always be computed from detail, never the reverse. Declaring it precisely, "one row
           per completed transaction, as recorded by the ledger", also settles questions such as whether reversed transactions
           are rows, and prevents facts at different grains from being mixed in one table.'''),
        H('Three kinds of fact table'),
        TABLE(['Kind', 'One row per', 'Example', 'Additivity'], [
            ['transaction', 'event', 'each deposit or withdrawal', 'amounts add across all dimensions'],
            ['periodic snapshot', 'entity per period', "each agent's float balance at the end of each day", 'balances do not add over time'],
            ['accumulating snapshot', 'process instance, updated as it progresses', 'each loan application, with dates for submitted, approved, disbursed, repaid', 'durations and counts by milestone'],
        ]),
        P('''A balance is semi-additive: summing the balances of all agents on one day is meaningful, but summing one agent's
           balance over thirty days is not; it must be averaged, or the last value taken. Getting this wrong is a classic error in
           dashboards, and the reason the measure's additivity belongs in the model's documentation.'''),
        H('The date dimension'),
        P('''Almost every fact table needs a date dimension: one row per calendar day with the attributes reports group and filter
           by, such as month, quarter, weekday, weekend flags and public holidays. Computing these once, in a table, beats
           repeating date arithmetic in every query, and it holds facts that no date function knows, such as which days were
           holidays. In Mauritania, the weekend is Saturday and Sunday, Independence Day is 28 November, and religious holidays
           follow the lunar calendar, so their dates must be entered from official announcements each year.'''),
        CODE('python', '''
import duckdb

dates = duckdb.connect()
dates.execute("""
    CREATE TABLE dim_date AS
    SELECT CAST(strftime(d, '%Y%m%d') AS INTEGER) AS date_key,
           CAST(d AS DATE) AS full_date,
           year(d) AS year, month(d) AS month, strftime(d, '%A') AS weekday,
           dayofweek(d) IN (0, 6) AS is_weekend,
           strftime(d, '%m-%d') = '11-28' AS is_independence_day
    FROM generate_series(TIMESTAMP '2026-01-01', TIMESTAMP '2026-12-31', INTERVAL 1 DAY) AS t(d)
""")
print(dates.execute("SELECT count(*), sum(is_weekend::INT) FROM dim_date").fetchone())
print(dates.execute("SELECT * FROM dim_date WHERE is_independence_day").fetchall())
''', result='''
            (365, 104)
            [(20261128, datetime.date(2026, 11, 28), 2026, 11, 'Saturday', True, True)]
            ''', run=True, chain=True),
        P('''The year has 365 days, 104 of them at weekends, and 28 November 2026 falls on a Saturday. The integer key 20261128 is
           readable and sorts in date order, a common convention for date dimensions.'''),
        H('An accumulating snapshot'),
        P('''Some processes have a beginning, milestones and an end: a microloan is applied for, approved, disbursed and repaid. An
           accumulating snapshot has one row per loan, with a date column for each milestone, empty until it happens, and the row
           is updated as the loan progresses. Measures such as days from application to disbursement are then simple
           subtractions, and questions like "how many approved loans are still waiting for disbursement?" become filters on
           missing dates. It is the one kind of fact table whose rows are routinely updated, so its loads must be idempotent
           upserts keyed on the loan, exactly like the incremental API loads of module 1.'''),
        H('Slowly changing dimensions'),
        P('''Dimension attributes change slowly and irregularly: an agent moves from Ksar to Arafat in mid-February. Kimball
           catalogues responses as types. Type 0 never changes the attribute. Type 1 overwrites it, keeping no history. Type 2
           keeps history by adding a new row for each version, with the dates between which it was valid. Type 3 keeps the
           previous value in an extra column, which handles exactly one change. Type 2 is the workhorse of analytical history, and
           it needs a surrogate key: a meaningless integer identifying one version of an agent, distinct from the agent's natural
           identifier in the source system.'''),
        CODE('python', DIM + '''
print(con.execute("SELECT * FROM dim_agent ORDER BY agent_key").df())
''', result='''
               agent_key  agent_id    name district valid_from   valid_to  is_current
            0          1         1  Mariem     Ksar 2026-01-01 9999-12-31        True
            1          2         2    Sidi   Arafat 2026-01-01 9999-12-31        True
            2          3         3   Vatma     Ksar 2026-01-01 9999-12-31        True
            ''', run=True, chain=True),
        P('''Each agent starts with one current version, valid from 1 January to the far-future date 9999-12-31, which marks it as
           open. A far-future end date, rather than a missing one, keeps range comparisons simple: every version satisfies
           valid_from <= date < valid_to for exactly the dates it covers.'''),
        H('Applying a change'),
        P('''Each day, the source system provides the current state of all agents. Applying it as a type 2 change has three parts,
           run in one transaction: close the current version of every agent whose tracked attributes changed, by setting its
           valid_to to the load date; insert a new current version for those agents; and insert first versions for agents never
           seen before. IS DISTINCT FROM compares values in a way that treats two missing values as equal, so missing attributes
           do not create spurious versions.'''),
        CODE('python', '''
def apply_snapshot(rows, load_date):
    con.execute("CREATE OR REPLACE TEMP TABLE incoming (agent_id INTEGER, name VARCHAR, district VARCHAR)")
    con.executemany("INSERT INTO incoming VALUES (?, ?, ?)", rows)
    con.execute("BEGIN")
    con.execute("""
        UPDATE dim_agent SET valid_to = ?, is_current = false
        FROM incoming i
        WHERE dim_agent.agent_id = i.agent_id AND dim_agent.is_current
          AND (dim_agent.name IS DISTINCT FROM i.name OR dim_agent.district IS DISTINCT FROM i.district)
    """, [load_date])
    con.execute("""
        INSERT INTO dim_agent
        SELECT nextval('agent_key_seq'), i.agent_id, i.name, i.district, ?, DATE '9999-12-31', true
        FROM incoming i
        WHERE NOT EXISTS (SELECT 1 FROM dim_agent d WHERE d.agent_id = i.agent_id AND d.is_current)
    """, [load_date])
    con.execute("COMMIT")


snapshot = [(1, "Mariem", "Ksar"), (2, "Sidi", "Arafat"), (3, "Vatma", "Arafat"), (4, "Oumar", "Riyad")]
apply_snapshot(snapshot, "2026-02-15")
print(con.execute("SELECT * FROM dim_agent ORDER BY agent_key").df())
apply_snapshot(snapshot, "2026-02-16")          # the same snapshot again the next day
print(con.execute("SELECT count(*) FROM dim_agent").fetchone()[0], "rows after reapplying an unchanged snapshot")
''', result='''
               agent_key  agent_id    name district valid_from   valid_to  is_current
            0          1         1  Mariem     Ksar 2026-01-01 9999-12-31        True
            1          2         2    Sidi   Arafat 2026-01-01 9999-12-31        True
            2          3         3   Vatma     Ksar 2026-01-01 2026-02-15       False
            3          4         3   Vatma   Arafat 2026-02-15 9999-12-31        True
            4          5         4   Oumar    Riyad 2026-02-15 9999-12-31        True
            5 rows after reapplying an unchanged snapshot
            ''', run=True, chain=True),
        P('''Vatma's Ksar version was closed on 15 February and a new Arafat version opened the same day, with its own surrogate
           key 4. Oumar, a new agent, received a first version with key 5. Reapplying the same snapshot a day later changed
           nothing, because nothing differed from the current versions: the process is idempotent, which lesson 1 established as
           essential for every load. dbt implements exactly this procedure as snapshots, configured in a few lines, as module 3
           shows.'''),
        H('Joining facts to history'),
        P('''A transaction must be attributed to the version of the agent that was valid on the transaction's date: a point-in-time
           join. Comparing it with a join on the current version shows what type 1 overwriting would have done to history.'''),
        CODE('python', '''
con.execute("""
    CREATE TABLE fact_txn AS SELECT * FROM (VALUES
        (1, DATE '2026-01-10', 3, 5000), (2, DATE '2026-01-20', 3, 3000), (3, DATE '2026-02-20', 3, 4000),
        (4, DATE '2026-01-15', 1, 2000), (5, DATE '2026-02-25', 4, 1500), (6, DATE '2026-02-01', 2, 2500)
    ) AS t(txn_id, day, agent_id, amount)
""")
as_it_was = con.execute("""
    SELECT strftime(f.day, '%Y-%m') AS month, d.district, CAST(sum(f.amount) AS BIGINT) AS total
    FROM fact_txn f
    JOIN dim_agent d ON f.agent_id = d.agent_id AND f.day >= d.valid_from AND f.day < d.valid_to
    GROUP BY ALL ORDER BY month, district
""").df()
as_it_is_now = con.execute("""
    SELECT strftime(f.day, '%Y-%m') AS month, d.district, CAST(sum(f.amount) AS BIGINT) AS total
    FROM fact_txn f JOIN dim_agent d ON f.agent_id = d.agent_id AND d.is_current
    GROUP BY ALL ORDER BY month, district
""").df()
print(as_it_was)
print(as_it_is_now)
''', result='''
                 month district  total
            0  2026-01     Ksar  10000
            1  2026-02   Arafat   6500
            2  2026-02    Riyad   1500
                 month district  total
            0  2026-01   Arafat   8000
            1  2026-01     Ksar   2000
            2  2026-02   Arafat   6500
            3  2026-02    Riyad   1500
            ''', run=True, chain=True),
        P('''With the point-in-time join, January's 10,000 ouguiyas belong to Ksar, where Vatma and Mariem worked then, and
           February's transactions to Arafat and Riyad. Joining on the current version moves Vatma's January transactions to
           Arafat, a district she had not yet joined: January's report would change after the fact. Neither answer is wrong;
           they answer different questions, "how did each district perform at the time?" and "how did the agents now in each
           district perform?" A type 2 dimension supports both, which is why it is the default for attributes that matter to
           history.'''),
        TIP('''In practice, fact tables usually store the surrogate key itself, looked up at load time with the same point-in-time
           condition, so queries join on a single integer. The range join shown here is what that lookup does.'''),
        H('Late-arriving data'),
        P('''Data does not arrive in order. A transaction may be loaded before the agent who made it appears in the dimension,
           because the agent register is extracted once a day while transactions stream in hourly. Dropping such facts loses
           money from the totals; failing the load stops everything. The standard answer is an inferred member: insert a
           placeholder version of the agent with the attributes known so far, marked as inferred, attach the fact to it, and let
           the next dimension load fill in the details. Late-arriving dimension changes, such as a district move recorded a week
           after it happened, are harder: the validity dates of existing versions must be adjusted and facts in the affected
           period re-keyed, which is why many teams rebuild type 2 dimensions from the full change history rather than updating
           them incrementally.'''),
        H('Testing a dimensional model'),
        P('''A type 2 dimension has invariants that can be tested after every load: each natural key has exactly one current
           version; no two versions of the same key overlap in time; and every fact matches exactly one version. The query below
           checks the second invariant with a self-join; it should return zero, and a scheduled test that alerts when it does not
           catches errors in the merge logic before reports use them.'''),
        CODE('python', '''
overlaps = con.execute("""
    SELECT count(*) FROM dim_agent a JOIN dim_agent b
      ON a.agent_id = b.agent_id AND a.agent_key < b.agent_key
     AND a.valid_from < b.valid_to AND b.valid_from < a.valid_to
""").fetchone()[0]
current_per_agent = con.execute(
    "SELECT max(n) FROM (SELECT count(*) AS n FROM dim_agent WHERE is_current GROUP BY agent_id)").fetchone()[0]
print(overlaps, "overlapping versions;", current_per_agent, "current version per agent at most")
''', result='''
            0 overlapping versions; 1 current version per agent at most
            ''', run=True, chain=True),
        P('''Both invariants hold for the dimension built in this lesson. The overlap condition is the standard test for two
           half-open intervals: they overlap exactly when each starts before the other ends. Module 3 turns checks like these
           into dbt tests that run with every build, so that a broken merge fails the pipeline instead of quietly corrupting
           reports. A third check, that every fact joins to exactly one version, catches gaps between versions as well as
           overlaps, and is worth adding wherever facts are keyed by a range join on validity dates in a dimension.'''),
        H('Other design questions'),
        P('''A conformed dimension is shared by several fact tables, for example one date dimension and one agent dimension used by
           transactions, balances and complaints alike, so that results from different processes can be compared row by row.
           A junk dimension groups small flags, such as channel and reversal status, into one table instead of cluttering the
           fact table. A degenerate dimension is an identifier such as a receipt number kept in the fact table with no dimension
           table of its own. Many teams today also publish wide, denormalised "one big table" views built from the star schema
           for dashboard tools that prefer them; the star remains the governed source from which they are generated.'''),
        H('Common mistakes'),
        LIST(
            'Leaving the grain undeclared, then mixing facts at different grains in one table.',
            'Overwriting dimension attributes that historical reports depend on.',
            'Joining facts to the current dimension version when the question is about history.',
            'Summing semi-additive measures such as balances over time.',
            'Using natural keys from source systems as dimension keys, which breaks when a source reuses or changes them.',
        ),
        EX('ex1', 'A point-in-time join',
           'Attribute facts to the dimension version valid at the time.',
           '''The starter builds dim_agent after Vatma's move and the fact_txn table of this lesson. Write a query that joins facts
              to the version valid on each transaction's day and returns, for agent 3 only, each txn_id with the district at the
              time, ordered by txn_id. Print the rows with fetchall().''',
           solution=DIM + '''
con.execute("UPDATE dim_agent SET valid_to = DATE '2026-02-15', is_current = false WHERE agent_id = 3")
con.execute("INSERT INTO dim_agent VALUES (4, 3, 'Vatma', 'Arafat', DATE '2026-02-15', DATE '9999-12-31', true)")
con.execute("""
    CREATE TABLE fact_txn AS SELECT * FROM (VALUES
        (1, DATE '2026-01-10', 3, 5000), (2, DATE '2026-01-20', 3, 3000), (3, DATE '2026-02-20', 3, 4000)
    ) AS t(txn_id, day, agent_id, amount)
""")
print(con.execute("""
    SELECT f.txn_id, d.district
    FROM fact_txn f
    JOIN dim_agent d ON f.agent_id = d.agent_id AND f.day >= d.valid_from AND f.day < d.valid_to
    WHERE f.agent_id = 3
    ORDER BY f.txn_id
""").fetchall())
''',
           expected='''
            [(1, 'Ksar'), (2, 'Ksar'), (3, 'Arafat')]
            ''',
           hint='Join on agent_id and on the transaction day falling inside [valid_from, valid_to).',
           hints=['The condition is f.day >= d.valid_from AND f.day < d.valid_to.'],
           checks=['f.day >= d.valid_from', 'f.day < d.valid_to'],
           starter=DIM + '''
con.execute("UPDATE dim_agent SET valid_to = DATE '2026-02-15', is_current = false WHERE agent_id = 3")
con.execute("INSERT INTO dim_agent VALUES (4, 3, 'Vatma', 'Arafat', DATE '2026-02-15', DATE '9999-12-31', true)")
con.execute("""
    CREATE TABLE fact_txn AS SELECT * FROM (VALUES
        (1, DATE '2026-01-10', 3, 5000), (2, DATE '2026-01-20', 3, 3000), (3, DATE '2026-02-20', 3, 4000)
    ) AS t(txn_id, day, agent_id, amount)
""")
''',
           explanation='''The half-open interval assigns each day to exactly one version, so the two January transactions stay
              in Ksar and the February one goes to Arafat.'''),
        EX('ex2', 'A semi-additive measure',
           'Summarise balances correctly over time.',
           '''The starter creates a periodic snapshot of end-of-day float balances for two agents over three days. Print, per agent
              ordered by agent_id, the balance on the last day and the average daily balance rounded to one decimal, using
              arg_max(balance, day) for the last value.''',
           solution='''
import duckdb

con = duckdb.connect()
con.execute("""
    CREATE TABLE balance_snapshot AS SELECT * FROM (VALUES
        (1, DATE '2026-03-01', 40000), (1, DATE '2026-03-02', 25000), (1, DATE '2026-03-03', 31000),
        (2, DATE '2026-03-01', 12000), (2, DATE '2026-03-02', 18000), (2, DATE '2026-03-03', 9000)
    ) AS t(agent_id, day, balance)
""")
print(con.execute("""
    SELECT agent_id, arg_max(balance, day) AS closing, round(avg(balance), 1) AS average
    FROM balance_snapshot GROUP BY agent_id ORDER BY agent_id
""").fetchall())
''',
           expected='''
            [(1, 31000, 32000.0), (2, 9000, 13000.0)]
            ''',
           hint='arg_max(balance, day) returns the balance on the latest day in each group.',
           hints=['Never sum a balance across days; take the closing value or the average.'],
           checks=['arg_max(balance, day)', 'avg(balance)'],
           starter='''
import duckdb

con = duckdb.connect()
con.execute("""
    CREATE TABLE balance_snapshot AS SELECT * FROM (VALUES
        (1, DATE '2026-03-01', 40000), (1, DATE '2026-03-02', 25000), (1, DATE '2026-03-03', 31000),
        (2, DATE '2026-03-01', 12000), (2, DATE '2026-03-02', 18000), (2, DATE '2026-03-03', 9000)
    ) AS t(agent_id, day, balance)
""")
''',
           explanation='''Agent 1 never held 96,000 ouguiyas, which a sum over days would claim; the closing and average
              balances are the meaningful summaries.'''),
        SUMMARY(
            'Design with four steps: process, grain, dimensions, facts; choose the most detailed grain available.',
            'Transaction, periodic snapshot and accumulating snapshot fact tables answer different questions.',
            'Type 2 dimensions keep history with surrogate keys and half-open validity intervals.',
            'Point-in-time joins report history as it was; joins on current versions report it as it is now.',
            'Balances are semi-additive: take closing values or averages over time, never sums.',
        ),
    ])

LESSONS = [L3, L4, L5]

QUIZ = quiz('dpf-m2-quiz', 'Module 2 quiz: Storage, formats and models', 'dpf-m2', difficulty='Intermediate', minutes=12, questions=[
    Q('scenario', 'Agent codes such as "007" arrive as 7 after a CSV round trip. What is the most robust fix?',
      ['Pad numbers with zeros after reading', 'Store the data in a format that keeps the schema, such as Parquet', 'Use a semicolon separator', 'Read the file twice'], 1,
      '''CSV records no types; Parquet stores the schema in the file.''',
      ('parquet-docs', 'Schema in the file footer')),
    Q('mcq', 'What does Parquet predicate pushdown use to skip row groups?',
      ['File names', 'Min and max statistics stored in the footer', 'The CSV header', 'Random sampling'], 1,
      '''If a row group's maximum is below the filter, no row in it can match.''',
      ('parquet-docs', 'Statistics')),
    Q('mcq', 'Why does a sorted, low-cardinality column take almost no space in Parquet?',
      ['Parquet drops repeated values', 'Dictionary and run-length encoding store long runs of the same code very compactly', 'It is stored as text', 'Statistics replace the data'], 1,
      '''Sorting creates long runs that run-length encoding collapses.''',
      ('parquet-docs', 'Encodings')),
    Q('find-the-bug', 'A new reader schema cannot read last year\'s Avro files. What is wrong?',
      ['The namespace is missing', 'The added field has no default, so old records cannot be resolved', 'Avro does not support strings', 'The file must be rewritten as Parquet'], 1,
      '''Add new fields with defaults to keep backward compatibility.''',
      ('avro-spec', 'Schema resolution'),
      code='''
        {"name": "channel", "type": "string"}
        ''', lang='json'),
    Q('mcq', 'What does a lakehouse table format add to Parquet files in object storage?',
      ['Faster compression', 'A transaction log or metadata that defines which files form each version', 'A new file format', 'Row-oriented storage'], 1,
      '''Immutable files plus atomically published versions give transactions and snapshots.''',
      ('delta-paper', 'The transaction log')),
    Q('scenario', 'Two jobs read version 7 and both try to publish version 8. What happens with optimistic concurrency?',
      ['Both succeed and data is merged', 'One succeeds; the other gets a conflict, re-reads version 8 and retries', 'Both fail permanently', 'The table is locked for an hour'], 1,
      '''The publish is atomic and exclusive; conflicts are detected at commit time.''',
      ('iceberg-spec', 'Optimistic concurrency')),
    Q('true-false', 'True or false: after vacuuming files older than the retention period, time travel to versions that used them is no longer possible.',
      ['True', 'False'], 0,
      '''Time travel needs the data files of the old version.''',
      ('delta-paper', 'Vacuum and retention')),
    Q('mcq', 'What is the grain of a fact table?',
      ['Its number of columns', 'Exactly what one row represents', 'Its primary key type', 'How often it is refreshed'], 1,
      '''Declare the grain before choosing dimensions and facts.''',
      ('kimball-techniques', 'Declare the grain')),
    Q('scenario', 'An agent moved district in February. A January report must show the district at the time. What is needed?',
      ['A type 1 dimension and a join on agent_id', 'A type 2 dimension and a point-in-time join on validity dates', 'A type 0 dimension', 'Deleting the old row'], 1,
      '''Type 2 keeps every version with its validity interval.''',
      ('kimball-techniques', 'Type 2: add new row')),
    Q('code-output', 'Daily closing balances for one agent are 40,000, 25,000 and 31,000. What does a correct "balance for the period" report show as the closing balance?',
      ['96,000', '31,000', '40,000', '25,000'], 1,
      '''Balances are semi-additive; take the last value, not the sum.''',
      ('kimball-techniques', 'Semi-additive facts'),
      code='''
        SELECT arg_max(balance, day) FROM balance_snapshot WHERE agent_id = 1
        ''', lang='sql'),
])
