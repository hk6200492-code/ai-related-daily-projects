"""Generate a large, realistic, intentionally dirty sales dataset (seeded)."""
import csv, random
from datetime import date, timedelta

REGIONS = ["North", "South", "East", "West", "Central"]
CATEGORIES = {
    "Electronics": [("Laptop", 55000), ("Smartphone", 22000), ("Headphones", 3500), ("Tablet", 28000)],
    "Furniture": [("Office Chair", 8500), ("Desk", 14000), ("Sofa", 32000)],
    "Clothing": [("T-Shirt", 899), ("Jeans", 1999), ("Jacket", 3499)],
    "Groceries": [("Rice 10kg", 650), ("Cooking Oil", 420), ("Coffee", 550)],
    "Sports": [("Cricket Bat", 4200), ("Football", 1200), ("Yoga Mat", 999)],
}
CHANNELS = ["Online", "Retail Store", "Marketplace", "Wholesale"]
DIRTY = {"Electronics": ["electronics", "ELECTRONICS", "Electronic"],
         "Furniture": ["furniture", "FURNITURE"], "Clothing": ["clothing", "CLOTHING"],
         "Groceries": ["groceries", "Grocery"], "Sports": ["sports", "SPORTS"]}

def generate(path="data/raw_sales.csv", rows=120000, seed=42):
    rng = random.Random(seed)
    cats = list(CATEGORIES)
    start = date(2023, 1, 1)
    import os; os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["order_id","order_date","customer_id","region","category","product",
                    "channel","quantity","unit_price","discount_pct","cost_price"])
        for i in range(1, rows + 1):
            cat = rng.choice(cats)
            product, base = rng.choice(CATEGORIES[cat])
            # growth trend + seasonality so forecasting has signal
            day = rng.randint(0, 729)
            d = start + timedelta(days=day)
            season = 1.25 if d.month in (10, 11, 12) else 0.9 if d.month in (2, 3) else 1.0
            qty = max(1, int(rng.gauss(3, 2) * season))
            price = round(base * rng.uniform(0.85, 1.2), 2)
            cost = round(price * rng.uniform(0.55, 0.8), 2)
            row = [f"ORD-{i:06d}", d.isoformat(), f"CUST-{rng.randint(1,8000):04d}",
                   rng.choice(REGIONS), cat, product, rng.choice(CHANNELS),
                   qty, price, rng.choice([0,5,10,15,20,25]), cost]
            r = rng.random()  # inject dirty data
            if r < 0.02: row[3] = ""                      # missing region
            elif r < 0.04: row[4] = rng.choice(DIRTY[cat]) # inconsistent category
            elif r < 0.05: row[7] = -abs(qty)             # negative quantity
            elif r < 0.06: row[8] = round(price * 50, 2)  # price outlier
            elif r < 0.07: row[1] = ""                    # missing date
            w.writerow(row)
            if rng.random() < 0.015: w.writerow(row)      # duplicate order
    return path

if __name__ == "__main__":
    print("Generated:", generate())
