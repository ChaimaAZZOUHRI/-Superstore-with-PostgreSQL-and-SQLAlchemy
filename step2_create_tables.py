from sqlalchemy import create_engine, text
import getpass

DB_USER = "postgres"
DB_PASSWORD = getpass.getpass("Postgres password: ")
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "superstore_db"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

sql = """
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS sub_categories CASCADE;
DROP TABLE IF EXISTS categories CASCADE;
DROP TABLE IF EXISTS geography CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP TABLE IF EXISTS regions CASCADE;

CREATE TABLE regions (
    region_id SERIAL PRIMARY KEY,
    region_name TEXT UNIQUE
);

CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    customer_name TEXT,
    segment TEXT
);

CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    category_name TEXT UNIQUE
);

CREATE TABLE sub_categories (
    sub_category_id SERIAL PRIMARY KEY,
    sub_category_name TEXT,
    category_id INT REFERENCES categories(category_id)
);

CREATE TABLE products (
    product_id TEXT PRIMARY KEY,
    product_name TEXT,
    sub_category_id INT REFERENCES sub_categories(sub_category_id)
);

CREATE TABLE geography (
    geo_id SERIAL PRIMARY KEY,
    country TEXT,
    state TEXT,
    city TEXT,
    postal_code TEXT,
    region_id INT REFERENCES regions(region_id)
);

CREATE TABLE orders (
    order_id TEXT PRIMARY KEY,
    order_date DATE,
    ship_date DATE,
    ship_mode TEXT,
    order_year INT,
    order_month INT,
    order_quarter INT,
    delivery_delay INT,
    customer_id TEXT REFERENCES customers(customer_id),
    geo_id INT REFERENCES geography(geo_id)
);

CREATE TABLE order_items (
    order_item_id SERIAL PRIMARY KEY,
    row_id INT UNIQUE,
    order_id TEXT REFERENCES orders(order_id),
    product_id TEXT REFERENCES products(product_id),
    sales NUMERIC
);
"""

with engine.begin() as conn:
    conn.execute(text(sql))

print("Tables created")