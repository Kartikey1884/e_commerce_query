import random
from faker import Faker
import psycopg2

fake = Faker()

# -----------------------------
# DATABASE CONNECTION
# -----------------------------

conn = psycopg2.connect(
    host="localhost",
    database="e_commerce",
    user="kartikey",
    password="Kartikey@123",
    port="5432"
)

cur = conn.cursor()

print("Connected to PostgreSQL 🚀")

# -----------------------------
# INSERT PRODUCTS (100)
# -----------------------------

categories = [
    "Electronics",
    "Clothing",
    "Books",
    "Home",
    "Sports",
    "Accessories"
]

for _ in range(100):

    name = fake.word().capitalize()
    description = fake.text(max_nb_chars=50)
    price = round(random.uniform(50, 50000), 2)
    category = random.choice(categories)
    in_stock = random.randint(1, 500)

    cur.execute("""
        INSERT INTO products
        (name, description, price, category, in_stock)
        VALUES (%s,%s,%s,%s,%s)
    """, (name, description, price, category, in_stock))

print("Inserted 100 products")

# -----------------------------
# INSERT CUSTOMERS (100)
# -----------------------------

for _ in range(100):

    first_name = fake.first_name()
    last_name = fake.last_name()
    email = fake.email()
    phone = fake.phone_number()
    address = fake.address()

    cur.execute("""
        INSERT INTO customers
        (first_name, last_name, email, phone, address)
        VALUES (%s,%s,%s,%s,%s)
    """, (first_name, last_name, email, phone, address))

print("Inserted 100 customers")

# -----------------------------
# INSERT ORDERS (500)
# -----------------------------

statuses = [
    "Processing",
    "Shipped",
    "Delivered",
    "Cancelled"
]

for _ in range(500):

    customer_id = random.randint(1, 100)
    order_date = fake.date_between(start_date="-1y", end_date="today")
    status = random.choice(statuses)
    total_amount = round(random.uniform(500, 100000), 2)

    cur.execute("""
        INSERT INTO orders
        (customer_id, order_date, status, total_amount)
        VALUES (%s,%s,%s,%s)
    """, (customer_id, order_date, status, total_amount))

print("Inserted 500 orders")

# -----------------------------
# INSERT ORDER ITEMS (1556)
# -----------------------------

for _ in range(1556):

    order_id = random.randint(1, 500)
    product_id = random.randint(1, 100)
    quantity = random.randint(1, 5)
    price_per_unit = round(random.uniform(50, 50000), 2)

    cur.execute("""
        INSERT INTO order_items
        (order_id, product_id, quantity, price_per_unit)
        VALUES (%s,%s,%s,%s)
    """, (order_id, product_id, quantity, price_per_unit))

print("Inserted 1556 order items")

# -----------------------------
# COMMIT CHANGES
# -----------------------------

conn.commit()

cur.close()
conn.close()

print("Database seeding completed successfully 🎉")