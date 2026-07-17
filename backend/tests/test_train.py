"""Tests for app.ml.train (Surprise SVD)."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from app.ml.train import effective_min_thresholds, train_model


def _dense_grid(n_users: int = 10, n_items: int = 10) -> pd.DataFrame:
    rows = []
    for u in range(1, n_users + 1):
        for i in range(1, n_items + 1):
            rows.append(
                {
                    "user_id": u,
                    "menu_item_id": i,
                    "interaction_score": float(2 + (u + i) % 4),
                }
            )
    return pd.DataFrame(rows)


def test_train_model_writes_artifacts(tmp_path: Path):
    df = _dense_grid()
    meta = train_model(df, models_dir=str(tmp_path))
    assert (tmp_path / meta["filename"]).exists()
    assert (tmp_path / "latest.json").exists()
    assert meta["rmse"] >= 0.0
    assert meta["mae"] >= 0.0
    assert meta["library"] == "scikit-surprise"
    log_name = meta.get("training_log_file")
    assert log_name
    assert (tmp_path / log_name).exists()
    with open(tmp_path / "latest.json", encoding="utf-8") as f:
        latest = json.load(f)
    assert "training_log_file" in latest


def test_train_model_rejects_too_small(monkeypatch, tmp_path: Path):
    monkeypatch.delenv("SMARTEATS_MIN_UNIQUE_USERS", raising=False)
    monkeypatch.delenv("SMARTEATS_MIN_UNIQUE_ITEMS", raising=False)
    monkeypatch.delenv("SMARTEATS_MIN_INTERACTIONS", raising=False)
    df = pd.DataFrame(
        {
            "user_id": [1, 1],
            "menu_item_id": [1, 2],
            "interaction_score": [3.0, 4.0],
        }
    )
    with pytest.raises(ValueError, match="Not enough"):
        train_model(df, models_dir=str(tmp_path))


def test_effective_min_thresholds_reads_env(monkeypatch):
    monkeypatch.setenv("SMARTEATS_MIN_UNIQUE_USERS", "3")
    monkeypatch.setenv("SMARTEATS_MIN_INTERACTIONS", "7")
    th = effective_min_thresholds()
    assert th["unique_users"] == 3
    assert th["total_interactions"] == 7
