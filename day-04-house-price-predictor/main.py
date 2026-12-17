"""Day 04: House Price Predictor (ML Regression, from scratch).

Predicts house price (in lakh INR) from size, rooms, age and distance
to city centre, using multiple linear regression trained with gradient
descent in pure Python (no numpy / sklearn needed).

Sample data is generated in code with a fixed seed, so the project runs
anywhere with only the standard library:  python3 main.py
"""
import math
import random

FEATURES = ["sqft", "bedrooms", "bathrooms", "age_years", "distance_km"]


def generate_houses(n=240, seed=42):
    """Synthetic houses. True price model + noise, prices in lakh INR."""
    rng = random.Random(seed)
    houses = []
    for _ in range(n):
        sqft = rng.uniform(600, 3200)
        bedrooms = max(1, min(6, round(sqft / 550 + rng.uniform(-0.6, 0.6))))
        bathrooms = max(1, min(5, round(bedrooms * 0.7 + rng.uniform(-0.4, 0.8))))
        age = rng.uniform(0, 30)
        distance = rng.uniform(1, 25)
        price = (
            8
            + 0.032 * sqft
            + 3.5 * bedrooms
            + 2.8 * bathrooms
            - 0.45 * age
            - 0.85 * distance
            + rng.gauss(0, 3.0)
        )
        houses.append({
            "sqft": round(sqft), "bedrooms": bedrooms, "bathrooms": bathrooms,
            "age_years": round(age, 1), "distance_km": round(distance, 1),
            "price_lakh": round(max(price, 12), 2),
        })
    return houses


def _standardize(train, test):
    """Z-score features using train stats (returns scaled copies)."""
    means, stds = {}, {}
    for f in FEATURES:
        vals = [h[f] for h in train]
        means[f] = sum(vals) / len(vals)
        var = sum((v - means[f]) ** 2 for v in vals) / len(vals)
        stds[f] = math.sqrt(var) or 1.0

    def scale(rows):
        return [[(h[f] - means[f]) / stds[f] for f in FEATURES] for h in rows]

    return scale(train), scale(test), means, stds


class LinearRegressionGD:
    """Multiple linear regression via batch gradient descent."""

    def __init__(self, lr=0.1, epochs=800):
        self.lr, self.epochs = lr, epochs
        self.weights, self.bias = [], 0.0

    def fit(self, X, y):
        n, d = len(X), len(X[0])
        self.weights, self.bias = [0.0] * d, sum(y) / n
        for _ in range(self.epochs):
            grad_w, grad_b = [0.0] * d, 0.0
            for xi, yi in zip(X, y):
                err = self._predict_row(xi) - yi
                for j in range(d):
                    grad_w[j] += err * xi[j]
                grad_b += err
            for j in range(d):
                self.weights[j] -= self.lr * (2 / n) * grad_w[j]
            self.bias -= self.lr * (2 / n) * grad_b
        return self

    def _predict_row(self, x):
        return self.bias + sum(w * v for w, v in zip(self.weights, x))

    def predict(self, X):
        return [self._predict_row(x) for x in X]


def metrics(y_true, y_pred):
    n = len(y_true)
    mae = sum(abs(a - b) for a, b in zip(y_true, y_pred)) / n
    rmse = math.sqrt(sum((a - b) ** 2 for a, b in zip(y_true, y_pred)) / n)
    mean_y = sum(y_true) / n
    ss_tot = sum((a - mean_y) ** 2 for a in y_true)
    ss_res = sum((a - b) ** 2 for a, b in zip(y_true, y_pred))
    r2 = 1 - ss_res / ss_tot if ss_tot else 0.0
    return {"MAE_lakh": round(mae, 2), "RMSE_lakh": round(rmse, 2), "R2": round(r2, 3)}


def train_model(seed=42):
    houses = generate_houses(seed=seed)
    rng = random.Random(7)
    rng.shuffle(houses)
    split = int(0.8 * len(houses))
    train, test = houses[:split], houses[split:]
    X_train, X_test, means, stds = _standardize(train, test)
    model = LinearRegressionGD().fit(X_train, [h["price_lakh"] for h in train])
    return model, train, test, X_test, means, stds


def predict_price(model, means, stds, **house):
    x = [(house[f] - means[f]) / stds[f] for f in FEATURES]
    return round(max(model._predict_row(x), 0), 2)


def main():
    model, train, test, X_test, means, stds = train_model()
    y_test = [h["price_lakh"] for h in test]
    print("Day 04: House Price Predictor (linear regression from scratch)")
    print(f"Train houses: {len(train)} | Test houses: {len(test)}")
    print("Test metrics:", metrics(y_test, model.predict(X_test)))
    print("\nFeature influence (standardized weights, lakh INR):")
    for f, w in sorted(zip(FEATURES, model.weights), key=lambda t: -abs(t[1])):
        print(f"  {f:12s} {w:+.2f}")
    print("\nSample predictions:")
    samples = [
        dict(sqft=1200, bedrooms=3, bathrooms=2, age_years=5, distance_km=6),
        dict(sqft=2600, bedrooms=5, bathrooms=4, age_years=2, distance_km=3),
        dict(sqft=750, bedrooms=2, bathrooms=1, age_years=20, distance_km=18),
    ]
    for s in samples:
        price = predict_price(model, means, stds, **s)
        print(f"  {s} -> Rs {price:.2f} lakh")


if __name__ == "__main__":
    main()
