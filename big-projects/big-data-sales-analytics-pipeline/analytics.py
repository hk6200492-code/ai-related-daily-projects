"""Analytics: KPIs, performance tables, RFM segmentation, 6-month forecast."""
import csv, os
from datetime import date

def _load(path):
    with open(path, newline="") as f: return list(csv.DictReader(f))

def analyse(out_dir="data"):
    monthly = _load(os.path.join(out_dir, "agg_monthly.csv"))
    region  = _load(os.path.join(out_dir, "agg_region.csv"))
    category= _load(os.path.join(out_dir, "agg_category.csv"))
    product = _load(os.path.join(out_dir, "agg_product.csv"))
    customer= _load(os.path.join(out_dir, "agg_customer.csv"))
    for rows in (monthly, region, category, product, customer):
        for r in rows:
            r["revenue"], r["profit"], r["orders"] = float(r["revenue"]), float(r["profit"]), int(r["orders"])

    total_rev = sum(r["revenue"] for r in monthly)
    total_prof = sum(r["profit"] for r in monthly)
    total_orders = sum(r["orders"] for r in monthly)
    kpis = {"total_revenue": total_rev, "total_profit": total_prof,
            "margin_pct": round(100*total_prof/total_rev, 2),
            "total_orders": total_orders,
            "avg_order_value": round(total_rev/total_orders, 2),
            "customers": len(customer),
            "best_month": max(monthly, key=lambda r: r["revenue"])["month"],
            "top_category": max(category, key=lambda r: r["revenue"])["category"],
            "top_region": max(region, key=lambda r: r["revenue"])["region"]}

    # RFM segmentation (recency days vs dataset end, frequency, monetary)
    end = date(2024, 12, 31)
    segments = {"Champions":0, "Loyal":0, "At Risk":0, "Regular":0}
    for c in customer:
        recency = (end - date.fromisoformat(c["last_order"])).days
        if recency <= 60 and c["orders"] >= 20: segments["Champions"] += 1
        elif recency <= 120 and c["orders"] >= 15: segments["Loyal"] += 1
        elif recency > 365: segments["At Risk"] += 1
        else: segments["Regular"] += 1

    # Forecast: linear trend (least squares) + 3-month moving average blend
    y = [r["revenue"] for r in monthly]; n = len(y); x = list(range(n))
    mx, my = sum(x)/n, sum(y)/n
    slope = sum((a-mx)*(b-my) for a, b in zip(x, y)) / sum((a-mx)**2 for a in x)
    intercept = my - slope*mx
    ma3 = sum(y[-3:])/3
    last = monthly[-1]["month"]; ly, lm = map(int, last.split("-"))
    forecast = []
    for i in range(1, 7):
        lm += 1
        if lm > 12: lm, ly = 1, ly+1
        trend = intercept + slope*(n-1+i)
        forecast.append({"month": f"{ly}-{lm:02d}", "forecast_revenue": round(0.6*trend + 0.4*ma3, 2)})

    top_customers = sorted(customer, key=lambda r: -r["revenue"])[:5]
    return {"kpis": kpis, "monthly": monthly, "region": sorted(region, key=lambda r:-r["revenue"]),
            "category": sorted(category, key=lambda r:-r["revenue"]),
            "product": sorted(product, key=lambda r:-r["revenue"]),
            "segments": segments, "forecast": forecast, "top_customers": top_customers}

if __name__ == "__main__":
    import json; print(json.dumps(analyse()["kpis"], indent=2))
