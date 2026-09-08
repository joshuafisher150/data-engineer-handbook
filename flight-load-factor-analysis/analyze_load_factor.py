#!/usr/bin/env python3
"""Rank carrier/route combinations by load factor and open (non-rev) seats.

Reads every CSV under data/raw/ (BTS T-100 Segment exports), aggregates by
carrier + route (+ whatever --group-by adds), and writes two ranked views to
output/:

  lowest_load_factor.csv  - emptiest routes by passengers/seats
  most_empty_seats.csv    - routes with the most unsold seats per departure

See README.md for where the raw data comes from and what "non-rev seats"
means here (T-100 doesn't split revenue vs. non-revenue passengers, so
seats - passengers is used as a proxy for seats a standby/non-rev rider
could have taken).
"""
import argparse
import glob
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
RAW_DIR = HERE / "data" / "raw"
OUT_DIR = HERE / "output"

# canonical column -> acceptable header aliases (case-insensitive)
COLUMN_ALIASES = {
    "year": ["YEAR"],
    "month": ["MONTH"],
    "carrier": ["UNIQUE_CARRIER", "CARRIER", "OP_UNIQUE_CARRIER"],
    "carrier_name": ["CARRIER_NAME", "UNIQUE_CARRIER_NAME"],
    "origin": ["ORIGIN"],
    "dest": ["DEST"],
    "aircraft_type": ["AIRCRAFT_TYPE", "AIRCRAFT_TYPE_NAME"],
    "departures_performed": ["DEPARTURES_PERFORMED"],
    "seats": ["SEATS"],
    "passengers": ["PASSENGERS"],
    "distance": ["DISTANCE"],
}

REQUIRED = ["carrier", "origin", "dest", "departures_performed", "seats", "passengers"]


def load_raw(raw_dir: Path) -> pd.DataFrame:
    files = sorted(glob.glob(str(raw_dir / "**" / "*.csv"), recursive=True))
    if not files:
        raise SystemExit(
            f"No CSV files found under {raw_dir}. Run download_data.py first "
            "(see README.md) or drop a T-100 Segment CSV in there by hand."
        )

    frames = []
    for f in files:
        df = pd.read_csv(f, low_memory=False)
        df.columns = [c.strip() for c in df.columns]
        upper_lookup = {c.upper(): c for c in df.columns}

        rename = {}
        for canonical, aliases in COLUMN_ALIASES.items():
            for alias in aliases:
                if alias in upper_lookup:
                    rename[upper_lookup[alias]] = canonical
                    break
        df = df.rename(columns=rename)

        missing = [c for c in REQUIRED if c not in df.columns]
        if missing:
            print(f"Skipping {f}: missing required columns {missing}")
            continue
        frames.append(df)

    if not frames:
        raise SystemExit("None of the CSVs under data/raw/ had the expected T-100 columns.")

    return pd.concat(frames, ignore_index=True, sort=False)


def analyze(df: pd.DataFrame, group_by: list[str], min_departures: int) -> pd.DataFrame:
    keep = [c for c in group_by if c in df.columns]
    missing = set(group_by) - set(keep)
    if missing:
        print(f"Ignoring unknown --group-by columns: {sorted(missing)}")

    agg = (
        df.groupby(keep, dropna=False)[["departures_performed", "seats", "passengers"]]
        .sum()
        .reset_index()
    )

    agg = agg[(agg["departures_performed"] >= min_departures) & (agg["seats"] > 0)]

    agg["load_factor"] = agg["passengers"] / agg["seats"]
    agg["empty_seats"] = agg["seats"] - agg["passengers"]
    agg["empty_seats_per_departure"] = agg["empty_seats"] / agg["departures_performed"]
    agg["seats_per_departure"] = agg["seats"] / agg["departures_performed"]

    return agg


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--raw-dir", default=str(RAW_DIR), help="Directory of T-100 CSVs (default: data/raw)")
    parser.add_argument("--out-dir", default=str(OUT_DIR), help="Where to write ranked CSVs (default: output)")
    parser.add_argument(
        "--group-by",
        default="carrier,origin,dest",
        help="Comma-separated columns to aggregate by. Available: "
        + ",".join(COLUMN_ALIASES.keys())
        + " (default: carrier,origin,dest)",
    )
    parser.add_argument(
        "--min-departures",
        type=int,
        default=5,
        help="Drop groups with fewer total departures than this (avoids noisy tiny samples). Default: 5",
    )
    parser.add_argument("--top", type=int, default=25, help="Rows to print/save per ranking (default: 25)")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    group_by = [c.strip() for c in args.group_by.split(",") if c.strip()]

    df = load_raw(raw_dir)
    agg = analyze(df, group_by, args.min_departures)

    lowest_lf = agg.sort_values("load_factor", ascending=True).head(args.top)
    most_empty = agg.sort_values("empty_seats_per_departure", ascending=False).head(args.top)

    lowest_lf.to_csv(out_dir / "lowest_load_factor.csv", index=False)
    most_empty.to_csv(out_dir / "most_empty_seats.csv", index=False)

    pd.set_option("display.width", 120)
    print(f"\n{len(agg)} route groups after filtering (min_departures={args.min_departures})\n")
    print(f"=== Lowest load factor (top {args.top}) ===")
    print(lowest_lf.to_string(index=False))
    print(f"\n=== Most empty (non-rev-available) seats per departure (top {args.top}) ===")
    print(most_empty.to_string(index=False))
    print(f"\nWrote {out_dir / 'lowest_load_factor.csv'} and {out_dir / 'most_empty_seats.csv'}")


if __name__ == "__main__":
    main()
