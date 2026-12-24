# Superstore Sales Analysis (SQL and Excel)

Which products, regions and discounts make or lose money?

## Contents
- `sql/queries.sql`: 10 business questions (JOIN, CTE, window functions), results in `results/`
- `excel/sales_report.xlsx`: formulas (SUMIFS, INDEX/MATCH), charts, drop-down lookup

## Run
```bash
pip install -r requirements.txt
python src/build_database.py
python src/run_queries.py
python src/build_excel.py
python src/charts.py
```

## Key findings (2014-2017)
- Sales $2.30M, profit $286K, margin 12.5%
- Furniture has a margin of only 2.5%; Tables lose $17.7K
- Rows with discounts over 20% lost $135K in total
- Central has the lowest margin (7.9%)

![Category](images/profit_by_category.png)
![Discount](images/profit_by_discount.png)
![Monthly](images/monthly_sales.png)

Dataset: [Superstore (Kaggle)](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final), a sample dataset.
