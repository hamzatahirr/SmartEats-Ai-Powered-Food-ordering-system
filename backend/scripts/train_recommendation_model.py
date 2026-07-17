#!/usr/bin/env python3
"""
Train the Surprise SVD recommendation model (same path as admin POST /recommendations/retrain).

Usage (from backend/):
    python scripts/train_recommendation_model.py
    python scripts/train_recommendation_model.py --dry-run   # print counts only, no train

Environment (optional, for small databases / thesis demos):
    SMARTEATS_MIN_UNIQUE_USERS
    SMARTEATS_MIN_UNIQUE_ITEMS
    SMARTEATS_MIN_INTERACTIONS
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description="Train SmartEats SVD recommendation model.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Load interaction matrix and print stats; do not train or write files.",
    )
    args = parser.parse_args()

    os.chdir(BACKEND_ROOT)
    sys.path.insert(0, str(BACKEND_ROOT))

    from dotenv import load_dotenv

    load_dotenv(BACKEND_ROOT / ".env")

    from app import create_app
    from app.ml.feature_builder import build_interaction_matrix
    from app.ml import train as train_mod

    app = create_app()
    with app.app_context():
        df = build_interaction_matrix()
        th = train_mod.effective_min_thresholds()
        print("Min thresholds:", th)
        print("Interaction matrix shape:", df.shape)
        if not df.empty:
            print(df.head())
            print(
                "users:", df["user_id"].nunique(),
                "items:", df["menu_item_id"].nunique(),
            )
        if args.dry_run:
            print("Dry run — skipping train_model.")
            return 0

        meta = train_mod.train_model()
        print("Training complete.")
        for k, v in sorted(meta.items()):
            print(f"  {k}: {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
