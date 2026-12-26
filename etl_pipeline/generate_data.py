"""Deterministic generator for the fictional raw sales file.

The data is invented for practice. A handful of deliberately dirty rows
(duplicates, missing values, bad dates, negative quantities, messy casing
and date formats) are included so the transform/reject logic has real
work to do.
"""
from __future__ import annotations

import csv
import random
from pathlib import Path

CUSTOMERS = [(f"C{100+i}", name) for i, name in enumerate([
    "Aarav Sharma", "Priya Nair", "Rohan Mehta", "Sneha Kulkarni",
    "Vikram Singh", "Ananya Iyer", "Karan Patel", "Divya Reddy",
    "Arjun Malhotra", "Meera Joshi", "Nikhil Verma", "Kavita Rao",
    "Rahul Gupta", "Ishita Bose", "Aditya Menon",
])]
PRODUCTS = [
    ("P01", "Wireless Headphones", "Electronics", 2999),
    ("P02", "Smart Watch", "Electronics", 4999),
    ("P03", "Cotton T-Shirt", "Clothing", 799),
    ("P04", "Running Shoes", "Footwear", 3499),
    ("P05", "Steel Water Bottle", "Home", 599),
    ("P06", "Yoga Mat", "Fitness", 1299),
    ("P07", "Bluetooth Speaker", "Electronics", 1999),
    ("P08", "Denim Jeans", "Clothing", 2199),
    ("P09", "Desk Lamp", "Home", 1499),
    ("P10", "Dumbbell Set", "Fitness", 2499),
]
REGIONS = ["North", "South", "East", "West", "Central"]
HEADER = ["order_id", "customer_id", "customer_name", "product_id",
          "product_name", "category", "region", "order_date",
          "quantity", "unit_price"]


def generate_rows(seed: int = 42, count: int = 120) -> list[dict]:
    rng = random.Random(seed)
    rows = []
    for i in range(1, count + 1):
        cust_id, cust_name = rng.choice(CUSTOMERS)
        prod_id, prod_name, category, price = rng.choice(PRODUCTS)
        month = rng.randint(1, 11)
        day = rng.randint(1, 28)
        # A few rows arrive in DD/MM/YYYY format, like real source systems.
        order_date = (f"{day:02d}/{month:02d}/2025" if i % 17 == 0
                      else f"2025-{month:02d}-{day:02d}")
        rows.append({
            "order_id": f"ORD-{1000+i}",
            "customer_id": cust_id,
            "customer_name": cust_name.lower() if i % 13 == 0 else cust_name,
            "product_id": prod_id,
            "product_name": prod_name,
            "category": category,
            "region": rng.choice(REGIONS).lower() if i % 11 == 0 else rng.choice(REGIONS),
            "order_date": order_date,
            "quantity": str(rng.randint(1, 5)),
            "unit_price": str(price),
        })

    # Deliberately dirty rows (each should land in the reject file).
    dirty = [
        dict(rows[0]),  # duplicate order_id
        {**rows[1], "order_id": "ORD-9001", "customer_name": ""},          # missing
        {**rows[2], "order_id": "ORD-9002", "order_date": "32/13/2025"},   # bad date
        {**rows[3], "order_id": "ORD-9003", "quantity": "-2"},             # negative qty
        {**rows[4], "order_id": "ORD-9004", "quantity": "two"},            # non-integer
        {**rows[5], "order_id": "ORD-9005", "unit_price": "free"},         # bad price
        {**rows[6], "order_id": "ORD-9006", "region": ""},                 # missing region
        {**rows[7], "order_id": "ORD-9007", "unit_price": "0"},            # zero price
    ]
    return rows + dirty


def main(out: str = "data/raw/sales_raw.csv") -> None:
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = generate_rows()
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=HEADER)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} raw rows to {path}")


if __name__ == "__main__":
    main()
