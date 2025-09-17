import mysql.connector
from faker import Faker
import random
from datetime import datetime

fake = Faker()
Faker.seed(1867176)
random.seed(1867176)

DB_NAME = "ecommerce"
BATCH_SIZE = 1000


def create_tables(cursor):
    cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
    cursor.execute(f"CREATE DATABASE {DB_NAME}")
    cursor.execute(f"USE {DB_NAME}")

    cursor.execute("""
        CREATE TABLE users (
            user_id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100),
            email VARCHAR(100) UNIQUE,
            country VARCHAR(50),
            state VARCHAR(50),
            signup_date DATE
        )
    """)

    cursor.execute("""
        CREATE TABLE products (
            product_id INT AUTO_INCREMENT PRIMARY KEY,
            product_name VARCHAR(200),
            category VARCHAR(100),
            price DECIMAL(10,2)
        )
    """)

    cursor.execute("""
        CREATE TABLE orders (
            order_id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            product_id INT,
            order_date DATE,
            total_amount DECIMAL(10,2),
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE reviews (
            review_id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            product_id INT,
            rating INT,
            review_text TEXT,
            review_date DATE,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)


def insert_users(cursor, num_users=20000):
    users = []
    usa_users_added = 0
    usa_limit = 10  # keep as requested

    for i in range(num_users):
        name = fake.name()[:100]
        email = fake.unique.email()[:100]

        if usa_users_added < usa_limit:
            country = "USA"
            state = "CA" if usa_users_added < 3 else fake.state()[:50]
            usa_users_added += 1
        else:
            country = fake.country()[:50]
            state = fake.state()[:50]

        signup_date = fake.date_between(start_date="-5y", end_date="today")
        users.append((name, email, country, state, signup_date))

    for i in range(0, len(users), BATCH_SIZE):
        cursor.executemany("""
            INSERT INTO users (name, email, country, state, signup_date)
            VALUES (%s, %s, %s, %s, %s)
        """, users[i:i+BATCH_SIZE])
    print(f"Inserted {num_users} users (including {usa_limit} USA users)")


def insert_products(cursor, num_products=5000):
    categories = ["Electronics", "Clothing", "Books", "Home", "Toys", "Sports", "Beauty"]
    products = []
    for i in range(num_products):
        if i % 100 == 0:
            product_name = f"Laptop {fake.word().capitalize()}"
            category = "Electronics"
        else:
            product_name = fake.word().capitalize() + " " + fake.word().capitalize()
            category = random.choice(categories)
        price = round(random.uniform(5.0, 2000.0), 2)
        products.append((product_name, category, price))

    for i in range(0, len(products), BATCH_SIZE):
        cursor.executemany("""
            INSERT INTO products (product_name, category, price)
            VALUES (%s, %s, %s)
        """, products[i:i+BATCH_SIZE])
    print(f"Inserted {num_products} products")


def insert_orders(cursor, num_orders=100000, user_max=20000, product_max=5000):
    orders = []
    for i in range(num_orders):
        user_id = random.randint(1, user_max)
        product_id = random.randint(1, product_max)
        # Ensure some 2020 orders exist
        if i % 2000 == 0:  # about 50 orders in 2020
            order_date = fake.date_between_dates(
                date_start=datetime(2020, 1, 1),
                date_end=datetime(2020, 12, 31)
            )
        else:
            order_date = fake.date_between(start_date="-3y", end_date="today")
        total_amount = round(random.uniform(10.0, 5000.0), 2)
        orders.append((user_id, product_id, order_date, total_amount))

    for i in range(0, len(orders), BATCH_SIZE):
        cursor.executemany("""
            INSERT INTO orders (user_id, product_id, order_date, total_amount)
            VALUES (%s, %s, %s, %s)
        """, orders[i:i+BATCH_SIZE])
    print(f"Inserted {num_orders} orders")


def insert_reviews(cursor, num_reviews=50000, user_max=20000, product_max=5000):
    reviews = []
    for _ in range(num_reviews):
        user_id = random.randint(1, user_max)
        product_id = random.randint(1, product_max)
        rating = random.randint(1, 5)
        review_text = fake.sentence(nb_words=15)
        review_date = fake.date_between(start_date="-3y", end_date="today")
        reviews.append((user_id, product_id, rating, review_text, review_date))

    for i in range(0, len(reviews), BATCH_SIZE):
        cursor.executemany("""
            INSERT INTO reviews (user_id, product_id, rating, review_text, review_date)
            VALUES (%s, %s, %s, %s, %s)
        """, reviews[i:i+BATCH_SIZE])
    print(f"Inserted {num_reviews} reviews")


def main():
    connection = mysql.connector.connect(user="root", password="", host="localhost")
    cursor = connection.cursor()

    num_users = 20000
    num_products = 5000
    num_orders = 100000
    num_reviews = 50000

    create_tables(cursor)
    insert_users(cursor, num_users)
    insert_products(cursor, num_products)
    insert_orders(cursor, num_orders, user_max=num_users, product_max=num_products)
    insert_reviews(cursor, num_reviews, user_max=num_users, product_max=num_products)

    connection.commit()
    cursor.close()
    connection.close()
    print("Database population complete.")


if __name__ == "__main__":
    main()
