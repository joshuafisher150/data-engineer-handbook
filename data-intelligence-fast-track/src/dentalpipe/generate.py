"""Generate a synthetic, Epic-Clarity-shaped dental dataset.

Why this exists
---------------
You cannot practice on real PDS data, and you should not want to. This module produces
data with the same *shape* as a dental EHR's reporting layer -- normalized, coded,
line-level, and imperfect -- so every exercise in this repo is realistic without any
compliance risk.

Design notes worth understanding (they are the point of the exercise):

* **Normalized, like Clarity.** Facts are split across parent/child tables. To answer
  "production by office last month" you must join four of them at the right grain.
* **Coded, like Clarity.** ``appt_status_c`` is a number. You join ``zc_appt_status``
  to get "Completed". Forgetting to decode is the classic Epic mistake.
* **Line-level.** One appointment has many procedures; one claim has many lines. Join
  carelessly and your sums inflate. This is the fan-out bug you will learn to catch.
* **Deliberately dirty.** ``--dirty`` (on by default) injects duplicates, nulls, an
  invalid status code, negative amounts and an impossible date. Week 8 is about
  finding them with rules rather than with your eyes.
* **Change history.** ``patient_updates.csv`` carries multiple versions of a patient's
  address and insurance over time, so Week 3 can build a real Type 2 dimension.

Standard library only, so it runs on a fresh machine before you install anything.

Usage
-----
    python -m dentalpipe.generate --out data/raw --patients 5000 --seed 42
"""

from __future__ import annotations

import argparse
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

# --------------------------------------------------------------------------------------
# Reference data
# --------------------------------------------------------------------------------------

# Real CDT (Current Dental Terminology) codes. Dental's equivalent of CPT.
# (code, description, category, base_fee)
PROCEDURES: list[tuple[str, str, str, float]] = [
    ("D0120", "Periodic oral evaluation", "Diagnostic", 62.0),
    ("D0150", "Comprehensive oral evaluation", "Diagnostic", 118.0),
    ("D0210", "Intraoral complete series radiographs", "Diagnostic", 165.0),
    ("D0220", "Intraoral periapical first radiographic image", "Diagnostic", 38.0),
    ("D0274", "Bitewings - four radiographic images", "Diagnostic", 82.0),
    ("D1110", "Prophylaxis - adult", "Preventive", 118.0),
    ("D1120", "Prophylaxis - child", "Preventive", 88.0),
    ("D1206", "Topical fluoride varnish", "Preventive", 45.0),
    ("D2140", "Amalgam - one surface, primary or permanent", "Restorative", 178.0),
    ("D2391", "Resin-based composite - one surface, posterior", "Restorative", 215.0),
    ("D2740", "Crown - porcelain/ceramic", "Restorative", 1420.0),
    ("D2750", "Crown - porcelain fused to high noble metal", "Restorative", 1385.0),
    ("D3310", "Endodontic therapy, anterior tooth", "Endodontics", 895.0),
    ("D3330", "Endodontic therapy, molar tooth", "Endodontics", 1310.0),
    ("D4341", "Periodontal scaling and root planing - four or more teeth", "Periodontics", 320.0),
    ("D4910", "Periodontal maintenance", "Periodontics", 165.0),
    ("D7140", "Extraction, erupted tooth or exposed root", "Oral Surgery", 245.0),
    ("D7210", "Extraction, erupted tooth requiring bone removal", "Oral Surgery", 415.0),
    ("D6010", "Surgical placement of implant body", "Implant", 2250.0),
    ("D8080", "Comprehensive orthodontic treatment, adolescent", "Orthodontics", 5800.0),
]

# Epic-style category/lookup table. Codes are meaningless without it -- that is the lesson.
ZC_APPT_STATUS: list[tuple[int, str]] = [
    (1, "Scheduled"),
    (2, "Completed"),
    (3, "Canceled"),
    (4, "No Show"),
    (5, "Left Without Seen"),
    (6, "Rescheduled"),
]

# Weighted so the mix looks like a real dental schedule.
STATUS_WEIGHTS = [(1, 10), (2, 68), (3, 12), (4, 7), (5, 1), (6, 2)]

INSURANCE_PLANS: list[tuple[int, str, str, float]] = [
    (1, "Delta Dental PPO", "PPO", 0.50),
    (2, "Delta Dental Premier", "PPO", 0.55),
    (3, "Cigna DPPO", "PPO", 0.48),
    (4, "Aetna Dental PPO", "PPO", 0.45),
    (5, "MetLife PDP Plus", "PPO", 0.52),
    (6, "Guardian DentalGuard", "PPO", 0.47),
    (7, "United Concordia", "PPO", 0.44),
    (8, "Self Pay", "None", 0.00),
]

STATES = ["CA", "TX", "AZ", "NV", "CO", "FL", "OR", "WA", "MO", "TN"]
CITIES = [
    "Irvine", "Anaheim", "Riverside", "Austin", "Houston", "Phoenix", "Tucson",
    "Las Vegas", "Denver", "Tampa", "Portland", "Seattle", "Kansas City", "Nashville",
]
FIRST_NAMES = [
    "James", "Maria", "Robert", "Linda", "Michael", "Patricia", "David", "Jennifer",
    "Carlos", "Aisha", "Wei", "Priya", "Jose", "Sarah", "Daniel", "Emily", "Omar",
    "Fatima", "Hiroshi", "Ana", "Kevin", "Grace", "Tyler", "Nia", "Diego", "Chloe",
]
LAST_NAMES = [
    "Smith", "Johnson", "Garcia", "Nguyen", "Patel", "Kim", "Lopez", "Brown", "Davis",
    "Martinez", "Wilson", "Anderson", "Chen", "Okafor", "Rossi", "Hernandez", "Cohen",
    "Ali", "Silva", "Novak", "Fisher", "Reyes", "Tran", "Murphy", "Singh", "Walker",
]
PROVIDER_TYPES = [("DDS", "Dentist", 0.45), ("RDH", "Hygienist", 0.40), ("DDS", "Specialist", 0.15)]


# --------------------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------------------


def _weighted_choice(rng: random.Random, weighted: list[tuple]) -> object:
    """Pick the first element of a (value, weight) pair, weighted."""
    values = [w[0] for w in weighted]
    weights = [w[-1] for w in weighted]
    return rng.choices(values, weights=weights, k=1)[0]


def _write_csv(path: Path, header: list[str], rows: list[list]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"  {path.name:<28} {len(rows):>8,} rows")


def _rand_date(rng: random.Random, start: date, end: date) -> date:
    return start + timedelta(days=rng.randint(0, (end - start).days))


# --------------------------------------------------------------------------------------
# Generators, one per source table
# --------------------------------------------------------------------------------------


def gen_offices(rng: random.Random, n: int) -> list[list]:
    rows = []
    for i in range(1, n + 1):
        city = rng.choice(CITIES)
        rows.append([
            i,                                          # office_id
            f"{city} Dental Group #{i:03d}",            # office_name
            city,
            rng.choice(STATES),
            f"{rng.randint(10000, 99999)}",             # zip
            rng.choice(["West", "Southwest", "Central", "Southeast", "Northwest"]),
            rng.randint(4, 14),                         # operatory_count
            _rand_date(rng, date(2005, 1, 1), date(2024, 6, 30)).isoformat(),  # opened_date
        ])
    return rows


def gen_providers(rng: random.Random, n: int, n_offices: int) -> list[list]:
    rows = []
    for i in range(1, n + 1):
        credential, ptype, _weight = rng.choices(
            PROVIDER_TYPES, weights=[p[2] for p in PROVIDER_TYPES], k=1
        )[0]
        rows.append([
            i,                                          # provider_id
            rng.choice(FIRST_NAMES),
            rng.choice(LAST_NAMES),
            credential,
            ptype,                                      # provider_type
            rng.randint(1, n_offices),                  # primary_office_id
            f"{rng.randint(1000000000, 1999999999)}",   # npi
            _rand_date(rng, date(2010, 1, 1), date(2025, 12, 31)).isoformat(),  # hire_date
            rng.choice(["Active", "Active", "Active", "Inactive"]),             # status
        ])
    return rows


def gen_patients(rng: random.Random, n: int, n_offices: int) -> list[list]:
    rows = []
    for i in range(1, n + 1):
        birth = _rand_date(rng, date(1935, 1, 1), date(2020, 12, 31))
        created = _rand_date(rng, date(2018, 1, 1), date(2026, 6, 30))
        rows.append([
            i,                                          # pat_id
            rng.choice(FIRST_NAMES),
            rng.choice(LAST_NAMES),
            birth.isoformat(),                          # birth_date
            rng.choice(["F", "M", "U"]),                # sex_c
            f"{rng.randint(100, 9999)} {rng.choice(LAST_NAMES)} St",  # address_line
            rng.choice(CITIES),
            rng.choice(STATES),
            f"{rng.randint(10000, 99999)}",
            rng.randint(1, n_offices),                  # primary_office_id
            rng.choices([p[0] for p in INSURANCE_PLANS],
                        weights=[18, 14, 12, 12, 12, 10, 10, 12], k=1)[0],  # insurance_plan_id
            created.isoformat(),                        # created_at
            created.isoformat(),                        # updated_at
        ])
    return rows


def gen_patient_updates(rng: random.Random, patients: list[list], n_updates: int) -> list[list]:
    """Change history, so Week 3 can build a real Type 2 slowly changing dimension.

    Each row is a new version of the patient's mutable attributes at a point in time.
    """
    rows = []
    for _ in range(n_updates):
        p = rng.choice(patients)
        eff = _rand_date(rng, date(2023, 1, 1), date(2026, 8, 1))
        changed = rng.choice(["address", "insurance", "office"])
        address_line, city, state, zipc = p[5], p[6], p[7], p[8]
        office_id, plan_id = p[9], p[10]
        if changed == "address":
            address_line = f"{rng.randint(100, 9999)} {rng.choice(LAST_NAMES)} Ave"
            city, state = rng.choice(CITIES), rng.choice(STATES)
            zipc = f"{rng.randint(10000, 99999)}"
        elif changed == "insurance":
            plan_id = rng.choice([p2[0] for p2 in INSURANCE_PLANS])
        else:
            office_id = rng.randint(1, 40)
        rows.append([
            p[0], eff.isoformat(), changed,
            address_line, city, state, zipc, office_id, plan_id,
            datetime.combine(eff, datetime.min.time()).isoformat(sep=" "),  # updated_at
        ])
    rows.sort(key=lambda r: (r[0], r[1]))
    return rows


def gen_appointments(
    rng: random.Random,
    patients: list[list],
    n_providers: int,
    n_offices: int,
    start: date,
    end: date,
) -> list[list]:
    rows = []
    appt_id = 1
    for p in patients:
        # Patients vary a lot: some never return, some are on 6-month recall for years.
        n_appt = rng.choices(
            [0, 1, 2, 3, 4, 5, 6, 8, 10],
            weights=[8, 14, 18, 18, 14, 10, 8, 6, 4],
            k=1,
        )[0]
        for _ in range(n_appt):
            appt_date = _rand_date(rng, start, end)
            hour = rng.randint(7, 17)
            minute = rng.choice([0, 15, 30, 45])
            status_c = _weighted_choice(rng, STATUS_WEIGHTS)
            rows.append([
                appt_id,
                p[0],                                       # pat_id
                rng.randint(1, n_providers),                # provider_id
                p[9] if rng.random() < 0.85 else rng.randint(1, n_offices),  # office_id
                appt_date.isoformat(),
                f"{hour:02d}:{minute:02d}",                 # appt_time
                status_c,                                   # appt_status_c  <- needs decoding
                rng.choice([30, 30, 45, 60, 60, 90]),       # scheduled_minutes
                rng.choice(["Hygiene", "Restorative", "Exam", "Emergency", "Consult"]),
                # created_at: booked between 1 and 120 days before the appointment
                (appt_date - timedelta(days=rng.randint(1, 120))).isoformat(),
            ])
            appt_id += 1
    rows.sort(key=lambda r: r[4])
    return rows


def gen_encounter_procedures(
    rng: random.Random, appointments: list[list]
) -> list[list]:
    """Line-level procedures. One appointment -> many rows. This is where fan-out lives."""
    rows = []
    line_id = 1
    for a in appointments:
        if a[6] != 2:  # only Completed appointments produce procedures
            continue
        n_proc = rng.choices([1, 2, 3, 4, 5], weights=[30, 32, 20, 12, 6], k=1)[0]
        line_no = 1
        for _ in range(n_proc):
            code, _desc, _cat, base_fee = rng.choice(PROCEDURES)
            # Fees vary by office/contract; production is the billed amount.
            fee = round(base_fee * rng.uniform(0.88, 1.18), 2)
            rows.append([
                line_id,
                a[0],           # appointment_id
                line_no,        # line  <- Epic-style repeating line number
                code,           # cdt_code
                a[2],           # provider_id (treating)
                rng.choice(["", "3", "14", "19", "30", "8", "9"]),  # tooth_num, blank if N/A
                fee,            # production_amt
                a[4],           # service_date
            ])
            line_id += 1
            line_no += 1
    return rows


def gen_claims(
    rng: random.Random, appointments: list[list], enc_proc: list[list], patients: list[list]
) -> tuple[list[list], list[list], list[list]]:
    """Claims, claim lines, and payments.

    Note the grain shift: a claim is per appointment, but a claim *line* is per procedure,
    and a payment can be insurance or patient. Summing production off a claim-line join
    without collapsing first is the single most common revenue-reporting bug.
    """
    plan_by_patient = {p[0]: p[10] for p in patients}
    coins_by_plan = {p[0]: p[3] for p in INSURANCE_PLANS}
    appt_by_id = {a[0]: a for a in appointments}

    procs_by_appt: dict[int, list[list]] = {}
    for r in enc_proc:
        procs_by_appt.setdefault(r[1], []).append(r)

    claims, claim_lines, payments = [], [], []
    claim_id = 1
    claim_line_id = 1
    payment_id = 1

    for appt_id, lines in procs_by_appt.items():
        a = appt_by_id[appt_id]
        plan_id = plan_by_patient[a[1]]
        service_date = date.fromisoformat(a[4])
        submitted = service_date + timedelta(days=rng.randint(0, 10))

        is_self_pay = plan_id == 8
        status = "Self Pay" if is_self_pay else rng.choices(
            ["Paid", "Paid", "Paid", "Partially Paid", "Denied", "Pending"],
            weights=[45, 20, 15, 10, 5, 5], k=1)[0]

        total_billed = round(sum(line[6] for line in lines), 2)
        claims.append([
            claim_id, appt_id, a[1], plan_id,
            service_date.isoformat(), submitted.isoformat(), status, total_billed,
        ])

        # Accumulate this claim's own totals as we go. Re-scanning the full claim_lines
        # list per claim would make this O(n^2) -- the kind of thing that looks fine on
        # 100 test rows and hangs on a real volume.
        claim_ins_total = 0.0
        claim_pat_total = 0.0

        for line in lines:
            billed = line[6]
            coins = 0.0 if is_self_pay else coins_by_plan[plan_id]
            # Contractual adjustment: the write-off to the plan's allowed amount.
            allowed = round(billed * rng.uniform(0.62, 0.95), 2) if not is_self_pay else billed
            adjustment = round(billed - allowed, 2)
            ins_portion = round(allowed * coins, 2)
            pat_portion = round(allowed - ins_portion, 2)
            claim_lines.append([
                claim_line_id, claim_id, line[0], line[3],
                billed, allowed, adjustment, ins_portion, pat_portion,
            ])
            claim_ins_total += ins_portion
            claim_pat_total += pat_portion
            claim_line_id += 1

        if status in ("Paid", "Partially Paid", "Self Pay"):
            paid_ratio = 1.0 if status in ("Paid", "Self Pay") else rng.uniform(0.3, 0.8)
            ins_total = round(claim_ins_total * paid_ratio, 2)
            pat_total = round(claim_pat_total * paid_ratio, 2)
            if ins_total > 0:
                payments.append([
                    payment_id, claim_id, a[1], "Insurance", ins_total,
                    (submitted + timedelta(days=rng.randint(7, 60))).isoformat(),
                    rng.choice(["EFT", "Check"]),
                ])
                payment_id += 1
            if pat_total > 0:
                payments.append([
                    payment_id, claim_id, a[1], "Patient", pat_total,
                    (service_date + timedelta(days=rng.randint(0, 90))).isoformat(),
                    rng.choice(["Card", "Cash", "Check", "Financing"]),
                ])
                payment_id += 1

        claim_id += 1

    return claims, claim_lines, payments


# --------------------------------------------------------------------------------------
# Dirt injection -- the point of Week 8
# --------------------------------------------------------------------------------------


def inject_dirt(rng: random.Random, tables: dict[str, list[list]]) -> list[str]:
    """Introduce realistic defects. Returns a human-readable list of what was broken.

    Do not read this list before Week 8's exercise -- find them with rules first, then
    check your answers. Finding defects you were not told about is the actual skill.
    """
    notes: list[str] = []

    appts = tables["appointments"]
    procs = tables["encounter_procedures"]
    pats = tables["patients"]

    # 1. Exact duplicate appointment rows (a source system re-sent a batch).
    dupes = rng.sample(appts, k=min(25, len(appts)))
    appts.extend([row[:] for row in dupes])
    notes.append(f"{len(dupes)} exact duplicate rows in appointments (re-sent batch)")

    # 2. An appointment status code that is not in zc_appt_status.
    for row in rng.sample(appts, k=min(8, len(appts))):
        row[6] = 99
    notes.append("8 appointments with appt_status_c = 99 (orphan code, not in zc_appt_status)")

    # 3. Null provider on some appointments (referential integrity gap).
    for row in rng.sample(appts, k=min(30, len(appts))):
        row[2] = ""
    notes.append("30 appointments with a missing provider_id")

    # 4. Negative production amounts (a reversal posted as a charge).
    for row in rng.sample(procs, k=min(15, len(procs))):
        row[6] = -abs(row[6])
    notes.append("15 encounter_procedures rows with negative production_amt")

    # 5. An impossible service date in the future.
    for row in rng.sample(procs, k=min(5, len(procs))):
        row[7] = "2099-12-31"
    notes.append("5 encounter_procedures rows dated 2099-12-31")

    # 6. Missing birth dates.
    for row in rng.sample(pats, k=min(40, len(pats))):
        row[3] = ""
    notes.append("40 patients with a missing birth_date")

    # 7. Orphan foreign key: procedures pointing at an appointment that does not exist.
    if procs:
        max_appt = max(a[0] for a in appts)
        for row in rng.sample(procs, k=min(10, len(procs))):
            row[1] = max_appt + 10_000
        notes.append("10 encounter_procedures rows referencing a nonexistent appointment_id")

    # 8. Whitespace and casing inconsistency in a text field used for grouping.
    for row in rng.sample(appts, k=min(50, len(appts))):
        row[8] = f"  {row[8].upper()} "
    notes.append("50 appointments with untrimmed/uppercased visit_type")

    return notes


# --------------------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------------------


def generate(
    out: Path,
    n_patients: int = 5000,
    n_offices: int = 40,
    n_providers: int = 120,
    seed: int = 42,
    dirty: bool = True,
    start: date = date(2023, 1, 1),
    end: date = date(2026, 8, 31),
) -> dict[str, list[list]]:
    rng = random.Random(seed)

    print(f"Generating synthetic dental data (seed={seed}) -> {out}")

    offices = gen_offices(rng, n_offices)
    providers = gen_providers(rng, n_providers, n_offices)
    patients = gen_patients(rng, n_patients, n_offices)
    patient_updates = gen_patient_updates(rng, patients, n_updates=max(1, n_patients // 3))
    appointments = gen_appointments(rng, patients, n_providers, n_offices, start, end)
    enc_proc = gen_encounter_procedures(rng, appointments)
    claims, claim_lines, payments = gen_claims(rng, appointments, enc_proc, patients)

    tables: dict[str, list[list]] = {
        "offices": offices,
        "providers": providers,
        "patients": patients,
        "patient_updates": patient_updates,
        "appointments": appointments,
        "encounter_procedures": enc_proc,
        "claims": claims,
        "claim_lines": claim_lines,
        "payments": payments,
    }

    notes: list[str] = []
    if dirty:
        notes = inject_dirt(rng, tables)

    headers = {
        "offices": ["office_id", "office_name", "city", "state", "zip", "region",
                    "operatory_count", "opened_date"],
        "providers": ["provider_id", "first_name", "last_name", "credential", "provider_type",
                      "primary_office_id", "npi", "hire_date", "status"],
        "patients": ["pat_id", "first_name", "last_name", "birth_date", "sex_c", "address_line",
                     "city", "state", "zip", "primary_office_id", "insurance_plan_id",
                     "created_at", "updated_at"],
        "patient_updates": ["pat_id", "effective_date", "changed_attribute", "address_line",
                            "city", "state", "zip", "primary_office_id", "insurance_plan_id",
                            "updated_at"],
        "appointments": ["appointment_id", "pat_id", "provider_id", "office_id",
                         "appointment_date", "appointment_time", "appt_status_c",
                         "scheduled_minutes", "visit_type", "created_at"],
        "encounter_procedures": ["encounter_procedure_id", "appointment_id", "line", "cdt_code",
                                 "provider_id", "tooth_num", "production_amt", "service_date"],
        "claims": ["claim_id", "appointment_id", "pat_id", "insurance_plan_id", "service_date",
                   "submitted_date", "claim_status", "total_billed_amt"],
        "claim_lines": ["claim_line_id", "claim_id", "encounter_procedure_id", "cdt_code",
                        "billed_amt", "allowed_amt", "adjustment_amt", "insurance_portion_amt",
                        "patient_portion_amt"],
        "payments": ["payment_id", "claim_id", "pat_id", "payment_source", "payment_amt",
                     "payment_date", "payment_method"],
    }

    out.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        _write_csv(out / f"{name}.csv", headers[name], rows)

    # Reference / lookup tables -- the Epic "ZC_" pattern.
    _write_csv(out / "zc_appt_status.csv", ["appt_status_c", "appt_status_name"],
               [list(r) for r in ZC_APPT_STATUS])
    _write_csv(out / "procedure_catalog.csv",
               ["cdt_code", "description", "category", "base_fee"],
               [list(r) for r in PROCEDURES])
    _write_csv(out / "insurance_plans.csv",
               ["insurance_plan_id", "plan_name", "plan_type", "coinsurance_rate"],
               [list(r) for r in INSURANCE_PLANS])

    if notes:
        (out / "_INJECTED_DEFECTS.md").write_text(
            "# Injected defects (spoilers for Week 8)\n\n"
            "Try to find these with validation rules before you read the list.\n\n"
            + "\n".join(f"- {n}" for n in notes) + "\n",
            encoding="utf-8",
        )
        print(f"\n  Injected {len(notes)} defect classes "
              f"(see {out / '_INJECTED_DEFECTS.md'} -- spoilers)")

    print("\nDone.")
    return tables


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=Path("data/raw"))
    ap.add_argument("--patients", type=int, default=5000)
    ap.add_argument("--offices", type=int, default=40)
    ap.add_argument("--providers", type=int, default=120)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--clean", action="store_true",
                    help="Skip defect injection (produces a pristine dataset)")
    args = ap.parse_args()

    generate(
        out=args.out,
        n_patients=args.patients,
        n_offices=args.offices,
        n_providers=args.providers,
        seed=args.seed,
        dirty=not args.clean,
    )


if __name__ == "__main__":
    main()
