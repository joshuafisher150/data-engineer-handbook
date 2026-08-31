# Architecture — Dental Practice Data Intelligence Platform

> **This is a template. Fill it in as you build.** Writing this document is not busywork —
> it's the artifact you screen-share, and Section 4 is the one that gets you hired. Anyone
> can follow a tutorial; explaining *why* is the job.

**Author:** ______   **Last updated:** ______

---

## 1. Problem

_Two paragraphs. What business need does this serve, who consumes it, what does "wrong"
cost?_

---

## 2. Diagram

_Paste your diagram. Draw it in Excalidraw, draw.io, or Mermaid — anything that isn't a wall
of text. It should fit on one screen and show the layers, the flow direction, and the
orchestration boundary._

```
(diagram here)
```

---

## 3. Components

| Layer | Technology | What it does | Fabric equivalent |
|---|---|---|---|
| Source | | | |
| Extract | | | |
| Bronze | | | |
| Silver | | | |
| Gold | | | |
| Orchestration | | | |
| Quality | | | |
| Streaming | | | |
| ML | | | |
| Serving | | | |

---

## 4. Design decisions

_The section that matters. For each: what you chose, what you rejected, and why. Be honest
about the trade-offs — a decision with no downside is a decision you haven't thought about._

### Why medallion (bronze/silver/gold)?

### Why is bronze immutable?

### Grain of each fact table, and why

### Why SCD2 on patient and provider, but Type 1 on office?

### How is the load made idempotent, and why that mechanism?

### Why Delta rather than plain Parquet?

### Why this partitioning scheme?

### Where do unresolved dimension keys go, and why not just drop the rows?

### Which quality checks are ERROR vs WARN, and how did you decide?

### Why separate production and collections into different facts?

---

## 5. Data quality and lineage

_The rules, their severities, where results are stored, and how failures surface. Include
your source → target lineage map._

---

## 6. Operations

- **Schedule:**
- **Runtime:**
- **Retry and alerting behavior:**
- **How to backfill a single day:**
- **How to tell whether last night's load was normal:**
- **What happens when it fails at 3am:**

---

## 7. What I'd do differently at 100× the volume

_A required section. Some honest candidates: partitioning strategy, incremental processing
of silver rather than full rebuild, moving gold to a warehouse engine, compaction and
OPTIMIZE scheduling, streaming ingest instead of batch, capacity sizing._

---

## 8. What I got wrong

_Keep a real list. This is the source of the best answer you'll give in the interview — the
"tell me about a bug you shipped" question. A genuine mistake, honestly diagnosed, is worth
more than a flawless project._

---

## 9. What's missing

_Be honest. Naming your own gaps before the interviewer does is a strength, not a weakness._
