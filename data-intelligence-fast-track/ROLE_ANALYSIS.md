# The Req, Decoded

PDS Health — **Engineer I, Business Analytics and Data Intelligence** (#110274)
Information Technology · $93,000–$117,000 · Full-time

This document translates each line of the posting into (a) what the work actually is,
(b) what they will probe in the interview, and (c) where in this repo you close the gap.

---

## What the title tells you

**"Engineer I"** is the entry rung of the engineering ladder. Compare that to the required
"2+ years." They are hiring for **trajectory, reasoning, and coachability**, not mastery. An
internal analyst with strong SQL, real domain knowledge, and demonstrable Python momentum is
exactly the profile this rung exists for.

**"Business Analytics and Data Intelligence"** inside **Information Technology** tells you
this is the enterprise data warehouse team, not a product engineering team. The work is ELT
into a governed warehouse serving business reporting — not microservices, not application
development.

**Salary band $93–117k.** For an internal move from an analyst seat this is very likely a
promotion. Know your current comp and where you'd land before the recruiter conversation.

---

## Responsibilities, decoded

### "Work closely with Data Warehouse Product Owner and BSA to understand business needs and collaborate to write user stories."

**Reality:** You sit in refinement sessions and turn "we need provider productivity by
office" into a ticket with acceptance criteria, source tables, and a definition of done.

**They will probe:** "Walk me through how you'd turn a vague reporting request into
something buildable." Answer with: clarify the grain, clarify the metric definition, find
the source system of record, identify what happens on late-arriving or corrected data, write
the acceptance test.

**Your edge:** You've been on the *requesting* side of this table. Say so. "I've written the
request; I know exactly which ambiguities cause rework."

**Where:** `INTERVIEW_PREP.md`, Week 3 (grain and metric definition).

---

### "Collaborate with Sr Engineer and Data Architect to develop data flows."

**Reality:** You will be handed a design and asked to implement it, and gradually asked to
propose designs. Being able to *read* an architecture diagram and ask good questions about
it is the Engineer I bar.

**They will probe:** Source-to-target mapping, why a layer exists, what breaks when a source
schema changes.

**Where:** Week 7 architecture doc, `capstone/ARCHITECTURE.md`.

---

### "Build data pipeline flow to load data from various data sources and apply complex business logic to populate normalized and denormalized data structure."

**This is the single most important bullet in the posting.** Read it carefully:

- *"various data sources"* → SQL Server, flat files, APIs, possibly Epic extracts, vendor feeds
- *"complex business logic"* → dental revenue cycle rules: what counts as production vs
  collections, adjustments, write-offs, insurance vs patient portion, provider attribution
- *"normalized and denormalized"* → they run both a 3NF integration layer **and** dimensional
  marts. That is the Clarity → Caboodle pattern almost verbatim.

**They will probe:** "How do you load a dimension that changes over time?" (SCD2). "How do
you make a load restartable?" (idempotency + watermarks). "A source sends you the same file
twice — what happens?"

**Where:** Weeks 2, 3, 4, 5 — the spine of the plan.

---

### "Diagnose and fix data pipelines, data quality, and data accessibility issues."

**Reality:** This is most of the actual job. Jobs fail at 3am, a source changes a column
type, a number doesn't tie to the report, someone can't see a table.

**They will probe:** "A stakeholder says yesterday's numbers are wrong. What do you do?"
This is a *process* question, not a syntax question. Good answer shape: reproduce and scope
it (one metric or all? one office or all? one day or ongoing?) → check pipeline run status
and row counts by layer → compare source to bronze to gold to isolate the layer → check for
a source schema/logic change → fix, backfill, and add a validation rule so it can't recur
silently.

That last clause — *add a check so it can't recur silently* — is what separates an engineer
answer from an analyst answer. Say it every time.

**Where:** Week 8 (data quality + observability), and it's baked into the capstone.

---

### "Manage and optimize data warehouse, data lake, and other data infrastructure components."

**Reality:** Partitioning, file sizes, indexes, statistics, capacity/cost. In Fabric this is
capacity units and Direct Lake behavior; in SQL Server it's indexes and execution plans.

**They will probe:** "This query/job got slow. Where do you look?"

**Where:** Weeks 4 (SQL Server side) and 6 (Spark side).

---

### "Develop and implement data validation rules, monitor systems, and data lineage tracking to ensure data accuracy, consistency, and reliability."

**Reality:** Row count reconciliation, referential checks, freshness SLAs, null and range
rules, and knowing which downstream report breaks when a table does.

Pair this with the preferred bullet *"data observability tools and anomaly detection
frameworks"* — they're clearly building this out and would love someone who cares about it.
**This is an easy place to look senior.** Most Engineer I candidates say nothing here.

**Where:** Week 8, `src/dentalpipe/quality.py`.

---

### "Implement automation to streamline data workflows and reduce manual effort."

**Reality:** Killing manual Excel refreshes and hand-run stored procedures — replacing them
with scheduled, monitored jobs.

**Your edge, and it is a big one:** As an analyst you have a personal inventory of manual
work. Bring a specific one to the interview: "We manually refresh X every Monday; here's how
I'd automate it." That is the most persuasive thing an internal candidate can say.

**Where:** `INTERNAL_PLAYBOOK.md` §3.

---

## Required qualifications, decoded

| Requirement | Read |
|---|---|
| Bachelor's in CS/MIS, or 5+ yrs experience in lieu | If you have a degree in anything plus analyst experience, apply. Do not self-screen out. |
| 2+ yrs database development | Analyst SQL work counts if you frame it as development — you wrote queries, views, and logic against a warehouse. Frame it that way. |
| OLTP **and** Data Warehouse and Dimensional | Know the difference cold. Week 3. |
| Cloud Data Platform | Fabric/Azure. Week 7. |
| Building and maintaining data pipelines | The gap. Weeks 2–8. |
| Agile methodologies | Standups, refinement, story points, sprints. You've likely been in these. |
| Source control (Bitbucket/Git/GitHub) | This repo's commit history is your evidence. Commit daily. |
| SDLC | Dev → test → prod promotion, code review, release. |
| **SQL, Python, Scala** | SQL: strength. Python: the gap, and the priority. Scala: read-only literacy is fine. |

### On Scala

Do not spend three weeks on Scala. It appears on this req because Spark is JVM-native and
the phrase gets copied into data engineering postings. Nothing else in the posting — Fabric,
SSIS, Epic, Airflow, Python — implies a Scala codebase. Week 6 gets you to: understand why
it exists, read a Spark Scala snippet, and say "I work in PySpark; the DataFrame API is the
same and I'd pick up the Scala syntax if the codebase needed it." That is a complete answer.

---

## Preferred qualifications, ranked by return on your time

| Rank | Item | Why | Time |
|---|---|---|---|
| 1 | **Epic Clarity / Caboodle** | Highest-signal domain item. Very few candidates have it. You may already have access internally. | 4–6 h reading + any internal exposure |
| 2 | **Microsoft Fabric** | Reveals the whole stack is Microsoft/Azure. Also the direction of travel. | Week 7 + free trial |
| 3 | **Python for data integration** | Restates the required Python line — that's emphasis, not redundancy. | Weeks 1–2 |
| 4 | **Data observability / anomaly detection** | Easy to look senior, most candidates ignore it. | Week 8 |
| 5 | **Airflow / Dagster** | Standard orchestration literacy. | Week 8 |
| 6 | **SSIS** | Legacy you'll inherit. Reading > writing. | Week 4, ~3 h |
| 7 | **Cloud Lakehouse (AWS/Azure/GCP)** | Pick **Azure** given Fabric. Medallion architecture concepts transfer. | Weeks 5–7 |
| 8 | **Kafka / streaming ingestion** | One working demo is plenty at Engineer I. | Week 9 |
| 9 | **MLOps / model data pipeline support** | Note the phrasing: *supporting* ML pipelines, not building models. Feature pipelines, scoring jobs, monitoring. | Week 9 |
| 10 | **AI copilots in dev workflows** | Free. You are literally using one to build this repo. Have a thoughtful take on where it helps and where you verify it. | 0 h |

---

## The KSA list is not filler

Scan these — they're unusually specific and several are scored in the behavioral round:

- *"Ability to draw conclusions and make independent decisions with limited information"* and
  *"intellectual curiosity to work through ambiguity"* → they expect messy, undocumented
  source data. Have a story about figuring something out without documentation.
- *"Ability to work with mathematical concepts: probability and statistical inference"* →
  unusual for a pipeline role. It pairs with the MLOps bullet. Be able to discuss
  distributions, sampling, and what a statistically meaningful anomaly threshold is
  (Week 8's anomaly detection section covers exactly this).
- *"Simplify moderate to complex data and communicate to leadership"* → **your strongest
  differentiator versus an external engineer hire.** Analysts do this daily. Prepare a
  concrete example.
- *"Change management in a fast-paced environment under time constraints"* → have a story
  about a deadline or a shifting requirement.

---

## Gap map

| Area | Current (typical internal analyst) | Target for Engineer I | Weeks |
|---|---|---|---|
| SQL | Strong — queries, views, reporting logic | Add MERGE, CDC, indexing, execution plans | 4 |
| Dimensional modeling | Consumes star schemas | Designs them; SCD1/2; grain discipline | 3 |
| Python | Little to none | Modules, functions, pandas, tests, APIs | 1, 2 |
| Pipelines | Manual/scheduled queries | Incremental, idempotent, restartable ELT | 2, 4, 8 |
| Spark | None | DataFrame API, Delta, medallion, basic tuning | 5, 6 |
| Cloud / lakehouse | Consumer | Understands OneLake/Fabric architecture | 7 |
| Orchestration | None | Airflow DAGs, backfills, dependencies | 8 |
| Data quality | Spot-checks | Codified rules, monitoring, lineage | 8 |
| Streaming | None | Kafka concepts + one working demo | 9 |
| MLOps | None | Feature pipeline, MLflow, batch scoring, drift | 9 |
| Domain | **Strong** | **Strong — keep leaning on it** | all |
| Communication | **Strong** | **Strong — an explicit scored KSA** | all |
