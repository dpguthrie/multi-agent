import random
import sqlite3
from datetime import datetime, timedelta

from faker import Faker

fake = Faker()

# Configuration
NUM_RESTAURANTS = 50
NUM_CUSTOMERS = 500
NUM_DRIVERS = 100
NUM_ORDERS = 2000
REVIEW_PERCENTAGE = 0.7  # 70% of delivered orders get reviewed


# Database setup
def create_database(db_name="doordash.db"):
    """Create the database and all tables"""
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    # Read and execute the schema
    with open("schema.sql") as f:
        schema = f.read()
        # Execute each statement separately
        for statement in schema.split(";"):
            if statement.strip():
                cursor.execute(statement)

    conn.commit()
    return conn


def generate_restaurants(cursor, num_restaurants):
    """Generate restaurant data"""
    cuisines = [
        "Italian",
        "Chinese",
        "Mexican",
        "Japanese",
        "Indian",
        "Thai",
        "American",
        "Mediterranean",
        "Korean",
        "Vietnamese",
        "Greek",
        "French",
    ]

    restaurants = []
    for i in range(num_restaurants):
        restaurant = (
            fake.company() + (" Restaurant" if random.random() > 0.5 else " Kitchen"),
            fake.text(max_nb_chars=200),
            fake.phone_number(),
            fake.email(),
            fake.street_address(),
            fake.secondary_address() if random.random() > 0.7 else None,
            fake.city(),
            fake.state_abbr(),
            fake.zipcode(),
            float(fake.latitude()),
            float(fake.longitude()),
            random.choice(cuisines),
            random.randint(1, 4),  # price range
            round(random.uniform(3.5, 5.0), 2),  # average rating
            random.randint(10, 500),  # total reviews
            1,  # is_active
            round(random.uniform(15.0, 30.0), 2),  # commission rate
        )
        restaurants.append(restaurant)

    cursor.executemany(
        """
        INSERT INTO restaurants (name, description, phone, email, address_line1, 
        address_line2, city, state, zip_code, latitude, longitude, cuisine_type,
        price_range, average_rating, total_reviews, is_active, commission_rate)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        restaurants,
    )

    return cursor.lastrowid


def generate_customers(cursor, num_customers):
    """Generate customer data"""
    customers = []
    for i in range(num_customers):
        customer = (
            fake.first_name(),
            fake.last_name(),
            fake.email(),
            fake.phone_number(),
            fake.street_address(),
            fake.secondary_address() if random.random() > 0.7 else None,
            fake.city(),
            fake.state_abbr(),
            fake.zipcode(),
        )
        customers.append(customer)

    cursor.executemany(
        """
        INSERT INTO customers (first_name, last_name, email, phone, address_line1,
        address_line2, city, state, zip_code)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        customers,
    )


def generate_drivers(cursor, num_drivers):
    """Generate driver data"""
    vehicles = ["Car", "Bike", "Scooter", "Motorcycle"]
    drivers = []

    for i in range(num_drivers):
        driver = (
            fake.first_name(),
            fake.last_name(),
            fake.phone_number(),
            fake.email(),
            random.choice(vehicles),
            fake.license_plate(),
            round(random.uniform(4.0, 5.0), 2),
            random.randint(0, 1000),
            1,  # is_active
        )
        drivers.append(driver)

    cursor.executemany(
        """
        INSERT INTO drivers (first_name, last_name, phone, email, vehicle_type,
        license_plate, average_rating, total_deliveries, is_active)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        drivers,
    )


def generate_menus_and_items(cursor, num_restaurants):
    """Generate menus and menu items for each restaurant"""
    categories = ["Appetizer", "Main Course", "Dessert", "Beverage", "Side Dish"]

    menu_items_list = [
        # Appetizers
        ("Spring Rolls", "Crispy vegetable spring rolls", 6.99, "Appetizer"),
        ("Mozzarella Sticks", "Breaded mozzarella with marinara", 7.99, "Appetizer"),
        ("Chicken Wings", "Spicy buffalo wings", 11.99, "Appetizer"),
        ("Calamari", "Fried calamari rings", 12.99, "Appetizer"),
        ("Bruschetta", "Tomato and basil on toasted bread", 8.99, "Appetizer"),
        # Main Courses
        ("Margherita Pizza", "Classic tomato and mozzarella pizza", 14.99, "Main Course"),
        ("Pasta Carbonara", "Creamy pasta with bacon", 16.99, "Main Course"),
        ("Chicken Teriyaki", "Grilled chicken with teriyaki sauce", 15.99, "Main Course"),
        ("Beef Burger", "Angus beef burger with fries", 13.99, "Main Course"),
        ("Pad Thai", "Traditional Thai noodles", 14.99, "Main Course"),
        ("Sushi Roll Combo", "Assorted sushi rolls", 19.99, "Main Course"),
        ("Steak Frites", "Ribeye steak with french fries", 28.99, "Main Course"),
        ("Chicken Tikka Masala", "Indian curry with rice", 16.99, "Main Course"),
        ("Fish and Chips", "Battered fish with chips", 17.99, "Main Course"),
        ("Vegetable Stir Fry", "Mixed vegetables with tofu", 13.99, "Main Course"),
        # Desserts
        ("Tiramisu", "Classic Italian dessert", 7.99, "Dessert"),
        ("Chocolate Lava Cake", "Warm chocolate cake", 8.99, "Dessert"),
        ("Cheesecake", "New York style cheesecake", 7.99, "Dessert"),
        ("Ice Cream Sundae", "Three scoops with toppings", 6.99, "Dessert"),
        # Beverages
        ("Soft Drink", "Coca-Cola, Sprite, or Fanta", 2.99, "Beverage"),
        ("Iced Tea", "Freshly brewed iced tea", 3.49, "Beverage"),
        ("Lemonade", "Fresh squeezed lemonade", 3.99, "Beverage"),
        ("Coffee", "Hot brewed coffee", 2.99, "Beverage"),
        # Sides
        ("French Fries", "Crispy golden fries", 4.99, "Side Dish"),
        ("Caesar Salad", "Romaine with caesar dressing", 6.99, "Side Dish"),
        ("Garlic Bread", "Toasted bread with garlic butter", 4.99, "Side Dish"),
    ]

    for restaurant_id in range(1, num_restaurants + 1):
        # Create main menu for restaurant
        cursor.execute(
            """
            INSERT INTO menus (restaurant_id, name, description, is_active)
            VALUES (?, ?, ?, ?)
        """,
            (restaurant_id, "Main Menu", "Our regular menu", 1),
        )

        menu_id = cursor.lastrowid

        # Add random selection of items to this menu
        num_items = random.randint(15, 25)
        selected_items = random.sample(menu_items_list, num_items)

        for item_name, description, base_price, category in selected_items:
            # Add some price variation
            price = round(base_price * random.uniform(0.9, 1.2), 2)

            cursor.execute(
                """
                INSERT INTO menu_items (menu_id, name, description, price, category,
                is_available, preparation_time_minutes, calories, is_vegetarian, is_vegan,
                is_gluten_free)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    menu_id,
                    item_name,
                    description,
                    price,
                    category,
                    random.random() > 0.05,  # 95% available
                    random.randint(10, 45),
                    random.randint(200, 1200)
                    if category != "Beverage"
                    else random.randint(50, 300),
                    random.random() > 0.6,
                    random.random() > 0.8,
                    random.random() > 0.7,
                ),
            )


def generate_restaurant_hours(cursor, num_restaurants):
    """Generate operating hours for restaurants"""
    for restaurant_id in range(1, num_restaurants + 1):
        for day in range(7):  # 0-6 for Monday-Sunday
            # Some restaurants closed on certain days
            if random.random() > 0.9:  # 10% chance of being closed
                cursor.execute(
                    """
                    INSERT INTO restaurant_hours (restaurant_id, day_of_week, is_closed)
                    VALUES (?, ?, ?)
                """,
                    (restaurant_id, day, 1),
                )
            else:
                open_hour = random.choice([7, 8, 9, 10, 11])
                close_hour = random.choice([20, 21, 22, 23, 0])

                cursor.execute(
                    """
                    INSERT INTO restaurant_hours (restaurant_id, day_of_week, 
                    open_time, close_time, is_closed)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (
                        restaurant_id,
                        day,
                        f"{open_hour:02d}:00:00",
                        f"{close_hour:02d}:00:00" if close_hour > 0 else "00:00:00",
                        0,
                    ),
                )


def generate_orders(cursor, num_orders, num_customers, num_restaurants, num_drivers):
    """Generate orders with items"""
    statuses = ["delivered", "delivered", "delivered", "delivered", "cancelled", "pending"]
    payment_methods = ["Credit Card", "Debit Card", "PayPal", "Apple Pay", "Google Pay"]

    # Get all menu items grouped by restaurant
    cursor.execute("""
        SELECT mi.menu_item_id, mi.menu_id, mi.price, m.restaurant_id
        FROM menu_items mi
        JOIN menus m ON mi.menu_id = m.menu_id
    """)
    menu_items = cursor.fetchall()

    # Group by restaurant
    restaurant_items = {}
    for item_id, menu_id, price, rest_id in menu_items:
        if rest_id not in restaurant_items:
            restaurant_items[rest_id] = []
        restaurant_items[rest_id].append((item_id, price))

    # Generate orders over the past 6 months
    end_date = datetime.now()
    start_date = end_date - timedelta(days=180)

    for i in range(num_orders):
        customer_id = random.randint(1, num_customers)
        restaurant_id = random.randint(1, num_restaurants)
        driver_id = random.randint(1, num_drivers)
        status = random.choice(statuses)

        # Random order date within the past 6 months
        order_date = start_date + timedelta(
            days=random.randint(0, 180), hours=random.randint(10, 22), minutes=random.randint(0, 59)
        )

        # Calculate order totals
        subtotal = 0
        order_items_data = []

        # Get items for this restaurant
        if restaurant_id in restaurant_items:
            items = restaurant_items[restaurant_id]
            num_items = random.randint(1, 5)

            for _ in range(num_items):
                item_id, price = random.choice(items)
                quantity = random.randint(1, 3)
                item_subtotal = price * quantity
                subtotal += item_subtotal
                order_items_data.append((item_id, quantity, price, item_subtotal))

        # Calculate fees
        tax = round(subtotal * 0.0875, 2)  # 8.75% tax
        delivery_fee = round(random.uniform(2.99, 5.99), 2)
        service_fee = round(subtotal * 0.10, 2)  # 10% service fee
        discount = round(random.uniform(0, subtotal * 0.2), 2) if random.random() > 0.7 else 0
        tip = round(random.uniform(2, subtotal * 0.25), 2) if random.random() > 0.2 else 0

        total = subtotal + tax + delivery_fee + service_fee - discount + tip

        # Delivery times
        estimated_delivery = order_date + timedelta(minutes=random.randint(30, 60))
        actual_delivery = None
        if status == "delivered":
            actual_delivery = order_date + timedelta(minutes=random.randint(25, 75))

        # Get customer address
        cursor.execute(
            "SELECT address_line1, city, state, zip_code FROM customers WHERE customer_id = ?",
            (customer_id,),
        )
        customer_addr = cursor.fetchone()

        # Insert order
        cursor.execute(
            """
            INSERT INTO orders (customer_id, restaurant_id, driver_id, order_number,
            order_date, subtotal, tax, delivery_fee, service_fee, discount_amount,
            tip_amount, total_amount, status, payment_method, delivery_address_line1,
            delivery_city, delivery_state, delivery_zip_code, estimated_delivery_time,
            actual_delivery_time)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                customer_id,
                restaurant_id,
                driver_id,
                f"ORD-{fake.uuid4()[:8].upper()}",
                order_date,
                subtotal,
                tax,
                delivery_fee,
                service_fee,
                discount,
                tip,
                total,
                status,
                random.choice(payment_methods),
                customer_addr[0],
                customer_addr[1],
                customer_addr[2],
                customer_addr[3],
                estimated_delivery,
                actual_delivery,
            ),
        )

        order_id = cursor.lastrowid

        # Insert order items
        for item_id, quantity, price, item_subtotal in order_items_data:
            special_instructions = fake.sentence() if random.random() > 0.8 else None
            cursor.execute(
                """
                INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price,
                special_instructions, subtotal)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (order_id, item_id, quantity, price, special_instructions, item_subtotal),
            )

        # Insert order status history
        status_progression = [
            "pending",
            "confirmed",
            "preparing",
            "ready",
            "picked_up",
            "delivered",
        ]
        if status == "cancelled":
            status_progression = ["pending", "confirmed", "cancelled"]
        elif status == "pending":
            status_progression = ["pending"]

        current_time = order_date
        for status_item in status_progression:
            cursor.execute(
                """
                INSERT INTO order_status_history (order_id, status, timestamp)
                VALUES (?, ?, ?)
            """,
                (order_id, status_item, current_time),
            )
            current_time += timedelta(minutes=random.randint(5, 15))


def generate_reviews(cursor):
    """Generate reviews for delivered orders"""
    cursor.execute("""
        SELECT order_id, customer_id, restaurant_id, actual_delivery_time
        FROM orders
        WHERE status = 'delivered'
    """)
    delivered_orders = cursor.fetchall()

    positive_comments = [
        "Great food! Delivered quickly and still hot.",
        "Amazing taste, will order again!",
        "Excellent service and delicious food.",
        "Best restaurant on the platform!",
        "Food was fresh and packaging was great.",
    ]

    neutral_comments = [
        "Food was okay, nothing special.",
        "Decent meal, reasonable price.",
        "It was fine, met expectations.",
    ]

    negative_comments = [
        "Food arrived cold and late.",
        "Not what I expected, disappointed.",
        "Poor quality for the price.",
        "Order was missing items.",
    ]

    for order_id, customer_id, restaurant_id, delivery_time in delivered_orders:
        if random.random() < REVIEW_PERCENTAGE:
            # Generate rating
            rating = random.choices([5, 4, 3, 2, 1], weights=[50, 30, 10, 7, 3])[0]
            food_rating = random.randint(max(1, rating - 1), min(5, rating + 1))
            delivery_rating = random.randint(max(1, rating - 1), min(5, rating + 1))

            # Select appropriate comment
            if rating >= 4:
                comment = random.choice(positive_comments)
            elif rating == 3:
                comment = random.choice(neutral_comments)
            else:
                comment = random.choice(negative_comments)

            review_date = datetime.fromisoformat(delivery_time) + timedelta(
                hours=random.randint(1, 48)
            )

            cursor.execute(
                """
                INSERT INTO reviews (order_id, customer_id, restaurant_id, rating,
                food_rating, delivery_rating, comment, review_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    order_id,
                    customer_id,
                    restaurant_id,
                    rating,
                    food_rating,
                    delivery_rating,
                    comment,
                    review_date,
                ),
            )


def main():
    """Main function to generate all data"""
    print("Creating database...")
    conn = sqlite3.connect("doordash.db")
    cursor = conn.cursor()

    # Execute schema (you'll need to paste the schema here or read from file)
    # For this example, we'll assume schema is in a separate file

    print(f"Generating {NUM_RESTAURANTS} restaurants...")
    generate_restaurants(cursor, NUM_RESTAURANTS)

    print(f"Generating {NUM_CUSTOMERS} customers...")
    generate_customers(cursor, NUM_CUSTOMERS)

    print(f"Generating {NUM_DRIVERS} drivers...")
    generate_drivers(cursor, NUM_DRIVERS)

    print("Generating menus and menu items...")
    generate_menus_and_items(cursor, NUM_RESTAURANTS)

    print("Generating restaurant hours...")
    generate_restaurant_hours(cursor, NUM_RESTAURANTS)

    print(f"Generating {NUM_ORDERS} orders with items...")
    generate_orders(cursor, NUM_ORDERS, NUM_CUSTOMERS, NUM_RESTAURANTS, NUM_DRIVERS)

    print("Generating reviews...")
    generate_reviews(cursor)

    conn.commit()

    # Print summary statistics
    cursor.execute("SELECT COUNT(*) FROM restaurants")
    print("\nDatabase created successfully!")
    print(f"Total restaurants: {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM customers")
    print(f"Total customers: {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM orders")
    print(f"Total orders: {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM order_items")
    print(f"Total order items: {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM reviews")
    print(f"Total reviews: {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM menu_items")
    print(f"Total menu items: {cursor.fetchone()[0]}")

    conn.close()
    print("\nDatabase file: doordash.db")


if __name__ == "__main__":
    main()
