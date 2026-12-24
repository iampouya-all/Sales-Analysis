"""Run every query in sql/queries.sql and save each result as a CSV."""
import sqlite3
import pandas as pd

queries = [q.strip() for q in open("sql/queries.sql").read().split(";") if q.strip()]

with sqlite3.connect("data/sales.db") as con:
    for number, query in enumerate(queries, start=1):
        result = pd.read_sql(query, con)
        result.to_csv(f"results/query_{number:02d}.csv", index=False)
        print(f"\n{query.splitlines()[0]}\n{result.head(12).to_string(index=False)}")
