"""Data Platforms, lesson 8 (module 4): streams and Kafka. Imported by dpf_m4."""
from dsl import P, H, LIST, TIP, WARN, CODE, TABLE, SUMMARY, EX, lesson

LOG = '''
import zlib
from collections import defaultdict


class MiniLog:
    """A teaching model of a Kafka topic: each partition is an append-only list, and an event's
    offset is its position in that list. Consumer groups remember the next offset to read."""

    def __init__(self, partitions=3):
        self.partitions = [[] for _ in range(partitions)]
        self.committed = defaultdict(int)          # (group, partition) -> next offset to read

    def produce(self, key, value):
        partition = zlib.crc32(key.encode()) % len(self.partitions)   # same key, same partition
        self.partitions[partition].append({"key": key, "value": value})
        return partition, len(self.partitions[partition]) - 1

    def poll(self, group, partition, max_records=10):
        start = self.committed[(group, partition)]
        batch = self.partitions[partition][start:start + max_records]
        return [(start + i, event) for i, event in enumerate(batch)]

    def commit(self, group, partition, next_offset):
        self.committed[(group, partition)] = next_offset


log = MiniLog(partitions=3)
for key, event_id, amount in [("agent-3", "e1", 500), ("agent-1", "e2", 900), ("agent-3", "e3", -200),
                              ("agent-5", "e4", 1200), ("agent-1", "e5", 300), ("agent-3", "e6", 700),
                              ("agent-2", "e7", 450), ("agent-4", "e8", 650)]:
    log.produce(key, {"id": event_id, "amount": amount})
'''

L8 = lesson(
    'dpf-l8', 'Streams and Apache Kafka', 'dpf-m4',
    objectives=[
        'Describe Kafka\'s model: topics, partitions, offsets, keys, producers, consumers and consumer groups',
        'Explain at-most-once, at-least-once and exactly-once processing, and build an idempotent consumer',
        'Aggregate streams in event-time windows with a watermark for late events',
        'Decide when a stream is needed, and run a real Kafka client locally',
    ],
    prerequisites=['Lessons 1 to 7 of this course'],
    references=[
        ('kafka-intro', 'Main concepts and terminology'),
        ('confluent-python', 'Producer and consumer configuration'),
        ('ddia', 'Chapter 11: stream processing'),
        ('avro-spec', 'Schemas for messages'),
    ],
    blocks=[
        P('''Batch pipelines answer questions about yesterday. Some questions cannot wait: is this transfer fraudulent, should this
           agent be warned that their float is about to run out, how many transactions failed in the last minute? These need
           data in motion, processed as each event happens. Apache Kafka is the most widely used platform for that. It stores
           streams of events durably, in order, and lets many independent applications read them at their own pace. This lesson
           explains Kafka's model with a small simulation that runs anywhere, then shows the same ideas with the real Python
           client.'''),
        P('''Kafka needs a running broker, which this page cannot provide. The class MiniLog below models the parts of Kafka that
           matter for correctness, partitions, offsets and committed positions, in thirty lines. It is a teaching model, not
           Kafka: it has no network, replication or durability.'''),
        H('The log'),
        P('''At its core, a Kafka topic is a log: an append-only sequence of events, each identified by its position, the offset.
           Events are never modified in place; consumers read forward from an offset of their choosing and remember where they
           got to. Because the log is retained, for days or forever depending on configuration, a new application can read the
           whole history, and a broken one can rewind and reprocess. A topic is split into partitions so that it can be spread
           across servers and read in parallel. The producer chooses the partition from the event's key, so all events with the
           same key, such as all events of one agent, land in the same partition, in order.'''),
        CODE('python', LOG + '''
print([len(p) for p in log.partitions], "events per partition")
for number, partition in enumerate(log.partitions):
    print(number, [(e["key"], e["value"]["id"]) for e in partition])
''', result='''
            [3, 3, 2] events per partition
            0 [('agent-3', 'e1'), ('agent-3', 'e3'), ('agent-3', 'e6')]
            1 [('agent-1', 'e2'), ('agent-5', 'e4'), ('agent-1', 'e5')]
            2 [('agent-2', 'e7'), ('agent-4', 'e8')]
            ''', run=True, chain=True),
        P('''Every event of agent-3 went to the same partition, in the order produced, so a consumer of that partition sees agent-3's
           deposit before its reversal, which matters for any running balance. Ordering is guaranteed only within a partition:
           events of different agents in different partitions can be read in any interleaving. MiniLog uses CRC32 of the key to
           choose a partition; Kafka's default partitioner uses the murmur2 hash, but the principle is identical. Keys also
           cause skew when a few keys dominate: a partition holding a very busy agent receives more events than the others.'''),
        H('Consumer groups'),
        P('''Consumers that share a group id divide a topic's partitions among themselves: each partition is read by exactly one
           consumer of the group, so the group processes the topic in parallel without reading any event twice. Different groups
           are independent: a fraud detector and a balance tracker each read every event, each with its own committed offsets.
           When consumers join or leave, the group rebalances partitions among those present. The assignment below follows a
           simple round-robin rule.'''),
        CODE('python', '''
def assign(partitions, consumers):
    return {c: [p for p in range(partitions) if p % len(consumers) == i] for i, c in enumerate(consumers)}


for group in (["c1"], ["c1", "c2"], ["c1", "c2", "c3", "c4"]):
    print(assign(3, group))
''', result='''
            {'c1': [0, 1, 2]}
            {'c1': [0, 2], 'c2': [1]}
            {'c1': [0], 'c2': [1], 'c3': [2], 'c4': []}
            ''', run=True, chain=True),
        P('''With three partitions, a fourth consumer sits idle: the number of partitions caps the parallelism of a group. Choosing
           a topic's partition count is therefore a capacity decision, made with growth in mind, because adding partitions later
           changes which partition each key maps to.'''),
        H('Delivery semantics'),
        P('''A consumer processes events and commits offsets, and a crash can happen between the two. If it commits before
           processing, a crash loses the uncommitted work: at-most-once. If it commits after processing, a crash means the events
           since the last commit are processed again on restart: at-least-once. The second is the usual choice, because losing
           money movements is worse than seeing them twice, provided the processing can tolerate repeats. The simulation shows
           a consumer that processes partition 0, crashes before committing, restarts and processes it again.'''),
        CODE('python', '''
def run_consumer(group, handle, crash_before_commit):
    for attempt in ("first attempt", "after restart"):
        batch = log.poll(group, 0)
        for offset, event in batch:
            handle(event)
        if attempt == "first attempt" and crash_before_commit:
            continue                                   # the process dies here: no commit
        log.commit(group, 0, batch[-1][0] + 1)
        break


naive = defaultdict(int)
run_consumer("naive", lambda e: naive.__setitem__(e["key"], naive[e["key"]] + e["value"]["amount"]), True)
print("naive consumer:", dict(naive))

seen, safe = set(), defaultdict(int)


def idempotent(event):
    if event["value"]["id"] in seen:                 # already applied: skip
        return
    seen.add(event["value"]["id"])
    safe[event["key"]] += event["value"]["amount"]


run_consumer("idempotent", idempotent, True)
print("idempotent consumer:", dict(safe))
''', result='''
            naive consumer: {'agent-3': 2000}
            idempotent consumer: {'agent-3': 1000}
            ''', run=True, chain=True),
        P('''Partition 0 holds agent-3's three events, a deposit of 500, a reversal of 200 and a deposit of 700, so the correct
           balance is 1,000. The naive consumer applied all three twice and reports 2,000; the idempotent one recorded which
           event ids it had applied and skipped the repeats, so its balance is correct despite the crash. In production the set of
           applied ids lives in the same database as the results and is updated in the same transaction, or the write is an
           upsert keyed on the event id, the pattern used throughout this course. Kafka's exactly-once features, idempotent
           producers and transactions, guarantee that a read-process-write cycle between Kafka topics happens once; as soon as
           the output goes to an external system, idempotent writes are still needed.'''),
        H('Consumer lag'),
        P('''The most important health signal of a streaming system is consumer lag: for each partition, how many events have been
           written but not yet committed by a group. Lag near zero means the consumers keep up; lag that grows means they are
           falling behind, because they are too slow, too few, or stuck on a failing event. The simulation computes it from the
           committed offsets left by the consumers above.'''),
        CODE('python', '''
def lag(group):
    return [len(partition) - log.committed[(group, number)] for number, partition in enumerate(log.partitions)]


print("idempotent group:", lag("idempotent"))
print("new reporting group:", lag("reports"))
''', result='''
            idempotent group: [0, 3, 2]
            new reporting group: [3, 3, 2]
            ''', run=True, chain=True),
        P('''The idempotent group has consumed partition 0 and nothing else, so it lags by the three and two events of the other
           partitions; a group that has never read lags by the whole topic. Production monitoring tracks lag per group and
           partition over time and alerts on sustained growth, not on a single spike after a deployment or a short burst of traffic.'''),
        H('Event time, windows and late data'),
        P('''Streams are usually aggregated over windows, such as the total amount per minute. Each event has an event time, when it
           happened, and an arrival time, when the processor sees it; on mobile networks the two can differ by seconds or hours.
           Windows should follow event time, or results depend on network delays. That raises a question: when is a window
           complete? A watermark is the processor's estimate that no events older than a certain time will still arrive,
           commonly the latest arrival time minus an allowed lateness. Windows that end before the watermark are closed and
           emitted; events that arrive for a closed window are late and must be dropped, sent to a correction path, or used to
           update a result already published.'''),
        CODE('python', '''
import datetime as dt


def at(clock):
    return dt.datetime.fromisoformat("2026-03-01T" + clock)


arrivals = [("10:00:05", "10:00:06", 500), ("10:00:40", "10:00:41", 900), ("10:01:10", "10:01:12", 300),
            ("10:00:55", "10:01:20", 700),     # happened in the 10:00 minute, arrived 25 seconds late
            ("10:01:50", "10:01:51", 400),
            ("10:00:30", "10:02:15", 250)]     # arrived more than a minute late
WINDOW, LATENESS = dt.timedelta(minutes=1), dt.timedelta(seconds=30)
totals, late, watermark = defaultdict(int), [], dt.datetime.min
for event_time, arrival_time, amount in arrivals:
    watermark = max(watermark, at(arrival_time) - LATENESS)
    window = at(event_time).replace(second=0)
    if window + WINDOW <= watermark:
        late.append((event_time, amount))           # its window is already closed
    else:
        totals[window] += amount
print({w.strftime("%H:%M"): total for w, total in totals.items()})
print("late:", late, "| watermark:", watermark.time())
''', result='''
            {'10:00': 2100, '10:01': 700}
            late: [('10:00:30', 250)] | watermark: 10:01:45
            ''', run=True, chain=True),
        P('''The event from 10:00:55 arrived at 10:01:20, but the watermark was then 10:00:50, so the 10:00 window was still open
           and the event counted. The event from 10:00:30 arrived at 10:02:15, when the watermark had passed 10:01:00, so it was
           set aside as late. Allowing more lateness makes results more complete and later; allowing less makes them faster and
           less complete. Stream processors such as Kafka Streams, Apache Flink and Spark Structured Streaming implement windows
           and watermarks with exactly these trade-offs, plus durable state so that open windows survive a crash.'''),
        H('A real Kafka client'),
        P('''The confluent-kafka package is the main Python client. A producer sends keyed messages and waits for the broker's
           acknowledgement; a consumer in a group polls messages and commits offsets after processing. The code below needs a
           broker: on your own machine, a single-broker Kafka can run in a container, following the quickstart in the Kafka
           documentation. It is not run here.'''),
        CODE('python', '''
import json

from confluent_kafka import Consumer, Producer

producer = Producer({"bootstrap.servers": "localhost:9092", "enable.idempotence": True, "acks": "all"})
event = {"id": "e9", "agent_id": 3, "amount": 1500, "event_time": "2026-03-01T10:02:00"}
producer.produce("transactions", key="agent-3", value=json.dumps(event))
producer.flush()                                   # wait until the broker has acknowledged

consumer = Consumer({"bootstrap.servers": "localhost:9092", "group.id": "balances",
                     "auto.offset.reset": "earliest", "enable.auto.commit": False})
consumer.subscribe(["transactions"])
try:
    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            raise RuntimeError(msg.error())
        apply_idempotently(json.loads(msg.value()))    # your upsert keyed on the event id
        consumer.commit(message=msg, asynchronous=False)
finally:
    consumer.close()
'''),
        P('''enable.idempotence and acks set to all make the producer wait until all in-sync replicas have the message and prevent
           duplicates from producer retries. Disabling auto-commit and committing after processing gives at-least-once delivery,
           which the idempotent apply function turns into effectively-once results. In production, messages usually carry Avro
           or Protobuf payloads validated against a schema registry, as lesson 3 described, rather than free-form JSON. The
           function apply_idempotently is a placeholder for your own upsert, and a real consumer also handles rebalances, by
           committing what it has processed before its partitions are reassigned to another member of the group.'''),
        H('Retention, compaction and schemas'),
        P('''Kafka keeps events for a configured time or size per topic, for instance seven days, after which old segments are
           deleted whether or not anyone read them; a consumer that falls further behind than the retention period loses data.
           Compacted topics keep instead at least the latest event for each key, which turns a topic into a durable table of
           current values, such as every agent's current float, that a new service can load by reading from the beginning.'''),
        P('''Producers and consumers evolve separately, so events need schemas, as files do. A schema registry stores each
           topic's Avro or Protobuf schema and rejects a producer's new version if it would break consumers, under a chosen
           compatibility rule: backward compatibility, for example, lets consumers using the new schema read events written with
           the old one, which is how adding a field with a default works in lesson 3.'''),
        H('When a stream is worth it'),
        TABLE(['Need', 'Stream?', 'Why'], [
            ['block a fraudulent transfer before it completes', 'yes', 'the decision is worthless a minute later'],
            ["alert when an agent's float runs low", 'yes', 'minutes matter to the agent'],
            ['daily reconciliation report', 'no', 'a nightly batch is simpler and easier to rerun'],
            ['monthly regulator report', 'no', 'reproducibility matters more than latency'],
            ['feeding many systems the same events', 'often', 'a log decouples producers from consumers'],
        ]),
        P('''Streams add durable state, ordering concerns, late data and harder testing. Many platforms keep Kafka as the
           transport that decouples systems, then land its events in the lakehouse every few minutes for batch processing,
           keeping true stream processing for the few uses that need seconds.'''),
        H('Common mistakes'),
        LIST(
            'Assuming global ordering across partitions; ordering holds only per partition.',
            'Committing offsets before processing, silently losing events on a crash.',
            'Non-idempotent consumers under at-least-once delivery, double-counting after restarts.',
            'Windowing by arrival time, so results depend on network delays.',
            'Choosing a partition count too small for future consumer parallelism.',
        ),
        EX('ex1', 'Keys and partitions',
           'Route events to partitions by key.',
           '''Using zlib.crc32(key.encode()) % 4, assign each of the keys agent-1 to agent-8 to one of 4 partitions. Print a
              dictionary mapping each partition number from 0 to 3 to the list of keys it receives, then print the size of the
              largest partition.''',
           solution='''
import zlib

keys = [f"agent-{i}" for i in range(1, 9)]
partitions = {p: [] for p in range(4)}
for key in keys:
    partitions[zlib.crc32(key.encode()) % 4].append(key)
print(partitions)
print(max(len(v) for v in partitions.values()))
''',
           expected='''
            {0: ['agent-5', 'agent-7'], 1: ['agent-1', 'agent-3', 'agent-8'], 2: ['agent-4', 'agent-6'], 3: ['agent-2']}
            3
            ''',
           hint='zlib.crc32 returns the same number for the same key every time.',
           hints=['Start from {p: [] for p in range(4)} and append each key to its partition.'],
           checks=['zlib.crc32(key.encode()) % 4', 'max(len('],
           starter='''
import zlib

keys = [f"agent-{i}" for i in range(1, 9)]
''',
           explanation='''Hashing spreads keys over partitions but not perfectly evenly; the largest partition limits how
              fast one consumer can keep up.'''),
        EX('ex2', 'An idempotent consumer',
           'Process a stream with duplicates exactly once in effect.',
           '''The starter defines a list of delivered events, including redeliveries after a crash. Write apply(event) that adds
              the amount to a per-agent total only if the event id has not been applied before, apply every event, and print the
              totals as a dictionary sorted by agent and the number of duplicates skipped.''',
           solution='''
delivered = [("e1", "agent-1", 500), ("e2", "agent-2", 300), ("e3", "agent-1", 200),
             ("e2", "agent-2", 300), ("e3", "agent-1", 200), ("e4", "agent-2", 100)]
applied, totals, skipped = set(), {}, 0


def apply(event):
    global skipped
    event_id, agent, amount = event
    if event_id in applied:
        skipped += 1
        return
    applied.add(event_id)
    totals[agent] = totals.get(agent, 0) + amount


for event in delivered:
    apply(event)
print(dict(sorted(totals.items())), skipped)
''',
           expected='''
            {'agent-1': 700, 'agent-2': 400} 2
            ''',
           hint='Keep a set of applied event ids and check it before adding.',
           hints=['Count a duplicate whenever the id is already in the set.'],
           checks=['if event_id in applied', 'applied.add(event_id)'],
           starter='''
delivered = [("e1", "agent-1", 500), ("e2", "agent-2", 300), ("e3", "agent-1", 200),
             ("e2", "agent-2", 300), ("e3", "agent-1", 200), ("e4", "agent-2", 100)]
''',
           explanation='''Redelivered events e2 and e3 are recognised by id and skipped, so the totals match a world in which
              each event was delivered once.'''),
        SUMMARY(
            'A Kafka topic is a partitioned, append-only log; offsets identify events; keys decide partitions.',
            'Ordering holds within a partition; consumer groups share partitions, capping parallelism at the partition count.',
            'Commit after processing for at-least-once delivery, and make consumers idempotent.',
            'Aggregate by event time in windows; a watermark decides when windows close and which events are late.',
            'Use streams where seconds matter, and land events for batch processing everywhere else.',
        ),
    ])
