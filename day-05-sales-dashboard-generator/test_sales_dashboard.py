"""Unit tests for Day 05 — Sales Dashboard Generator.
Run: python -m unittest test_sales_dashboard -v
"""
import unittest

from main import (Order, compute_kpis, format_inr, generate_orders,
                  render_dashboard_html)


def make_order(**overrides):
    base = dict(order_id=1, month="2026-01", region="South",
                category="Electronics", product="Smart Watch",
                quantity=2, unit_price=1000.0, discount_pct=10.0)
    base.update(overrides)
    return Order(**base)


class TestOrders(unittest.TestCase):
    def test_revenue_applies_discount(self):
        self.assertAlmostEqual(make_order().revenue, 1800.0)

    def test_revenue_no_discount(self):
        self.assertAlmostEqual(make_order(discount_pct=0).revenue, 2000.0)

    def test_generation_is_reproducible(self):
        self.assertEqual(generate_orders(50), generate_orders(50))

    def test_generation_count_and_fields(self):
        orders = generate_orders()
        self.assertEqual(len(orders), 720)
        self.assertTrue(all(o.quantity >= 1 for o in orders))
        self.assertTrue(all(0 <= o.discount_pct <= 20 for o in orders))


class TestKpis(unittest.TestCase):
    def setUp(self):
        self.orders = generate_orders()
        self.kpis = compute_kpis(self.orders)

    def test_total_revenue_matches_orders(self):
        self.assertAlmostEqual(self.kpis["total_revenue"],
                               sum(o.revenue for o in self.orders))

    def test_aov_is_revenue_over_orders(self):
        self.assertAlmostEqual(
            self.kpis["average_order_value"],
            self.kpis["total_revenue"] / self.kpis["order_count"])

    def test_region_breakdown_sums_to_total(self):
        self.assertAlmostEqual(sum(v for _, v in self.kpis["by_region"]),
                               self.kpis["total_revenue"])

    def test_category_breakdown_sums_to_total(self):
        self.assertAlmostEqual(sum(v for _, v in self.kpis["by_category"]),
                               self.kpis["total_revenue"])

    def test_monthly_breakdown_sums_to_total(self):
        self.assertAlmostEqual(sum(v for _, v in self.kpis["monthly_revenue"]),
                               self.kpis["total_revenue"])

    def test_breakdowns_sorted_descending(self):
        for key in ("by_region", "by_category", "top_products"):
            values = [v for _, v in self.kpis[key]]
            self.assertEqual(values, sorted(values, reverse=True))

    def test_best_region_is_max(self):
        self.assertEqual(self.kpis["best_region"], self.kpis["by_region"][0])

    def test_mom_growth_has_five_points(self):
        self.assertEqual(len(self.kpis["mom_growth_pct"]), 5)

    def test_empty_orders_rejected(self):
        with self.assertRaises(ValueError):
            compute_kpis([])


class TestFormattingAndHtml(unittest.TestCase):
    def test_indian_grouping_lakh(self):
        self.assertEqual(format_inr(3426108), "Rs 34,26,108")

    def test_indian_grouping_small(self):
        self.assertEqual(format_inr(999), "Rs 999")
        self.assertEqual(format_inr(4758), "Rs 4,758")

    def test_dashboard_html_contains_kpis(self):
        kpis = compute_kpis(generate_orders())
        page = render_dashboard_html(kpis)
        self.assertIn("Sales Dashboard", page)
        self.assertIn(format_inr(kpis["total_revenue"]), page)
        self.assertIn(kpis["best_region"][0], page)
        self.assertNotIn("http://", page)   # fully offline, no CDN
        self.assertNotIn("https://", page)


if __name__ == "__main__":
    unittest.main()
