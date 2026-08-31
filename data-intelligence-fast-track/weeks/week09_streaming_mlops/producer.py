"""Emit synthetic appointment check-in events to Kafka.

    docker compose up -d kafka
    python weeks/week09_streaming_mlops/producer.py --rate 5 --count 500

Then consume them with consumer.py, or with a Spark Structured Streaming job.
"""

from __future__ import annotations

import argparse
import json
import random
import time
from datetime import datetime, timezone

try:
    from confluent_kafka import Producer
except ImportError:  # pragma: no cover
    raise SystemExit("pip install confluent-kafka") from None

TOPIC = "appointment.checkin"
EVENT_TYPES = ["ARRIVED", "SEATED", "IN_TREATMENT", "CHECKED_OUT", "CANCELLED_SAME_DAY"]


def make_event(rng: random.Random) -> dict:
    return {
        "event_id": f"evt-{rng.randint(10**9, 10**10 - 1)}",
        "event_type": rng.choices(EVENT_TYPES, weights=[40, 20, 20, 15, 5], k=1)[0],
        "appointment_id": rng.randint(1, 20_000),
        "pat_id": rng.randint(1, 5_000),
        "office_id": rng.randint(1, 40),
        "provider_id": rng.randint(1, 120),
        "operatory": f"OP-{rng.randint(1, 14):02d}",
        # Always emit UTC with an explicit offset. A naive local timestamp in an event
        # stream is a bug you will chase for a week when the clocks change.
        "event_ts": datetime.now(timezone.utc).isoformat(),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bootstrap", default="localhost:9092")
    ap.add_argument("--rate", type=float, default=5.0, help="events per second")
    ap.add_argument("--count", type=int, default=0, help="0 = run forever")
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    producer = Producer({"bootstrap.servers": args.bootstrap})

    def delivered(err, msg):
        if err is not None:
            print(f"DELIVERY FAILED: {err}")

    sent = 0
    try:
        while args.count == 0 or sent < args.count:
            event = make_event(rng)
            # The KEY determines the partition. Keying on appointment_id means every event
            # for one appointment lands in the same partition, and therefore arrives in
            # order. Order is guaranteed within a partition, never across a topic -- so
            # choosing the key IS choosing your ordering guarantee.
            producer.produce(
                TOPIC,
                key=str(event["appointment_id"]),
                value=json.dumps(event).encode("utf-8"),
                callback=delivered,
            )
            producer.poll(0)          # serve delivery callbacks
            sent += 1
            if sent % 50 == 0:
                print(f"sent {sent}")
            time.sleep(1.0 / args.rate)
    except KeyboardInterrupt:
        print("\nstopping")
    finally:
        # flush() blocks until every buffered message is delivered. Skipping it is how
        # you silently lose the last few hundred events on shutdown.
        producer.flush(timeout=10)
        print(f"done, {sent} events sent")


if __name__ == "__main__":
    main()
