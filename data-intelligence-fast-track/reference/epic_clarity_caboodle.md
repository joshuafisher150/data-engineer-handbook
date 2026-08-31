# Epic, Clarity, and Caboodle — the highest-leverage thing on the preferred list

The posting says:

> *Experience integrating Epic (Clarity/Caboodle) data models or related healthcare data.*

This is the **single most differentiating preferred qualification** on the req. Spark and
Airflow have a million tutorials; Epic's data model is behind a customer wall and most
candidates have never touched it. If you can speak fluently about Clarity vs Caboodle, you
sound like someone who has worked in a healthcare data warehouse — which is exactly the
person they're hiring.

> **Verify this internally.** Everything below is the general Epic architecture as it works
> at Epic customers. How *PDS* has it configured — which modules, which extracts, whether
> Caboodle is live — is something you should ask about in your informational chat
> (`INTERNAL_PLAYBOOK.md` §2). That question alone signals you've done homework.

---

## The three layers

```
   CHRONICLES            the live EHR. Hierarchical (MUMPS/InterSystems), not relational.
       |                 Optimized for one thing: a clinician opening one patient's chart
       |                 in milliseconds. You do not query this. Nobody reports off it.
       |
       |   nightly ETL ("Clarity ETL")
       v
    CLARITY              relational, usually SQL Server. Thousands of narrow, highly
       |                 NORMALIZED tables that mirror Chronicles' structure. Complete and
       |                 flexible, but you join a lot to answer anything. This is the
       |                 "normalized data structure" half of the req's pipeline bullet.
       |
       |   Epic "Data Handlers" ETL
       v
   CABOODLE              Epic's data warehouse. DIMENSIONAL (Kimball-style star schemas),
                         SQL Server. Conformed dims, surrogate keys, SCD history built in.
                         This is the "denormalized data structure" half.
```

Read the req's key bullet again with that picture in mind:

> *"Build data pipeline flow to load data from various data sources and apply complex
> business logic to populate **normalized and denormalized** data structure."*

That sentence is describing a Clarity-and-Caboodle-shaped world almost word for word.
Whether PDS is using Epic's own Caboodle or building their own dimensional layer downstream
(very common — orgs frequently build custom marts on top of Clarity), the pattern is the
same, and it's the pattern you build in the capstone.

---

## Clarity — what it feels like

**Character:** normalized to a fault. A single logical fact is spread across many tables.
Column names are terse and abbreviated. There are thousands of tables.

**Conventions worth recognizing on sight:**

| Pattern | Meaning |
|---|---|
| `PAT_ID` | the patient identifier — the join key you will use constantly |
| `PAT_ENC_CSN_ID` | Contact Serial Number: unique ID for a single patient encounter/visit |
| `ZC_*` tables | category / lookup tables. `ZC_APPT_STATUS` decodes an appointment status code. Epic's answer to a reference dimension. |
| `*_HX` / history tables | change history |
| `LINE` column | many tables are parent/child with a `LINE` number — one row per repeating item within a record. Getting `LINE` wrong is a classic fan-out bug. |
| `CONTACT_DATE` | the date a record was touched — many tables are one-row-per-contact, not one-row-per-entity |

**The two traps:**

1. **Codes are not values.** `APPT_STATUS_C` is a numeric code; you join to `ZC_APPT_STATUS`
   to get "Completed" / "No Show" / "Canceled". Forgetting this is how you produce a report
   full of integers.
2. **Fan-out.** Many Clarity tables are one-row-per-line or one-row-per-contact. Joining two
   of them without collapsing to a common grain multiplies rows and inflates every sum.
   This is *the* Clarity bug, and it's the same skill as the `validate="many_to_one"` habit
   in the Rosetta stone file.

Both of these are excellent things to mention. "I'd check the grain of each table before
joining, and I'd expect to decode `_C` columns against the `ZC_` tables" is a sentence that
sounds like experience.

---

## Caboodle — what it feels like

**Character:** dimensional, query-friendly, pre-joined, opinionated. Far fewer tables, much
wider, designed for reporting and for the semantic layer above it.

**Conventions:**

| Pattern | Meaning |
|---|---|
| `*Dim` | dimension tables (`PatientDim`, `DepartmentDim`, `ProviderDim`, `DateDim`) |
| `*Fact` | fact tables (`EncounterFact`, `VisitFact`) |
| `*Key` | surrogate integer key — the join key inside the warehouse |
| `DurableKey` | **Caboodle's SCD2 mechanism.** `_Key` identifies a *version* of a row; `DurableKey` identifies the *entity* across all its versions. |
| `IsCurrent` | flags the current version of a slowly-changing row |
| `-1` key values | the "unknown / not applicable" member — the standard dimensional trick for unmatched facts |

**The concept that matters most:** the `DurableKey` / `_Key` / `IsCurrent` triple **is a
Type 2 slowly changing dimension**. If you learn SCD2 properly in Week 3, you already
understand Caboodle's core design — you just have to know the vocabulary.

That's the connection to make out loud in an interview: *"Caboodle's DurableKey pattern is
Type 2 SCD — the surrogate key versions the row, the durable key tracks the entity, and
IsCurrent gives you the point-in-time view."*

---

## Why organizations build on top of both

Even with Caboodle, most healthcare orgs build custom marts, because:

- Caboodle covers Epic data; the business needs Epic **plus** payroll, plus scheduling
  systems, plus finance, plus vendor feeds. Someone has to conform those together.
- Business logic is org-specific. What counts as "production," how an adjustment is
  categorized, how a provider is attributed to a visit — Epic doesn't decide that, PDS does.
- Custom metrics need custom grain.

That gap — Epic data plus everything else, with PDS's own business rules on top — is
literally the job being posted.

---

## Dental specifics

PDS Health is a dental support organization, and the posting names Epic. Epic's dental
module is **Wisdom**, and PDS is well known in the industry as an early large-scale dental
Epic adopter — worth confirming internally, and worth knowing the vocabulary either way.

Domain concepts you should be able to discuss (you likely already can — this is your edge):

| Concept | Why it matters to a pipeline |
|---|---|
| **CDT codes** | Current Dental Terminology procedure codes (`D0120` periodic exam, `D1110` prophylaxis…). Dental's analog to CPT. A procedure dimension is keyed on these. |
| **Production vs collections** | Production = value of work performed; collections = cash actually received. Different grains, different timing, endlessly confused. A metric definition question. |
| **Adjustments / write-offs** | Insurance contractual adjustments reduce production to expected. Getting these wrong misstates every revenue metric. |
| **Insurance vs patient portion** | One claim line splits across payers and patient responsibility. Classic many-rows-per-fact modeling problem. |
| **Treatment plan vs completed** | Planned procedures vs performed ones. Case acceptance rate = a core DSO metric, and a nice fact-table design question. |
| **Recall / hygiene reappointment** | Patients on periodic recall. Drives no-show and retention analysis — the capstone's ML use case. |
| **Chair / operatory utilization** | Capacity metrics by operatory and provider. A scheduling fact table. |
| **Provider attribution** | Which provider gets credit — treating vs billing vs supervising? Rarely simple. |

**Use this.** When they ask a modeling question, answering in dental terms — "I'd make the
grain one row per procedure per claim line, because an adjustment can apply at the line
level" — is far more convincing than a generic e-commerce example. You have domain fluency
an external candidate does not. Spend it.

---

## What to actually do this week

1. Ask internally whether you can get read access to Clarity or Caboodle, or a data
   dictionary. If you already have warehouse access as an analyst, look at what's under it.
2. If PDS has an Epic-certified data model training path (Epic offers customer training and
   certifications like Clarity Data Model and Caboodle Data Model), **ask about it**. The
   req lists tuition reimbursement, and asking is itself a signal of intent.
3. Learn the vocabulary in this file cold. Six terms — Chronicles, Clarity, Caboodle,
   `PAT_ID`, `ZC_` lookup, `DurableKey` — buy you a lot of credibility for an hour's work.
