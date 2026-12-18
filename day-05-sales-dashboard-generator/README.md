<div align="center">

# 📊 Day 05 — Sales Dashboard Generator

### Raw orders in → analyst-grade KPIs + a self-contained HTML dashboard out

![Day](https://img.shields.io/badge/Day-05_of_30-orange?style=flat-square)
![Theme](https://img.shields.io/badge/Theme-Data_Viz_%26_Dashboards-blue?style=flat-square)
![Python](https://img.shields.io/badge/Python-Stdlib_Only-3776AB?style=flat-square&logo=python&logoColor=white)
![Revenue](https://img.shields.io/badge/Revenue_Rs_34.26_Lakh-720_Orders-brightgreen?style=flat-square)
![Tests](https://img.shields.io/badge/Tests-16%2F16_Pass-success?style=flat-square)

**Part of [AI Related Daily Projects](../)** · by [Harish Kumar P](https://github.com/hk6200492-code),
final-year CSE (Big Data Analytics), SRM Trichy · Aspiring Data Analyst

</div>

---

## 🎯 Problem

Every business asks the same five questions of its sales data:
*How much did we make? Is it growing? Which region / category / product
is carrying us? What is an average order worth?* This project answers
all five from raw orders — and renders the answer as a dashboard anyone
can open, with **zero installs and zero external requests**.

## ✨ Features

- 🧾 **720 seeded synthetic orders** — 6 months, 4 regions, 5 categories,
  20 products, discounts applied (reproducible, no downloads/API keys)
- 📈 **Real analyst KPIs**: total revenue, orders, average order value,
  units sold, average discount, **month-over-month growth**
- 🗺️ Revenue breakdowns by **month, region, category** with % shares,
  plus **Top 5 products** and best month/region/category/product
- 🇮🇳 **Indian number formatting** done right: `Rs 34,26,108` (lakh grouping)
- 🖥️ **`dashboard.html`** — one self-contained file, inline CSS bar charts,
  dark theme, opens offline in any browser (safe to email)
- 📊 Hand-generated **SVG monthly-revenue chart** with MoM labels
- ✅ **16 unit tests** — including "every breakdown sums back to total revenue"

## 🏗 Architecture

```mermaid
flowchart LR
    A[Generate 720 orders<br/>seeded, growth trend] --> B[compute_kpis<br/>pure function]
    B --> C[Console report<br/>KPIs + shares]
    B --> D[dashboard.html<br/>self-contained]
    B --> E[chart.py →<br/>sales_chart.svg]
    B --> F[16 unit tests<br/>sum-to-total checks]
```

`compute_kpis()` is a **pure function** (orders in → dict out, no I/O),
so the console report, HTML dashboard, SVG chart and tests all read
from one verified source of truth — they can never disagree.

## 🛠 Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3, **standard library only** | Runs anywhere, nothing to install |
| Data model | Frozen `dataclass` orders | Immutable records, revenue as a property |
| Aggregation | `defaultdict` group-by | The same logic as SQL `GROUP BY`, by hand |
| Dashboard | Inline-CSS HTML, CSS bars | No JS libraries, no CDN, works offline |
| Chart | Hand-generated SVG | Zero plotting dependencies |
| Tests | `unittest` — 16 tests | KPI maths verified, not eyeballed |

## 📊 Results (real run — 720 orders, Jan–Jun 2026)

| KPI | Value |
|---|---|
| **Total revenue** | **Rs 34,26,108** |
| Orders | 720 |
| Average order value | Rs 4,758 |
| Units sold | 1,839 |
| Average discount | 8.8% |
| Unit tests passing | **16 / 16** |

### Monthly revenue & growth

| Month | Revenue | MoM |
|---|---|---|
| 2026-01 | Rs 3,63,629 | — |
| 2026-02 | Rs 4,18,980 | +15.2% |
| 2026-03 | Rs 5,92,971 | **+41.5%** |
| 2026-04 | Rs 6,63,076 | +11.8% |
| 2026-05 | **Rs 7,25,040** | +9.3% |
| 2026-06 | Rs 6,62,411 | −8.6% |

![Monthly revenue chart](sales_chart.svg)

### Where the money comes from

| Region | Revenue | Share | | Category | Revenue | Share |
|---|---|---|---|---|---|---|
| **South** | Rs 11,31,923 | **33.0%** | | **Home & Kitchen** | Rs 9,87,064 | **28.8%** |
| North | Rs 8,73,304 | 25.5% | | Electronics | Rs 9,19,415 | 26.8% |
| West | Rs 8,62,406 | 25.2% | | Sports | Rs 7,50,595 | 21.9% |
| East | Rs 5,58,474 | 16.3% | | Fashion | Rs 6,08,254 | 17.8% |
| | | | | Grocery | Rs 1,60,780 | 4.7% |

**Top product:** Air Fryer — Rs 4,22,906, just ahead of Smart Watch (Rs 4,18,096).

### 💡 Analyst insights (what I'd tell the business)

1. **South is the engine** — one-third of all revenue; East (16.3%) is the
   growth opportunity, not a rounding error.
2. **Growth stalled in June** (−8.6% MoM after four straight gains) —
   worth investigating before it becomes a trend: seasonality, stock, or pricing?
3. **Grocery is only 4.7% of revenue** despite everyday demand — low ticket
   size means it needs volume/bundling, not discounts.
4. **Average discount is already 8.8%** — margin protection matters more
   than another sale event.

## ▶️ How to Run

```bash
python main.py                            # KPI report + writes dashboard.html
python chart.py                           # writes sales_chart.svg
python -m unittest test_sales_dashboard -v  # 16 tests
# then open dashboard.html in any browser
```

Nothing to install. Full console output: [sample_output.txt](sample_output.txt)

## 📁 Project Structure

```text
day-05-sales-dashboard-generator/
├── main.py                    # orders, KPI engine, HTML dashboard renderer
├── chart.py                   # monthly-revenue SVG generator
├── sales_chart.svg            # generated chart
├── dashboard.html             # generated dashboard (open in browser)
├── test_sales_dashboard.py    # 16 unit tests
├── sample_output.txt          # real run output
├── LEARNINGS.md               # build notes
├── requirements.txt           # no external packages
└── README.md
```

## 💡 Learnings

- **One pure KPI function, many views** — console, HTML, SVG and tests
  share it, so numbers can never drift between outputs.
- **Breakdowns must reconcile**: tests assert region/category/month
  totals each sum exactly to total revenue — the first check a real
  analyst runs before showing a dashboard to anyone.
- **Indian digit grouping is its own algorithm** (lakh/crore commas,
  not thousands) — small detail, instantly visible to an Indian reader.
- See [LEARNINGS.md](LEARNINGS.md) for full notes.

## 🎯 Interview Talking Points

- How `GROUP BY` aggregation works under the hood (and its SQL equivalent).
- Why AOV + MoM growth together beat revenue alone for judging health.
- Designing a dashboard that reconciles: every view sums to the same total.
- Trade-offs of a self-contained HTML dashboard vs BI tools (Power BI/Tableau).

## 🔭 Future Scope

- Load real CSV/Excel orders instead of synthetic data
- Profit margin, returns and customer-segment KPIs
- Interactive filters (region/category) and a forecast overlay (Day 09)

---

<div align="center">

[← All Daily Projects](../) · [Portfolio](https://hk6200492-code.github.io/harish9876-portfolio/) · [LinkedIn](https://www.linkedin.com/in/harishkumar-bda/) · [Email](mailto:hk6200492@gmail.com)

</div>
