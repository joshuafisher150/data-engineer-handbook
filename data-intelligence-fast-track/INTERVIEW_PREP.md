# Interview Prep

For **Engineer I, Business Analytics and Data Intelligence** at PDS Health, as an internal
analyst candidate.

## The frame

You are not competing against senior data engineers. At Engineer I on a $93–117k band, the
panel is deciding:

1. Can this person write and debug code without hand-holding?
2. Do they understand warehouse fundamentals — grain, keys, history, incremental loads?
3. Will they figure things out when the data is undocumented and the requirements are vague?
4. Can they talk to the business? (Explicitly on the req's KSA list.)
5. Do we want them in standup every day?

You have 3, 4, and 5 already. Ten weeks buys you 1 and 2. **Interview like someone closing a
known gap deliberately, not like someone hoping nobody notices.**

---

## Technical questions, with the shape of a good answer

### SQL — expect live coding

You're strong here. Practice **talking while you type**, which is the actual failure mode.

**"Find each patient's most recent completed appointment."**

```sql
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY pat_id ORDER BY appointment_date DESC) AS rn
    FROM appointments
    WHERE appt_status_name = 'Completed'
)
SELECT * FROM ranked WHERE rn = 1;
```

Say why `ROW_NUMBER` rather than `MAX` + self-join: one pass, no ambiguity about ties, and it
gives you the whole row rather than just the date. Mention that `RANK` would return ties if
that were desired — showing you chose deliberately.

**"Patients with no appointment in the last 18 months."** Talk through `NOT EXISTS` vs `LEFT
JOIN ... IS NULL` vs `NOT IN`, and note that **`NOT IN` with a nullable column returns nothing
at all** — a real bug most people hit once.

**"Production by office by month, including months with zero."** The answer is a date
dimension (or `generate_series`) `LEFT JOIN`ed to the facts. Reaching for the date dimension
unprompted signals warehouse thinking.

**Others to drill:** running totals with window frames, month-over-month change with `LAG`,
gaps-and-islands (consecutive appointment streaks), pivoting with conditional aggregation,
deduplicating a staging table.

### Python

Expect something small and practical, not LeetCode. Parse a file, aggregate it, handle bad
rows.

They're watching for: do you write a function or a 40-line script? Do you handle the malformed
row or crash? Do you name things well? Do you mention how you'd test it?

**"How would you test this?"** — always have an answer. "I'd pull the transformation into a
function taking a DataFrame and returning one, then feed it a small fixture including the
edge cases: a null, a duplicate, a bad type."

**pandas vs PySpark:** know when each. If you reach for Spark on a 50 MB file, that's a tell.

### Modeling

The highest-probability area, because it's required and it's cheap to assess.

- **"Difference between OLTP and a data warehouse?"** Normalized for writes and integrity vs
  dimensional for reads and comprehension; current state vs preserved history.
- **"What's grain?"** What one row of the fact table means. Give three concrete examples.
- **"A patient moves. Walk me through your dimension."** SCD2, out loud, fluently. Close the
  old row, open a new one, facts keep pointing at the old surrogate key, `is_current` gives
  you the "as is" view.
- **"Why surrogate keys?"** History, source independence, performance, unknown members.
- **"Star vs snowflake?"** Prefer star; fewer joins, comprehensible; and Power BI/Direct Lake
  is optimized for it.
- **"How would you model dental production and collections?"** Separate facts, different
  grains, different dates. This is where your domain knowledge shows.

### Pipelines

- **"How do you make a load idempotent?"** Full refresh, delete-insert by partition, or
  MERGE — and when you'd pick each.
- **"How do you do incremental loads?"** Watermark on `updated_at`, `>=` plus dedupe,
  advance the watermark only on success. Then raise the two gaps yourself: **late-arriving
  data** and **hard deletes**. Raising problems unprompted is the strongest signal available.
- **"A source sends the same file twice."** Nothing happens, because the load is idempotent —
  and explain the mechanism.
- **"A job fails halfway."** Restartable by design; partition-level atomicity; the run log
  records where it got to.

### The scenario question

> *"A stakeholder emails saying yesterday's production numbers look wrong. Go."*

This is the one that matters most, because it's the job. Structure your answer:

1. **Scope it.** One metric or all of them? One office or every office? One day or a trend?
   How wrong — 2% or 200%? Is there a number they expected, and where did it come from?
2. **Check the pipeline.** Did it run? Did it succeed? Row counts by layer against yesterday
   and last week. This is what the run log is for.
3. **Isolate the layer.** Compare source → bronze → silver → gold. Wherever the number stops
   matching is where the bug lives.
4. **Look for change.** Source schema change, a new code value the mapping doesn't handle, a
   deploy, a business rule change nobody told the data team about. New code values are a
   remarkably common cause.
5. **Fix, backfill, and prevent.** Correct the logic, re-run the affected period, **and add a
   validation rule so it fails loudly next time.**
6. **Close the loop.** Tell the stakeholder what happened in their language, and what you did
   so it won't recur.

Steps 5 and 6 are what make this an engineer's answer rather than an analyst's. Most
candidates stop at 4.

---

## Behavioral — mapped to their KSA list

The req's KSA section is unusually specific, which means it's a scoring rubric. Prepare a
STAR story for each:

| Their KSA | Your story should show |
|---|---|
| "Draw conclusions and make independent decisions with limited information" | A time you shipped something correct without documentation or a spec |
| "Intellectual curiosity to work through ambiguity" | Reverse-engineering an undocumented data source |
| "Change management in a fast-paced environment under time constraints" | A deadline shift or a mid-flight requirement change |
| "Simplify complex data and communicate to leadership" | **Your strongest.** An executive-facing explanation of something messy. |
| "Multi-task without compromising quality" | Competing stakeholders, how you prioritized |
| "Work with probability and statistical inference" | Anomaly thresholds, sampling, or any statistical judgment call |
| "Respond to inquiries from customers, staff, vendors" | Handling a difficult data request well |

### The question you must nail

> **"You're an analyst. Why do you want to be an engineer, and why should we take the risk?"**

A good answer has three parts:

1. **A real reason.** Not "I want to grow." Something like: *"I kept hitting the same wall —
   the data I needed wasn't modeled for the question, and I'd work around it in a query
   instead of fixing it upstream. I wanted to be on the side that fixes it."*
2. **Evidence you've already started.** The repo, the project, the ten weeks. Not a promise —
   a thing that exists.
3. **What you bring that an external hire doesn't.** Domain knowledge, stakeholder
   relationships, and knowing where the data is actually messy. You will not spend six months
   learning what production vs collections means.

Then be straight about the gap: *"I haven't owned a production pipeline. That's the
experience I don't have. What I've done is build one end-to-end so the concepts aren't
theoretical, and I'd expect to lean on the Sr Engineer heavily for the first few months."*

Honesty about the gap makes everything else you said more credible. Overclaiming, to an
internal panel who can check, is fatal.

---

## Questions to ask them

Ask three or four. These are real and useful:

- Is the warehouse on SQL Server today, and where does Fabric fit — live, piloting, planned?
- How does Epic data reach the warehouse — Clarity, Caboodle, or both?
- How much of the estate is still SSIS, and is there a migration underway?
- What does orchestration look like — SQL Agent, ADF, Fabric pipelines, Airflow?
- How does the team handle data quality today — tooling, or code review and checks?
- What does success look like for an Engineer I in the first 90 days?
- What's the split between new build and keeping the lights on?
- How does this team work with analysts? *(You'd be the bridge — say so.)*

---

## Logistics

- **Salary.** The band is public: $93–117k. Know your current comp. As an internal candidate
  you have less room to negotiate a base, but the band is real — don't anchor yourself at the
  bottom of it because you feel like a career-changer.
- **Internal process.** Talk to your manager *first*. Find out whether internal candidates get
  a different loop.
- **Timing.** Apply before you feel ready. The process takes weeks; you'll be further along by
  the onsite than you are at the application.

---

## The night before

- [ ] Re-read the job posting. Out loud.
- [ ] Re-read your capstone `ARCHITECTURE.md`
- [ ] Say the 3-minute story once
- [ ] Say the SCD2 walkthrough once
- [ ] Say the "numbers are wrong" answer once
- [ ] Have your questions written down
- [ ] Have the repo open in a tab, in case you're asked to screen-share

Then stop. Cramming Kafka trivia the night before an Engineer I interview has never helped
anyone.
