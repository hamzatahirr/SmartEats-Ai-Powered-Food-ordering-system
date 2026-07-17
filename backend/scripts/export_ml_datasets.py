#!/usr/bin/env python3
"""
Export canonical ML / recommendation datasets (Module A).

Usage (from backend directory):
    python scripts/export_ml_datasets.py

Output: ../training_evaluation/snapshots/<timestamp>/
    - manifest.json (row counts, paths, optional git revision)
    - users.csv (password_hash excluded)
    - user_preferences.csv, menu_items.csv, categories.csv
    - interactions_ml.csv (aggregated; build_interaction_matrix default sum)
    - interactions_events.csv (long format: collect_interaction_events)
    - orders.csv, order_items.csv, cart_items.csv, user_activities.csv
    - reviews.csv, recommendations.csv, chat_sessions.csv, chat_messages.csv

Requires: backend/.env or DATABASE_URL; run after migrations.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

BACKEND_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_ROOT.parent


def _git_revision() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=5,
        )
        if out.returncode == 0:
            return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def _safe_read_sql_table(engine, table: str) -> pd.DataFrame | None:
    try:
        return pd.read_sql_table(table, engine)
    except Exception as e:  # noqa: BLE001 — export script: log and continue
        print(f"  skip table {table}: {e}")
        return None


def export_tables(engine, out_dir: Path, tables: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for table in tables:
        df = _safe_read_sql_table(engine, table)
        if df is None:
            counts[table] = -1
            continue
        path = out_dir / f"{table}.csv"
        df.to_csv(path, index=False)
        counts[table] = len(df)
        print(f"  wrote {path.name} ({len(df)} rows)")
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description="Export ML datasets for SmartEats.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Snapshot directory (default: training_evaluation/snapshots/<UTC timestamp>)",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=REPO_ROOT,
        help="Repository root (parent of backend/)",
    )
    args = parser.parse_args()

    os.chdir(BACKEND_ROOT)
    sys.path.insert(0, str(BACKEND_ROOT))

    from dotenv import load_dotenv

    load_dotenv(BACKEND_ROOT / ".env")

    from app import create_app
    from app.extensions import db
    from app.ml.feature_builder import build_interaction_matrix, collect_interaction_events

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SZ")
    if args.output_dir is None:
        out_dir = args.repo_root / "training_evaluation" / "snapshots" / ts
    else:
        out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    app = create_app()
    with app.app_context():
        engine = db.engine

        print("Exporting core tables...")
        core_tables = [
            "user_preferences",
            "menu_items",
            "categories",
            "orders",
            "order_items",
            "cart_items",
            "user_activities",
            "reviews",
            "recommendations",
            "chat_sessions",
            "chat_messages",
        ]
        counts = export_tables(engine, out_dir, core_tables)

        print("Exporting users (no password_hash)...")
        users_df = _safe_read_sql_table(engine, "users")
        if users_df is not None:
            if "password_hash" in users_df.columns:
                users_df = users_df.drop(columns=["password_hash"])
            users_df.to_csv(out_dir / "users.csv", index=False)
            counts["users"] = len(users_df)
            print(f"  wrote users.csv ({len(users_df)} rows)")
        else:
            counts["users"] = -1

        print("Exporting interactions_ml.csv (feature_builder)...")
        ix = build_interaction_matrix()
        ix_path = out_dir / "interactions_ml.csv"
        ix.to_csv(ix_path, index=False)
        counts["interactions_ml"] = len(ix)
        print(f"  wrote interactions_ml.csv ({len(ix)} rows)")

        ev = collect_interaction_events()
        ev_path = out_dir / "interactions_events.csv"
        ev.to_csv(ev_path, index=False)
        counts["interactions_events"] = len(ev)
        print(f"  wrote interactions_events.csv ({len(ev)} rows)")

        manifest = {
            "exported_at_utc": ts,
            "output_dir": str(out_dir.resolve()),
            "database_url_redacted": (
                str(engine.url).split("///")[-1][:80] if engine.url else None
            ),
            "row_counts": counts,
            "git_revision": _git_revision(),
            "files": sorted(p.name for p in out_dir.iterdir() if p.is_file()),
        }
        manifest_path = out_dir / "manifest.json"
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2)
        print(f"Wrote {manifest_path}")

    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
