"""
Offline ranking evaluation for collaborative filtering (Module D).

Computes Precision@K, Recall@K, MAP@K, and NDCG@K on a per-user holdout of
aggregated interaction rows (same schema as build_interaction_matrix).

Protocol: per-user randomized holdout of a fraction of (user, item) pairs; train
Surprise SVD on train pairs only; rank held-out candidates by excluding items
seen in train for that user; compare top-K to test positives.

Time-based split: not supported on the aggregated matrix (no per-pair timestamp);
use collect_interaction_events + merge timestamps in a future iteration.
"""

from __future__ import annotations

import math
from typing import Iterable

import numpy as np
import pandas as pd
from surprise import Dataset, Reader, SVD


def per_user_holdout_split(
    df: pd.DataFrame,
    test_size: float = 0.2,
    min_user_interactions: int = 2,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    For each user, move ~test_size of their rows into test (at least 1 if possible).
    Users with at most min_user_interactions rows stay entirely in train (need more
    than min_user_interactions rows to allocate any to test without emptying train).
    """
    cols = list(df.columns)
    train_parts: list[pd.DataFrame] = []
    test_parts: list[pd.DataFrame] = []

    for user_id, g in df.groupby("user_id", sort=False):
        g = g.sample(frac=1.0, random_state=random_state + int(user_id)).reset_index(
            drop=True
        )
        n = len(g)
        if n <= min_user_interactions:
            train_parts.append(g)
            continue
        n_test = max(1, min(n - 1, int(round(n * test_size))))
        test_parts.append(g.iloc[:n_test])
        train_parts.append(g.iloc[n_test:])

    train_df = (
        pd.concat(train_parts, ignore_index=True)
        if train_parts
        else pd.DataFrame(columns=cols)
    )
    test_df = (
        pd.concat(test_parts, ignore_index=True)
        if test_parts
        else pd.DataFrame(columns=cols)
    )
    return train_df, test_df


def _apk(ranked: list[int], relevant: set[int], k: int) -> float:
    if not relevant or k <= 0:
        return 0.0
    ranked = ranked[:k]
    score = 0.0
    hits = 0
    for i, item in enumerate(ranked, 1):
        if item in relevant:
            hits += 1
            score += hits / i
    return score / min(len(relevant), k)


def _ndcg_at_k(ranked: list[int], relevant: set[int], k: int) -> float:
    dcg = 0.0
    for i, item in enumerate(ranked[:k]):
        if item in relevant:
            dcg += 1.0 / math.log2(i + 2)
    ideal_len = min(len(relevant), k)
    idcg = sum(1.0 / math.log2(i + 2) for i in range(ideal_len))
    return (dcg / idcg) if idcg > 0 else 0.0


def _rank_for_user(
    algo: SVD,
    user_id: int,
    train_items: set[int],
    all_item_ids: Iterable[int],
) -> list[int]:
    candidates = [i for i in all_item_ids if i not in train_items]
    scored: list[tuple[int, float]] = []
    for iid in candidates:
        pred = algo.predict(user_id, iid)
        scored.append((iid, float(pred.est)))
    scored.sort(key=lambda x: -x[1])
    return [iid for iid, _ in scored]


def ranking_metrics_at_k(
    algo: SVD,
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    all_item_ids: list[int],
    k_list: tuple[int, ...] = (5, 10),
) -> dict[str, float]:
    """
    Mean Precision@K, Recall@K, MAP@K, NDCG@K over users who appear in test_df.
    """
    if test_df.empty:
        return {}

    train_by_user = {
        uid: set(g["menu_item_id"].tolist())
        for uid, g in train_df.groupby("user_id")
    }

    metrics: dict[str, list[float]] = {f"p@{k}": [] for k in k_list}
    for k in k_list:
        metrics[f"r@{k}"] = []
        metrics[f"map@{k}"] = []
        metrics[f"ndcg@{k}"] = []

    for user_id, g in test_df.groupby("user_id"):
        relevant = set(g["menu_item_id"].tolist())
        if not relevant:
            continue
        train_items = train_by_user.get(user_id, set())
        try:
            ranked = _rank_for_user(algo, int(user_id), train_items, all_item_ids)
        except Exception:  # noqa: BLE001 — skip users Surprise cannot map
            continue

        for k in k_list:
            topk = set(ranked[:k])
            metrics[f"p@{k}"].append(len(topk & relevant) / float(k))
            metrics[f"r@{k}"].append(
                len(topk & relevant) / float(len(relevant)) if relevant else 0.0
            )
            metrics[f"map@{k}"].append(_apk(ranked, relevant, k))
            metrics[f"ndcg@{k}"].append(_ndcg_at_k(ranked, relevant, k))

    out: dict[str, float] = {}
    for k in k_list:
        for prefix in ("p", "r", "map", "ndcg"):
            key = f"{prefix}@{k}"
            vals = metrics[key]
            out[f"mean_{key}"] = float(np.mean(vals)) if vals else 0.0
            out[f"n_users_{key}"] = float(len(vals))
    return out


def fit_svd_on_interactions(
    train_df: pd.DataFrame,
    n_factors: int = 50,
    n_epochs: int = 20,
    lr_all: float = 0.005,
    reg_all: float = 0.02,
    random_state: int = 42,
) -> SVD:
    if train_df.empty or train_df["user_id"].nunique() < 2:
        raise ValueError("Need at least 2 users in train_df for SVD")
    if train_df["menu_item_id"].nunique() < 2:
        raise ValueError("Need at least 2 items in train_df for SVD")

    rmin = float(train_df["interaction_score"].min())
    rmax = float(train_df["interaction_score"].max())
    if rmin >= rmax:
        rmax = rmin + 1e-6

    reader = Reader(rating_scale=(rmin, rmax))
    data = Dataset.load_from_df(
        train_df[["user_id", "menu_item_id", "interaction_score"]], reader
    )
    trainset = data.build_full_trainset()
    algo = SVD(
        n_factors=n_factors,
        n_epochs=n_epochs,
        lr_all=lr_all,
        reg_all=reg_all,
        random_state=random_state,
    )
    algo.fit(trainset)
    return algo


def run_offline_ranking_evaluation(
    interaction_df: pd.DataFrame,
    *,
    all_item_ids: list[int] | None = None,
    test_size: float = 0.2,
    k_list: tuple[int, ...] = (5, 10),
    n_factors: int = 30,
    n_epochs: int = 15,
    random_state: int = 42,
    user_order_counts: dict[int, int] | None = None,
    min_orders_collab: int = 3,
) -> dict:
    """
    Full pipeline: holdout split → train SVD → ranking metrics.

    Args:
        interaction_df: columns user_id, menu_item_id, interaction_score
        all_item_ids: universe for ranking (default: unique items in interaction_df)
        user_order_counts: optional delivered-order counts for cold vs collab segments
        min_orders_collab: threshold matching predict.MIN_ORDERS_FOR_COLLAB
    """
    if interaction_df.empty:
        return {"error": "empty_interaction_df"}

    train_df, test_df = per_user_holdout_split(
        interaction_df, test_size=test_size, random_state=random_state
    )
    if test_df.empty:
        return {"error": "empty_holdout_test_set", "train_rows": len(train_df)}

    items = (
        all_item_ids
        if all_item_ids is not None
        else sorted(interaction_df["menu_item_id"].unique().tolist())
    )

    algo = fit_svd_on_interactions(
        train_df,
        n_factors=n_factors,
        n_epochs=n_epochs,
        random_state=random_state,
    )
    overall = ranking_metrics_at_k(algo, train_df, test_df, items, k_list=k_list)

    result = {
        "protocol": "per_user_random_holdout",
        "test_size": test_size,
        "k_list": list(k_list),
        "train_rows": len(train_df),
        "test_rows": len(test_df),
        "n_users_train": int(train_df["user_id"].nunique()),
        "n_users_test": int(test_df["user_id"].nunique()),
        "n_items_universe": len(items),
        "svd_hyperparams": {
            "n_factors": n_factors,
            "n_epochs": n_epochs,
        },
        "metrics": overall,
    }

    if user_order_counts:
        cold_u = {u for u, c in user_order_counts.items() if c < min_orders_collab}
        coll_u = {u for u, c in user_order_counts.items() if c >= min_orders_collab}
        test_cold = test_df[test_df["user_id"].isin(cold_u)]
        test_coll = test_df[test_df["user_id"].isin(coll_u)]
        if not test_cold.empty:
            result["segment_cold_start_users"] = ranking_metrics_at_k(
                algo, train_df, test_cold, items, k_list=k_list
            )
        if not test_coll.empty:
            result["segment_collaborative_users"] = ranking_metrics_at_k(
                algo, train_df, test_coll, items, k_list=k_list
            )

    return result


def load_delivered_order_counts_by_user():
    """Requires Flask app context and DB."""
    from app.extensions import db
    from app.models import Order

    rows = (
        db.session.query(Order.user_id, db.func.count(Order.id))
        .filter(Order.status == "delivered")
        .group_by(Order.user_id)
        .all()
    )
    return {int(uid): int(cnt) for uid, cnt in rows}
