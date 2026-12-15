"""
Day 02 - Customer Churn Predictor
==================================
Predicts whether a customer will churn (leave) using logistic regression
implemented from scratch with NumPy - no scikit-learn needed.

Data is generated in code (seeded, so results are reproducible).
No downloads, no API keys.

Run:  python main.py
"""

import numpy as np
import pandas as pd

RNG_SEED = 42
FEATURES = [
    "tenure_months",        # how long they have been a customer
    "monthly_charges",      # rupees per month
    "support_tickets",      # complaints raised
    "usage_hours",          # avg app usage hours / month
    "late_payments",        # number of late payments
    "contract_monthly",     # 1 = month-to-month, 0 = yearly contract
]


def generate_customers(n: int = 1000, seed: int = RNG_SEED) -> pd.DataFrame:
    """Create realistic synthetic customer data with a known churn signal."""
    rng = np.random.default_rng(seed)
    tenure = rng.integers(1, 73, n)
    monthly = rng.normal(900, 300, n).clip(199, 2499).round(0)
    tickets = rng.poisson(1.2, n)
    usage = rng.normal(45, 18, n).clip(2, 120).round(1)
    late = rng.poisson(0.6, n)
    contract_monthly = rng.integers(0, 2, n)

    # Hidden "true" churn score: new, unhappy, low-usage, monthly-contract
    # customers leave more often.
    logit = (
        -0.9
        - 0.045 * tenure
        + 0.0016 * monthly
        + 0.55 * tickets
        - 0.035 * usage
        + 0.70 * late
        + 0.95 * contract_monthly
    )
    churn_prob = 1 / (1 + np.exp(-logit))
    churn = (rng.random(n) < churn_prob).astype(int)

    return pd.DataFrame({
        "tenure_months": tenure,
        "monthly_charges": monthly,
        "support_tickets": tickets,
        "usage_hours": usage,
        "late_payments": late,
        "contract_monthly": contract_monthly,
        "churn": churn,
    })


class LogisticRegressionScratch:
    """Binary logistic regression trained with gradient descent."""

    def __init__(self, lr: float = 0.1, epochs: int = 2000):
        self.lr, self.epochs = lr, epochs
        self.weights = None
        self.bias = 0.0
        self.mean_ = None
        self.std_ = None

    @staticmethod
    def _sigmoid(z):
        return 1 / (1 + np.exp(-z))

    def fit(self, X: np.ndarray, y: np.ndarray):
        self.mean_, self.std_ = X.mean(axis=0), X.std(axis=0)
        Xs = (X - self.mean_) / self.std_
        n, d = Xs.shape
        self.weights = np.zeros(d)
        self.bias = 0.0
        for _ in range(self.epochs):
            p = self._sigmoid(Xs @ self.weights + self.bias)
            error = p - y
            self.weights -= self.lr * (Xs.T @ error) / n
            self.bias -= self.lr * error.mean()
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        Xs = (X - self.mean_) / self.std_
        return self._sigmoid(Xs @ self.weights + self.bias)

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        return (self.predict_proba(X) >= threshold).astype(int)


def evaluate(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    tp = int(((y_pred == 1) & (y_true == 1)).sum())
    tn = int(((y_pred == 0) & (y_true == 0)).sum())
    fp = int(((y_pred == 1) & (y_true == 0)).sum())
    fn = int(((y_pred == 0) & (y_true == 1)).sum())
    accuracy = (tp + tn) / len(y_true)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": tp, "tn": tn, "fp": fp, "fn": fn,
            "accuracy": accuracy, "precision": precision,
            "recall": recall, "f1": f1}


def main():
    df = generate_customers()
    print("=" * 60)
    print("DAY 02: CUSTOMER CHURN PREDICTOR")
    print("=" * 60)
    print(f"\nCustomers generated : {len(df)}")
    print(f"Churn rate          : {df['churn'].mean():.1%}")
    print("\nFirst 5 customers:")
    print(df.head().to_string(index=False))

    # 80/20 train-test split (shuffled, seeded)
    shuffled = df.sample(frac=1, random_state=RNG_SEED).reset_index(drop=True)
    split = int(0.8 * len(shuffled))
    train, test = shuffled[:split], shuffled[split:]

    model = LogisticRegressionScratch().fit(
        train[FEATURES].to_numpy(float), train["churn"].to_numpy(float)
    )
    preds = model.predict(test[FEATURES].to_numpy(float))
    m = evaluate(test["churn"].to_numpy(), preds)

    print(f"\nTrained on {len(train)} customers, tested on {len(test)} unseen customers")
    print("\n--- Test results ---")
    print(f"Accuracy  : {m['accuracy']:.1%}")
    print(f"Precision : {m['precision']:.1%}  (of flagged customers, how many really churn)")
    print(f"Recall    : {m['recall']:.1%}  (of real churners, how many we caught)")
    print(f"F1 score  : {m['f1']:.3f}")
    print(f"Confusion : TP={m['tp']}  TN={m['tn']}  FP={m['fp']}  FN={m['fn']}")

    print("\n--- What drives churn? (standardized weights) ---")
    for name, w in sorted(zip(FEATURES, model.weights), key=lambda x: -abs(x[1])):
        arrow = "increases" if w > 0 else "decreases"
        print(f"  {name:<18} weight {w:+.3f}  -> {arrow} churn risk")

    print("\n--- Predict 3 new customers ---")
    new = pd.DataFrame([
        # tenure, charges, tickets, usage, late, monthly-contract
        [2,  1499, 4, 8,  3, 1],   # new, unhappy, barely uses it
        [48, 699,  0, 80, 0, 0],   # loyal, happy, heavy user
        [14, 999,  2, 35, 1, 1],   # in-between
    ], columns=FEATURES)
    probs = model.predict_proba(new.to_numpy(float))
    labels = ["New + unhappy + low usage", "Loyal + happy + heavy user", "In-between customer"]
    for label, p in zip(labels, probs):
        risk = "HIGH RISK - offer retention deal" if p >= 0.5 else "likely to stay"
        print(f"  {label:<32} churn probability {p:.1%}  -> {risk}")

    print("\nBusiness takeaway: catch high-risk customers early with a")
    print("retention offer - keeping a customer is cheaper than finding a new one.")


if __name__ == "__main__":
    main()
