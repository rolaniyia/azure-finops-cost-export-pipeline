from pathlib import Path
from decimal import Decimal
from collections import defaultdict
import csv

path = Path(__file__).resolve().parents[1] / "data" / "azure-cost-sanitised.csv"
with path.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 15
assert {r["Currency"] for r in rows} == {"GBP"}
assert all(not r["Tags"].strip() for r in rows)
by_service = defaultdict(Decimal)
by_date = defaultdict(Decimal)
for row in rows:
    cost = Decimal(row["PreTaxCost"])
    by_service[row["ServiceName"]] += cost
    by_date[row["UsageDateTime"]] += cost
total = sum(by_service.values())
assert total.quantize(Decimal("0.000001")) == Decimal("1.248514")
assert sum(by_date.values()) == total
print(f"Rows: {len(rows)} | Total GBP: {total} | Tag coverage: 0%")
print(f"Average per observed day: {total / len(by_date):.6f}")
for key, value in sorted(by_service.items()):
    print(f"{key}: {value:.9f}")
for key, value in sorted(by_date.items()):
    print(f"{key}: {value:.9f}")
print("Public dataset checks passed.")
