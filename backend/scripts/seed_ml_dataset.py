#!/usr/bin/env python3
"""
Seed large dummy data for ML training & offline evaluation.

Usage (from backend/):
    python scripts/seed_ml_dataset.py
    python scripts/seed_ml_dataset.py --reset   # remove prior seed rows first

Flask CLI (from backend/):
    flask --app run.py seed-ml-dataset
    flask --app run.py seed-ml-dataset --reset

Creates:
  - 18 menu items (slug prefix mlseed-), 14 customers (mlcust00@seed.smarteats.local …),
  - 6 delivered orders per user with 2–4 line items,
  - user_activities (views, cart, rec click/order),
  - reviews (unique per user-item).

Default train.py thresholds: 10 users, 10 items, 50 interactions — satisfied after seed.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description="Seed ML dataset for SmartEats.")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete prior seed rows (emails *@seed.smarteats.local, slugs mlseed-*).",
    )
    args = parser.parse_args()

    os.chdir(BACKEND_ROOT)
    sys.path.insert(0, str(BACKEND_ROOT))

    from dotenv import load_dotenv

    load_dotenv(BACKEND_ROOT / ".env")

    from app import create_app
    from app.seeding.ml_dataset import seed_ml_dataset

    app = create_app()
    with app.app_context():
        summary = seed_ml_dataset(reset=args.reset)

    print(json.dumps(summary, indent=2))
    print("\nLogin any seed user with password:", summary.get("password_all_seed_users"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
