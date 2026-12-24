"""Save three summary charts for the README."""
import matplotlib.pyplot as plt
import pandas as pd


def chart(query_number, x, y, title, name, kind="bar"):
    data = pd.read_csv(f"results/query_{query_number:02d}.csv")
    data.plot(x=x, y=y, kind=kind, title=title, figsize=(8, 4), legend=False, rot=0 if kind == "bar" else 45)
    plt.ylabel("$")
    plt.xlabel("")
    plt.savefig(f"images/{name}.png", bbox_inches="tight", dpi=110)
    plt.close()


chart(2, "category", "profit", "Profit by category", "profit_by_category")
chart(5, "discount_group", "profit", "Profit by discount level", "profit_by_discount")
chart(10, "month", "sales", "Monthly sales", "monthly_sales", kind="line")
