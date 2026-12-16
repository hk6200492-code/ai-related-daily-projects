"""Unit tests for Day 03 Sentiment Analyzer. Run: python -m unittest -v"""

import unittest

from main import analyze, evaluate, tokenize


class TestSentimentAnalyzer(unittest.TestCase):
    def test_clear_positive(self):
        self.assertEqual(analyze("This is amazing and I love it")["label"], "Positive")

    def test_clear_negative(self):
        self.assertEqual(analyze("Terrible, awful, worst product")["label"], "Negative")

    def test_neutral_no_sentiment_words(self):
        result = analyze("The box arrived on Tuesday")
        self.assertEqual(result["label"], "Neutral")
        self.assertEqual(result["compound"], 0.0)

    def test_negation_flips_positive(self):
        self.assertEqual(analyze("This is not good")["label"], "Negative")

    def test_negation_flips_negative(self):
        self.assertEqual(analyze("This is not bad")["label"], "Positive")

    def test_contraction_negation(self):
        self.assertEqual(analyze("I don't like it, it isn't good")["label"], "Negative")

    def test_intensifier_boosts_score(self):
        plain = analyze("This is good")["compound"]
        boosted = analyze("This is very good")["compound"]
        self.assertGreater(boosted, plain)

    def test_diminisher_reduces_score(self):
        plain = analyze("This is slow")["compound"]
        softened = analyze("This is slightly slow")["compound"]
        self.assertGreater(softened, plain)  # less negative

    def test_compound_stays_in_range(self):
        for text in ["amazing " * 50, "terrible " * 50, "good bad", ""]:
            compound = analyze(text)["compound"]
            self.assertGreaterEqual(compound, -1.0)
            self.assertLessEqual(compound, 1.0)

    def test_empty_text_is_neutral(self):
        self.assertEqual(analyze("")["label"], "Neutral")

    def test_tokenize_keeps_contractions(self):
        self.assertIn("don't", tokenize("I don't agree"))

    def test_evidence_is_returned(self):
        result = analyze("Good but slow")
        words = [word for word, _ in result["evidence"]]
        self.assertIn("good", words)
        self.assertIn("slow", words)

    def test_sample_accuracy_is_high(self):
        self.assertGreaterEqual(evaluate()["accuracy"], 0.9)


if __name__ == "__main__":
    unittest.main()
