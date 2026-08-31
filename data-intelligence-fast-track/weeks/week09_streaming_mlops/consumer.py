"""Consume appointment check-in events from Kafka.

    python weeks/week09_streaming_mlops/consumer.py --group demo

Experiments worth running -- these are the lessons, not the code:

1. Start two consumers with the SAME --group. Watch the partitions get split between
   them, and each event go to exactly one. That is a consumer group.
2. Start two with DIFFERENT groups. Both get every event. That is fan-out.
3. Kill a consumer mid-stream and restart it. With enable.auto.commit=False and a manual
   commit AFTER processing, you may see a few duplicates and no gaps -- at-least-once.
   Set auto-commit True and commit before processing to see the opposite trade.
4. Set auto.offset.reset=earliest with a brand-new group id to replay history. Kafka is
   a log, not a queue -- reading does not consume.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter

try:
    from confluent_kafka import Consumer, KafkaError
except ImportError:  # pragma: no cover
    raise SystemExit("pip install confluent-kafka") from None

TOPIC = "appointment.checkin"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bootstrap", default="localhost:9092")
    ap.add_argument("--group", default="checkin-demo")
    ap.add_argument("--from-beginning", action="store_true")
    args = ap.parse_args()

    consumer = Consumer({
        "bootstrap.servers": args.bootstrap,
        "group.id": args.group,
        "auto.offset.reset": "earliest" if args.from_beginning else "latest",
        # Manual commit. Committing AFTER processing gives at-least-once: a crash between
        # processing and committing replays the message, so the consumer must be
        # idempotent. Committing BEFORE processing would give at-most-once, and a crash
        # would silently drop it.
        "enable.auto.commit": False,
    })
    consumer.subscribe([TOPIC])

    seen: Counter = Counter()
    total = 0

    try:
        while True:
            msg = consumer.poll(timeout=1.0)
            if msg is None:
                continue
            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    continue
                print(f"consumer error: {msg.error()}")
                continue

            event = json.loads(msg.value().decode("utf-8"))

            # ---- process the event here (write to Delta, update a dashboard, ...) ----
            seen[event["event_type"]] += 1
            total += 1

            # Commit only after the work succeeded.
            consumer.commit(msg, asynchronous=False)

            if total % 25 == 0:
                print(f"[partition {msg.partition()} offset {msg.offset()}] "
                      f"{total} events: {dict(seen)}")
    except KeyboardInterrupt:
        print("\nstopping")
    finally:
        consumer.close()
        print(f"consumed {total} events: {dict(seen)}")


if __name__ == "__main__":
    main()
