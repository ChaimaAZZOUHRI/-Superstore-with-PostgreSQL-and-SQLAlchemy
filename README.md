# Superstore Data Engineering Project (PostgreSQL + SQLAlchemy)

## Overview

This project demonstrates the transformation of a raw transactional CSV dataset into a normalized relational database using **PostgreSQL** and **Python (SQLAlchemy)**.
The workflow follows a typical data engineering pipeline:

**Ingestion → Cleaning → Normalization → Loading → Analytical Views**

The goal is to convert a raw dataset into a structured database that supports efficient analysis and reporting.

---

# Dataset

The project uses the **Superstore dataset**, containing retail sales transactions.

Each row in the dataset represents a **product line within an order** and includes information such as:

* Order details
* Customer information
* Product categories
* Geographic location
* Sales values

Original dataset size:

| Metric  | Value |
| ------- | ----- |
| Rows    | 9800  |
| Columns | 18+   |

---

# Project Workflow

## Step 1 — Data ingestion

The CSV dataset is loaded into PostgreSQL as a **staging table**.

File:

```
step1_connect_and_load_staging.py
```

Purpose:

* Connect to PostgreSQL
* Import the CSV file
* Store raw data in `superstore_staging`

Verification query:

```sql
SELECT COUNT(*) FROM superstore_staging;
```

Expected result:

```
9800 rows
```

---

## Step 2 — Normalized database schema

The raw dataset is decomposed into normalized relational tables (3NF).

File:

```
step2_create_tables.py
```

### Tables created

| Table          | Description                        |
| -------------- | ---------------------------------- |
| customers      | customer information               |
| regions        | sales regions                      |
| geography      | location data (city/state/country) |
| categories     | product categories                 |
| sub_categories | product subcategories              |
| products       | individual products                |
| orders         | purchase transactions              |
| order_items    | product lines inside orders        |

---

## Database schema structure

Relationship overview:

```
customers
    │
    └── orders
            │
            └── order_items
                    │
                    └── products
                           │
                           └── sub_categories
                                   │
                                   └── categories

orders
    │
    └── geography
            │
            └── regions
```

This structure resolves the **many-to-many relationship between orders and products** using the `order_items` table.

---

## Step 3 — Loading normalized tables

The staging data is separated and inserted into the normalized schema.

File:

```
step3_load_normalized_tables.py
```

Main operations:

* Extract distinct entities from staging
* Insert them into the corresponding tables
* Maintain referential integrity using foreign keys

Verification query:

```sql
SELECT
    (SELECT COUNT(*) FROM products) AS products,
    (SELECT COUNT(*) FROM orders) AS orders,
    (SELECT COUNT(*) FROM order_items) AS order_items;
```

Expected results:

| Table       | Rows |
| ----------- | ---- |
| products    | 1861 |
| orders      | 4922 |
| order_items | 9800 |

Explanation:

* Each **order can contain multiple products**
* Therefore:
  `order_items > orders`

---

## Step 4 — Analytical transformations

To support quick analysis, aggregated metrics are computed directly in the database.

File:

```
step4_create_views.py
```

### Views created

#### Sales by region

```
sales_by_region
```

Example query:

```sql
SELECT * FROM sales_by_region;
```

---

#### Sales by category

```
sales_by_category
```

Example query:

```sql
SELECT * FROM sales_by_category;
```

---

#### Sales by product

```
sales_by_product
```

Example query:

```sql
SELECT *
FROM sales_by_product
ORDER BY total_sales DESC
LIMIT 20;
```

These views allow rapid analysis without recomputing complex joins.

---

# Tools used

| Tool       | Purpose                 |
| ---------- | ----------------------- |
| PostgreSQL | relational database     |
| Python     | data pipeline scripting |
| SQLAlchemy | database connection     |
| pgAdmin    | database management     |
   |

---

# Key concepts demonstrated

* Relational database design
* Data normalization (3NF)
* Primary and foreign keys
* ETL pipeline development
* SQL aggregation and analytical views
* PostgreSQL integration with Python

---

# Running the project

## 1 Install dependencies

```
pip install pandas sqlalchemy psycopg2
```

## 2 Create the PostgreSQL database

```
superstore_db
```

## 3 Run the pipeline

```
python step1_connect_and_load_staging.py
python step2_create_tables.py
python step3_load_normalized_tables.py
python step4_create_views.py
```

---

# Example analytical query

Average number of products per order:

```sql
SELECT
    COUNT(*) AS order_lines,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(COUNT(*)::numeric / COUNT(DISTINCT order_id),2) AS avg_products_per_order
FROM order_items;
```

Typical result:

```
avg_products_per_order ≈ 2
```

---

