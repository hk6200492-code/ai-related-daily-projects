"""ETL pipeline: chunked extract -> clean -> transform -> load aggregates.

Chunked processing mirrors how Spark/Hadoop jobs stream large files
partition-by-partition instead of loading everything into memory.
"""
import csv, os
from collections import defaultdict
from datetime import datetime

CANON = {"electronic":"Electronics","electronics":"Electronics","furniture":"Furniture",
         "clothing":"Clothing","groceries":"Groceries","grocery":"Groceries","sports":"Sports"}

def run_etl(raw="data/raw_sales.csv", out_dir="data", chunk=20000):
    os.makedirs(out_dir, exist_ok=True)
    q = defaultdict(int)          # data-quality counters
    seen = set()
    clean_path = os.path.join(out_dir, "clean_sales.csv")
    monthly, region, category, product, customer = (defaultdict(lambda: [0.0,0.0,0]) for _ in range(5))
    cust_last, cust_freq = {}, defaultdict(int)

    with open(raw, newline="") as fin, open(clean_path, "w", newline="") as fout:
        reader = csv.DictReader(fin)
        writer = csv.writer(fout)
        writer.writerow(["order_id","order_date","year","month","customer_id","region","category",
                         "product","channel","quantity","revenue","profit","margin_pct"])
        batch = []
        def flush(batch):
            for row in batch:
                q["rows_in"] += 1
                if row["order_id"] in seen:
                    q["duplicates_removed"] += 1; continue
                seen.add(row["order_id"])
                if not row["order_date"]:
                    q["missing_date_dropped"] += 1; continue
                try:
                    d = datetime.strptime(row["order_date"], "%Y-%m-%d").date()
                    qty, price = int(row["quantity"]), float(row["unit_price"])
                    disc, cost = float(row["discount_pct"]), float(row["cost_price"])
                except (ValueError, TypeError):
                    q["unparseable_dropped"] += 1; continue
                if qty <= 0:
                    q["negative_qty_fixed"] += 1; qty = abs(qty) or 1
                if price > 500000:   # outlier cap (IQR-style guard)
                    q["price_outliers_capped"] += 1; price = 500000
                cat_raw = row["category"].strip()
                cat = CANON.get(cat_raw.lower(), cat_raw.title())
                if cat != cat_raw: q["category_names_fixed"] += 1
                reg = row["region"].strip() or "Unknown"
                if reg == "Unknown": q["missing_region_filled"] += 1
                revenue = qty * price * (1 - disc/100)
                profit = revenue - qty * cost
                margin = round(100*profit/revenue, 2) if revenue else 0
                writer.writerow([row["order_id"], d.isoformat(), d.year, d.month,
                                 row["customer_id"], reg, cat, row["product"], row["channel"],
                                 qty, round(revenue,2), round(profit,2), margin])
                q["rows_out"] += 1
                for table, key in ((monthly, f"{d.year}-{d.month:02d}"), (region, reg),
                                   (category, cat), (product, row["product"]),
                                   (customer, row["customer_id"])):
                    t = table[key]; t[0] += revenue; t[1] += profit; t[2] += 1
                cust_freq[row["customer_id"]] += 1
                if row["customer_id"] not in cust_last or d > cust_last[row["customer_id"]]:
                    cust_last[row["customer_id"]] = d
        for row in reader:
            batch.append(row)
            if len(batch) >= chunk:
                flush(batch); batch = []
        flush(batch)

    def dump(name, table, header):
        with open(os.path.join(out_dir, name), "w", newline="") as f:
            w = csv.writer(f); w.writerow(header)
            for k in sorted(table):
                rev, prof, n = table[k]
                w.writerow([k, round(rev,2), round(prof,2), n])
    dump("agg_monthly.csv", monthly, ["month","revenue","profit","orders"])
    dump("agg_region.csv", region, ["region","revenue","profit","orders"])
    dump("agg_category.csv", category, ["category","revenue","profit","orders"])
    dump("agg_product.csv", product, ["product","revenue","profit","orders"])
    with open(os.path.join(out_dir, "agg_customer.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["customer_id","revenue","profit","orders","last_order"])
        for k in sorted(customer):
            rev, prof, n = customer[k]
            w.writerow([k, round(rev,2), round(prof,2), n, cust_last[k].isoformat()])
    return dict(q)

if __name__ == "__main__":
    print(run_etl())
