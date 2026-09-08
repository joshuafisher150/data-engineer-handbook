#!/usr/bin/env python3
"""Fetch a DOT/BTS TranStats T-100 segment export into data/raw/.

TranStats (transtats.bts.gov) doesn't have a stable, documented REST API for
generating exports - the download URL is produced by the site's own field
picker after you choose a table/fields/date range in a browser. This script
does not guess that URL; you supply it (or a file you already saved by hand)
and this just handles the fetch + unzip + storage into data/raw/.

Usage:
    python3 download_data.py --url "<url copied from your browser>"
    python3 download_data.py --file ~/Downloads/T_T100_SEGMENT_ALL_CARRIER.zip
"""
import argparse
import sys
import zipfile
from pathlib import Path

RAW_DIR = Path(__file__).parent / "data" / "raw"


def fetch_url(url: str, out_path: Path) -> Path:
    import requests

    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with requests.get(url, stream=True, timeout=60) as resp:
            resp.raise_for_status()
            with open(out_path, "wb") as f:
                for chunk in resp.iter_content(chunk_size=1 << 20):
                    f.write(chunk)
    except requests.exceptions.RequestException as exc:
        sys.exit(
            f"Download failed: {exc}\n"
            "If this is a connection/DNS error, this environment likely can't "
            "reach transtats.bts.gov - see README.md for the manual download "
            "path, then re-run with --file instead of --url."
        )
    return out_path


def extract_if_zip(path: Path) -> list[Path]:
    if path.suffix.lower() != ".zip":
        return [path]
    extracted = []
    with zipfile.ZipFile(path) as zf:
        for name in zf.namelist():
            if name.lower().endswith(".csv"):
                zf.extract(name, RAW_DIR)
                extracted.append(RAW_DIR / name)
    return extracted or [path]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--url", help="Direct download URL copied from the TranStats site")
    src.add_argument("--file", help="Path to a zip/csv you already downloaded by hand")
    parser.add_argument(
        "--out",
        default=None,
        help="Where to save the downloaded file (default: data/raw/<name from url>)",
    )
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    if args.url:
        out_path = Path(args.out) if args.out else RAW_DIR / args.url.split("/")[-1].split("?")[0]
        if not out_path.suffix:
            out_path = out_path.with_suffix(".zip")
        downloaded = fetch_url(args.url, out_path)
    else:
        downloaded = Path(args.file).expanduser().resolve()
        if not downloaded.exists():
            sys.exit(f"No such file: {downloaded}")
        if args.out:
            dest = Path(args.out)
        else:
            dest = RAW_DIR / downloaded.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if downloaded != dest:
            dest.write_bytes(downloaded.read_bytes())
        downloaded = dest

    csvs = extract_if_zip(downloaded)
    for csv_path in csvs:
        print(f"Ready: {csv_path}")


if __name__ == "__main__":
    main()
