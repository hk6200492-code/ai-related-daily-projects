<div align="center">

# 📊 Big Data Sales Analytics Pipeline

### End-to-end ETL → data marts → RFM segmentation → forecasting → interactive dashboard

![Python](https://img.shields.io/badge/Python-Stdlib_Only-3776AB?style=for-the-badge&logo=python&logoColor=white)
![ETL](https://img.shields.io/badge/ETL-Chunked_Streaming-orange?style=for-the-badge)
![Rows](https://img.shields.io/badge/Rows_Processed-121%2C842-blue?style=for-the-badge)
![Revenue](https://img.shields.io/badge/Revenue_Analysed-%E2%82%B9374.7_Cr-success?style=for-the-badge)

**Built by [Harish Kumar P](https://github.com/hk6200492-code)** · Final-year CSE (Big Data Analytics),
SRM Institute of Science and Technology, Tiruchirappalli · Aspiring Data Analyst

[![Portfolio](https://img.shields.io/badge/Portfolio-Live_Site-D97706?style=flat-square&logo=googlechrome&logoColor=white)](https://hk6200492-code.github.io/harish9876-portfolio/)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/harishkumar-bda/)
[![Email](https://img.shields.io/badge/Email-hk6200492%40gmail.com-EA4335?style=flat-square&logo=gmail&logoColor=white)](mailto:hk6200492@gmail.com)

</div>

---

## 🎯 Problem

Retail sales data arrives messy: duplicate orders, missing regions, inconsistent
category names (`electronics` / `ELECTRONICS` / `Electronic`), negative quantities
and price outliers. **Decisions made on dirty data are wrong decisions.**

This pipeline cleans, transforms and analyses **121,842 raw sales records** the
big-data way — chunked streaming with an explicit data-quality report, aggregated
data marts, RFM customer segmentation, a 6-month sales forecast, and a
self-contained interactive dashboard.

## ✨ Features

- 🌊 **Chunked ETL** — streams 20,000 rows per chunk instead of loading everything
  into memory (the Spark/Hadoop partition pattern)
- 🧹 **Data-quality reporting** — every fix counted: duplicates, missing dates,
  category standardisation, region fill, negative quantities, outlier capping
- 🗂 **Aggregated data marts** — monthly, region, category, product, customer
- 👥 **RFM segmentation** — Champions / Loyal / Regular / At Risk customer segments
- 🔮 **6-month forecast** — linear trend blended with a 3-month moving average
- 📈 **Interactive dashboard** — single self-contained `dashboard.html`, inline SVG/CSS
- ⚡ **Zero installs** — pure Python standard library, end-to-end in ~5 seconds

## 🏗 Architecture

```mermaid
flowchart LR
    A[generate_data.py<br/>121,842 raw rows + dirty data] --> B[pipeline.py<br/>Chunked ETL · 20k rows/chunk]
    B --> C[(clean_sales.csv<br/>118,756 orders)]
    B --> D[(Aggregated marts<br/>monthly · region · category<br/>product · customer)]
    D --> E[analytics.py<br/>KPIs · RFM · Forecast]
    E --> F[dashboard.py]
    F --> G[dashboard.html<br/>interactive, self-contained]
```

> Chunked processing mirrors how **Apache Spark / Hadoop** jobs stream data
> partition-by-partition — the same design scales from 121k rows to millions.

## 🛠 Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3, standard library only | Zero setup; every transformation is auditable |
| Ingestion | Chunked CSV streaming (20k/chunk) | Bounded memory, big-data pattern |
| Cleaning | Rule-based DQ checks with counted fixes | Nothing silently dropped |
| Analytics | KPI aggregation · RFM scoring · trend + moving-average forecast | Business-ready outputs |
| Presentation | Inline SVG/CSS dashboard (single HTML file) | Shareable anywhere, no server |
| Concepts | Hadoop / Apache Spark partitioning model | Directly transferable to PySpark |

## 📊 Results (real run)

### Data quality — 121,842 raw rows → **118,756 clean orders**

| Issue found | Rows affected | Fix applied |
|---|---|---|
| Duplicate orders | 1,842 | Removed |
| Missing dates | 1,244 | Dropped (reported, not hidden) |
| Inconsistent category names | 2,445 | Standardised |
| Missing regions | 2,417 | Filled |
| Negative quantities | 1,208 | Corrected |
| Price outliers | 330 | Capped |

### KPIs (2023–2024)

| Metric | Value |
|---|---|
| Total revenue | **₹374.7 Cr** |
| Total profit | ₹136.8 Cr (36.5% margin) |
| Orders | 118,756 |
| Average order value | ₹31,551 |
| Customers | 8,000 |
| Top category / region | Electronics / West |
| Best month | 2023-10 (festive season) |

### RFM customer segments

| Segment | Customers |
|---|---|
| 🏆 Champions | 743 |
| 💙 Loyal | 3,220 |
| 🙂 Regular | 4,036 |
| ⚠️ At Risk | 1 |

### Forecast

**Jan–Jun 2025 revenue projected at ₹18.2–18.7 Cr/month** — steady growth via
linear trend blended with a 3-month moving average.

## 💡 Key Insights

- 🎉 The **festive quarter (Oct–Dec)** drives the revenue peak — inventory and
  campaigns should be planned around it.
- 💻 **Electronics** dominates revenue but needs margin watching due to discounting.
- 🏆 **~9% of customers are Champions** (743 of 8,000) — retaining them protects a
  disproportionate revenue share.

## ▶️ How to Run

```bash
python main.py        # generate → ETL → analytics → dashboard.html
```

Runs end-to-end in ~5 seconds, nothing to install. Open `dashboard.html` in any browser.

## 📁 Project Structure

```text
big-data-sales-analytics-pipeline/
├── main.py            # orchestrates the full pipeline
├── generate_data.py   # 121,842 raw rows with realistic dirty data
├── pipeline.py        # chunked ETL + data-quality checks + marts
├── analytics.py       # KPIs, RFM segmentation, forecasting
├── dashboard.py       # builds dashboard.html
├── dashboard.html     # generated interactive dashboard
├── data/              # raw, clean and aggregated CSVs
├── sample.csv
├── LINKEDIN_POST.md
└── README.md
```

## 🎯 Interview Talking Points

- **Why chunk?** Bounded memory + the partition model behind Spark/Hadoop —
  design for the data size you will have, not the size you have.
- **Data-quality as a deliverable**: counted fixes (1,842 duplicates, 2,445
  standardised categories…) build stakeholder trust in every downstream number.
- **RFM in plain English**: who are our best customers, and what do we do about
  the At-Risk segment before they churn?
- **Forecast honesty**: trend + moving average is a transparent baseline;
  seasonality-aware models (Prophet/ARIMA) are the named next step.

## 🔭 Future Scope

- Port the ETL to **PySpark** for true distributed processing
- Real-time ingestion with **Kafka** · warehouse load (BigQuery/Snowflake)
- **Prophet/ARIMA** forecasting with festive-season effects
- **Power BI / Tableau** dashboard on the same data marts

---

<div align="center">

[← All Projects](../../) · [Portfolio](https://hk6200492-code.github.io/harish9876-portfolio/) · [LinkedIn](https://www.linkedin.com/in/harishkumar-bda/) · [Email](mailto:hk6200492@gmail.com)

*Built by Harish Kumar P — final-year CSE (Big Data Analytics), SRM Trichy · Aspiring Data Analyst*

</div>
