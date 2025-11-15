"""
Database Setup Script for E-commerce SQL Generator
Creates SQLite database with realistic sample data for testing NL to SQL conversion
"""

import sqlite3
from datetime import datetime, timedelta
import random


def create_database(db_path="ecommerce.db"):
    """Create and populate the e-commerce database"""

    # Connect to database (creates if doesn't exist)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Drop existing tables if they exist
    print("Dropping existing tables...")
    cursor.execute("DROP TABLE IF EXISTS reviews")
    cursor.execute("DROP TABLE IF EXISTS order_items")
    cursor.execute("DROP TABLE IF EXISTS orders")
    cursor.execute("DROP TABLE IF EXISTS products")
    cursor.execute("DROP TABLE IF EXISTS categories")
    cursor.execute("DROP TABLE IF EXISTS customers")

    # Create tables
    print("Creating tables...")

    # Customers table
    cursor.execute("""
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            join_date DATE NOT NULL,
            country TEXT NOT NULL,
            age INTEGER
        )
    """)

    # Categories table
    cursor.execute("""
        CREATE TABLE categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT
        )
    """)

    # Products table
    cursor.execute("""
        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category_id INTEGER,
            price REAL NOT NULL,
            stock_quantity INTEGER DEFAULT 0,
            brand TEXT,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
    """)

    # Orders table
    cursor.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            order_date DATE NOT NULL,
            total_amount REAL NOT NULL,
            status TEXT CHECK(status IN ('pending', 'processing', 'shipped', 'delivered', 'cancelled')),
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)

    # Order items table
    cursor.execute("""
        CREATE TABLE order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_id INTEGER,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)

    # Reviews table
    cursor.execute("""
        CREATE TABLE reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            customer_id INTEGER,
            rating INTEGER CHECK(rating >= 1 AND rating <= 5),
            review_text TEXT,
            review_date DATE NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products(id),
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)

    print("Tables created successfully!")

    # Insert sample data
    print("Inserting sample data...")

    # Sample categories
    categories = [
        ("Electronics", "Electronic devices and accessories"),
        ("Clothing", "Fashion and apparel"),
        ("Home & Garden", "Home improvement and garden supplies"),
        ("Sports & Outdoors", "Sports equipment and outdoor gear"),
        ("Books", "Physical and digital books"),
        ("Toys & Games", "Toys, games, and puzzles"),
        ("Beauty & Health", "Beauty products and health items"),
        ("Automotive", "Car parts and accessories")
    ]

    cursor.executemany("INSERT INTO categories (name, description) VALUES (?, ?)", categories)

    # Sample customers
    first_names = ["John", "Emma", "Michael", "Sophia", "William", "Olivia", "James", "Ava",
                   "Robert", "Isabella", "David", "Mia", "Richard", "Charlotte", "Thomas", "Amelia",
                   "Daniel", "Harper", "Matthew", "Evelyn", "Donald", "Abigail", "Mark", "Emily",
                   "Paul", "Elizabeth", "Steven", "Sofia", "Andrew", "Avery", "Joshua", "Ella",
                   "Kenneth", "Madison", "Kevin", "Scarlett", "Brian", "Victoria", "George", "Aria",
                   "Timothy", "Grace", "Ronald", "Chloe", "Edward", "Camila", "Jason", "Penelope",
                   "Jeffrey", "Riley", "Ryan", "Layla", "Jacob", "Lillian", "Gary", "Nora",
                   "Nicholas", "Zoey", "Eric", "Mila", "Jonathan", "Aubrey"]

    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
                  "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
                  "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
                  "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson"]

    countries = ["USA", "UK", "Canada", "Australia", "Germany", "France", "Spain", "Italy",
                 "Netherlands", "Sweden", "Norway", "Japan", "South Korea", "Singapore"]

    customers = []
    used_emails = set()
    for i in range(500):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        # Ensure unique email by adding a number if needed
        base_email = f"{name.lower().replace(' ', '.')}"
        email = f"{base_email}@email.com"
        counter = 1
        while email in used_emails:
            email = f"{base_email}{counter}@email.com"
            counter += 1
        used_emails.add(email)

        join_date = (datetime.now() - timedelta(days=random.randint(30, 1095))).strftime('%Y-%m-%d')
        country = random.choice(countries)
        age = random.randint(18, 75)
        customers.append((name, email, join_date, country, age))

    cursor.executemany("INSERT INTO customers (name, email, join_date, country, age) VALUES (?, ?, ?, ?, ?)",
                      customers)

    # Sample products - expanded list
    product_templates = {
        1: [  # Electronics
            ("iPhone 14 Pro", 999.99, "Apple"), ("Samsung Galaxy S23", 899.99, "Samsung"),
            ("MacBook Pro 16\"", 2499.99, "Apple"), ("Dell XPS 15", 1799.99, "Dell"),
            ("Sony WH-1000XM5 Headphones", 399.99, "Sony"), ("iPad Air", 599.99, "Apple"),
            ("AirPods Pro", 249.99, "Apple"), ("Samsung 55\" QLED TV", 1299.99, "Samsung"),
            ("Nintendo Switch", 299.99, "Nintendo"), ("PlayStation 5", 499.99, "Sony"),
            ("Wireless Mouse", 29.99, "Logitech"), ("Mechanical Keyboard", 149.99, "Corsair"),
            ("USB-C Hub", 49.99, "Anker"), ("Webcam 1080p", 79.99, "Logitech"),
            ("Gaming Monitor 27\"", 349.99, "ASUS"), ("Bluetooth Speaker", 129.99, "JBL"),
            ("Smart Watch", 399.99, "Apple"), ("Fitness Tracker", 149.99, "Fitbit"),
            ("Wireless Earbuds", 179.99, "Sony"), ("External SSD 1TB", 119.99, "Samsung"),
        ],
        2: [  # Clothing
            ("Men's Running Shoes", 89.99, "Nike"), ("Women's Yoga Pants", 49.99, "Lululemon"),
            ("Denim Jeans", 79.99, "Levi's"), ("Leather Jacket", 299.99, "Zara"),
            ("Cotton T-Shirt Pack", 29.99, "Hanes"), ("Winter Coat", 199.99, "North Face"),
            ("Sneakers", 119.99, "Adidas"), ("Dress Shirt", 59.99, "Calvin Klein"),
            ("Hoodie", 69.99, "Champion"), ("Athletic Shorts", 34.99, "Under Armour"),
            ("Sweatpants", 44.99, "Nike"), ("Polo Shirt", 49.99, "Ralph Lauren"),
            ("Women's Dress", 89.99, "H&M"), ("Men's Belt", 39.99, "Fossil"),
            ("Socks Pack", 19.99, "Adidas"), ("Baseball Cap", 24.99, "New Era"),
            ("Winter Gloves", 29.99, "Columbia"), ("Scarf", 34.99, "Burberry"),
            ("Sandals", 54.99, "Birkenstock"), ("Boots", 149.99, "Timberland"),
        ],
        3: [  # Home & Garden
            ("Robot Vacuum", 349.99, "Roomba"), ("Air Purifier", 199.99, "Dyson"),
            ("Coffee Maker", 89.99, "Keurig"), ("Blender", 129.99, "Vitamix"),
            ("Garden Tool Set", 79.99, "Craftsman"), ("LED Desk Lamp", 45.99, "Phillips"),
            ("Throw Pillows Set", 39.99, "HomeGoods"), ("Bed Sheets Set", 59.99, "Brooklinen"),
            ("Kitchen Knife Set", 99.99, "Wusthof"), ("Cookware Set", 199.99, "All-Clad"),
            ("Dish Set", 79.99, "Corelle"), ("Curtains", 49.99, "IKEA"),
            ("Area Rug 5x7", 149.99, "Safavieh"), ("Wall Art Canvas", 69.99, "Wayfair"),
            ("Storage Bins Set", 34.99, "Sterilite"), ("Trash Can", 44.99, "Simplehuman"),
            ("Shower Curtain", 24.99, "mDesign"), ("Bath Towels Set", 39.99, "Pottery Barn"),
            ("Plant Pot Set", 29.99, "IKEA"), ("Garden Hose", 44.99, "Flexzilla"),
        ],
        4: [  # Sports & Outdoors
            ("Yoga Mat", 34.99, "Manduka"), ("Camping Tent", 249.99, "Coleman"),
            ("Bicycle", 599.99, "Trek"), ("Dumbbells Set", 149.99, "Bowflex"),
            ("Hiking Backpack", 89.99, "Osprey"), ("Fishing Rod", 119.99, "Shimano"),
            ("Treadmill", 899.99, "NordicTrack"), ("Exercise Ball", 24.99, "TRX"),
            ("Resistance Bands", 19.99, "Fit Simplify"), ("Jump Rope", 14.99, "Crossrope"),
            ("Foam Roller", 29.99, "TriggerPoint"), ("Water Bottle", 24.99, "Hydro Flask"),
            ("Tennis Racket", 129.99, "Wilson"), ("Basketball", 29.99, "Spalding"),
            ("Soccer Ball", 34.99, "Adidas"), ("Golf Clubs Set", 599.99, "Callaway"),
            ("Kayak", 499.99, "Perception"), ("Sleeping Bag", 79.99, "Coleman"),
            ("Cooler", 199.99, "YETI"), ("Binoculars", 149.99, "Nikon"),
        ],
        5: [  # Books
            ("The Great Gatsby", 14.99, "Penguin Classics"), ("Atomic Habits", 16.99, "Penguin Random House"),
            ("1984", 13.99, "Signet Classic"), ("Thinking Fast and Slow", 18.99, "Farrar Straus"),
            ("To Kill a Mockingbird", 12.99, "Harper Collins"), ("Harry Potter Set", 89.99, "Scholastic"),
            ("The Alchemist", 15.99, "HarperOne"), ("Sapiens", 19.99, "Harper"),
            ("Educated", 17.99, "Random House"), ("Becoming", 18.99, "Crown"),
            ("The Subtle Art", 16.99, "Harper"), ("Dune", 19.99, "Ace"),
            ("The Hobbit", 14.99, "Mariner Books"), ("Pride and Prejudice", 11.99, "Penguin"),
            ("The Catcher in the Rye", 13.99, "Little Brown"), ("Lord of the Flies", 12.99, "Penguin"),
        ],
        6: [  # Toys & Games
            ("LEGO Star Wars Set", 79.99, "LEGO"), ("Board Game - Catan", 49.99, "Catan Studio"),
            ("Action Figure Collection", 34.99, "Hasbro"), ("Puzzle 1000 pieces", 24.99, "Ravensburger"),
            ("Monopoly", 24.99, "Hasbro"), ("Chess Set", 39.99, "House of Staunton"),
            ("Playing Cards", 9.99, "Bicycle"), ("Rubik's Cube", 14.99, "Rubik's"),
            ("Remote Control Car", 59.99, "Traxxas"), ("Drone", 299.99, "DJI"),
            ("Barbie Doll", 19.99, "Mattel"), ("Hot Wheels Set", 29.99, "Mattel"),
            ("LEGO City Set", 49.99, "LEGO"), ("Nerf Blaster", 34.99, "Nerf"),
            ("Play-Doh Set", 19.99, "Hasbro"), ("Jenga", 14.99, "Hasbro"),
        ],
        7: [  # Beauty & Health
            ("Facial Cleanser", 24.99, "CeraVe"), ("Vitamin D Supplements", 15.99, "Nature Made"),
            ("Electric Toothbrush", 89.99, "Oral-B"), ("Hair Dryer", 69.99, "Dyson"),
            ("Skincare Set", 129.99, "Neutrogena"), ("Moisturizer", 34.99, "CeraVe"),
            ("Shampoo & Conditioner", 24.99, "Pantene"), ("Perfume", 89.99, "Chanel"),
            ("Makeup Palette", 49.99, "Urban Decay"), ("Lipstick Set", 39.99, "MAC"),
            ("Nail Polish Set", 19.99, "OPI"), ("Hair Straightener", 99.99, "GHD"),
            ("Body Lotion", 14.99, "Nivea"), ("Sunscreen SPF 50", 12.99, "Neutrogena"),
            ("Protein Powder", 44.99, "Optimum Nutrition"), ("Multivitamin", 19.99, "Centrum"),
        ],
        8: [  # Automotive
            ("Car Phone Mount", 19.99, "iOttie"), ("Dash Cam", 99.99, "Garmin"),
            ("Car Vacuum", 49.99, "Black+Decker"), ("Floor Mats Set", 39.99, "WeatherTech"),
            ("Tire Pressure Gauge", 12.99, "AstroAI"), ("Car Air Freshener Pack", 8.99, "Little Trees"),
            ("Jumper Cables", 24.99, "Energizer"), ("Car Cover", 79.99, "Budge"),
            ("Seat Covers", 49.99, "FH Group"), ("Steering Wheel Cover", 14.99, "SEG Direct"),
            ("Car Charger USB", 16.99, "Anker"), ("Windshield Sun Shade", 19.99, "EcoNour"),
            ("Emergency Kit", 39.99, "Lifeline"), ("Trunk Organizer", 29.99, "Drive Auto"),
        ],
    }

    products = []
    for category_id, items in product_templates.items():
        for name, price, brand in items:
            stock = random.randint(10, 300)
            products.append((name, category_id, price, stock, brand))

    cursor.executemany("INSERT INTO products (name, category_id, price, stock_quantity, brand) VALUES (?, ?, ?, ?, ?)",
                      products)

    # Sample orders (6000 orders)
    order_statuses = ['pending', 'processing', 'shipped', 'delivered', 'cancelled']
    orders = []

    num_products = len(products)
    for i in range(6000):
        customer_id = random.randint(1, 500)
        order_date = (datetime.now() - timedelta(days=random.randint(1, 730))).strftime('%Y-%m-%d')
        total_amount = round(random.uniform(20, 2000), 2)
        status = random.choices(order_statuses, weights=[5, 10, 15, 60, 10])[0]
        orders.append((customer_id, order_date, total_amount, status))

    cursor.executemany("INSERT INTO orders (customer_id, order_date, total_amount, status) VALUES (?, ?, ?, ?)",
                      orders)

    # Sample order items (18000+ items)
    print("Generating order items (this may take a moment)...")
    order_items = []
    for order_id in range(1, 6001):
        num_items = random.randint(1, 5)
        for _ in range(num_items):
            product_id = random.randint(1, num_products)
            quantity = random.randint(1, 3)
            # Get product price
            cursor.execute("SELECT price FROM products WHERE id = ?", (product_id,))
            price = cursor.fetchone()[0]
            order_items.append((order_id, product_id, quantity, price))

    cursor.executemany("INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)",
                      order_items)

    # Sample reviews (4000 reviews)
    review_texts = [
        "Excellent product! Highly recommended.",
        "Good quality for the price.",
        "Not what I expected, but okay.",
        "Terrible experience, would not buy again.",
        "Amazing! Exceeded my expectations.",
        "Decent product, nothing special.",
        "Love it! Will buy again.",
        "Poor quality, disappointed.",
        "Great value for money!",
        "Just okay, expected better.",
        "Fantastic! Best purchase ever.",
        "Would not recommend to others.",
        "Satisfied with the purchase.",
        "Could be better for the price.",
        "Outstanding quality and service!",
        "Mediocre at best.",
        "Superb product, five stars!",
        "Waste of money.",
        "Pretty good, meets expectations.",
        "Excellent craftsmanship!"
    ]

    print("Generating reviews...")
    reviews = []
    for _ in range(4000):
        product_id = random.randint(1, num_products)
        customer_id = random.randint(1, 500)
        rating = random.choices([1, 2, 3, 4, 5], weights=[5, 10, 15, 30, 40])[0]
        review_text = random.choice(review_texts)
        review_date = (datetime.now() - timedelta(days=random.randint(1, 730))).strftime('%Y-%m-%d')
        reviews.append((product_id, customer_id, rating, review_text, review_date))

    cursor.executemany("INSERT INTO reviews (product_id, customer_id, rating, review_text, review_date) VALUES (?, ?, ?, ?, ?)",
                      reviews)

    # Commit changes
    conn.commit()

    # Print statistics
    print("\n" + "="*50)
    print("DATABASE CREATED SUCCESSFULLY!")
    print("="*50)
    print(f"Customers: {cursor.execute('SELECT COUNT(*) FROM customers').fetchone()[0]}")
    print(f"Categories: {cursor.execute('SELECT COUNT(*) FROM categories').fetchone()[0]}")
    print(f"Products: {cursor.execute('SELECT COUNT(*) FROM products').fetchone()[0]}")
    print(f"Orders: {cursor.execute('SELECT COUNT(*) FROM orders').fetchone()[0]}")
    print(f"Order Items: {cursor.execute('SELECT COUNT(*) FROM order_items').fetchone()[0]}")
    print(f"Reviews: {cursor.execute('SELECT COUNT(*) FROM reviews').fetchone()[0]}")
    print("="*50 + "\n")

    # Close connection
    conn.close()

    return db_path


if __name__ == "__main__":
    create_database()
    print("Database setup complete! You can now run the Streamlit app.")
