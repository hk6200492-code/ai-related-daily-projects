"""Unit tests for Day 04 House Price Predictor. Run: python3 -m unittest -v"""
import unittest

from main import generate_houses, metrics, predict_price, train_model


class TestData(unittest.TestCase):
    def test_generates_requested_count(self):
        self.assertEqual(len(generate_houses(50)), 50)

    def test_prices_positive(self):
        self.assertTrue(all(h["price_lakh"] > 0 for h in generate_houses()))

    def test_deterministic_with_seed(self):
        self.assertEqual(generate_houses(5, seed=1), generate_houses(5, seed=1))


class TestMetrics(unittest.TestCase):
    def test_perfect_prediction(self):
        m = metrics([10, 20, 30], [10, 20, 30])
        self.assertEqual(m["MAE_lakh"], 0)
        self.assertEqual(m["R2"], 1.0)

    def test_mae(self):
        self.assertEqual(metrics([10, 20], [12, 18])["MAE_lakh"], 2.0)


class TestModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model, _, cls.test, cls.X_test, cls.means, cls.stds = train_model()

    def test_r2_above_095(self):
        y = [h["price_lakh"] for h in self.test]
        self.assertGreater(metrics(y, self.model.predict(self.X_test))["R2"], 0.95)

    def test_bigger_house_costs_more(self):
        small = predict_price(self.model, self.means, self.stds, sqft=800,
                              bedrooms=2, bathrooms=1, age_years=5, distance_km=8)
        big = predict_price(self.model, self.means, self.stds, sqft=2800,
                            bedrooms=5, bathrooms=4, age_years=5, distance_km=8)
        self.assertGreater(big, small)

    def test_farther_house_costs_less(self):
        near = predict_price(self.model, self.means, self.stds, sqft=1500,
                             bedrooms=3, bathrooms=2, age_years=5, distance_km=2)
        far = predict_price(self.model, self.means, self.stds, sqft=1500,
                            bedrooms=3, bathrooms=2, age_years=5, distance_km=22)
        self.assertGreater(near, far)

    def test_prediction_positive(self):
        price = predict_price(self.model, self.means, self.stds, sqft=1000,
                              bedrooms=2, bathrooms=1, age_years=10, distance_km=10)
        self.assertGreater(price, 0)


if __name__ == "__main__":
    unittest.main()
