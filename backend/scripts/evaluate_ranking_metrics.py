#!/usr/bin/env python3
"""
Offline ranking evaluation (Precision@K / Recall@K / MAP@K / NDCG@K).

Usage (from backend/):
    python scripts/evaluate_ranking_metrics.py
    python scripts/evaluate_ranking_metrics.py --json   # single-line JSON for logs

Prints a summary dict from app.ml.offline_eval.run_offline_ranking_evaluation.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true", help="Print compact JSON only")
    parser.add_argument("--test-size", type=float, default=0.2)
    args = parser.parse_args()

    os.chdir(BACKEND_ROOT)
    sys.path.insert(0, str(BACKEND_ROOT))

    from dotenv import load_dotenv

    load_dotenv(BACKEND_ROOT / ".env")

    from app import create_app
    from app.ml.feature_builder import build_interaction_matrix
    from app.ml import offline_eval

    app = create_app()
    with app.app_context():
        df = build_interaction_matrix()
        if df.empty:
            out = {"error": "empty_interaction_matrix"}
        else:
            try:
                order_counts = offline_eval.load_delivered_order_counts_by_user()
            except Exception:  # noqa: BLE001
                order_counts = None
            out = offline_eval.run_offline_ranking_evaluation(
                df,
                test_size=args.test_size,
                user_order_counts=order_counts,
            )

    if args.json:
        print(json.dumps(out, default=str))
    else:
        print(json.dumps(out, indent=2, default=str))
    return 0 if "error" not in out else 1


if __name__ == "__main__":
    raise SystemExit(main())
