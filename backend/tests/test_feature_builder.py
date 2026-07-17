"""Tests for app.ml.feature_builder (Module B — interaction matrix)."""

from __future__ import annotations

import uuid

import pandas as pd
import pytest

from app.extensions import db
from app.models import Category, MenuItem, Order, OrderItem, User, UserActivity
from app.ml.feature_builder import (
    INTERACTION_WEIGHTS,
    aggregate_interaction_events,
    build_interaction_matrix,
    collect_interaction_events,
)


def _unique(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def _seed_menu(slug_suffix: str | None = None):
    suf = slug_suffix or uuid.uuid4().hex[:8]
    cat = Category(
        name=f"Cat_{suf}",
        slug=f"cat-{suf}",
        description="d",
        is_active=True,
    )
    db.session.add(cat)
    db.session.flush()
    item = MenuItem(
        name=f"Burger_{suf}",
        slug=f"burger-{suf}",
        description="x",
        price=10.0,
        category_id=cat.id,
        is_available=True,
    )
    db.session.add(item)
    db.session.commit()
    return cat, item


def _seed_user(role: str = "customer", is_active: bool = True):
    suf = uuid.uuid4().hex[:8]
    u = User(
        username=f"u_{suf}",
        email=f"u_{suf}@test.local",
        password_hash="not-a-real-hash",
        role=role,
        is_active=is_active,
    )
    db.session.add(u)
    db.session.commit()
    return u


def test_empty_database_returns_empty_matrix(app):
    with app.app_context():
        df = build_interaction_matrix()
        assert list(df.columns) == ["user_id", "menu_item_id", "interaction_score"]
        assert len(df) == 0


def test_collect_and_aggregate_parity_with_build_matrix(app):
    with app.app_context():
        _, item = _seed_menu()
        user = _seed_user(role="customer")
        order = Order(
            user_id=user.id,
            order_id=_unique("ord"),
            status="delivered",
            subtotal=10.0,
            total_amount=10.0,
        )
        db.session.add(order)
        db.session.flush()
        db.session.add(
            OrderItem(
                order_id=order.id,
                menu_item_id=item.id,
                item_name=item.name,
                unit_price=item.price,
                quantity=1,
                subtotal=item.price,
            )
        )
        db.session.commit()

        events = collect_interaction_events()
        agg = aggregate_interaction_events(events, how="sum")
        direct = build_interaction_matrix(aggregate="sum")
        assert len(agg) == 1
        assert agg.iloc[0]["interaction_score"] == INTERACTION_WEIGHTS["delivered_order"]
        pd.testing.assert_frame_equal(
            direct.sort_values(["user_id", "menu_item_id"]).reset_index(drop=True),
            agg.sort_values(["user_id", "menu_item_id"]).reset_index(drop=True),
        )


def test_admin_delivered_order_excluded_by_default(app):
    with app.app_context():
        _, item = _seed_menu()
        admin = _seed_user(role="admin")
        order = Order(
            user_id=admin.id,
            order_id=_unique("ord"),
            status="delivered",
            subtotal=10.0,
            total_amount=10.0,
        )
        db.session.add(order)
        db.session.flush()
        db.session.add(
            OrderItem(
                order_id=order.id,
                menu_item_id=item.id,
                item_name=item.name,
                unit_price=item.price,
                quantity=1,
                subtotal=item.price,
            )
        )
        db.session.commit()

        filtered = build_interaction_matrix(only_active_customers=True)
        assert len(filtered) == 0

        legacy = build_interaction_matrix(only_active_customers=False)
        assert len(legacy) == 1


def test_inactive_customer_excluded(app):
    with app.app_context():
        _, item = _seed_menu()
        user = _seed_user(role="customer", is_active=False)
        order = Order(
            user_id=user.id,
            order_id=_unique("ord"),
            status="delivered",
            subtotal=10.0,
            total_amount=10.0,
        )
        db.session.add(order)
        db.session.flush()
        db.session.add(
            OrderItem(
                order_id=order.id,
                menu_item_id=item.id,
                item_name=item.name,
                unit_price=item.price,
                quantity=1,
                subtotal=item.price,
            )
        )
        db.session.commit()

        assert len(build_interaction_matrix(only_active_customers=True)) == 0
        assert len(build_interaction_matrix(only_active_customers=False)) == 1


def test_sum_vs_max_aggregation(app):
    with app.app_context():
        _, item = _seed_menu()
        user = _seed_user()
        for _ in range(3):
            db.session.add(
                UserActivity(
                    user_id=user.id,
                    activity_type="item_view",
                    target_type="menu_item",
                    target_id=item.id,
                )
            )
        db.session.commit()

        events = collect_interaction_events()
        s = aggregate_interaction_events(events, how="sum")
        m = aggregate_interaction_events(events, how="max")
        w = INTERACTION_WEIGHTS["item_view"]
        assert s.iloc[0]["interaction_score"] == pytest.approx(3 * w)
        assert m.iloc[0]["interaction_score"] == pytest.approx(w)


def test_aggregate_invalid_how_raises(app):
    with app.app_context():
        events = collect_interaction_events()
        with pytest.raises(ValueError):
            aggregate_interaction_events(events, how="mean")
