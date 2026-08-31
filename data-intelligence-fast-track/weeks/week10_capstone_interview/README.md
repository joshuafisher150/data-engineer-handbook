# Week 10 — Capstone Polish and Interview Reps

**Goal:** turn ten weeks of work into a three-minute story and a repo someone would want to
read. **Time: ~11 hours.**

Nobody gets hired for the code. They get hired because they can *explain* the code, and
because the reasoning behind it sounds like someone who'd be good to work with.

## Monday–Tuesday: finish the capstone (4h)

Against [`../../capstone/README.md`](../../capstone/README.md), close the gaps:

- [ ] Everything runs from a clean clone with documented commands
- [ ] `README.md` at the repo root explains what it is in the first 5 lines
- [ ] `ARCHITECTURE.md` has a diagram and — more importantly — the **decisions and
      trade-offs**
- [ ] Tests pass. Some tests exist. `pytest` is green.
- [ ] The pipeline is provably idempotent, and you say so with the evidence
- [ ] Data quality rules run and report
- [ ] `.gitignore` excludes data; no credentials anywhere in the history
- [ ] Commit history shows steady work rather than one giant "initial commit"

**Then delete or privatize the job-hunting docs.** `ROLE_ANALYSIS.md`, `INTERNAL_PLAYBOOK.md`
and `INTERVIEW_PREP.md` are for you, not for a hiring manager who follows the link.

## Wednesday: write the README a stranger would read (2h)

The single highest-leverage two hours of the week. Most portfolio repos fail here — the code
is fine and the README is three lines, so nobody ever finds out.

Structure:

1. **What it is**, in two sentences. No preamble.
2. **The architecture diagram.**
3. **What problem it solves** — a dental support organization needs production, collections,
   and utilization reporting across many offices from a normalized clinical source.
4. **How to run it**, exactly.
5. **Design decisions and trade-offs** — the section that gets you hired. Why medallion. Why
   SCD2 on patient. Why the fact grain is per-procedure-line. Why Delta. Where you'd do it
   differently at 100× the volume.
6. **What you'd do next**, with honesty about what's missing.

Section 5 is what separates a portfolio project from a tutorial. Anyone can follow a
tutorial; explaining *why* is the job.

## Thursday: the story (2h)

### The 3-minute version

Write it out, then say it until it's natural rather than memorized:

> *"I'm a data analyst at PDS — I've spent [N] years building reporting on top of our
> warehouse, so I know the business logic and where the data is messy. I wanted to move from
> consuming that warehouse to building it, so over the last few months I built an end-to-end
> platform: a normalized clinical source landing into a bronze/silver/gold lakehouse, a
> Kimball star schema with Type 2 dimensions, orchestrated in Airflow with data quality gates
> at each layer, plus streaming ingest and a no-show model with batch scoring.*
>
> *The thing I care most about is that it's idempotent and it validates itself — you can
> re-run any day and get the same answer, and if a source sends bad data the pipeline stops
> rather than publishing it quietly.*
>
> *I built it locally on Postgres, Spark and Airflow, and mapped every component to its
> Fabric equivalent, because that's where I understand PDS is heading."*

That's a hire-me paragraph for an Engineer I. It's specific, it's honest about the level, and
it demonstrates you understand the environment.

### The three questions you will definitely get

1. **"Tell me about a pipeline you built."** → the capstone, then depth on one part.
2. **"A stakeholder says yesterday's numbers are wrong. What do you do?"** → the diagnostic
   process in `ROLE_ANALYSIS.md`, ending with *"and I'd add a validation rule so it can't
   recur silently."*
3. **"You're an analyst — why engineering, and why should we bet on you?"** → because you
   know the domain and the stakeholders, because you've already been building, and because
   the gap they're taking a risk on is Python, which you've spent ten weeks closing and can
   demonstrate.

Full bank in [`../../INTERVIEW_PREP.md`](../../INTERVIEW_PREP.md).

## Friday: mock interviews (3h)

- [ ] Live-code a medium SQL problem out loud — window function, dedupe, or a gaps-and-islands
- [ ] Live-code a Python problem out loud — parse a file, aggregate, handle bad rows
- [ ] Whiteboard the capstone architecture from memory
- [ ] Walk through SCD2 out loud, twice
- [ ] Do the "numbers are wrong" question with someone playing the stakeholder
- [ ] Prepare 5 questions to ask them (`INTERNAL_PLAYBOOK.md` §6)

**Talk while you code.** Silence during a live-coding exercise is scored as "can't
communicate," which is explicitly on the req's KSA list. Narrate: what you're assuming, why
you picked that approach, what you'd check.

Ask an engineer friend, or record yourself and watch it back. Watching yourself is
unpleasant and unusually effective.

## Then

Apply. Send thank-you notes to everyone in `INTERNAL_PLAYBOOK.md` §2. Keep committing —
a repo that stops the day you apply tells its own story.

If this req closes or goes to someone else: you now have ten weeks of Python, a real project,
and relationships with the data team. That's the actual asset, and it doesn't expire. The
next req — internal or not — you walk into as a different candidate.
