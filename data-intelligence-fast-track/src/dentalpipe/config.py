"""Central paths and constants.

Keeping paths in one module (rather than hardcoding them in every script) is a small
habit that separates a pipeline from a pile of scripts. Every week's code imports
from here.
"""

from __future__ import annotations

import os
from pathlib import Path

# Repo root = two levels up from src/dentalpipe/config.py
ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = Path(os.getenv("DENTALPIPE_DATA", ROOT / "data"))
RAW_DIR = DATA_DIR / "raw"
LAKEHOUSE_DIR = DATA_DIR / "lakehouse"
BRONZE_DIR = LAKEHOUSE_DIR / "bronze"
SILVER_DIR = LAKEHOUSE_DIR / "silver"
GOLD_DIR = LAKEHOUSE_DIR / "gold"

# Local Postgres from docker-compose.yml, standing in for SQL Server / Clarity.
PG_DSN = os.getenv("DENTALPIPE_PG_DSN", "postgresql://dental:dental@localhost:5432/dental")

KAFKA_BOOTSTRAP = os.getenv("DENTALPIPE_KAFKA", "localhost:9092")
KAFKA_TOPIC_CHECKIN = "appointment.checkin"

# The "unknown member" surrogate key. Standard dimensional practice: facts that fail
# to match a dimension point at -1 rather than being dropped or left null, so row
# counts reconcile and the problem stays visible.
UNKNOWN_KEY = -1


def ensure_dirs() -> None:
    """Create the data directories if they don't exist."""
    for d in (RAW_DIR, BRONZE_DIR, SILVER_DIR, GOLD_DIR):
        d.mkdir(parents=True, exist_ok=True)
