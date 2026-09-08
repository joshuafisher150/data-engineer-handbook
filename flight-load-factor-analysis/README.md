# Flight Load Factor Analysis

Goal: use DOT/BTS air traffic data to find which flights run the emptiest —
i.e. lowest load factor and highest number of open (non-revenue-eligible)
seats — as a proxy for where standby/non-rev seats are most likely to be
available.

## Data source

The Bureau of Transportation Statistics (part of DOT) publishes this via
**TranStats**: https://www.transtats.bts.gov/

The relevant table is **T-100 Segment data** (Form 41 Traffic, "Air Carrier
Statistics"):

- Domestic: *T-100 Domestic Segment (U.S. Carriers)*
- International: *T-100 International Segment (All Carriers)*

Navigate: TranStats homepage → **Aviation** → **Airline Origin and
Destination Survey / Air Carrier Statistics (Form 41 Traffic)** → pick the
Domestic or International Segment table → "Download" tool.

### Important grain caveat

DOT does **not** publish seat counts per specific flight number/tail/date —
that level of detail is commercially sensitive and not part of any public
BTS release. T-100 Segment data is reported monthly, aggregated by:

```
carrier x origin airport x destination airport x aircraft type x month
```

So "which flights have the lowest load factor" in practice means "which
carrier/route/aircraft combinations run the emptiest, on average, in a given
month" — not an individual 6:45am flight on a specific day. This is still
exactly what you want for finding routes with the most consistently
available non-rev seats.

T-100 also does not separate revenue vs. non-revenue passengers, so
`SEATS - PASSENGERS` (all reported passengers) is used as a proxy for
**seats not sold to revenue passengers** — the pool a non-rev/standby seat
would come from. It slightly overstates true non-rev availability since a
few of those "empty" seats represent misconnects/no-shows already logged
as passengers, but it's the best public approximation.

### Fields to select when downloading

When using the TranStats field picker, check at least:

- `YEAR`, `MONTH`
- `UNIQUE_CARRIER`, `CARRIER_NAME`
- `ORIGIN`, `ORIGIN_CITY_NAME`
- `DEST`, `DEST_CITY_NAME`
- `AIRCRAFT_TYPE` (optional, adds granularity)
- `DEPARTURES_PERFORMED`
- `SEATS`
- `PASSENGERS`
- `DISTANCE`

## Downloading the raw data

**This sandboxed session cannot reach `transtats.bts.gov` / `bts.gov` /
`transportation.gov`** — outbound access to those hosts is blocked by this
environment's network egress policy (confirmed via the proxy status
endpoint, not a transient failure). So the download has to happen outside
this session. Two options:

1. **Manual (recommended):** open the TranStats download tool in your own
   browser, select the fields above, choose the year/month range, and click
   Download. TranStats zips the CSV for you.
2. **Scripted, once you have a URL:** after clicking Download in your
   browser, your browser's network tab will show the actual file request
   (a `DownLoad_Table.asp?...` or similar URL). Copy that URL and run:

   ```bash
   python3 download_data.py --url "<url you copied>" --out data/raw/t100_segment.zip
   ```

   `download_data.py` also accepts a local file you already downloaded by
   hand:

   ```bash
   python3 download_data.py --file ~/Downloads/T_T100_SEGMENT_ALL_CARRIER.zip
   ```

   Either way it lands in `data/raw/` and gets unzipped automatically.

Raw data files are git-ignored (`data/`) — they're large and not something
to commit.

## Running the analysis

```bash
pip install -r requirements.txt
python3 analyze_load_factor.py
```

This reads every CSV under `data/raw/`, computes per row:

- `load_factor = PASSENGERS / SEATS`
- `empty_seats = SEATS - PASSENGERS`
- `empty_seats_per_departure = empty_seats / DEPARTURES_PERFORMED`

then aggregates by carrier + origin + destination (+ aircraft type, if
present) and writes two ranked CSVs to `output/`:

- `lowest_load_factor.csv` — routes sorted ascending by load factor
- `most_empty_seats.csv` — routes sorted descending by average empty seats
  per departure (the "most non-rev seats available" view)

Use `--group-by` to change the aggregation grain (e.g. add `year,month` to
see seasonality, or `aircraft_type` to see it by equipment), and `--top` to
change how many rows print/save. Run `python3 analyze_load_factor.py --help`
for all options.
