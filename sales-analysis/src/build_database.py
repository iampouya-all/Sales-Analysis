"""Clean the CSV and load it into a SQLite database with two tables."""
import sqlite3
import pandas as pd

df = pd.read_csv("data/superstore.csv", encoding="latin-1")
df.columns = [c.lower().replace(" ", "_").replace("-", "_") for c in df.columns]
for col in ["order_date", "ship_date"]:
    df[col] = pd.to_datetime(df[col], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")

customers = df[["customer_id", "customer_name", "segment"]].drop_duplicates()
sales = df.drop(columns=["customer_name", "segment"])

with sqlite3.connect("data/sales.db") as con:
    customers.to_sql("customers", con, index=False, if_exists="replace")
    sales.to_sql("sales", con, index=False, if_exists="replace")

# Clean copy of the data
df.to_csv("data/sales_clean.csv", index=False)
