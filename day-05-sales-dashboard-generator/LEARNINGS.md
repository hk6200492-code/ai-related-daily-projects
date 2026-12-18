# Day 05 — Learnings: Sales Dashboard Generator

## What I built
A stdlib-only pipeline: 720 seeded orders → one pure `compute_kpis()`
function → console report + self-contained `dashboard.html` + SVG chart,
guarded by 16 unit tests.

## Key lessons

1. **One source of truth.** The console report, HTML dashboard, SVG chart
   and tests all consume the same KPI dict. If a number is wrong, it is
   wrong in exactly one place — and the tests catch it there.
2. **Reconciliation is the analyst's seatbelt.** Region, category and
   month breakdowns must each sum to total revenue. I encoded that as
   tests, not hope. In real BI work, a dashboard whose parts don't sum
   to the whole destroys trust instantly.
3. **KPIs need context.** Revenue alone (Rs 34.26 lakh) says little;
   AOV (Rs 4,758), MoM growth (+41.5% in March, −8.6% in June) and
   regional share (South 33.0%) turn a number into a decision.
4. **Indian number formatting is not `f"{n:,}"`.** Lakh/crore grouping
   (34,26,108) needs its own algorithm — and getting it right signals
   care to the exact audience reading the dashboard.
5. **Self-contained HTML is a feature.** Inline CSS, CSS bar charts and
   zero external requests mean the dashboard opens offline and can be
   emailed — no BI licence, no server, no broken CDN.
6. **Seeded synthetic data with a planted signal** (growth trend, strong
   South region) makes insights reproducible: anyone re-running gets the
   same numbers and can verify every claim in the README.

## SQL equivalents (for interviews)
- Revenue by region = `SELECT region, SUM(qty*price*(1-discount/100)) FROM orders GROUP BY region`
- AOV = `SELECT AVG(order_revenue) FROM (SELECT ... GROUP BY order_id)`
- MoM growth = `LAG(revenue) OVER (ORDER BY month)` window function

## Next
Day 06 rotates to LLM tools (Ollama prompt playground) per ROADMAP.md.
