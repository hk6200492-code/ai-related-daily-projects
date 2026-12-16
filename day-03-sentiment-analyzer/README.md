# Day 03 — Sentiment Analyzer (NLP)

A lexicon-based sentiment analyzer built **from scratch in pure Python** —
no downloads, no API keys, no external packages.

It reads a product review and labels it **Positive / Negative / Neutral**,
with a compound score from −1 (very negative) to +1 (very positive).

## Why this is more than word counting

Naive sentiment tools just count "good" vs "bad" words. This one handles
the cases that break that approach:

| Trick | Example | What happens |
|-------|---------|--------------|
| **Negation** | "not good" / "not bad" | Polarity flips (dampened ×0.85) |
| **Intensifiers** | "very good", "absolutely amazing" | Score boosted ×1.3–1.8 |
| **Diminishers** | "slightly slow" | Score reduced ×0.5 |
| **Emphasis** | "AMAZING!!!", ALL-CAPS | Score boosted |
| **Normalization** | compound = score / (\|score\| + 4) | Squashes any score into −1…+1 (VADER-style) |

Every result also returns the **evidence** — which words contributed what —
so the decision is explainable, not a black box.

## Run it

```bash
python main.py          # demo on 12 labeled sample reviews
python chart.py         # generates sentiment_chart.svg
python -m unittest test_sentiment_analyzer.py -v
```

## Sample output

```
[OK ] Positive compound=+0.676  This phone is absolutely amazing, the camera is superb!
[OK ] Negative compound=-0.672  Terrible battery life, it crashes every day. Worst purchase.
[OK ] Negative compound=-0.556  Not good at all. The screen is slow and confusing.
[OK ] Positive compound=+0.440  It is not bad for the price, fairly comfortable to use.
[OK ] Neutral  compound=+0.000  The product arrived on Tuesday in a brown box.
Accuracy on 12 labeled reviews: 12/12 = 100%
```

Full output: [sample_output.txt](sample_output.txt) ·
Chart: [sentiment_chart.svg](sentiment_chart.svg)

> Honest note: the 12 reviews are a small hand-labeled demo set, not a
> benchmark. A real system would be evaluated on thousands of labeled
> reviews and would use a trained model (e.g. TF-IDF + logistic
> regression — planned for a later day).

## Files

| File | What it does |
|------|--------------|
| `main.py` | Lexicon, tokenizer, negation/intensifier logic, evaluation |
| `test_sentiment_analyzer.py` | 13 unit tests (negation, intensifiers, edge cases) |
| `chart.py` | Generates an SVG bar chart of compound scores |
| `sample_output.txt` | Real output from running `main.py` |
| `LEARNINGS.md` | What I learned building this |
| `requirements.txt` | No dependencies — stdlib only |

## Concepts used

NLP tokenization · sentiment lexicons · negation handling ·
score normalization · explainable AI (evidence per word) · unit testing

---
*Part of [AI Related Daily Projects](../) — one AI project every day.*
