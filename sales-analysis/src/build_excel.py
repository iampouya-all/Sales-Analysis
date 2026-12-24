"""Create the Excel report. All summary numbers are live formulas."""
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

df = pd.read_csv("data/sales_clean.csv", parse_dates=["order_date"])
df["year"] = df["order_date"].dt.year
data = df[["order_id", "order_date", "year", "region", "segment", "category",
           "sub_category", "sales", "quantity", "discount", "profit"]]
last = len(data) + 1
col = {name: f"Data!${letter}$2:${letter}${last}" for name, letter in zip(data.columns, "ABCDEFGHIJK")}

wb = Workbook()
summary = wb.active
summary.title = "Summary"
raw = wb.create_sheet("Data")
raw.append(list(data.columns))
for row in data.itertuples(index=False):
    raw.append(list(row))
for cell in raw["B"][1:]:
    cell.number_format = "yyyy-mm-dd"
raw.freeze_panes = "A2"
raw.auto_filter.ref = raw.dimensions

MONEY, PCT = '$#,##0;($#,##0);-', '0.0%'


def table(sheet, row, title, field, items):
    """A summary table with Sales, Profit and Margin formulas."""
    for i, text in enumerate([title, "Sales", "Profit", "Margin"], start=1):
        cell = sheet.cell(row, i, text)
        cell.font = Font(name="Arial", bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="14532D")
    for r, item in enumerate(items, start=row + 1):
        sheet.cell(r, 1, item)
        sheet.cell(r, 2, f"=SUMIFS({col['sales']},{col[field]},A{r})").number_format = MONEY
        sheet.cell(r, 3, f"=SUMIFS({col['profit']},{col[field]},A{r})").number_format = MONEY
        sheet.cell(r, 4, f"=IFERROR(C{r}/B{r},0)").number_format = PCT
    return row + len(items) + 2


def bar_chart(sheet, start, count, title, anchor):
    chart = BarChart()
    chart.title, chart.width, chart.height = title, 16, 7
    chart.add_data(Reference(sheet, min_col=2, max_col=3, min_row=start, max_row=start + count),
                   titles_from_data=True)
    chart.set_categories(Reference(sheet, min_col=1, min_row=start + 1, max_row=start + count))
    chart.roundedCorners = False
    chart.title.overlay = False
    chart.legend.overlay = False
    chart.x_axis.delete = False
    chart.y_axis.delete = False
    sheet.add_chart(chart, anchor)


# KPIs
kpis = [("Total sales", f"=SUM({col['sales']})", MONEY),
        ("Total profit", f"=SUM({col['profit']})", MONEY),
        ("Profit margin", "=IFERROR(B2/B1,0)", PCT)]
for r, (label, formula, fmt) in enumerate(kpis, start=1):
    summary.cell(r, 1, label)
    summary.cell(r, 2, formula).number_format = fmt

row = 5
for title, field, anchor in [("Category", "category", "F1"), ("Region", "region", "F16"),
                             ("Year", "year", "F31"), ("Sub-category", "sub_category", "F46")]:
    items = sorted(data[field].unique().tolist())
    bar_chart(summary, row, len(items), f"Sales and profit by {title.lower()}", anchor)
    row = table(summary, row, title, field, items)

# Lookup sheet: pick a sub-category from a list
lookup = wb.create_sheet("Lookup", 1)
subs = sorted(data["sub_category"].unique())
lookup["A1"], lookup["B1"] = "Choose sub-category", "Phones"
lookup["B1"].fill = PatternFill("solid", fgColor="FFFF00")
lookup["C1"] = "<- pick from the list"
for i, s in enumerate(subs, start=2):
    lookup.cell(i, 8, s)
lookup["H1"] = "List"
validation = DataValidation(type="list", formula1=f"$H$2:$H${len(subs) + 1}")
lookup.add_data_validation(validation)
validation.add("B1")
start = summary.max_row - len(subs) + 1
for r, (label, letter, fmt) in enumerate([("Sales", "B", MONEY), ("Profit", "C", MONEY), ("Margin", "D", PCT)], start=2):
    lookup.cell(r, 1, label)
    lookup.cell(r, 2, f"=INDEX(Summary!${letter}${start}:${letter}${summary.max_row},"
                      f"MATCH($B$1,Summary!$A${start}:$A${summary.max_row},0))").number_format = fmt

for sheet in [summary, lookup, raw]:
    for row_cells in sheet.iter_rows():
        for cell in row_cells:
            if not cell.font.bold:
                cell.font = Font(name="Arial")
    for letter in "ABCDEFGHIJK":
        sheet.column_dimensions[letter].width = 16
lookup.column_dimensions["A"].width = 22

wb.save("excel/sales_report.xlsx")
