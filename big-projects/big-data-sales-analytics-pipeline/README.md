# 📊 Big Data Sales Analytics Pipeline

An end-to-end **ETL + analytics + forecasting** pipeline that processes
**120,000+ sales records** the big-data way: chunked streaming, data-quality
checks, aggregated data marts, RFM customer segmentation, sales forecasting,
and a self-contained interactive dashboard.

Built by **Harish Kumar P** — final-year CSE (Big Data Analytics),
SRM Institute of Science and Technology · Aspiring Data Analyst.

## 🎯 Problem
Retail sales data arrives messy: duplicate orders, missing regions,
inconsistent category names (`electronics` / `ELECTRONICS` / `Electronic`),
negative quantities and price outliers. Decisions made on dirty data are
wrong decisions. This pipeline cleans, transforms and analyses it at scale.

## 🏗 Architecture
```mermaid
flowchart LR
    A[generate_data.py<br/>120k raw rows + dirty data] --> B[pipeline.py<br/>Chunked ETL · 20k rows/chunk]
    B --> C[(clean_sales.csv)]
    B --> D[(Aggregated marts<br/>monthly · region · category<br/>product · customer)]
    D --> E[analytics.py<br/>KPIs · RFM · Forecast]
    E --> F[dashboard.py<br/>dashboard.html]
```
Chunked processing mirrors how **Apache Spark / Hadoop** jobs stream data
partition-by-partition instead of loading everything into memory — the same
design scales from 120k rows to millions.

## 🛠 Tech Stack
Python (standard library only — zero installs) · ETL design · Data cleaning ·
Data-quality reporting · RFM segmentation · Linear-trend + moving-average
forecasting · Inline SVG/CSS dashboard · Concepts from Hadoop & Apache Spark

## ▶️ How to Run
```bash
python main.py        # generate → ETL → analytics → dashboard.html
```
Runs end-to-end in ~5 seconds. Open `dashboard.html` in any browser.

## 📈 Results (real run)
**Data quality:** 121,842 raw rows in → **118,756 clean orders out**
- 1,842 duplicates removed · 1,244 missing-date rows dropped
- 2,445 category names standardised · 2,417 missing regions filled
- 1,208 negative quantities fixed · 330 price outliers capped

**KPIs (2023–2024):**
| Metric | Value |
|---|---|
| Total revenue | ₹374.7 Cr |
| Total profit | ₹136.8 Cr (36.5% margin) |
| Orders | 118,756 |
| Avg order value | ₹31,551 |
| Customers | 8,000 |
| Top category / region | Electronics / West |
| Best month | 2023-10 (festive season) |

**RFM segments:** 743 Champions · 3,220 Loyal · 4,036 Regular · 1 At Risk

**6-month forecast:** Jan–Jun 2025 revenue projected at **₹18.2–18.7 Cr/month**,
steady growth via linear trend blended with a 3-month moving average.

## 💡 Key Insights
- Festive quarter (Oct–Dec) drives the revenue peak — inventory and campaigns
  should be planned around it.
- Electronics dominates revenue but needs margin watching due to discounting.
- ~9% of customers are Champions; retaining them protects a large revenue share.

## 🔭 Future Scope
- Port the ETL to PySpark for true distributed processing
- Real-time ingestion with Kafka · warehouse load (BigQuery/Snowflake)
- Prophet/ARIMA forecasting · Power BI/Tableau dashboard

---
🌐 Portfolio: https://hk6200492-code.github.io/harish9876-portfolio/ ·
💼 LinkedIn: https://www.linkedin.com/in/harishkumar-bda
