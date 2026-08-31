# Week 0 — Setup and Recon (3 days)

Two goals: a working environment, and the internal conversations started. Week 0 is short
on purpose — the point is to get moving before motivation cools.

## Technical (2 hours)

- [ ] Work through [`../../SETUP.md`](../../SETUP.md) end to end
- [ ] `gh auth login` and push this repo to your own GitHub
- [ ] `python -m dentalpipe.generate --out data/raw --patients 2000` runs clean
- [ ] VS Code opens the project with the venv interpreter selected
- [ ] Skim [`../../reference/datasets.md`](../../reference/datasets.md) and download **one**
      dataset — the Kaggle no-show set is the fastest start

Don't install PySpark yet. It's a large download that you won't touch until Week 5, and
fighting a JDK on day one is how people quit in week one.

## Reading (2 hours)

- [ ] [`../../ROLE_ANALYSIS.md`](../../ROLE_ANALYSIS.md) — the req decoded
- [ ] [`../../reference/epic_clarity_caboodle.md`](../../reference/epic_clarity_caboodle.md) —
      four pages, and the highest-value-per-minute reading in this repo
- [ ] Skim [`../../reference/sql_to_python_pandas_pyspark.md`](../../reference/sql_to_python_pandas_pyspark.md)
      — don't memorize, just see the shape of it

## Internal — Track B (the important part)

- [ ] Build the org map: DW Product Owner, Sr Engineer, Data Architect, BSA, hiring manager
- [ ] **Talk to your own manager.** Before anything else, and before they hear it elsewhere.
- [ ] Draft the ask for an informational chat with the DW Product Owner or Sr Engineer
- [ ] Start a running list of the manual work you do that ought to be automated

Full script in [`../../INTERNAL_PLAYBOOK.md`](../../INTERNAL_PLAYBOOK.md).

## Set your schedule now

Put it in the calendar as recurring blocks, or it won't happen:

- 2 weekday evenings, 90 minutes each
- 1 weekend block, 4 hours

That's ~11 hours/week for 10 weeks. Protect the weekend block hardest — the deep work
(Spark, Airflow, the capstone) needs uninterrupted time.

## Checkpoint

You're done with Week 0 when you can say out loud, without notes:

1. What the difference is between Clarity and Caboodle, and why an org has both.
2. Which three preferred qualifications on the req you're going to be able to claim in
   10 weeks, and which one you're deliberately skipping.
3. The name of the person you're going to ask for an informational chat.
