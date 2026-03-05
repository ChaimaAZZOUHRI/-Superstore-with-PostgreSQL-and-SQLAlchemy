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

CREATE OR REPLACE VIEW sales_by_region AS
SELECT r.region_name,
SUM(oi.sales) total_sales
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN geography g ON o.geo_id = g.geo_id
JOIN regions r ON g.region_id = r.region_id
GROUP BY r.region_name;

CREATE OR REPLACE VIEW sales_by_category AS
SELECT c.category_name,
SUM(oi.sales) total_sales
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN sub_categories sc ON p.sub_category_id = sc.sub_category_id
JOIN categories c ON sc.category_id = c.category_id
GROUP BY c.category_name;


CREATE OR REPLACE VIEW sales_by_product AS
SELECT 
    p.product_id,
    p.product_name,
    SUM(oi.sales) AS total_sales
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.product_id, p.product_name
ORDER BY total_sales DESC;

"""

with engine.begin() as conn:
    conn.execute(text(sql))

print("Views created")