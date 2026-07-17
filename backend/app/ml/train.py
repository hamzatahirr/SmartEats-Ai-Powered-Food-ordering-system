"""
ML Training Module for Recommendation System

Trains SVD collaborative filtering model using scikit-surprise.
"""

from __future__ import annotations

import json
import os
import pickle
import subprocess
from datetime import datetime, timezone

import pandas as pd
from surprise import SVD, Dataset, Reader, accuracy
from surprise.model_selection import train_test_split as surprise_train_test_split


# Model hyperparameters - can be tuned without changing code
N_FACTORS = 50        # Number of latent factors
N_EPOCHS = 20         # Training epochs
LR_ALL = 0.005        # Learning rate for all parameters
REG_ALL = 0.02        # Regularization term

# Minimum data requirements (override with SMARTEATS_MIN_* env vars for dev/thesis)
MIN_UNIQUE_USERS = 10
MIN_UNIQUE_ITEMS = 10
MIN_INTERACTIONS = 50

# Model version
MODEL_VERSION = "1.0.0"

MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return int(raw)


def effective_min_thresholds():
    """Resolve MIN_* from environment (thesis / small DB runs)."""
    return {
        "unique_users": _env_int("SMARTEATS_MIN_UNIQUE_USERS", MIN_UNIQUE_USERS),
        "unique_items": _env_int("SMARTEATS_MIN_UNIQUE_ITEMS", MIN_UNIQUE_ITEMS),
        "total_interactions": _env_int(
            "SMARTEATS_MIN_INTERACTIONS", MIN_INTERACTIONS
        ),
    }


def _git_revision() -> str | None:
    try:
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=5,
        )
        if out.returncode == 0:
            return out.stdout.strip()
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    return None


def check_sufficient_data(interaction_df: pd.DataFrame, thresholds: dict | None = None):
    """
    Check if there's enough data to train meaningfully.

    Args:
        interaction_df: user_id, menu_item_id, interaction_score
        thresholds: optional dict with keys unique_users, unique_items, total_interactions

    Raises:
        ValueError: If not enough data
    """
    th = thresholds or effective_min_thresholds()
    unique_users = interaction_df["user_id"].nunique()
    unique_items = interaction_df["menu_item_id"].nunique()
    total_interactions = len(interaction_df)

    if unique_users < th["unique_users"]:
        raise ValueError(
            f"Not enough users for training. Found {unique_users}, "
            f"need at least {th['unique_users']}"
        )

    if unique_items < th["unique_items"]:
        raise ValueError(
            f"Not enough items for training. Found {unique_items}, "
            f"need at least {th['unique_items']}"
        )

    if total_interactions < th["total_interactions"]:
        raise ValueError(
            f"Not enough interactions for training. Found {total_interactions}, "
            f"need at least {th['total_interactions']}"
        )

    return {
        "unique_users": unique_users,
        "unique_items": unique_items,
        "total_interactions": total_interactions,
    }


def train_model(
    interaction_df: pd.DataFrame | None = None,
    *,
    aggregate: str = "sum",
    only_active_customers: bool = True,
    models_dir: str | None = None,
    test_size: float = 0.2,
):
    """
    Train SVD collaborative filtering model.

    Evaluation uses Surprise's train/test split on the rating triples (not sklearn
    on anti_testset lists).

    Args:
        interaction_df: Optional DataFrame. If None, uses build_interaction_matrix().
        aggregate / only_active_customers: passed to build_interaction_matrix when df is None.
        models_dir: Output directory (default: app/ml/models). Set for tests.
        test_size: Holdout fraction for RMSE/MAE reporting.

    Returns:
        dict: Training metadata including metrics and file names
    """
    from app.ml.feature_builder import build_interaction_matrix

    out_dir = models_dir or MODELS_DIR

    if interaction_df is None:
        interaction_df = build_interaction_matrix(
            aggregate=aggregate, only_active_customers=only_active_customers
        )

    if interaction_df.empty:
        raise ValueError("No interaction data available for training")

    thresholds = effective_min_thresholds()
    data_info = check_sufficient_data(interaction_df, thresholds=thresholds)

    rmin = float(interaction_df["interaction_score"].min())
    rmax = float(interaction_df["interaction_score"].max())
    if rmin >= rmax:
        rmax = rmin + 1e-6

    reader = Reader(rating_scale=(rmin, rmax))
    data = Dataset.load_from_df(
        interaction_df[["user_id", "menu_item_id", "interaction_score"]],
        reader,
    )

    trainset, testset = surprise_train_test_split(
        data, test_size=test_size, random_state=42
    )

    algo = SVD(
        n_factors=N_FACTORS,
        n_epochs=N_EPOCHS,
        lr_all=LR_ALL,
        reg_all=REG_ALL,
        random_state=42,
    )
    algo.fit(trainset)
    predictions = algo.test(testset)
    rmse = float(accuracy.rmse(predictions, verbose=False))
    mae = float(accuracy.mae(predictions, verbose=False))

    trainset_full = data.build_full_trainset()
    algo_full = SVD(
        n_factors=N_FACTORS,
        n_epochs=N_EPOCHS,
        lr_all=LR_ALL,
        reg_all=REG_ALL,
        random_state=42,
    )
    algo_full.fit(trainset_full)

    os.makedirs(out_dir, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    model_filename = f"svd_model_{timestamp}.pkl"
    model_path = os.path.join(out_dir, model_filename)

    with open(model_path, "wb") as f:
        pickle.dump(algo_full, f)

    git_rev = _git_revision()
    metadata = {
        "model_version": MODEL_VERSION,
        "training_timestamp": timestamp,
        "library": "scikit-surprise",
        "rmse": rmse,
        "mae": mae,
        "num_users": data_info["unique_users"],
        "num_items": data_info["unique_items"],
        "num_interactions": data_info["total_interactions"],
        "n_factors": N_FACTORS,
        "n_epochs": N_EPOCHS,
        "lr_all": LR_ALL,
        "reg_all": REG_ALL,
        "test_size": test_size,
        "interaction_aggregate": aggregate,
        "only_active_customers": only_active_customers,
        "min_thresholds_used": thresholds,
        "git_revision": git_rev,
        "filename": model_filename,
    }

    metadata_filename = f"{model_filename}.json"
    metadata_path = os.path.join(out_dir, metadata_filename)
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    training_log_name = f"training_log_{timestamp}.json"
    training_log_path = os.path.join(out_dir, training_log_name)
    training_log = {
        **metadata,
        "models_dir": os.path.abspath(out_dir),
        "exported_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    with open(training_log_path, "w", encoding="utf-8") as f:
        json.dump(training_log, f, indent=2)

    latest = {
        "model_file": model_filename,
        "metadata_file": metadata_filename,
        "training_log_file": training_log_name,
        "model_version": MODEL_VERSION,
        "updated_at": timestamp,
    }
    latest_path = os.path.join(out_dir, "latest.json")
    with open(latest_path, "w", encoding="utf-8") as f:
        json.dump(latest, f, indent=2)

    metadata["training_log_file"] = training_log_name
    return metadata


def get_latest_model_info(models_dir: str | None = None):
    """
    Get information about the latest trained model.

    Returns:
        dict: Model metadata or None if no model exists
    """
    out_dir = models_dir or MODELS_DIR
    latest_path = os.path.join(out_dir, "latest.json")
    if not os.path.exists(latest_path):
        return None

    with open(latest_path, encoding="utf-8") as f:
        latest = json.load(f)

    metadata_path = os.path.join(out_dir, latest.get("metadata_file", ""))
    if os.path.exists(metadata_path):
        with open(metadata_path, encoding="utf-8") as f:
            return json.load(f)

    return latest


def model_exists(models_dir: str | None = None) -> bool:
    out_dir = models_dir or MODELS_DIR
    return os.path.exists(os.path.join(out_dir, "latest.json"))
