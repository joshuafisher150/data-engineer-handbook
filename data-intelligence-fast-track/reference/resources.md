# Resources

Curated, not exhaustive. A long list you don't read is worse than a short one you do.

## Books worth owning

| Book | Why | When |
|---|---|---|
| Kimball & Ross, **The Data Warehouse Toolkit** | The dimensional modeling canon. Chapters 1–3 cover 80% of what this role needs. | Week 3 |
| **Fundamentals of Data Engineering** (Reis & Housley) | The best single overview of the discipline. Vendor-neutral, opinionated, current. | Weeks 1–2, as background reading |
| **Designing Data-Intensive Applications** (Kleppmann) | Deeper than this role requires, but chapters 1, 3, and 11 are excellent on storage and streaming. | Optional, weeks 5–9 |
| **Automate the Boring Stuff with Python** (Sweigart) | Free online. Chapters 4–6 are exactly Week 1. | Week 1, if you want more reps |

## Free and high-signal

- **Microsoft Learn — Fabric learning paths.** Free, hands-on, and it's the target stack.
  The "Implement a Lakehouse with Microsoft Fabric" path is the one to do. Start here in
  Week 7; it's better than any third-party Fabric course.
- **Spark: The Definitive Guide** — often available free from Databricks. Dated in places,
  still the clearest explanation of the execution model.
- **The Kimball Group's dimensional modeling techniques** — a free, compact reference to
  every pattern, useful as a checklist.
- **Airflow's own documentation** — genuinely good, especially the "best practices" and
  "DAG authoring" pages.
- **`select * from data engineering`** — the reference SQL and dbt style guides published by
  various consultancies are a fast way to absorb conventions.

## Certifications — worth it or not

You do **not** need a certification to get this job. But two are worth considering, and the
req mentions tuition reimbursement, so ask:

| Cert | Verdict |
|---|---|
| **DP-700: Fabric Data Engineer Associate** | The most relevant one that exists for this role. If you're going to do one, do this one. |
| **DP-203 / Azure Data Engineer** | Being superseded by Fabric-era certs; check current status before investing. |
| **Epic Clarity / Caboodle Data Model certification** | Only available through an Epic customer — **which PDS is.** By far the highest-value credential for your specific situation. Ask about it internally. |
| Databricks / AWS / GCP certs | Wrong ecosystem for this employer. Skip. |

The Epic one is the interesting entry on this table. Ask about it in your informational chat.

## Practice

- **StrataScratch / DataLemur** — SQL and Python questions in a data context, closer to real
  interviews than LeetCode.
- **Advent of Code** — good pure-Python practice if Week 1's exercises leave you wanting
  more. Days 1–8 only; it gets algorithmic after that and stops being relevant.
- **dbt's free "dbt Fundamentals" course** — worth 4 hours even though dbt isn't on the req.
  It teaches modular SQL, testing, and documentation habits that transfer everywhere.

## Communities

- **r/dataengineering** — the "how do I break in" and "is X worth learning" threads are
  genuinely useful for calibration.
- **DataExpert.io / Zach Wilson's data engineering handbook** — the repo this folder lives
  next to. Good breadth.
- **Fabric Community forums** — where you'll find the answer to the specific Fabric error
  nobody else has documented.

## What to skip

Being explicit, because the biggest risk over ten weeks is scattering:

- **Deep learning / LLM engineering.** Not this job.
- **Kubernetes.** Not this job.
- **Extensive Scala.** See `ROLE_ANALYSIS.md`.
- **AWS.** Wrong cloud for this employer.
- **A fifth YouTube "data engineering roadmap."** You have a roadmap. Build the thing.
