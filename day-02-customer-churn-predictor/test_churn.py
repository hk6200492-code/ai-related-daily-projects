"""Unit tests for Day 02 Customer Churn Predictor. Run: python -m pytest test_churn.py -v  (or python test_churn.py)"""
import numpy as np
from main import FEATURES, LogisticRegressionScratch, evaluate, generate_customers


def test_generate_customers_shape_and_columns():
    df = generate_customers(n=200, seed=1)
    assert len(df) == 200
    assert list(df.columns) == FEATURES + ["churn"]
    assert set(df["churn"].unique()) <= {0, 1}


def test_generate_customers_reproducible():
    a = generate_customers(n=50, seed=7)
    b = generate_customers(n=50, seed=7)
    assert a.equals(b)


def test_sigmoid_bounds():
    p = LogisticRegressionScratch._sigmoid(np.array([-100.0, 0.0, 100.0]))
    assert p[0] < 0.01 and abs(p[1] - 0.5) < 1e-9 and p[2] > 0.99


def test_model_learns_signal():
    df = generate_customers(n=1000, seed=42)
    shuffled = df.sample(frac=1, random_state=42).reset_index(drop=True)
    train, test = shuffled[:800], shuffled[800:]
    model = LogisticRegressionScratch().fit(
        train[FEATURES].to_numpy(float), train["churn"].to_numpy(float))
    m = evaluate(test["churn"].to_numpy(), model.predict(test[FEATURES].to_numpy(float)))
    assert m["accuracy"] > 0.70
    # tenure should decrease churn risk, support tickets increase it
    w = dict(zip(FEATURES, model.weights))
    assert w["tenure_months"] < 0 < w["support_tickets"]


def test_predict_proba_range():
    df = generate_customers(n=300, seed=3)
    model = LogisticRegressionScratch(epochs=300).fit(
        df[FEATURES].to_numpy(float), df["churn"].to_numpy(float))
    probs = model.predict_proba(df[FEATURES].to_numpy(float))
    assert probs.min() >= 0.0 and probs.max() <= 1.0


def test_evaluate_perfect_predictions():
    y = np.array([0, 1, 1, 0, 1])
    m = evaluate(y, y)
    assert m["accuracy"] == 1.0 and m["precision"] == 1.0 and m["recall"] == 1.0


if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items()
                            if k.startswith("test_")}.items()):
        fn()
        print(f"PASS {name}")
    print("All tests passed ✅")
