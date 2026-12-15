# Day 02 — Customer Churn Predictor 📉

**Theme:** ML Classification

Predicts whether a customer will **churn** (leave the service) using
**logistic regression implemented from scratch** with NumPy — gradient
descent, feature standardization, sigmoid, the full pipeline, no
scikit-learn black box.

## What it does

1. Generates 1,000 synthetic customers in code (seeded, reproducible):
   tenure, monthly charges, support tickets, usage hours, late payments,
   contract type — with a realistic hidden churn signal.
2. Splits 80/20 into train / test.
3. Trains logistic regression by gradient descent on standardized features.
4. Evaluates on 200 unseen customers: accuracy, precision, recall, F1,
   confusion matrix.
5. Ranks what drives churn (standardized weights) and predicts churn
   probability for 3 new example customers.

## How to run

```bash
pip install -r requirements.txt
python main.py
```

No downloads, no API keys — all data is generated in the code.

## Sample output

```
Customers generated : 1000
Churn rate          : 28.2%

Trained on 800 customers, tested on 200 unseen customers

--- Test results ---
Accuracy  : 81.0%
Precision : 69.4%  (of flagged customers, how many really churn)
Recall    : 48.1%  (of real churners, how many we caught)
F1 score  : 0.568
Confusion : TP=25  TN=137  FP=11  FN=27

--- What drives churn? (standardized weights) ---
  tenure_months      weight -0.942  -> decreases churn risk
  support_tickets    weight +0.576  -> increases churn risk
  contract_monthly   weight +0.555  -> increases churn risk
  late_payments      weight +0.497  -> increases churn risk
  monthly_charges    weight +0.457  -> increases churn risk
  usage_hours        weight -0.374  -> decreases churn risk

--- Predict 3 new customers ---
  New + unhappy + low usage        churn probability 99.7%  -> HIGH RISK
  Loyal + happy + heavy user       churn probability 1.3%   -> likely to stay
  In-between customer              churn probability 81.5%  -> HIGH RISK
```

## What I learned

- Logistic regression is just a weighted sum + sigmoid; training it by
  hand shows exactly how gradient descent moves the weights.
- Features must be **standardized** first — otherwise monthly charges
  (₹199–2499) would dominate tenure (1–72 months) for no real reason.
- Accuracy alone lies on imbalanced data (28% churn): precision/recall
  tell the real story. Recall is only 48% at the 0.5 threshold — lowering
  the threshold would catch more churners at the cost of more false alarms,
  which is often the right business trade-off.
- Standardized weights double as an explanation tool: tenure protects,
  support tickets and month-to-month contracts warn.

## Tech used

Python · NumPy · Pandas
