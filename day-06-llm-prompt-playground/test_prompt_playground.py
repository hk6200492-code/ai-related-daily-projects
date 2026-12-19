"""Unit tests for Day 06 LLM Prompt Playground. Run: python -m unittest test_prompt_playground -v"""
import unittest
from main import (PromptTemplate, PromptScorer, FewShotBuilder, MockLLM,
                  compare_variants, SAMPLE_PROMPTS, TEMPLATES)

class TestTemplate(unittest.TestCase):
    def test_variables_detected(self):
        t = PromptTemplate("x", "Hi {name}, you have {count} mails")
        self.assertEqual(t.variables, ["count", "name"])
    def test_render_fills_values(self):
        t = PromptTemplate("x", "Hi {name}")
        self.assertEqual(t.render(name="Harish"), "Hi Harish")
    def test_render_missing_raises(self):
        t = PromptTemplate("x", "Hi {name} {count}")
        with self.assertRaises(ValueError):
            t.render(name="Harish")
    def test_builtin_templates_render(self):
        out = TEMPLATES[1].render(dialect="MySQL", task="count orders", table="sales")
        self.assertIn("MySQL", out)

class TestScorer(unittest.TestCase):
    def setUp(self): self.s = PromptScorer()
    def test_strong_beats_weak(self):
        self.assertGreater(self.s.score(SAMPLE_PROMPTS["strong"]).total,
                           self.s.score(SAMPLE_PROMPTS["weak"]).total)
    def test_strong_scores_high(self):
        self.assertGreaterEqual(self.s.score(SAMPLE_PROMPTS["strong"]).total, 85)
    def test_weak_scores_low(self):
        self.assertLess(self.s.score(SAMPLE_PROMPTS["weak"]).total, 45)
    def test_score_bounds(self):
        for p in SAMPLE_PROMPTS.values():
            self.assertTrue(0 <= self.s.score(p).total <= 100)
    def test_breakdown_sums_to_total(self):
        r = self.s.score(SAMPLE_PROMPTS["strong"])
        self.assertEqual(sum(r.breakdown.values()), r.total)
    def test_tips_for_weak_prompt(self):
        self.assertTrue(len(self.s.score(SAMPLE_PROMPTS["weak"]).tips) >= 3)
    def test_format_hint_earns_points(self):
        base = "You are an analyst. Summarize this data for a manager with enough context words here please now today"
        with_fmt = base + " Output format: JSON table only, maximum 50 words."
        self.assertGreater(self.s.score(with_fmt).total, self.s.score(base).total)

class TestFewShotAndMock(unittest.TestCase):
    def test_few_shot_structure(self):
        p = FewShotBuilder("Classify.").add("good", "Positive").build("bad")
        self.assertIn("Input: good", p); self.assertTrue(p.rstrip().endswith("Output:"))
    def test_mock_is_deterministic(self):
        self.assertEqual(MockLLM().generate("hello world"), MockLLM().generate("hello world"))
    def test_compare_variants(self):
        r = compare_variants(SAMPLE_PROMPTS["weak"], SAMPLE_PROMPTS["strong"])
        self.assertEqual(r["winner"], "B"); self.assertGreater(r["margin"], 0)
    def test_compare_tie(self):
        r = compare_variants("same prompt here", "same prompt here")
        self.assertEqual(r["winner"], "tie")

if __name__ == "__main__":
    unittest.main()
