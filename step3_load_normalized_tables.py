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

load_sql = """

INSERT INTO regions (region_name)
SELECT DISTINCT "Region"
FROM superstore_staging
WHERE "Region" IS NOT NULL;


INSERT INTO customers (customer_id, customer_name, segment)
SELECT DISTINCT "Customer ID", "Customer Name", "Segment"
FROM superstore_staging
WHERE "Customer ID" IS NOT NULL;


INSERT INTO categories (category_name)
SELECT DISTINCT "Category"
FROM superstore_staging
WHERE "Category" IS NOT NULL;


INSERT INTO sub_categories (sub_category_name, category_id)
SELECT DISTINCT s."Sub-Category", c.category_id
FROM superstore_staging s
JOIN categories c ON c.category_name = s."Category"
WHERE s."Sub-Category" IS NOT NULL;


INSERT INTO products (product_id, product_name, sub_category_id)
SELECT
  s."Product ID" AS product_id,
  MIN(s."Product Name") AS product_name,
  MIN(sc.sub_category_id) AS sub_category_id
FROM superstore_staging s
JOIN categories c ON c.category_name = s."Category"
JOIN sub_categories sc
  ON sc.sub_category_name = s."Sub-Category"
 AND sc.category_id = c.category_id
WHERE s."Product ID" IS NOT NULL
GROUP BY s."Product ID";


INSERT INTO geography (country, state, city, postal_code, region_id)
SELECT DISTINCT
  s."Country",
  s."State",
  s."City",
  CAST(s."Postal Code" AS TEXT),
  r.region_id
FROM superstore_staging s
JOIN regions r ON r.region_name = s."Region";


INSERT INTO orders (
  order_id, order_date, ship_date, ship_mode,
  order_year, order_month, order_quarter, delivery_delay,
  customer_id, geo_id
)
SELECT DISTINCT
  s."Order ID",
  CAST(s."Order Date" AS DATE),
  CAST(s."Ship Date" AS DATE),
  s."Ship Mode",
  s."Order Year",
  s."Order Month",
  s."Order Quarter",
  s."Delivery Delay",
  s."Customer ID",
  g.geo_id
FROM superstore_staging s
JOIN regions r ON r.region_name = s."Region"
JOIN geography g
  ON g.country = s."Country"
 AND g.state = s."State"
 AND g.city = s."City"
 AND g.postal_code = CAST(s."Postal Code" AS TEXT)
 AND g.region_id = r.region_id
WHERE s."Order ID" IS NOT NULL;


INSERT INTO order_items (row_id, order_id, product_id, sales)
SELECT
  s."Row ID"::INT,
  s."Order ID",
  s."Product ID",
  s."Sales"
FROM superstore_staging s
WHERE s."Row ID" IS NOT NULL;
"""

with engine.begin() as conn:
    conn.execute(text(load_sql))

print("Data inserted into normalized tables")