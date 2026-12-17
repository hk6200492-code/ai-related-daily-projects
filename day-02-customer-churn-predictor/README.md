<div align="center">

# 📉 Day 02 — Customer Churn Predictor

### Logistic regression from scratch — gradient descent, sigmoid, and honest metrics

![Day](https://img.shields.io/badge/Day-02_of_30-orange?style=flat-square)
![Theme](https://img.shields.io/badge/Theme-ML_Classification-blue?style=flat-square)
![Python](https://img.shields.io/badge/Python-NumPy_%2B_Pandas-3776AB?style=flat-square&logo=python&logoColor=white)
![F1](https://img.shields.io/badge/F1_Score-0.568-brightgreen?style=flat-square)
![Accuracy](https://img.shields.io/badge/Accuracy-81.0%25-success?style=flat-square)

**Part of [AI Related Daily Projects](../)** · by [Harish Kumar P](https://github.com/hk6200492-code),
final-year CSE (Big Data Analytics), SRM Trichy · Aspiring Data Analyst

</div>

---

## 🎯 Problem

Retaining a customer is cheaper than acquiring one. Which customers are about
to churn — and *what is driving them away*? This project answers both, with a
model built from first principles instead of a scikit-learn black box.

## ✨ Features

- 🧮 **Logistic regression implemented from scratch** — gradient descent, sigmoid,
  feature standardization, full training loop in NumPy
- 🎲 1,000 seeded synthetic customers (tenure, charges, tickets, usage, late payments,
  contract type) with a realistic hidden churn signal — fully reproducible
- 📏 Honest evaluation on 200 unseen customers: accuracy, **precision, recall, F1,
  confusion matrix**
- 🔎 **Churn-driver ranking** from standardized weights — the model explains itself
- 👤 Live churn-probability predictions for 3 example customer profiles

## 🏗 Architecture

```mermaid
flowchart LR
    A[Generate 1,000 customers<br/>seeded, hidden signal] --> B[80/20 train-test split]
    B --> C[Standardize features<br/>z-score]
    C --> D[Gradient descent<br/>logistic regression]
    D --> E[Evaluate: accuracy<br/>precision · recall · F1]
    D --> F[Driver ranking<br/>standardized weights]
    D --> G[Predict new customers<br/>churn probability]
```

## 🛠 Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3 | Industry standard for ML |
| Numerics | NumPy | Vectorised gradient descent, no sklearn |
| Data | Pandas | Tabular generation and inspection |
| Chart | Hand-generated SVG (`churn_drivers.svg`) | Zero plotting dependencies |
| Tests | `unittest` (`test_churn.py`) | Model behaviour verified before push |

## 📊 Results (real run — 200 unseen test customers)

| Metric | Value | Plain-English meaning |
|---|---|---|
| Accuracy | **81.0%** | Overall correct predictions |
| Precision | **69.4%** | Of customers flagged, how many really churn |
| Recall | **48.1%** | Of real churners, how many we caught |
| F1 score | **0.568** | Balance of precision and recall |
| Confusion matrix | TP=25 · TN=137 · FP=11 · FN=27 | — |
| Dataset churn rate | 28.2% | Imbalanced — accuracy alone would mislead |

### What drives churn? (standardized weights)

![Churn drivers chart](churn_drivers.svg)

| Feature | Weight | Effect |
|---|---|---|
| tenure_months | −0.942 | Strongly **decreases** churn risk |
| support_tickets | +0.576 | Increases churn risk |
| contract_monthly | +0.555 | Increases churn risk |
| late_payments | +0.497 | Increases churn risk |
| monthly_charges | +0.457 | Increases churn risk |
| usage_hours | −0.374 | Decreases churn risk |

**Example predictions:** new + unhappy + low-usage customer → **99.7% churn probability (HIGH RISK)**;
loyal + happy + heavy user → **1.3% (likely to stay)**.

## ▶️ How to Run

```bash
pip install -r requirements.txt
python main.py
python chart.py        # regenerates churn_drivers.svg
python -m unittest test_churn -v
```

No downloads, no API keys — all data is generated in code. Full output: [sample_output.txt](sample_output.txt)

## 📁 Project Structure

```text
day-02-customer-churn-predictor/
├── main.py             # data generation, model, evaluation, predictions
├── chart.py            # churn-driver SVG chart generator
├── churn_drivers.svg   # generated chart
├── test_churn.py       # unit tests
├── sample_output.txt   # real run output
├── requirements.txt    # numpy, pandas
└── README.md
```

## 💡 Learnings

- Logistic regression is a weighted sum + sigmoid; training by hand shows exactly
  how gradient descent moves the weights.
- **Standardize first** — otherwise monthly charges (₹199–2499) dominate tenure
  (1–72 months) for no real reason.
- **Accuracy lies on imbalanced data** (28% churn): precision/recall tell the story.
  Recall is 48.1% at the 0.5 threshold — lowering it catches more churners at the
  cost of more false alarms, often the right business trade-off.
- Standardized weights double as an **explanation tool** stakeholders understand.

## 🎯 Interview Talking Points

- Precision vs recall as a *business* decision, not just a metric choice.
- Why feature scaling changes what gradient descent learns.
- Reading a confusion matrix (TP=25, FN=27) and what each cell costs the business.

## 🔭 Future Scope

- Threshold tuning with a precision–recall curve · class weighting / SMOTE
- Compare against Random Forest / XGBoost baselines
- Serve predictions via a small API with a retention-action dashboard

---

<div align="center">

[← All Daily Projects](../) · [Portfolio](https://hk6200492-code.github.io/harish9876-portfolio/) · [LinkedIn](https://www.linkedin.com/in/harishkumar-bda/) · [Email](mailto:hk6200492@gmail.com)

</div>
