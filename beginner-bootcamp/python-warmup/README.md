# Python warm-up

Ten exercises in plain Python against the same Halo 5 match data used by the
Spark module later in this repo
(`intermediate-bootcamp/materials/3-spark-fundamentals/data/`).

The goal is that when you reach the Spark homework you are learning *Spark*,
not Python and Spark and an unfamiliar dataset all at once. Every exercise
here maps to an operation you will redo in Spark, and exercise 9 is one of
the actual questions from that homework.

No libraries to install. Python 3.11+ and the standard library only.

## Start here

```
cd beginner-bootcamp/python-warmup
python3 check.py
```

You should see ten exercises listed as "not started". Then open
`exercises/ex01_count_rows.py`, read the docstring at the top, replace the
`raise NotImplementedError` with your answer, and run:

```
python3 check.py 1
```

Repeat through exercise 10. Work them in order -- each builds on the last.
`python3 check.py` with no number checks everything.

You can also run an exercise directly to see its output while you work:

```
python3 exercises/ex01_count_rows.py
```

## What each exercise teaches

| # | File | Python | Spark equivalent |
|---|---|---|---|
| 1 | `ex01_count_rows.py` | lists, `len()` | `df.count()` |
| 2 | `ex02_column_names.py` | dicts, keys | `df.columns` |
| 3 | `ex03_filter.py` | `if`, `int()`, empty values | `df.filter(...)` |
| 4 | `ex04_select.py` | tuples, building a list | `df.select(...)` |
| 5 | `ex05_group_count.py` | dict accumulation | `df.groupBy().count()` |
| 6 | `ex06_average.py` | running totals, `round()` | `df.agg(avg(...))` |
| 7 | `ex07_join.py` | dict lookups | `df.join(broadcast(...))` |
| 8 | `ex08_top_n.py` | `sorted()`, `lambda` | `df.orderBy(...).limit(n)` |
| 9 | `ex09_killing_spree.py` | all of the above, four files | the actual homework question |
| 10 | `ex10_refactor.py` | writing functions | reusable pipeline code |

Exercises 5 and 7 are the two that matter most. Group-and-count and
build-a-lookup-dict are the backbone of nearly everything in data
engineering, and exercise 7 is a broadcast join done by hand -- which is
precisely what the Spark homework asks you to make explicit.

## If you get stuck

Read the docstring again first; each one names the trap it is testing. The
two that catch everyone:

- **Everything from a CSV is a string.** `row["player_total_kills"]` is
  `"6"`, not `6`. Convert with `int()` or `float()` before doing math.
- **Real data has holes.** Two medals have no name, some maps have no name,
  some difficulties are empty. `int("")` raises `ValueError`. Skip empty
  values rather than assuming every row is complete.

Reference answers are in `solutions/`. Use them to check your approach after
you have a working answer, or when you are properly stuck on one exercise --
not as a first move. Typing the loop yourself is the entire point.

## Where this fits

Do these alongside the SQL modules, not before them. Modules 1 and 2 of the
intermediate bootcamp are pure SQL and need no Python at all, so you can
start those on day one and work through these ten over the same few weeks.
Finish them before you open
`intermediate-bootcamp/materials/3-spark-fundamentals/`.

For fundamentals beyond what these cover, this repo recommends
[Automate the Boring Stuff](https://automatetheboringstuff.com/) -- chapters
on basics, flow control, functions, lists, dictionaries, strings, file
reading, and CSV/JSON are the ones worth your time for data engineering.
