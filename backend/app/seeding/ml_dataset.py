"""
Large deterministic dummy dataset for ML training and offline evaluation.

Markers (for --reset):
  - Users: email ends with @seed.smarteats.local
  - Menu items: slug starts with mlseed-

Default thresholds (train.py): >=10 users, >=10 items, >=50 aggregated pairs.
This seed aims well above that on a fresh DB.
"""

from __future__ import annotations

import os
import random
import uuid
from datetime import datetime, timedelta

from app.extensions import db
from app.models import (
    CartItem,
    Category,
    MenuItem,
    Order,
    OrderItem,
    Recommendation,
    Review,
    User,
    UserActivity,
    UserPreference,
)

SEED_EMAIL_DOMAIN = "seed.smarteats.local"
SEED_SLUG_PREFIX = "mlseed-"
N_CUSTOMERS = 14
N_ITEMS_PER_CATEGORY = 6  # 18 items across 3 categories
ORDERS_PER_USER = 6
ITEMS_PER_ORDER_MIN = 2
ITEMS_PER_ORDER_MAX = 4


def _reset_seed_rows() -> None:
    """Delete rows created by this seed (safe markers only)."""
    users = User.query.filter(User.email.like(f"%@{SEED_EMAIL_DOMAIN}")).all()
    uids = [u.id for u in users]
    if uids:
        Recommendation.query.filter(Recommendation.user_id.in_(uids)).delete(
            synchronize_session=False
        )
        UserActivity.query.filter(UserActivity.user_id.in_(uids)).delete(
            synchronize_session=False
        )
        Review.query.filter(Review.user_id.in_(uids)).delete(synchronize_session=False)
        CartItem.query.filter(CartItem.user_id.in_(uids)).delete(synchronize_session=False)
        orders = Order.query.filter(Order.user_id.in_(uids)).all()
        for o in orders:
            db.session.delete(o)
        UserPreference.query.filter(UserPreference.user_id.in_(uids)).delete(
            synchronize_session=False
        )
        for u in users:
            db.session.delete(u)

    items = MenuItem.query.filter(MenuItem.slug.like(f"{SEED_SLUG_PREFIX}%")).all()
    for it in items:
        db.session.delete(it)

    db.session.commit()


def _ensure_categories() -> list[Category]:
    specs = [
        ("Breakfast", "breakfast", 1),
        ("Lunch", "lunch", 2),
        ("Dinner", "dinner", 3),
    ]
    out: list[Category] = []
    for name, slug, order in specs:
        c = Category.query.filter_by(slug=slug).first()
        if not c:
            c = Category(name=name, slug=slug, display_order=order, is_active=True)
            db.session.add(c)
            db.session.flush()
        out.append(c)
    db.session.commit()
    return out


def _slugify_unique(base: str) -> str:
    s = f"{SEED_SLUG_PREFIX}{base}"[:190]
    if MenuItem.query.filter_by(slug=s).first():
        s = f"{SEED_SLUG_PREFIX}{base}-{uuid.uuid4().hex[:8]}"[:190]
    return s


def _create_seed_menu_items(categories: list[Category]) -> list[MenuItem]:
    rng = random.Random(42)
    items: list[MenuItem] = []
    templates = [
        ("Seed Dosa", True, False, True, False, 2, 320),
        ("Seed Idli", True, True, True, True, 1, 280),
        ("Seed Paratha", True, False, True, False, 2, 400),
        ("Seed Biryani", False, False, True, True, 3, 620),
        ("Seed Curry", False, False, True, True, 3, 340),
        ("Seed Thali", True, False, True, False, 2, 480),
    ]
    idx = 0
    for cat in categories:
        for n in range(N_ITEMS_PER_CATEGORY):
            name, veg, vegan, halal, gf, spice, cal = templates[n % len(templates)]
            name = f"{name} {cat.slug[0].upper()}{n + 1}"
            slug = _slugify_unique(f"{cat.slug}-{n + 1}-{idx}")
            price = float(120 + idx * 7 + rng.randint(0, 40))
            item = MenuItem(
                name=name[:200],
                slug=slug,
                description=f"ML seed item for category {cat.name}",
                price=price,
                category_id=cat.id,
                vegetarian=veg,
                vegan=vegan,
                halal=halal,
                gluten_free=gf,
                spice_level=spice,
                calories=cal + rng.randint(0, 80),
                cuisine_tag=rng.choice(["Indian", "Asian", "Continental"]),
                is_available=True,
                avg_rating=round(3.2 + rng.random() * 1.6, 2),
                total_orders=rng.randint(5, 200),
            )
            db.session.add(item)
            db.session.flush()
            items.append(item)
            idx += 1
    db.session.commit()
    return items


def _create_seed_customers(n: int) -> list[User]:
    created_ids: list[int] = []
    for i in range(n):
        email = f"mlcust{i:02d}@{SEED_EMAIL_DOMAIN}"
        u = User(
            username=f"mlcust{i:02d}"[:80],
            email=email,
            role="customer",
            first_name="Seed",
            last_name=f"Customer{i}",
            phone=f"900000{i:04d}"[:20],
            city="Mumbai",
            country="IN",
            default_address=f"{i} Seed Street",
            is_active=True,
            profile_completed=True,
        )
        u.password = "Seedpass123"
        db.session.add(u)
        db.session.flush()
        created_ids.append(u.id)
        prefs = UserPreference(
            user_id=u.id,
            vegetarian=(i % 3 == 0),
            vegan=False,
            halal=True,
            gluten_free=(i % 4 == 0),
            spice_tolerance=2 + (i % 3),
            budget_min=80.0,
            budget_max=600.0,
            preferred_cuisines="Indian,Chinese" if i % 2 == 0 else "Italian,Indian",
        )
        db.session.add(prefs)
    db.session.commit()
    return User.query.filter(User.id.in_(created_ids)).order_by(User.id).all()


def _delivered_order(
    user: User,
    menu_items: list[MenuItem],
    order_suffix: str,
    base_time: datetime,
    rng: random.Random,
) -> None:
    picks = rng.sample(menu_items, k=rng.randint(ITEMS_PER_ORDER_MIN, ITEMS_PER_ORDER_MAX))
    subtotal = sum(p.price * rng.randint(1, 2) for p in picks)
    tax = round(subtotal * 0.05, 2)
    delivery = 40.0
    total = round(subtotal + tax + delivery, 2)
    oid = f"SEED-{user.id}-{order_suffix}"[:100]
    if Order.query.filter_by(order_id=oid).first():
        oid = f"SEED-{user.id}-{order_suffix}-{uuid.uuid4().hex[:6]}"[:100]
    order = Order(
        user_id=user.id,
        order_id=oid,
        status="delivered",
        subtotal=subtotal,
        delivery_fee=delivery,
        tax=tax,
        total_amount=total,
        payment_method="COD",
        payment_status="paid",
        ordered_at=base_time,
        confirmed_at=base_time + timedelta(minutes=5),
        delivered_at=base_time + timedelta(hours=1),
    )
    db.session.add(order)
    db.session.flush()
    for p in picks:
        qty = rng.randint(1, 2)
        db.session.add(
            OrderItem(
                order_id=order.id,
                menu_item_id=p.id,
                item_name=p.name,
                unit_price=p.price,
                quantity=qty,
                subtotal=round(p.price * qty, 2),
            )
        )
    db.session.flush()


def _add_user_activities(users: list[User], menu_items: list[MenuItem], rng: random.Random) -> int:
    n = 0
    types_weights = [
        ("item_view", 25),
        ("add_to_cart", 18),
        ("recommendation_click", 12),
        ("recommendation_order", 6),
    ]
    for atype, count in types_weights:
        for _ in range(count):
            u = rng.choice(users)
            item = rng.choice(menu_items)
            db.session.add(
                UserActivity(
                    user_id=u.id,
                    activity_type=atype,
                    target_type="menu_item",
                    target_id=item.id,
                )
            )
            n += 1
    db.session.flush()
    return n


def _add_reviews(users: list[User], menu_items: list[MenuItem], rng: random.Random) -> int:
    added = 0
    for u in users:
        for item in rng.sample(menu_items, k=min(4, len(menu_items))):
            if Review.query.filter_by(user_id=u.id, menu_item_id=item.id).first():
                continue
            db.session.add(
                Review(
                    user_id=u.id,
                    menu_item_id=item.id,
                    rating=rng.randint(3, 5),
                    title="Seed review",
                    comment="Seeded for ML.",
                    is_approved=True,
                    is_flagged=False,
                )
            )
            added += 1
    db.session.flush()
    return added


def seed_ml_dataset(reset: bool = False) -> dict:
    """
    Insert ML-oriented dummy data. Call inside Flask app context.

    Args:
        reset: If True, remove prior seed rows (marker email domain + slugs) first.

    Returns:
        Summary dict with counts and post-seed interaction matrix shape.
    """
    rng = random.Random(2026)

    existing_seed_users = User.query.filter(
        User.email.like(f"mlcust%@{SEED_EMAIL_DOMAIN}")
    ).count()
    if existing_seed_users > 0 and not reset:
        raise ValueError(
            "ML seed data already exists (users @%s). Re-run with reset=True / --reset."
            % (SEED_EMAIL_DOMAIN,)
        )

    if reset:
        _reset_seed_rows()

    categories = _ensure_categories()
    menu_items = _create_seed_menu_items(categories)
    users = _create_seed_customers(N_CUSTOMERS)

    all_seed_items = MenuItem.query.filter(MenuItem.slug.like(f"{SEED_SLUG_PREFIX}%")).all()
    pool = all_seed_items if len(all_seed_items) >= 10 else menu_items
    base = datetime.utcnow() - timedelta(days=120)

    for ui, user in enumerate(users):
        for oi in range(ORDERS_PER_USER):
            _delivered_order(
                user,
                pool,
                order_suffix=f"{ui}-{oi}-{uuid.uuid4().hex[:4]}",
                base_time=base + timedelta(days=ui * 3 + oi, hours=rng.randint(0, 20)),
                rng=rng,
            )
    db.session.commit()

    act_count = _add_user_activities(users, pool, rng)
    rev_count = _add_reviews(users, pool, rng)
    db.session.commit()

    from app.ml.feature_builder import build_interaction_matrix
    from app.seeding.bootstrap_accounts import ensure_default_admin_user

    ix = build_interaction_matrix()
    admin_inserted = False
    if os.getenv("FLASK_ENV", "development").lower() != "production":
        admin_inserted = ensure_default_admin_user()

    summary = {
        "seed_users": len(users),
        "seed_menu_items": len(all_seed_items) or len(menu_items),
        "delivered_order_batches": len(users) * ORDERS_PER_USER,
        "user_activities_added": act_count,
        "reviews_added": rev_count,
        "interaction_matrix_rows": len(ix),
        "interaction_users": int(ix["user_id"].nunique()) if not ix.empty else 0,
        "interaction_items": int(ix["menu_item_id"].nunique()) if not ix.empty else 0,
        "password_all_seed_users": "Seedpass123",
        "login_example": f"mlcust00@{SEED_EMAIL_DOMAIN}",
        "dev_admin_ensured": admin_inserted,
        "dev_admin_login": "admin@smarteats.com / admin123 (only if created; skipped in production)",
    }
    return summary
