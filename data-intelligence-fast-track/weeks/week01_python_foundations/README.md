# Week 1 — Python Foundations for SQL People

**Goal:** write real Python — functions, dicts, comprehensions, error handling, tests —
without touching pandas. **Time: ~11 hours.**

## Why no pandas this week

Because pandas will let you avoid learning Python. You'll copy a `groupby` incantation,
it'll work, and six weeks later you still won't be able to write a function or debug a
`KeyError`. That gap is exactly what shows up in a technical screen.

So this week you rebuild SQL operations — SELECT, WHERE, GROUP BY, JOIN — out of plain
Python. It's the fastest way to convert what you already know into Python fluency, because
you're never learning a new *concept*, only new syntax for one you have.

## Concepts

### The five data structures

| Python | Think of it as | Use it for |
|---|---|---|
| `list` | an ordered result set | rows |
| `dict` | one row, keyed by column name | a record |
| `set` | `DISTINCT` values | membership tests, dedup |
| `tuple` | an immutable row | composite keys |
| `list[dict]` | **a table** | this is your mental model all week |

`list[dict]` — a list of rows, each row a dict of column → value — is exactly what
`csv.DictReader` gives you, and it's how you should picture every dataset until Week 2.

### Comprehensions are SELECT ... WHERE

```python
# SELECT patient_id FROM appointments WHERE status = 'Completed'
[r["pat_id"] for r in rows if r["status"] == "Completed"]
```

Read it right-to-left-ish: *for each row, if the condition holds, produce this value.* Once
this clicks, most data code becomes readable.

### Dicts for grouping

`GROUP BY` in plain Python is "a dict keyed by the group, accumulating values":

```python
totals = {}
for r in rows:
    totals[r["office_id"]] = totals.get(r["office_id"], 0) + r["amount"]
```

`collections.defaultdict` and `collections.Counter` make this tidier. Learn both.

### Functions, and why they matter more than syntax

The line between "analyst who writes Python" and "engineer" is largely: engineers write
**small named functions that can be tested**, analysts write long scripts. A function with a
clear name, typed arguments, a docstring, and one job is the unit of engineering work.

```python
def total_production(rows: list[dict], office_id: int) -> float:
    """Sum production_amt for one office."""
    return sum(float(r["production_amt"]) for r in rows if int(r["office_id"]) == office_id)
```

### Errors are data

Real source data has `""` where a number should be and `"N/A"` where a date should be. In
SQL you get a NULL; in Python you get an exception that kills the job at 3am. Handle it
deliberately:

```python
def safe_float(value, default=0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default
```

Every pipeline you ever write has some version of this function in it.

### Tests

`pytest` is how you get feedback without a stakeholder. The exercises come with tests; your
job is to turn them green.

```bash
pytest weeks/week01_python_foundations -v
```

They will all fail at first. That's the point — it's your progress bar.

## Drills

Work through `exercises.py`. Each function has a docstring spec and a matching test.

| # | Function | SQL equivalent |
|---|---|---|
| 1 | `read_rows` | reading a table |
| 2 | `select_columns` | `SELECT a, b` |
| 3 | `filter_rows` | `WHERE` |
| 4 | `safe_float` | `TRY_CAST` |
| 5 | `group_and_sum` | `GROUP BY ... SUM()` |
| 6 | `count_distinct` | `COUNT(DISTINCT x)` |
| 7 | `inner_join` | `INNER JOIN` |
| 8 | `left_join` | `LEFT JOIN` |
| 9 | `top_n` | `ORDER BY ... LIMIT n` |
| 10 | `decode_status` | joining to a `ZC_` lookup table |

Exercise 10 is the Epic pattern from `reference/epic_clarity_caboodle.md` — the raw data has
a numeric `appt_status_c` and it means nothing until you join the lookup.

Stuck? `solutions/week01.py` exists. Try for 20 minutes first — the struggle is where the
learning is, but an hour of being stuck alone with no mentor is just attrition.

## Daily plan

| Day | Time | Do |
|---|---|---|
| 1 | 90m | Read the concepts above. Exercises 1–3. |
| 2 | 90m | Exercises 4–6. Read about `defaultdict` and `Counter`. |
| 3 | 90m | Exercises 7–8. Joins in plain Python are worth the struggle. |
| 4 | 90m | Exercises 9–10. Get the full suite green. |
| 5 | 4h | Rewrite one of your real analyst queries as a Python script over CSVs. |

That last one matters most. Take a query you actually run at work, export the (synthetic or
public) equivalent, and reproduce the logic in Python. That's the moment it becomes real.

## Checkpoint

Before moving to Week 2, without looking anything up:

1. Write a comprehension that filters a `list[dict]` and returns one field.
2. Explain when you'd use a `dict` vs a `list` vs a `set`.
3. Write a function with a type hint and a docstring.
4. Explain what `try/except` is for and why bare `except:` is a bad idea.
5. Run `pytest` and read a failure message well enough to know which line broke.

## Going deeper

- *Automate the Boring Stuff with Python* (free online) — chapters 4–6 cover exactly this
- The `csv`, `collections`, and `datetime` docs in the standard library
- Ruff: run `ruff check .` and fix what it says. Free code review.
