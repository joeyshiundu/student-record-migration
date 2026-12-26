"""Load the clean data into PostgreSQL staging tables."""
import os

import pandas as pd
from sqlalchemy import URL, create_engine, text

url = URL.create(
    "postgresql+psycopg2",
    username="postgres",
    password=os.environ["PGPASSWORD"],  # never write the password in the code
    host="localhost",
    port=5432,
    database="student_records",
)
engine = create_engine(url)

tables = {
    "students": "data/processed/students_clean.csv",
    "courses": "data/raw/courses.csv",
}

with engine.begin() as conn:  # all or nothing
    conn.execute(text("CREATE SCHEMA IF NOT EXISTS staging"))
    for name, path in tables.items():
        df = pd.read_csv(path, dtype=str)
        conn.execute(text(f"DROP TABLE IF EXISTS staging.{name} CASCADE"))
        df.to_sql(name, conn, schema="staging", index=False)
        loaded = conn.execute(text(f"SELECT COUNT(*) FROM staging.{name}")).scalar()
        assert loaded == len(df), f"{name}: expected {len(df)}, loaded {loaded}"
        print(f"staging.{name}: {loaded} rows")