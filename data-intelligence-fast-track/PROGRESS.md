# Progress Tracker

Tick things off. Momentum is the whole game — ten weeks is long enough that visible progress
is what keeps you going.

**Started:** ______   **Target application date:** ______

---

## Track A — Technical

### Week 0 — Setup and recon
- [ ] Linux container, Python, JDK, git installed
- [ ] `gh auth login` done; repo pushed to my own GitHub
- [ ] `python -m dentalpipe.generate` runs clean
- [ ] VS Code using the project venv
- [ ] Read `ROLE_ANALYSIS.md` and `reference/epic_clarity_caboodle.md`
- [ ] Downloaded one public dataset

### Week 1 — Python foundations
- [ ] Exercises 1–5 green
- [ ] Exercises 6–10 green
- [ ] Rewrote one real analyst query as a Python script
- [ ] Checkpoint questions answered out loud

### Week 2 — pandas and data integration
- [ ] Exercises 1–5 green
- [ ] Exercises 6–10 green
- [ ] `ingest.py` written
- [ ] **Ran it twice and proved the row count didn't change**
- [ ] Checkpoint

### Week 3 — Dimensional modeling
- [ ] Star schema designed on paper, every key defended
- [ ] `dim_date` built and populated
- [ ] Dimensions and facts loaded
- [ ] SCD2 loader implemented
- [ ] **SCD2 loader proven idempotent**
- [ ] Checkpoint

### Week 4 — SQL engineering and SSIS
- [ ] `MERGE`-based SCD2 written in SQL
- [ ] Read an execution plan; found a scan I expected to be a seek
- [ ] Read an SSIS package's XML and explained it
- [ ] SSIS → Fabric migration memo written
- [ ] Incremental load end to end, run twice
- [ ] Checkpoint

### Week 5 — PySpark foundations
- [ ] Spark running locally (or in Colab / Fabric)
- [ ] Bronze layer built
- [ ] Silver layer built
- [ ] Gold star schema built with a Delta `MERGE`
- [ ] Checkpoint

### Week 6 — Tuning and Scala
- [ ] Broadcast join measured before/after — numbers written down
- [ ] **Created skew deliberately, saw it in the Spark UI, fixed it**
- [ ] Partitioning experiment: day vs month
- [ ] UDF vs native timing comparison
- [ ] One job translated to Scala and run
- [ ] Checkpoint

### Week 7 — Fabric and Azure
- [ ] Fabric trial active
- [ ] Lakehouse created, data loaded
- [ ] Medallion pipeline running in a Fabric notebook
- [ ] Data Factory pipeline orchestrating it
- [ ] Power BI report on gold in Direct Lake mode
- [ ] Workspace connected to git
- [ ] `capstone/ARCHITECTURE.md` written with the Fabric mapping
- [ ] Checkpoint

### Week 8 — Orchestration and data quality
- [ ] Airflow running; DAG built
- [ ] **Broke a task on purpose and watched the retry and alert**
- [ ] Quality rules at bronze, silver, gold
- [ ] `dq_results` table with history
- [ ] Anomaly detection on daily counts
- [ ] Found the injected defects *before* reading the spoiler file
- [ ] Checkpoint

### Week 9 — Streaming and MLOps
- [ ] Kafka producer and consumer running
- [ ] Structured Streaming job landing to bronze
- [ ] **Killed it mid-stream, restarted, verified no gaps or duplicates**
- [ ] Feature pipeline as a tested module
- [ ] Model trained, logged to MLflow
- [ ] Batch scoring DAG
- [ ] Drift monitoring
- [ ] Checkpoint

### Week 10 — Capstone and interview
- [ ] Capstone definition-of-done complete
- [ ] README rewritten for a stranger
- [ ] Architecture diagram
- [ ] 3-minute story rehearsed
- [ ] SQL live-coding practice
- [ ] Python live-coding practice
- [ ] Mock interview done
- [ ] Questions for them written down

---

## Track B — Internal

- [ ] Org map built
- [ ] **Talked to my manager**
- [ ] Informational chat booked with DW Product Owner / Sr Engineer
- [ ] Informational chat done
- [ ] Picked an internal manual process to fix
- [ ] Wrote it up: current state + proposed engineered version
- [ ] Showed the proposal to someone on the data team
- [ ] Asked about Epic data model training / tuition reimbursement
- [ ] Resume and LinkedIn reframed (§4 of the playbook)
- [ ] Reached out to recruiter / hiring manager
- [ ] **Applied**
- [ ] Thank-you notes sent

---

## Evidence I can point to

Fill this in as you go. It becomes your talking points.

| Claim | Evidence |
|---|---|
| I write Python, not just notebooks | |
| I build idempotent pipelines | |
| I model dimensionally | |
| I care about data quality | |
| I understand the lakehouse / Fabric | |
| I know the dental domain | |
| I communicate to leadership | |

---

## Notes and blockers

_Things that stumped you, and what unstuck them. Week 10 you'll want this for the
"what did you get wrong?" question — which is the one most people flub._
