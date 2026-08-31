# Public datasets to practice on

You asked for generic data you can pull from Kaggle and elsewhere rather than relying on
the built-in generator. Here's the shortlist, ordered by how much each one is worth **for
this specific job**.

Two honest notes up front:

- **Dataset slugs and URLs change.** I've given you the dataset *names* and the search
  terms; confirm the exact slug on the site before scripting against it. Where I give a
  `kaggle datasets download` command, treat the slug as "very likely correct, verify once."
- **There is no good public dental dataset.** Dental claims data is closely held. Use
  general healthcare data and bring the dental domain knowledge yourself — which you have
  and other candidates don't.

---

## Tier 1 — highest value for the PDS req

### 1. Microsoft AdventureWorksDW + WideWorldImporters

**Why it's first:** these are *Microsoft's own* sample databases. Every SSIS tutorial,
every Fabric tutorial, every SQL Server dimensional-modeling walkthrough uses them.
AdventureWorksDW is a ready-made Kimball star schema — `FactInternetSales`,
`DimCustomer`, `DimDate`, `DimProduct`, with a real Type 2 SCD already implemented on
`DimProduct` and `DimCustomer`.

For a Microsoft shop running SSIS and Fabric, practicing on Microsoft's own sample warehouse
is strictly better than practicing on a Kaggle CSV.

- Search: `AdventureWorks sample databases microsoft learn`
- Get the `.bak` (SQL Server backup) or the CSV extracts from the
  `microsoft/sql-server-samples` GitHub repo.
- **Use it for:** Week 3 (study a real star schema, and its SCD2 columns:
  `StartDate` / `EndDate` / `Status`), Week 4 (T-SQL, execution plans, SSIS packages).

`WideWorldImporters` is the newer sample, and ships in both OLTP and DW flavors — which
makes it a perfect side-by-side for the req's "normalized **and** denormalized" line.

### 2. Synthea — synthetic patient records

**Why:** Synthea generates realistic, fully synthetic patient health records — encounters,
conditions, procedures, medications, claims, payers, providers, organizations — in CSV and
FHIR. It is the closest public thing to an Epic-shaped clinical dataset, and it's free of
any PHI concern by construction.

- Search: `synthetichealth/synthea github` — it's an open-source Java generator, and there
  are pre-generated CSV sample sets (look for "Synthea sample data 1k patients").
- **Use it for:** the whole capstone, if you want a healthcare-flavored one on public data.
  `patients.csv`, `encounters.csv`, `procedures.csv`, `claims.csv`, `payers.csv`,
  `organizations.csv`, `providers.csv` map almost one-to-one onto the model in
  `capstone/README.md`.

This is the one I'd pick if you want your portfolio project to be healthcare-specific and
publicly reproducible.

### 3. Medical Appointment No-Shows (Kaggle)

**Why:** ~110,000 real Brazilian medical appointments with a no-show flag. It is *the*
canonical healthcare no-show dataset, and no-show prediction is exactly the ML use case in
the capstone — and a genuine dental industry problem you can speak to.

```bash
kaggle datasets download -d joniarroba/noshowappointments
```

Columns include `PatientId`, `AppointmentID`, `Gender`, `ScheduledDay`, `AppointmentDay`,
`Age`, `Neighbourhood`, `SMS_received`, and `No-show`.

- **Use it for:** Week 9 (MLflow, feature pipeline, batch scoring, drift monitoring).
- **Watch out for:** the class imbalance (~20% no-show), the notorious rows with negative
  ages, and the fact that `AppointmentDay` has no time component. Those defects are a
  feature for you — cleaning them *is* Week 2 and Week 8.

---

## Tier 2 — great for the engineering mechanics

### 4. Brazilian E-Commerce Public Dataset by Olist (Kaggle)

**Why:** ~100k orders spread across **nine normalized, related tables** — orders, order
items, customers, products, sellers, payments, reviews, geolocation, and a product-category
translation table. Almost every other Kaggle dataset is a single flat CSV, which is useless
for learning dimensional modeling.

```bash
kaggle datasets download -d olistbr/brazilian-ecommerce
```

- **Use it for:** Week 3. Building a star schema from a normalized source is the exercise,
  and this gives you a genuine normalized source with real referential-integrity messiness.
  Grain question to answer: is your fact one row per order, or per order item? (Per item —
  and knowing why is the whole lesson.)

### 5. NYC TLC Trip Record Data

**Why:** hundreds of millions of rows, published monthly as Parquet, partitioned by month.
It is the standard dataset for learning Spark because it's genuinely too big for pandas —
which is the *entire point* of the pandas-vs-Spark distinction you'll be asked about.

- Search: `NYC TLC trip record data` (the official NYC.gov page).
- **Use it for:** Weeks 5–6. Partitioning, predicate pushdown, file sizes, shuffle, skew,
  broadcast joins. Download 2–3 months to start; one month is ~3M rows and a few hundred MB.
- **Bonus:** it's already Parquet with a partitioned directory layout, so it teaches the
  bronze-layer conventions for free.

### 6. TPC-H / TPC-DS

**Why:** the industry-standard benchmark schemas. TPC-H is 8 tables in 3NF with a well-known
set of analytical queries; TPC-DS is a proper retail star schema. Generators let you dial
the size from 1 GB to terabytes.

- Search: `tpch dbgen github` or use `duckdb`'s built-in TPC-H extension, which is by far
  the easiest route (`INSTALL tpch; LOAD tpch; CALL dbgen(sf=1);`).
- **Use it for:** Week 6 tuning exercises where you want to control data volume precisely.

---

## Tier 3 — real healthcare, real messiness

### 7. CMS Medicare Provider Utilization and Payment Data

Genuine US healthcare data, public, large, and messy in the ways real healthcare data is
messy — provider identifiers (NPIs), procedure codes (HCPCS/CPT), place-of-service codes,
suppressed small cells.

- Source: `data.cms.gov` — look for "Medicare Physician & Other Practitioners".
- **Use it for:** practicing with real code sets and real provider dimensions. If you want
  to say "I've worked with NPI-keyed provider data and HCPCS code sets," this is how.

### 8. MIMIC-IV Clinical Database Demo (PhysioNet)

The full MIMIC dataset requires credentialed access and an ethics course. The **demo**
subset (100 patients) is openly downloadable and is genuinely EHR-shaped — admissions,
transfers, labs, prescriptions, ICD diagnosis codes.

- Search: `MIMIC-IV clinical database demo physionet`
- **Use it for:** getting comfortable with ICD codes and encounter-level modeling. Skip if
  time is short; Synthea covers similar ground with less friction.

### 9. `prasad22/healthcare-dataset` (Kaggle)

```bash
kaggle datasets download -d prasad22/healthcare-dataset -p data/raw --unzip
# or:  bash scripts/download_data.sh healthcare
```

A widely-used synthetic hospital dataset — roughly 55k rows with columns along the lines of
patient name, age, gender, blood type, medical condition, admission and discharge dates,
doctor, hospital, insurance provider, billing amount, room number, admission type,
medication, and test results.

**Honest assessment:** it's a **single flat table** of synthetic data. That makes it a good
Week 2 dataset — plenty of type coercion, date parsing, text normalization, and duplicate
handling to practice on, and small enough to iterate fast. It is *not* a good foundation for
the capstone, because there are no relationships to model. You can't practice dimensional
modeling on one table, and a star schema you invented out of thin air doesn't demonstrate
much.

Best use: **Week 2 pandas drills**, and as a source you *denormalize into* dimensions as an
exercise — split hospital, doctor, and insurance provider out into dimension tables and see
what breaks (spoiler: doctor names aren't unique, and there's no stable patient identifier,
which is exactly the "the source has no good business key" problem you'll hit in real life).

For project work, prefer **Synthea** (multi-table, healthcare-shaped) or **Olist**
(multi-table, genuinely normalized).

### 10. Other "Healthcare Dataset" entries on Kaggle

There are many. Most are small, synthetic, single-table, and not very instructive. Fine for
a quick pandas drill, not worth building a project on.

---

## Setting up the Kaggle CLI on your Chromebook Linux container

```bash
pip install kaggle

# Get an API token: kaggle.com -> your avatar -> Settings -> API -> "Create New Token"
# That downloads kaggle.json. Move it into place and lock down the permissions:
mkdir -p ~/.config/kaggle
mv ~/Downloads/kaggle.json ~/.config/kaggle/kaggle.json
chmod 600 ~/.config/kaggle/kaggle.json

# Verify
kaggle datasets list -s "no show appointments"

# Download + unzip into this repo's data dir (which is gitignored)
kaggle datasets download -d joniarroba/noshowappointments -p data/raw --unzip
```

> On a Chromebook, files downloaded in the Chrome browser land in the Chrome OS
> **Downloads** folder, which is *not* the same filesystem as your Linux container. In the
> Files app, right-click the file and choose **"Copy to Linux files"** first, then it will
> appear in your Linux home directory. This trips up everyone once.

### Using the Kaggle MCP server instead

Kaggle publishes an MCP server at `https://www.kaggle.com/mcp`, which lets Claude Code search
and download datasets directly rather than you shelling out to the CLI. Add it on your own
machine with:

```bash
claude mcp add --transport http kaggle https://www.kaggle.com/mcp
claude mcp list          # confirm it connected
```

Then in a session you can ask for a dataset by name and Claude will fetch it. Authentication
happens on first use — follow the prompt.

This is a convenience, not a requirement; `scripts/download_data.sh` does the same job with
the CLI, and the CLI is what you'd use inside a pipeline anyway.

**`data/` is in `.gitignore` on purpose.** Never commit datasets — repos bloat instantly and
some datasets have licenses that prohibit redistribution. Commit the *code that downloads
them* instead. That's the engineering habit, and it's what a reviewer looks for.

---

## Which to actually use, by week

| Week | Dataset | Why |
|---|---|---|
| 1 | none needed | pure Python drills |
| 2 | No-Shows (Kaggle) | small, dirty, real — ideal first pandas cleaning job |
| 3 | Olist **or** AdventureWorksDW | normalized source → build the star; AWDW to study a finished one |
| 4 | AdventureWorks / WideWorldImporters | Microsoft's own, in SQL Server, with SSIS samples |
| 5–6 | NYC TLC | genuinely too big for pandas — the whole point of Spark |
| 7 | any of the above | load it into a Fabric trial lakehouse |
| 8 | No-Shows or Olist | both have real defects to write rules against |
| 9 | No-Shows | no-show prediction, the capstone's ML use case |
| 10 | whichever you built on | polish and present |

The built-in generator (`python -m dentalpipe.generate`) stays useful for two things: it
works with no network at all, and it's shaped like Epic Clarity — coded status columns,
`ZC_` lookups, line-level fan-out — which no public dataset reproduces. Use it when you want
to practice the *Epic-specific* patterns, and use the public sets for everything you'd
actually show someone.
