"""
Day 05 — Sales Dashboard Generator
==================================
Turns raw sales orders into an analyst-grade KPI summary and a
self-contained HTML dashboard — Python standard library only.

What it does
------------
1. Generates 720 seeded synthetic orders across 6 months, 4 regions
   and 5 categories (reproducible, no downloads, no API keys).
2. Computes the KPIs a data analyst is actually asked for:
   total revenue, orders, average order value (AOV), units sold,
   month-over-month growth, best region / category / product.
3. Aggregates revenue by month, region and category with shares.
4. Renders `dashboard.html` — one file, inline CSS, no JavaScript
   libraries — that opens in any browser.

Run:  python main.py
"""

from __future__ import annotations

import html
import random
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

SEED = 42
ORDER_COUNT = 720
MONTHS = ["2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06"]
REGIONS = ["North", "South", "East", "West"]

# category -> [(product, base price in Rs), ...]
CATALOG: dict[str, list[tuple[str, int]]] = {
    "Electronics": [("Wireless Earbuds", 2499), ("Smart Watch", 4999),
                    ("Bluetooth Speaker", 1999), ("Laptop Stand", 1299)],
    "Fashion": [("Running Shoes", 2999), ("Cotton T-Shirt", 799),
                ("Denim Jacket", 2499), ("Sunglasses", 1199)],
    "Home & Kitchen": [("Air Fryer", 5999), ("Mixer Grinder", 3499),
                       ("LED Lamp", 999), ("Cookware Set", 2799)],
    "Grocery": [("Organic Rice 5kg", 649), ("Cold-Pressed Oil 1L", 399),
                ("Mixed Nuts 500g", 549), ("Honey 500g", 349)],
    "Sports": [("Yoga Mat", 899), ("Dumbbell Pair", 1799),
               ("Cricket Bat", 3299), ("Fitness Band", 2199)],
}


@dataclass(frozen=True)
class Order:
    order_id: int
    month: str
    region: str
    category: str
    product: str
    quantity: int
    unit_price: float
    discount_pct: float

    @property
    def revenue(self) -> float:
        return self.quantity * self.unit_price * (1 - self.discount_pct / 100)


def generate_orders(count: int = ORDER_COUNT, seed: int = SEED) -> list[Order]:
    """Seeded synthetic orders. Later months trend upward so MoM
    growth is a real signal, not noise; South is the strongest region."""
    rng = random.Random(seed)
    categories = list(CATALOG)
    region_weights = [0.24, 0.34, 0.18, 0.24]          # South leads
    month_weights = [0.12, 0.14, 0.16, 0.18, 0.19, 0.21]  # growth trend
    orders: list[Order] = []
    for i in range(1, count + 1):
        month = rng.choices(MONTHS, weights=month_weights)[0]
        region = rng.choices(REGIONS, weights=region_weights)[0]
        category = rng.choice(categories)
        product, base_price = rng.choice(CATALOG[category])
        price = round(base_price * rng.uniform(0.92, 1.08), 2)
        orders.append(Order(
            order_id=i, month=month, region=region, category=category,
            product=product, quantity=rng.randint(1, 4),
            unit_price=price,
            discount_pct=rng.choice([0, 0, 5, 10, 10, 15, 20]),
        ))
    return orders


def _revenue_by(orders: list[Order], key: str) -> dict[str, float]:
    totals: dict[str, float] = defaultdict(float)
    for order in orders:
        totals[getattr(order, key)] += order.revenue
    return dict(totals)


def compute_kpis(orders: list[Order]) -> dict:
    """All headline KPIs + breakdowns, as plain data (testable)."""
    if not orders:
        raise ValueError("compute_kpis needs at least one order")
    total_revenue = sum(o.revenue for o in orders)
    by_month = _revenue_by(orders, "month")
    by_region = _revenue_by(orders, "region")
    by_category = _revenue_by(orders, "category")
    by_product = _revenue_by(orders, "product")

    monthly = [(m, by_month.get(m, 0.0)) for m in MONTHS if m in by_month]
    growth = []
    for (prev_m, prev), (cur_m, cur) in zip(monthly, monthly[1:]):
        growth.append((cur_m, (cur - prev) / prev * 100 if prev else 0.0))

    def best(totals: dict[str, float]) -> tuple[str, float]:
        name = max(totals, key=totals.get)
        return name, totals[name]

    return {
        "total_revenue": total_revenue,
        "order_count": len(orders),
        "average_order_value": total_revenue / len(orders),
        "units_sold": sum(o.quantity for o in orders),
        "avg_discount_pct": sum(o.discount_pct for o in orders) / len(orders),
        "monthly_revenue": monthly,
        "mom_growth_pct": growth,
        "by_region": sorted(by_region.items(), key=lambda kv: -kv[1]),
        "by_category": sorted(by_category.items(), key=lambda kv: -kv[1]),
        "top_products": sorted(by_product.items(), key=lambda kv: -kv[1])[:5],
        "best_region": best(by_region),
        "best_category": best(by_category),
        "best_product": best(by_product),
        "best_month": best(by_month),
    }


def format_inr(amount: float) -> str:
    """Indian-style grouping: Rs 12,34,567 (lakh/crore commas)."""
    value = int(round(amount))
    sign = "-" if value < 0 else ""
    digits = str(abs(value))
    if len(digits) <= 3:
        return f"{sign}Rs {digits}"
    head, tail = digits[:-3], digits[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return f"{sign}Rs {','.join(parts + [tail])}"


def render_dashboard_html(kpis: dict) -> str:
    """One self-contained HTML file: inline CSS, CSS bar charts,
    zero external requests — safe to email or open offline."""
    def bars(rows: list[tuple[str, float]]) -> str:
        peak = max(v for _, v in rows) or 1
        return "\n".join(
            f'<div class="row"><span class="label">{html.escape(name)}</span>'
            f'<span class="bar" style="width:{v / peak * 100:.1f}%"></span>'
            f'<span class="value">{format_inr(v)}</span></div>'
            for name, v in rows)

    cards = [
        ("Total Revenue", format_inr(kpis["total_revenue"])),
        ("Orders", f'{kpis["order_count"]:,}'),
        ("Avg Order Value", format_inr(kpis["average_order_value"])),
        ("Units Sold", f'{kpis["units_sold"]:,}'),
        ("Best Region", kpis["best_region"][0]),
        ("Best Category", kpis["best_category"][0]),
    ]
    card_html = "\n".join(
        f'<div class="card"><div class="card-label">{label}</div>'
        f'<div class="card-value">{html.escape(value)}</div></div>'
        for label, value in cards)
    growth_rows = "\n".join(
        f"<tr><td>{month}</td><td>{pct:+.1f}%</td></tr>"
        for month, pct in kpis["mom_growth_pct"])

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Sales Dashboard — Day 05</title>
<style>
 body{{font-family:system-ui,sans-serif;background:#0f172a;color:#e2e8f0;margin:0;padding:32px}}
 h1{{margin:0 0 4px}} .sub{{color:#94a3b8;margin-bottom:24px}}
 .cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin-bottom:28px}}
 .card{{background:#1e293b;border-radius:12px;padding:16px}}
 .card-label{{color:#94a3b8;font-size:12px;text-transform:uppercase;letter-spacing:.08em}}
 .card-value{{font-size:24px;font-weight:700;margin-top:6px}}
 section{{background:#1e293b;border-radius:12px;padding:18px;margin-bottom:18px}}
 .row{{display:flex;align-items:center;gap:10px;margin:7px 0}}
 .label{{width:150px;color:#cbd5e1}} .value{{color:#f8fafc;font-weight:600}}
 .bar{{display:inline-block;height:16px;min-width:2px;background:#f59e0b;border-radius:4px}}
 table{{border-collapse:collapse}} td{{padding:5px 18px 5px 0}}
</style></head><body>
<h1>Sales Dashboard</h1>
<div class="sub">Jan-Jun 2026 · {kpis['order_count']} orders · generated by Day 05 Sales Dashboard Generator</div>
<div class="cards">{card_html}</div>
<section><h2>Revenue by Month</h2>{bars(kpis['monthly_revenue'])}
<h3>Month-over-Month Growth</h3><table>{growth_rows}</table></section>
<section><h2>Revenue by Region</h2>{bars(kpis['by_region'])}</section>
<section><h2>Revenue by Category</h2>{bars(kpis['by_category'])}</section>
<section><h2>Top 5 Products</h2>{bars(kpis['top_products'])}</section>
</body></html>
"""


def print_report(kpis: dict) -> None:
    print("=" * 62)
    print("DAY 05 - SALES DASHBOARD GENERATOR")
    print("720 seeded orders | Jan-Jun 2026 | 4 regions | 5 categories")
    print("=" * 62)
    print(f"Total revenue      : {format_inr(kpis['total_revenue'])}")
    print(f"Orders             : {kpis['order_count']}")
    print(f"Average order value: {format_inr(kpis['average_order_value'])}")
    print(f"Units sold         : {kpis['units_sold']}")
    print(f"Average discount   : {kpis['avg_discount_pct']:.1f}%")
    print()
    print("Revenue by month (MoM growth):")
    growth = dict(kpis["mom_growth_pct"])
    for month, revenue in kpis["monthly_revenue"]:
        suffix = f"  ({growth[month]:+.1f}% MoM)" if month in growth else ""
        print(f"  {month}  {format_inr(revenue):>14}{suffix}")
    print()
    print("Revenue by region:")
    for name, revenue in kpis["by_region"]:
        share = revenue / kpis["total_revenue"] * 100
        print(f"  {name:<6} {format_inr(revenue):>14}  ({share:.1f}%)")
    print()
    print("Revenue by category:")
    for name, revenue in kpis["by_category"]:
        share = revenue / kpis["total_revenue"] * 100
        print(f"  {name:<15} {format_inr(revenue):>14}  ({share:.1f}%)")
    print()
    print("Top 5 products by revenue:")
    for rank, (name, revenue) in enumerate(kpis["top_products"], 1):
        print(f"  {rank}. {name:<22} {format_inr(revenue)}")
    print()
    print(f"Best month   : {kpis['best_month'][0]} ({format_inr(kpis['best_month'][1])})")
    print(f"Best region  : {kpis['best_region'][0]} ({format_inr(kpis['best_region'][1])})")
    print(f"Best category: {kpis['best_category'][0]} ({format_inr(kpis['best_category'][1])})")
    print(f"Best product : {kpis['best_product'][0]} ({format_inr(kpis['best_product'][1])})")


def main() -> None:
    orders = generate_orders()
    kpis = compute_kpis(orders)
    print_report(kpis)
    out = Path(__file__).with_name("dashboard.html")
    out.write_text(render_dashboard_html(kpis), encoding="utf-8")
    print()
    print(f"Dashboard written: {out.name} (open it in any browser)")


if __name__ == "__main__":
    main()
