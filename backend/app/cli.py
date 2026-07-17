"""
Flask CLI commands for database management.
"""

import click
import random
from datetime import datetime, timedelta
from app.extensions import db
from app.models import (
    User, UserPreference, Category, MenuItem, Order, OrderItem,
    Review, UserActivity
)


def seed_db():
    """Seed the database with initial data"""
    click.echo("Seeding database...")
    
    # Clean up existing data except admin
    try:
        UserActivity.query.delete()
        Review.query.delete()
        OrderItem.query.delete()
        Order.query.delete()
        MenuItem.query.delete()
        Category.query.delete()
        UserPreference.query.delete()
        User.query.filter(User.role != 'admin').delete()
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        click.echo(f"Warning: Could not clear existing data: {e}")

    # Create admin user
    from app.seeding.bootstrap_accounts import ensure_default_admin_user
    if ensure_default_admin_user():
        click.echo("Created admin user (admin@smarteats.com / admin123)")
        
    # Categories
    categories_data = [
        ("Breakfast", "breakfast", 1),
        ("Lunch", "lunch", 2),
        ("Dinner", "dinner", 3),
        ("Snacks", "snacks", 4),
        ("Beverages", "beverages", 5)
    ]
    categories = {}
    for name, slug, order in categories_data:
        cat = Category(name=name, slug=slug, display_order=order)
        db.session.add(cat)
        categories[name] = cat
    db.session.commit()
    
    # 100 Menu Items (20 per category)
    base_menu_items = {
        "Breakfast": [
            ("Pancakes", 150, True, False), ("Waffles", 160, True, False), ("Omelette", 90, False, False),
            ("Avocado Toast", 200, True, True), ("French Toast", 170, True, False), ("Fruit Bowl", 120, True, True),
            ("Granola Bowl", 140, True, False), ("Bagel & Cream Cheese", 110, True, False), ("Breakfast Burrito", 190, False, False),
            ("Eggs Benedict", 220, False, False), ("Masala Dosa", 180, True, True), ("Idli Sambar", 120, True, True),
            ("Poha", 100, True, True), ("Aloo Paratha", 130, True, False), ("Upma", 90, True, True),
            ("Chhole Bhature", 150, True, False), ("Hash Browns", 80, True, True), ("Croissant", 100, True, False),
            ("Muffin", 90, True, False), ("Smoothie Bowl", 180, True, True)
        ],
        "Lunch": [
            ("Chicken Biryani", 280, False, False), ("Veg Biryani", 220, True, True), ("Paneer Tikka Wrap", 180, True, False),
            ("Grilled Chicken Salad", 240, False, False), ("Fish and Chips", 350, False, False), ("Mushroom Risotto", 310, True, False),
            ("Thali Combo", 299, True, False), ("Dal Makhani", 200, True, False), ("Palak Paneer", 220, True, False),
            ("Chicken Curry", 250, False, False), ("Caesar Salad", 210, False, False), ("Beef Burger", 350, False, False),
            ("Veggie Burger", 220, True, False), ("Chicken Wrap", 200, False, False), ("Pasta Alfredo", 280, True, False),
            ("Quinoa Salad", 230, True, True), ("Club Sandwich", 190, False, False), ("Margherita Pizza", 250, True, False),
            ("Sushi Roll", 320, False, False), ("Pad Thai", 270, False, False)
        ],
        "Dinner": [
            ("Tandoori Chicken", 380, False, False), ("Butter Chicken", 320, False, False), ("Dal Tadka", 180, True, True),
            ("Mix Grill", 550, False, False), ("Malai Kofta", 250, True, False), ("Fish Curry", 350, False, False),
            ("Mutton Rogan Josh", 420, False, False), ("Kadai Paneer", 240, True, False), ("Garlic Naan", 60, True, False),
            ("Veg Pulao", 180, True, True), ("Steak", 600, False, False), ("Salmon Filet", 550, False, False),
            ("Spaghetti Bolognese", 320, False, False), ("Lamb Chops", 580, False, False), ("Prawn Curry", 450, False, False),
            ("BBQ Ribs", 480, False, False), ("Vegetable Stir Fry", 220, True, True), ("Chicken Fajitas", 340, False, False),
            ("Beef Stew", 380, False, False), ("Ravioli", 290, True, False)
        ],
        "Snacks": [
            ("Samosa", 50, True, True), ("French Fries", 100, True, True), ("Chicken Wings", 220, False, False),
            ("Spring Rolls", 150, True, True), ("Nachos", 180, True, False), ("Pani Puri", 60, True, True),
            ("Onion Rings", 120, True, True), ("Momos", 140, True, False), ("Garlic Bread", 110, True, False),
            ("Cheese Balls", 160, True, False), ("Tacos", 180, False, False), ("Quesadilla", 200, True, False),
            ("Bruschetta", 150, True, True), ("Stuffed Mushrooms", 190, True, False), ("Chicken Nuggets", 170, False, False),
            ("Fish Fingers", 210, False, False), ("Jalapeno Poppers", 180, True, False), ("Potato Wedges", 130, True, True),
            ("Edamame", 120, True, True), ("Popcorn", 80, True, True)
        ],
        "Beverages": [
            ("Masala Chai", 40, True, False), ("Cold Coffee", 120, True, False), ("Mango Lassi", 90, True, False),
            ("Fresh Lime Soda", 60, True, True), ("Cappuccino", 140, True, False), ("Green Tea", 70, True, True),
            ("Oreo Shake", 160, True, False), ("Iced Tea", 80, True, True), ("Orange Juice", 100, True, True),
            ("Mojito", 150, True, True), ("Espresso", 90, True, True), ("Latte", 130, True, False),
            ("Strawberry Smoothie", 150, True, False), ("Apple Juice", 100, True, True), ("Lemonade", 70, True, True),
            ("Hot Chocolate", 120, True, False), ("Diet Coke", 60, True, True), ("Water Bottle", 20, True, True),
            ("Milkshake", 140, True, False), ("Ginger Ale", 80, True, True)
        ]
    }

    menu_items = []
    for cat_name, items in base_menu_items.items():
        for name, price, veg, vegan in items:
            item = MenuItem(
                name=name,
                slug=name.lower().replace(" ", "-"),
                description=f"Delicious {name.lower()} prepared fresh.",
                price=price,
                category_id=categories[cat_name].id,
                vegetarian=veg,
                vegan=vegan,
                halal=True,
                gluten_free=random.choice([True, False]),
                spice_level=random.randint(1, 4),
                calories=random.randint(100, 800),
                is_available=True,
                avg_rating=round(3.5 + random.random() * 1.5, 2),
                total_orders=random.randint(50, 500)
            )
            db.session.add(item)
            menu_items.append(item)
    db.session.commit()
    click.echo(f"Created {len(menu_items)} menu items across 5 categories")

    # 10 Users
    user_profiles = [
        ("john", "John", "Doe", "john@example.com", "9876543210", "Mumbai"),
        ("jane", "Jane", "Smith", "jane@example.com", "9876543211", "Delhi"),
        ("mike", "Mike", "Ross", "mike@example.com", "9876543212", "Bangalore"),
        ("sara", "Sara", "Ali", "sara@example.com", "9876543213", "Pune"),
        ("david", "David", "Chen", "david@example.com", "9876543214", "Hyderabad"),
        ("emma", "Emma", "Watson", "emma@example.com", "9876543215", "Chennai"),
        ("rahul", "Rahul", "Sharma", "rahul@example.com", "9876543216", "Kolkata"),
        ("priya", "Priya", "Patel", "priya@example.com", "9876543217", "Ahmedabad"),
        ("alex", "Alex", "Hunter", "alex@example.com", "9876543218", "Jaipur"),
        ("zara", "Zara", "Khan", "zara@example.com", "9876543219", "Lucknow"),
    ]

    customers = []
    for username, fname, lname, email, phone, city in user_profiles:
        cust = User(
            username=username,
            email=email,
            role="customer",
            first_name=fname,
            last_name=lname,
            phone=phone,
            city=city,
            default_address=f"123 Main St, {city}",
            is_active=True,
            profile_completed=True
        )
        cust.password = "password123"
        db.session.add(cust)
        db.session.commit()
        customers.append(cust)

        # Random preferences
        prefs = UserPreference(
            user_id=cust.id,
            vegetarian=random.choice([True, False]),
            vegan=random.choice([True, False, False, False]),
            halal=True,
            gluten_free=random.choice([True, False, False]),
            spice_tolerance=random.randint(1, 5),
            budget_min=random.randint(50, 150),
            budget_max=random.randint(300, 800),
            preferred_cuisines=random.choice(["Italian,Mexican", "Indian,Chinese", "Continental", "Indian", "Fast Food"])
        )
        db.session.add(prefs)
    db.session.commit()
    click.echo(f"Created {len(customers)} users")

    # Generate Interactions: Orders, OrderItems, Reviews
    total_orders = 0
    total_reviews = 0
    for customer in customers:
        reviewed_items = set()
        num_orders = random.randint(5, 12)
        for i in range(num_orders):
            # random order date in past 30 days
            days_ago = random.randint(1, 30)
            hours_ago = random.randint(0, 23)
            order_date = datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)

            order = Order(
                user_id=customer.id,
                order_id=f"SMART{customer.id:03d}{i:04d}{random.randint(10,99)}",
                status="delivered",
                subtotal=0,
                delivery_fee=49,
                tax=0,
                total_amount=0,
                payment_method=random.choice(["COD", "CARD", "UPI"]),
                payment_status="paid",
                ordered_at=order_date,
                confirmed_at=order_date + timedelta(minutes=5),
                delivered_at=order_date + timedelta(minutes=45)
            )
            db.session.add(order)
            db.session.flush()

            # Add 2-5 items to order
            order_items_count = random.randint(2, 5)
            items = random.sample(menu_items, order_items_count)
            
            subtotal = 0
            for item in items:
                qty = random.randint(1, 3)
                item_subtotal = item.price * qty
                subtotal += item_subtotal
                oi = OrderItem(
                    order_id=order.id,
                    menu_item_id=item.id,
                    item_name=item.name,
                    unit_price=item.price,
                    quantity=qty,
                    subtotal=item_subtotal
                )
                db.session.add(oi)

                # 30% chance to leave a review
                if item.id not in reviewed_items and random.random() < 0.3:
                    review = Review(
                        user_id=customer.id,
                        menu_item_id=item.id,
                        rating=random.randint(3, 5),
                        title="Good choice",
                        comment=random.choice(["Loved it!", "Tasty and fresh.", "Will order again.", "Nice flavors.", "Good portion size."]),
                        is_approved=True,
                        is_flagged=False
                    )
                    db.session.add(review)
                    reviewed_items.add(item.id)
                    total_reviews += 1

            order.subtotal = subtotal
            order.tax = round(subtotal * 0.08, 2)
            order.total_amount = round(subtotal + 49 + order.tax, 2)
            total_orders += 1
            
        db.session.commit()

    # Generate User Activities
    total_activities = 0
    activity_types = ['page_view', 'item_view', 'item_click', 'add_to_cart', 'remove_from_cart', 'search', 'category_browse', 'login']
    for customer in customers:
        for _ in range(random.randint(40, 100)):
            act_type = random.choice(activity_types)
            act_date = datetime.utcnow() - timedelta(days=random.randint(1, 30), hours=random.randint(0, 23))
            target_id = random.choice(menu_items).id if act_type in ['item_view', 'item_click', 'add_to_cart', 'remove_from_cart'] else None
            activity = UserActivity(
                user_id=customer.id,
                activity_type=act_type,
                target_type='menu_item' if target_id else None,
                target_id=target_id,
                session_id=f"sess_{customer.id}_{random.randint(1000, 9999)}",
                ip_address=f"192.168.1.{random.randint(1, 255)}",
                created_at=act_date
            )
            db.session.add(activity)
            total_activities += 1
    db.session.commit()

    click.echo(f"Created {total_orders} total orders, {total_reviews} reviews, and {total_activities} user activities")
    click.echo("Database seeding complete!")
    click.echo("\nTest credentials:")
    click.echo("  Admin: admin@smarteats.com / admin123")
    click.echo("  Customer: john@example.com / password123")


def create_admin_user(email):
    """Create or promote a user to admin role"""
    user = User.query.filter_by(email=email).first()
    
    if user:
        user.role = "admin"
        user.profile_completed = True
        db.session.commit()
        click.echo(f"Promoted {email} to admin")
    else:
        password = click.prompt("Enter password", hide_input=True)
        user = User(
            username=email.split("@")[0],
            email=email,
            role="admin",
            is_active=True,
            profile_completed=True
        )
        user.password = password
        db.session.add(user)
        db.session.commit()
        click.echo(f"Created admin user: {email}")
