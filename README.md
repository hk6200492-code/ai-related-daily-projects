<div align="center">

# 🤖 AI Related Daily Projects

### One working, tested AI project — every single day

**By [Harish Kumar P](https://github.com/hk6200492-code)** · Final-year CSE (Big Data Analytics),
SRM Institute of Science and Technology, Tiruchirappalli · Aspiring Data Analyst

[![Portfolio](https://img.shields.io/badge/Portfolio-Live_Site-D97706?style=for-the-badge&logo=googlechrome&logoColor=white)](https://hk6200492-code.github.io/harish9876-portfolio/)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/harishkumar-bda/)
[![Email](https://img.shields.io/badge/Email-hk6200492%40gmail.com-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](mailto:hk6200492@gmail.com)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Status](https://img.shields.io/badge/Streak-Day_07_of_30-success?style=flat-square)
![Tests](https://img.shields.io/badge/Every_Project-Unit_Tested-blue?style=flat-square)
![Commits](https://img.shields.io/badge/Per_Day-7%2B_Meaningful_Commits-orange?style=flat-square)

</div>

---

## 🎯 What This Repository Is

A public 30-day challenge: **one small AI project built, tested and pushed every day.**
Each folder is self-contained and runnable — no copy-paste, no tutorial clones.
Core ML algorithms (logistic regression, linear regression, sentiment scoring) are
implemented **from scratch** so the maths is visible and explainable in an interview.

**The daily shipping standard — 7 meaningful commits per project:**

`code` → `README` → `unit tests` → `sample output` → `chart` → `root index` → `learnings/docs`

---

## 📅 Project Index — With Verified Results

| Day | Project | Theme | Headline result (real run) |
|---|---|---|---|
| 01 | [Resume Skill Extractor](day-01-resume-skill-extractor/) | NLP | **15 skills** extracted · **60.0%** job-description match |
| 02 | [Customer Churn Predictor](day-02-customer-churn-predictor/) | ML Classification | Accuracy **81.0%** · Precision **69.4%** · Recall **48.1%** · F1 **0.568** |
| 03 | [Sentiment Analyzer](day-03-sentiment-analyzer/) | NLP | **12/12** sample reviews correct · **13/13** unit tests pass |
| 04 | [House Price Predictor](day-04-house-price-predictor/) | ML Regression | **R² 0.992** · MAE **₹2.16 lakh** · **9/9** unit tests pass |
| 05 | [Sales Dashboard Generator](day-05-sales-dashboard-generator/) | Data Viz | **Rs 34.26 lakh** revenue · AOV **Rs 4,758** · **16/16** unit tests pass |
| 06 | [LLM Prompt Playground](day-06-llm-prompt-playground/) | LLM Tools | Weak prompt **0/100** → strong prompt **100/100** · **15/15** unit tests pass |
| 07 | [Image Color Palette Extractor](day-07-image-color-palette-extractor/) | Computer Vision | **5/5** ground-truth colours recovered exactly · **18/18** unit tests pass |

## 🏗 Big Projects (weekly builds)

| Project | What it proves | Headline result |
|---|---|---|
| [Big Data Sales Analytics Pipeline](big-projects/big-data-sales-analytics-pipeline/) | Chunked ETL, data-quality reporting, RFM, forecasting, dashboard | 121,842 → 118,756 clean orders · ₹374.7 Cr analysed |
| [JARVIS Assistant](big-projects/jarvis-assistant/) | Voice, computer vision, gesture control, local-first design | 36/36 tests pass |

---

## 🔥 Progress Tracker

| Day | Project | Theme | Status |
|---|---|---|---|
| 01 | Resume Skill Extractor | NLP | ✅ Done |
| 02 | Customer Churn Predictor | ML Classification | ✅ Done |
| 03 | Sentiment Analyzer | NLP | ✅ Done |
| 04 | House Price Predictor | ML Regression | ✅ Done |
| 05 | Sales Dashboard Generator | Data Viz | ✅ Done |
| 06 | LLM Prompt Playground (Ollama) | LLM Tools | ✅ Done |
| 07 | Image Color Palette Extractor | Computer Vision | ✅ Done |
| 08 | Movie Recommender | Recommendation | ⏳ Next |

**Streak:** 7 days · **Goal:** 30 days — full plan in [ROADMAP.md](ROADMAP.md)

---

## 🧭 How Each Project Is Structured

```mermaid
flowchart LR
    A[Problem statement] --> B[main.py<br/>from-scratch implementation]
    B --> C[Unit tests<br/>must pass before push]
    B --> D[sample_output.txt<br/>real run output]
    B --> E[chart.py → SVG chart]
    C --> F[README: results,<br/>learnings, talking points]
    D --> F
    E --> F
```

## 🛠 Tech Stack

| Area | Tools used in this repo |
|---|---|
| **Language** | Python 3 (standard library first — most projects need zero installs) |
| **Data / ML** | NumPy · Pandas · gradient descent · standardization · lexicon NLP · regex |
| **Big Data concepts** | Chunked/streaming ETL (Spark/Hadoop-style partitioning) |
| **Quality** | `unittest` suites · seeded, reproducible synthetic data · sample outputs committed |
| **Visuals** | Hand-generated SVG charts (no plotting dependency needed) |

## ▶️ Run Any Project

```bash
git clone https://github.com/hk6200492-code/ai-related-daily-projects.git
cd ai-related-daily-projects/day-07-image-color-palette-extractor
python main.py
python -m unittest test_palette_extractor -v
```

No API keys, no downloads — data is generated in code with a fixed seed,
so every result in every README reproduces exactly on your machine.

## 📁 Repository Structure

```text
ai-related-daily-projects/
├── README.md                  ← you are here
├── ROADMAP.md                 ← 30-day plan
├── day-01-resume-skill-extractor/
├── day-02-customer-churn-predictor/
├── day-03-sentiment-analyzer/
├── day-04-house-price-predictor/
├── day-05-sales-dashboard-generator/
├── day-06-llm-prompt-playground/
├── day-07-image-color-palette-extractor/
└── big-projects/
    ├── big-data-sales-analytics-pipeline/
    └── jarvis-assistant/
```

## 💡 What I'm Learning (so far)

- **Standardization is not optional** — unscaled features let ₹-denominated columns
  dominate gradient descent for no real reason (Day 02, Day 04).
- **Accuracy lies on imbalanced data** — churn precision/recall tell the business story (Day 02).
- **Explainability is a feature** — standardized weights, per-word sentiment evidence,
  and skill taxonomies make every output defensible (Day 01–04).
- **Data quality must be counted, not assumed** — every ETL fix is reported with a number.
- **Initialisation decides clustering quality** — K-Means++ seeding recovered all 5 true colours in 3 iterations (Day 07).

## 🎯 Interview Talking Points

- Why from-scratch ML beats black-box `.fit()` for learning and debugging.
- Threshold choice as a business decision: catching churners (recall) vs false alarms (precision).
- Designing a daily shipping system: tests, sample output and docs as part of "done".

## 🔭 Future Scope

Days 08–30 rotate through LLM tools (Ollama), recommenders, forecasting,
anomaly detection, OCR, SQL generation, clustering, and a capstone ML app —
see [ROADMAP.md](ROADMAP.md).

---

<div align="center">

**Consistency > intensity.** 🔥

[Portfolio](https://hk6200492-code.github.io/harish9876-portfolio/) · [LinkedIn](https://www.linkedin.com/in/harishkumar-bda/) · [Email](mailto:hk6200492@gmail.com)

*Built by Harish Kumar P — final-year CSE (Big Data Analytics), SRM Trichy · Aspiring Data Analyst*

</div>
