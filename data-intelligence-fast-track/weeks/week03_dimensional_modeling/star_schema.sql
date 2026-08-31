-- =====================================================================================
-- Week 3: a dental star schema.
--
-- PostgreSQL syntax (matches docker-compose). Translation notes for SQL Server are
-- inline, since that is the target stack -- being able to move between them is useful.
--
-- Read this, then rebuild it yourself from your own design. Copying it teaches nothing;
-- defending each choice is the exercise.
-- =====================================================================================

DROP SCHEMA IF EXISTS gold CASCADE;
CREATE SCHEMA gold;

-- -------------------------------------------------------------------------------------
-- DIM_DATE
--
-- Every warehouse has one. It turns date logic into joins and gives you one place to
-- encode YOUR organization's fiscal calendar and office-open rules.
--
-- The key is a smart integer (20260315) rather than a sequence. This is the one accepted
-- exception to "surrogate keys are meaningless" -- it makes partitioning and eyeballing
-- a fact table vastly easier, and a date's identity genuinely never changes.
-- -------------------------------------------------------------------------------------
CREATE TABLE gold.dim_date (
    date_key           INTEGER      PRIMARY KEY,   -- 20260315
    full_date          DATE         NOT NULL UNIQUE,
    day_of_week        SMALLINT     NOT NULL,
    day_name           VARCHAR(10)  NOT NULL,
    day_of_month       SMALLINT     NOT NULL,
    week_of_year       SMALLINT     NOT NULL,
    month_number       SMALLINT     NOT NULL,
    month_name         VARCHAR(10)  NOT NULL,
    quarter_number     SMALLINT     NOT NULL,
    year_number        SMALLINT     NOT NULL,
    year_month         INTEGER      NOT NULL,      -- 202603, for easy grouping
    is_weekend         BOOLEAN      NOT NULL,
    is_holiday         BOOLEAN      NOT NULL DEFAULT FALSE,
    fiscal_year        SMALLINT,                   -- your org's calendar, not the world's
    fiscal_quarter     SMALLINT,
    fiscal_period      SMALLINT
);

-- Populate 2015-2035 in one statement. Do this once, forget about it.
INSERT INTO gold.dim_date
SELECT
    CAST(TO_CHAR(d, 'YYYYMMDD') AS INTEGER),
    d::DATE,
    EXTRACT(ISODOW FROM d),
    TRIM(TO_CHAR(d, 'Day')),
    EXTRACT(DAY FROM d),
    EXTRACT(WEEK FROM d),
    EXTRACT(MONTH FROM d),
    TRIM(TO_CHAR(d, 'Month')),
    EXTRACT(QUARTER FROM d),
    EXTRACT(YEAR FROM d),
    CAST(TO_CHAR(d, 'YYYYMM') AS INTEGER),
    EXTRACT(ISODOW FROM d) IN (6, 7),
    FALSE,
    EXTRACT(YEAR FROM d),
    EXTRACT(QUARTER FROM d),
    EXTRACT(MONTH FROM d)
FROM GENERATE_SERIES('2015-01-01'::DATE, '2035-12-31'::DATE, '1 day') AS d;

-- SQL Server: no GENERATE_SERIES; use a recursive CTE or a numbers table.


-- -------------------------------------------------------------------------------------
-- DIM_PATIENT  --  Type 2 slowly changing dimension
--
-- The three columns that make it Type 2:
--     effective_date / end_date  -- the validity window
--     is_current                 -- the "as is" shortcut
--
-- patient_key identifies a VERSION of the patient. pat_id identifies the PERSON across
-- all versions. That pair is exactly Caboodle's _Key / DurableKey.
--
-- end_date uses 9999-12-31 rather than NULL so that BETWEEN range queries work without
-- special-casing. Some shops prefer NULL; either is defensible, pick one and be
-- consistent across every dimension.
-- -------------------------------------------------------------------------------------
CREATE TABLE gold.dim_patient (
    patient_key        BIGSERIAL    PRIMARY KEY,   -- surrogate: identifies a VERSION
    pat_id             INTEGER      NOT NULL,      -- business key: identifies the PERSON
    first_name         VARCHAR(60),
    last_name          VARCHAR(60),
    birth_date         DATE,                       -- Type 0: never changes
    sex_code           VARCHAR(1),
    -- Type 2 tracked attributes: a change to any of these opens a new row.
    address_line       VARCHAR(120),
    city               VARCHAR(60),
    state              VARCHAR(2),
    zip                VARCHAR(10),
    primary_office_id  INTEGER,
    insurance_plan_id  INTEGER,
    -- SCD2 bookkeeping
    effective_date     DATE         NOT NULL,
    end_date           DATE         NOT NULL DEFAULT '9999-12-31',
    is_current         BOOLEAN      NOT NULL DEFAULT TRUE,
    -- Lineage: which load wrote this row, and when. You will thank yourself at 3am.
    source_system      VARCHAR(30)  NOT NULL DEFAULT 'clarity',
    load_run_id        BIGINT,
    row_hash           CHAR(64),                   -- for cheap change detection
    inserted_at        TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Exactly one current row per patient. This constraint catches a broken SCD2 loader
-- immediately instead of six months later. Worth having.
CREATE UNIQUE INDEX ux_dim_patient_current
    ON gold.dim_patient (pat_id) WHERE is_current;

CREATE INDEX ix_dim_patient_bk ON gold.dim_patient (pat_id, effective_date);

-- The unknown member. Facts that cannot resolve a patient point here instead of being
-- dropped (which loses data) or nulled (which breaks inner joins). Row counts still
-- reconcile and the problem stays VISIBLE in reporting -- that is the whole point.
INSERT INTO gold.dim_patient
    (patient_key, pat_id, first_name, last_name, effective_date, end_date, is_current)
VALUES (-1, -1, 'Unknown', 'Unknown', '1900-01-01', '9999-12-31', TRUE);


-- -------------------------------------------------------------------------------------
-- DIM_PROVIDER  --  also Type 2 (providers change office and status)
-- -------------------------------------------------------------------------------------
CREATE TABLE gold.dim_provider (
    provider_key       BIGSERIAL    PRIMARY KEY,
    provider_id        INTEGER      NOT NULL,
    first_name         VARCHAR(60),
    last_name          VARCHAR(60),
    credential         VARCHAR(10),                -- DDS, RDH
    provider_type      VARCHAR(30),                -- Dentist, Hygienist, Specialist
    npi                VARCHAR(10),
    primary_office_id  INTEGER,
    status             VARCHAR(20),
    hire_date          DATE,
    effective_date     DATE         NOT NULL,
    end_date           DATE         NOT NULL DEFAULT '9999-12-31',
    is_current         BOOLEAN      NOT NULL DEFAULT TRUE
);
CREATE UNIQUE INDEX ux_dim_provider_current
    ON gold.dim_provider (provider_id) WHERE is_current;

INSERT INTO gold.dim_provider
    (provider_key, provider_id, last_name, effective_date, is_current)
VALUES (-1, -1, 'Unknown', '1900-01-01', TRUE);


-- -------------------------------------------------------------------------------------
-- DIM_OFFICE  --  Type 1. An office's city being corrected is a fix, not history.
-- -------------------------------------------------------------------------------------
CREATE TABLE gold.dim_office (
    office_key         BIGSERIAL    PRIMARY KEY,
    office_id          INTEGER      NOT NULL UNIQUE,
    office_name        VARCHAR(120),
    city               VARCHAR(60),
    state              VARCHAR(2),
    zip                VARCHAR(10),
    region             VARCHAR(30),
    operatory_count    SMALLINT,
    opened_date        DATE,
    updated_at         TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO gold.dim_office (office_key, office_id, office_name)
VALUES (-1, -1, 'Unknown');


-- -------------------------------------------------------------------------------------
-- DIM_PROCEDURE  --  the CDT code dimension, with its hierarchy
-- -------------------------------------------------------------------------------------
CREATE TABLE gold.dim_procedure (
    procedure_key      BIGSERIAL    PRIMARY KEY,
    cdt_code           VARCHAR(8)   NOT NULL UNIQUE,
    description        VARCHAR(200),
    category           VARCHAR(40),   -- Diagnostic, Preventive, Restorative, ...
    is_preventive      BOOLEAN,
    is_hygiene         BOOLEAN,
    base_fee           NUMERIC(10,2)
);
INSERT INTO gold.dim_procedure (procedure_key, cdt_code, description)
VALUES (-1, 'UNK', 'Unknown');


CREATE TABLE gold.dim_insurance_plan (
    insurance_plan_key BIGSERIAL    PRIMARY KEY,
    insurance_plan_id  INTEGER      NOT NULL UNIQUE,
    plan_name          VARCHAR(80),
    plan_type          VARCHAR(20),   -- PPO, HMO, None
    coinsurance_rate   NUMERIC(5,4)
);
INSERT INTO gold.dim_insurance_plan (insurance_plan_key, insurance_plan_id, plan_name)
VALUES (-1, -1, 'Unknown');


-- =====================================================================================
-- FACTS
-- =====================================================================================

-- -------------------------------------------------------------------------------------
-- FACT_APPOINTMENT
-- GRAIN: one row per appointment.
--
-- Write the grain down. In the table comment, in the docs, in the ticket. Every
-- argument about whether a number is right traces back to a grain misunderstanding.
--
-- Note appointment_id is kept as a "degenerate dimension" -- a business key that lives
-- on the fact with no dimension table of its own, because there is nothing to describe
-- about an appointment beyond what the other dimensions already say.
-- -------------------------------------------------------------------------------------
CREATE TABLE gold.fact_appointment (
    appointment_key    BIGSERIAL    PRIMARY KEY,
    appointment_id     INTEGER      NOT NULL UNIQUE,  -- degenerate dimension
    date_key           INTEGER      NOT NULL REFERENCES gold.dim_date(date_key),
    patient_key        BIGINT       NOT NULL REFERENCES gold.dim_patient(patient_key),
    provider_key       BIGINT       NOT NULL REFERENCES gold.dim_provider(provider_key),
    office_key         BIGINT       NOT NULL REFERENCES gold.dim_office(office_key),
    -- Measures
    scheduled_minutes  SMALLINT,
    appt_status_name   VARCHAR(30),    -- decoded from appt_status_c via the ZC_ lookup
    visit_type         VARCHAR(30),
    is_completed       SMALLINT NOT NULL DEFAULT 0,   -- 0/1 additive flags let you SUM()
    is_no_show         SMALLINT NOT NULL DEFAULT 0,   -- instead of COUNT(CASE WHEN...)
    is_cancelled       SMALLINT NOT NULL DEFAULT 0,
    days_booked_ahead  SMALLINT,       -- a strong no-show predictor; precompute it
    -- Lineage
    load_run_id        BIGINT,
    inserted_at        TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_fact_appt_date  ON gold.fact_appointment (date_key);
CREATE INDEX ix_fact_appt_pat   ON gold.fact_appointment (patient_key);
CREATE INDEX ix_fact_appt_off   ON gold.fact_appointment (office_key);


-- -------------------------------------------------------------------------------------
-- FACT_PROCEDURE
-- GRAIN: one row per procedure line per appointment.
--
-- A DIFFERENT grain from fact_appointment. This is why you never join them and then
-- sum -- you would multiply every appointment measure by its procedure count. Aggregate
-- to a common grain first, or query them separately and combine on the dimensions.
-- -------------------------------------------------------------------------------------
CREATE TABLE gold.fact_procedure (
    procedure_fact_key BIGSERIAL    PRIMARY KEY,
    appointment_id     INTEGER      NOT NULL,
    line_number        SMALLINT     NOT NULL,
    date_key           INTEGER      NOT NULL REFERENCES gold.dim_date(date_key),
    patient_key        BIGINT       NOT NULL REFERENCES gold.dim_patient(patient_key),
    provider_key       BIGINT       NOT NULL REFERENCES gold.dim_provider(provider_key),
    office_key         BIGINT       NOT NULL REFERENCES gold.dim_office(office_key),
    procedure_key      BIGINT       NOT NULL REFERENCES gold.dim_procedure(procedure_key),
    insurance_plan_key BIGINT       REFERENCES gold.dim_insurance_plan(insurance_plan_key),
    tooth_number       VARCHAR(4),
    -- Measures. All fully additive -- that is what makes this table useful.
    production_amt     NUMERIC(12,2) NOT NULL DEFAULT 0,  -- billed
    allowed_amt        NUMERIC(12,2),                     -- contracted
    adjustment_amt     NUMERIC(12,2),                     -- the write-off
    insurance_portion  NUMERIC(12,2),
    patient_portion    NUMERIC(12,2),
    procedure_count    SMALLINT     NOT NULL DEFAULT 1,   -- always 1; makes SUM work
    load_run_id        BIGINT,
    inserted_at        TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (appointment_id, line_number)   -- the natural key; makes the load idempotent
);
CREATE INDEX ix_fact_proc_date ON gold.fact_procedure (date_key);
CREATE INDEX ix_fact_proc_proc ON gold.fact_procedure (procedure_key);


-- -------------------------------------------------------------------------------------
-- FACT_PAYMENT
-- GRAIN: one row per payment transaction.
--
-- Deliberately separate from fact_procedure, because collections happen on a DIFFERENT
-- DATE than production. Modeling them in one table forces you to pick one date and
-- guarantees somebody's report is wrong. "Production and collections are different
-- facts at different grains with different dates" is a good sentence to be able to say.
-- -------------------------------------------------------------------------------------
CREATE TABLE gold.fact_payment (
    payment_key        BIGSERIAL    PRIMARY KEY,
    payment_id         INTEGER      NOT NULL UNIQUE,
    date_key           INTEGER      NOT NULL REFERENCES gold.dim_date(date_key),
    patient_key        BIGINT       NOT NULL REFERENCES gold.dim_patient(patient_key),
    office_key         BIGINT       NOT NULL REFERENCES gold.dim_office(office_key),
    insurance_plan_key BIGINT       REFERENCES gold.dim_insurance_plan(insurance_plan_key),
    payment_source     VARCHAR(20),   -- Insurance | Patient
    payment_method     VARCHAR(20),
    payment_amt        NUMERIC(12,2) NOT NULL,
    load_run_id        BIGINT,
    inserted_at        TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- -------------------------------------------------------------------------------------
-- ETL_RUN_LOG -- observability, not decoration.
--
-- This is what lets you answer "did last night's load run, and was it normal?" without
-- reading logs. Row counts per run are also the input to Week 8's anomaly detection.
-- -------------------------------------------------------------------------------------
CREATE TABLE gold.etl_run_log (
    load_run_id        BIGSERIAL    PRIMARY KEY,
    pipeline_name      VARCHAR(80)  NOT NULL,
    target_table       VARCHAR(80)  NOT NULL,
    started_at         TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at        TIMESTAMP,
    status             VARCHAR(20)  NOT NULL DEFAULT 'RUNNING',  -- RUNNING|SUCCESS|FAILED
    rows_read          BIGINT,
    rows_inserted      BIGINT,
    rows_updated       BIGINT,
    rows_rejected      BIGINT,
    watermark_from     TIMESTAMP,
    watermark_to       TIMESTAMP,
    error_message      TEXT
);


-- =====================================================================================
-- Sanity queries. Run these after every load -- they are your first line of defense.
-- =====================================================================================

-- 1. Exactly one current row per patient. Any result here means the SCD2 loader is broken.
-- SELECT pat_id, COUNT(*) FROM gold.dim_patient WHERE is_current
-- GROUP BY pat_id HAVING COUNT(*) > 1;

-- 2. No overlapping SCD2 validity windows for the same patient.
-- SELECT a.pat_id FROM gold.dim_patient a JOIN gold.dim_patient b
--   ON a.pat_id = b.pat_id AND a.patient_key <> b.patient_key
--  AND a.effective_date <= b.end_date AND b.effective_date <= a.end_date;

-- 3. How many facts failed to resolve a dimension? A rising number means a source change.
-- SELECT COUNT(*) FROM gold.fact_procedure WHERE patient_key = -1;

-- 4. Production reconciles between the fact and the source.
-- SELECT SUM(production_amt) FROM gold.fact_procedure WHERE date_key = 20260315;
