# Week 9 — Streaming and MLOps

**Goal:** one credible demo of each, and a good paragraph about both.
**Time: ~11 hours.** Split roughly 6h streaming / 5h MLOps.

Both are *preferred* items on the req, not required. At Engineer I, "I built a small one and
here's what I learned" is a complete answer. Do not sink three weeks here — the required
Python and dimensional modeling matter more.

Note the exact phrasing of the ML bullet: *"Exposure to MLOps practices and **model data
pipeline support**."* They are not hiring you to build models. They want someone who can
**feed** models: build the feature pipeline, run the scoring job, monitor for drift. That is
data engineering, and it's a much smaller lift than becoming a data scientist.

## Part 1 — Streaming (6h)

### The mental model

Batch asks "what happened between midnight and 1am?" Streaming asks "what's happening right
now?" — an unbounded, continuously-arriving sequence of events.

Dental use cases that are genuinely real-time, not just batch-with-extra-steps:

- Patient check-in events driving an operatory board
- Schedule changes propagating to a front-desk dashboard
- Eligibility verification responses
- Same-day cancellation → automated waitlist outreach (the one with obvious ROI)

Be honest about when streaming isn't warranted. Most warehouse reporting genuinely does not
need it, and "we made it real-time" is often complexity for its own sake. Saying so is a
maturity signal.

### Kafka concepts

| Concept | What it is |
|---|---|
| **Topic** | a named, append-only log of events |
| **Partition** | topics split into partitions for parallelism. **Order is guaranteed within a partition, not across a topic.** |
| **Offset** | a message's position in a partition. Consumers track their own. |
| **Producer** | writes events. A message key determines the partition — same key, same partition, so order is preserved per key. |
| **Consumer group** | consumers sharing the work. Each partition goes to exactly one consumer in the group, which caps parallelism at the partition count. |
| **Retention** | Kafka keeps messages for a configured window (time or size). It's a **log**, not a queue — reading doesn't delete, so you can replay. |

That replay property is the thing that makes Kafka useful for data engineering: a bad
consumer deploy is recoverable by resetting the offset, not by begging the source to resend.

### Delivery semantics

Know all three; the middle one is the default and the third is the interesting one:

- **At-most-once** — commit the offset before processing. Fast, drops messages on crash.
- **At-least-once** — process, then commit. The default. **Duplicates are possible**, so
  your consumer must be idempotent. This is the same lesson as Week 2, and it's why
  idempotency keeps coming up.
- **Exactly-once** — achievable in Kafka with transactions, and in Spark Structured
  Streaming with checkpointing plus an idempotent sink. Expensive and often unnecessary:
  at-least-once with an idempotent consumer gets you the same *outcome* more cheaply.

### Spark Structured Streaming

A stream is treated as an unbounded table; the same DataFrame API applies. This is why
Week 5 was worth it.

```python
events = (spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "appointment.checkin")
    .option("startingOffsets", "latest")
    .load())

parsed = events.select(F.from_json(F.col("value").cast("string"), schema).alias("d")).select("d.*")

(parsed.writeStream
    .format("delta")
    .outputMode("append")
    .option("checkpointLocation", "/lakehouse/_checkpoints/checkin")   # NOT optional
    .trigger(processingTime="30 seconds")
    .start("/lakehouse/bronze/checkin_events"))
```

**The checkpoint location is what makes it restartable.** It stores the offsets processed.
Lose it and you either reprocess everything or skip data. Every streaming interview question
eventually lands on checkpointing.

Two more concepts worth having: **watermarks** (how long to wait for late-arriving events
before finalizing a window — same word as Week 2, different meaning, don't conflate them) and
**windowing** (tumbling, sliding, session).

### In Azure and Fabric

- **Azure Event Hubs** has a **Kafka-compatible endpoint** — you point a Kafka client at it
  by changing the connection config. Your Kafka knowledge transfers directly, which is worth
  saying out loud.
- **Fabric Real-Time Intelligence**: **Eventstream** (ingest and route) → **Eventhouse/KQL
  Database** (fast time-series store) → **Data Activator** (trigger alerts and actions).

### Do

```bash
docker compose up -d kafka
python weeks/week09_streaming_mlops/producer.py      # emits synthetic check-in events
python weeks/week09_streaming_mlops/consumer.py      # reads them
```

Then: write a Structured Streaming job that lands the events in a Delta bronze table; kill it
mid-stream and restart it; prove no duplicates and no gaps. **That experiment is the whole
lesson** — and "I killed the job and verified the checkpoint recovered correctly" is a much
better interview sentence than "I've used Kafka."

## Part 2 — MLOps (5h)

### Your actual role

The data engineer's job around ML:

1. **Feature pipelines** — turn raw data into model inputs, reproducibly
2. **Training data** — correct, versioned, and *point-in-time correct*
3. **Scoring pipelines** — run the model on a schedule, land predictions where they're used
4. **Monitoring** — data drift, prediction drift, and whether performance decayed
5. **Reproducibility** — this prediction came from that model version, that code, that data

The modeling itself is the data scientist's job. Your value is that models are 10% modeling
and 90% pipeline, and the 90% is what you already know how to build.

### Training-serving skew and leakage

The two failure modes worth being able to name, because they're where a data engineer
prevents disaster:

**Leakage** — a feature that wouldn't have been available at prediction time. Predicting
no-shows using `appointment_status` is the trivially broken version. The subtle version:
using a patient's *lifetime* visit count when scoring an appointment from 2024 — that count
includes visits that hadn't happened yet. Your features must be **point-in-time correct**.

This is precisely why Week 3's SCD2 matters: to know a patient's address *as of* an
appointment, you join on the dimension row that was current then. A Type 1 dimension makes
point-in-time correctness impossible, and models trained on it silently cheat.

**Training-serving skew** — features computed one way in training (a SQL script) and another
way in production (a Python function), and they quietly disagree. The fix is one code path
for both, which is what a feature store is for.

### MLflow

```python
import mlflow

mlflow.set_experiment("no_show_prediction")
with mlflow.start_run():
    mlflow.log_param("model_type", "gradient_boosting")
    mlflow.log_param("features", ",".join(feature_cols))
    mlflow.log_metric("auc", auc)
    mlflow.log_metric("precision_at_10pct", p10)
    mlflow.sklearn.log_model(model, "model")
    mlflow.log_input(dataset, context="training")
```

Tracking (params, metrics, artifacts per run), Model Registry (versions and stages), and
reproducible packaging. **MLflow is built into Microsoft Fabric**, so this transfers directly
to the target stack — worth knowing and worth saying.

### Monitoring

- **Data drift** — input distributions shift. Patient mix changes after an acquisition.
- **Concept drift** — the relationship shifts. Post-pandemic no-show behavior isn't
  pre-pandemic behavior.
- **Prediction drift** — output distribution shifts, often the earliest visible signal.
- **Performance decay** — the one that matters, and the one you often can't measure for weeks
  because ground truth arrives late. For no-shows you learn the truth on the appointment
  date; for a 6-month recall model, six months later.

That lag is why you monitor inputs and predictions as leading indicators. Explaining *why*
demonstrates real understanding.

Simple, defensible drift checks: population stability index (PSI) on key features, KS test on
continuous distributions, and a plain chart of the mean prediction over time. Same statistical
caveats as Week 8 apply.

### Do

Build a no-show prediction pipeline on the Kaggle no-show dataset:

1. Feature pipeline — a **testable Python module**, not a notebook: patient history, lead
   time (days between booking and appointment), prior no-show rate, day of week, appointment
   time, provider, office. Watch for leakage in every one.
2. Train a baseline (logistic regression, then gradient boosting). Log everything to MLflow.
3. Batch scoring job — score tomorrow's appointments, write to a `predictions` table with
   the model version stamped on every row.
4. An Airflow DAG that runs scoring daily and monitors drift.
5. A drift check comparing this week's feature distributions to the training baseline.

Note what's actually being assessed here: steps 1, 3, 4, and 5 are data engineering. Step 2
is 20 minutes of scikit-learn. **That ratio is the point**, and stating it shows you
understand the role.

## Checkpoint

1. What's a Kafka partition, and what does it guarantee about ordering?
2. Explain the three delivery semantics. Why is at-least-once usually fine?
3. What does a Structured Streaming checkpoint do, and what breaks without one?
4. What's data leakage? Give a no-show-specific example.
5. Why does point-in-time correctness require a Type 2 dimension?
6. What's training-serving skew and how do you prevent it?
7. Name three kinds of drift and say why you monitor inputs rather than waiting for
   performance decay.
