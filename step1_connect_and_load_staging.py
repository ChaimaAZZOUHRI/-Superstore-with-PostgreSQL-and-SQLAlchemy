import pandas as pd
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

df = pd.read_csv("superstore_clean.csv")

print("CSV loaded:", df.shape)

df.to_sql("superstore_staging", engine, if_exists="replace", index=False)

with engine.connect() as conn:
    rows = conn.execute(text("SELECT COUNT(*) FROM superstore_staging")).fetchone()[0]
    print("Rows loaded:", rows)