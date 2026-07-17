"""Tests for app.ml.offline_eval ranking metrics."""

from __future__ import annotations

import pandas as pd

from app.ml.offline_eval import (
    per_user_holdout_split,
    ranking_metrics_at_k,
    run_offline_ranking_evaluation,
    fit_svd_on_interactions,
)


def _grid(n_users: int = 8, n_items: int = 8) -> pd.DataFrame:
    rows = []
    for u in range(1, n_users + 1):
        for i in range(1, n_items + 1):
            rows.append(
                {
                    "user_id": u,
                    "menu_item_id": i,
                    "interaction_score": float(1 + (u + i) % 5),
                }
            )
    return pd.DataFrame(rows)


def test_per_user_holdout_respects_min_interactions():
    df = pd.DataFrame(
        {
            "user_id": [1, 1, 2, 2, 2],
            "menu_item_id": [10, 11, 20, 21, 22],
            "interaction_score": [1.0, 2.0, 1.0, 2.0, 3.0],
        }
    )
    train_df, test_df = per_user_holdout_split(
        df, test_size=0.33, min_user_interactions=2, random_state=0
    )
    assert len(train_df) + len(test_df) == len(df)
    # user 1 has only 2 rows -> all train
    assert set(train_df.loc[train_df.user_id == 1, "menu_item_id"]) == {10, 11}
    assert (test_df["user_id"] == 1).sum() == 0


def test_run_offline_ranking_evaluation_returns_metrics():
    df = _grid(8, 8)
    out = run_offline_ranking_evaluation(
        df,
        k_list=(5, 10),
        n_factors=10,
        n_epochs=5,
        random_state=42,
    )
    assert "metrics" in out
    m = out["metrics"]
    assert m["mean_p@5"] >= 0.0
    assert m["mean_p@5"] <= 1.0
    assert m["mean_r@10"] >= 0.0
    assert m["mean_ndcg@10"] >= 0.0
    assert m["mean_ndcg@10"] <= 1.0 + 1e-9


def test_segment_metrics_when_order_counts_provided():
    df = _grid(6, 6)
    # user 1 cold, rest collab
    counts = {u: (1 if u == 1 else 5) for u in range(1, 7)}
    out = run_offline_ranking_evaluation(
        df,
        k_list=(5,),
        n_factors=8,
        n_epochs=4,
        user_order_counts=counts,
        min_orders_collab=3,
    )
    assert "segment_cold_start_users" in out
    assert "segment_collaborative_users" in out


def test_fit_svd_raises_with_single_user():
    df = pd.DataFrame(
        {
            "user_id": [1, 1, 1],
            "menu_item_id": [1, 2, 3],
            "interaction_score": [2.0, 3.0, 4.0],
        }
    )
    try:
        fit_svd_on_interactions(df, n_factors=5, n_epochs=2)
    except ValueError as e:
        assert "2 users" in str(e) or "users" in str(e).lower()
    else:  # pragma: no cover
        raise AssertionError("expected ValueError")
