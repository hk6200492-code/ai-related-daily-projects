<div align="center">

# 💬 Day 03 — Sentiment Analyzer

### Lexicon NLP from scratch that understands "not good", "VERY good!!!" and "slightly slow"

![Day](https://img.shields.io/badge/Day-03_of_30-orange?style=flat-square)
![Theme](https://img.shields.io/badge/Theme-NLP-blue?style=flat-square)
![Python](https://img.shields.io/badge/Python-Stdlib_Only-3776AB?style=flat-square&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-13%2F13_Pass-brightgreen?style=flat-square)
![Samples](https://img.shields.io/badge/Samples-12%2F12_Correct-success?style=flat-square)

**Part of [AI Related Daily Projects](../)** · by [Harish Kumar P](https://github.com/hk6200492-code),
final-year CSE (Big Data Analytics), SRM Trichy · Aspiring Data Analyst

</div>

---

## 🎯 Problem

Businesses read thousands of reviews to know if customers are happy. Naive
sentiment tools just count "good" vs "bad" — and fail on exactly the sentences
humans write most: negations, intensifiers, and emphasis.

## ✨ Features

Reads a review and labels it **Positive / Negative / Neutral** with a compound
score from −1 (very negative) to +1 (very positive) — plus the **evidence**:
which words contributed what, so every decision is explainable.

| Trick | Example | What happens |
|---|---|---|
| **Negation** | "not good" / "not bad" | Polarity flips (dampened ×0.85) |
| **Intensifiers** | "very good", "absolutely amazing" | Score boosted ×1.3–1.8 |
| **Diminishers** | "slightly slow" | Score reduced ×0.5 |
| **Emphasis** | "AMAZING!!!", ALL-CAPS | Score boosted |
| **Normalization** | compound = score / (\|score\| + 4) | Squashes any score into −1…+1 (VADER-style) |

## 🏗 Architecture

```mermaid
flowchart LR
    A[Review text] --> B[Tokenizer]
    B --> C[Lexicon lookup<br/>word polarity scores]
    C --> D[Context rules<br/>negation · intensifier<br/>diminisher · emphasis]
    D --> E[Compound score<br/>score / score + 4]
    E --> F[Label + evidence<br/>Positive / Negative / Neutral]
```

## 🛠 Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3, **standard library only** | Zero installs, fully transparent logic |
| NLP | Hand-built sentiment lexicon + rule engine | Explainable, no black box |
| Scoring | VADER-style compound normalization | Bounded, comparable scores |
| Chart | Hand-generated SVG (`sentiment_chart.svg`) | No plotting dependency |
| Tests | `unittest` — 13 tests | Negation, intensifiers, edge cases locked in |

## 📊 Results (real run)

| Metric | Value |
|---|---|
| Labeled sample reviews correct | **12 / 12 (100%)** |
| Unit tests passing | **13 / 13** |
| Label distribution in demo | Positive 7 · Negative 4 · Neutral 1 |
| External dependencies | **0** |

![Sentiment chart](sentiment_chart.svg)

```text
[OK ] Positive compound=+0.676  This phone is absolutely amazing, the camera is superb!
[OK ] Negative compound=-0.556  Not good at all. The screen is slow and confusing.
[OK ] Positive compound=+0.440  It is not bad for the price, fairly comfortable to use.
[OK ] Neutral  compound=+0.000  The product arrived on Tuesday in a brown box.
Accuracy on 12 labeled reviews: 12/12 = 100%
```

> **Honest note:** the 12 reviews are a small hand-labeled demo set, not a benchmark.
> A production system would be evaluated on thousands of labeled reviews and would
> use a trained model (e.g. TF-IDF + logistic regression — planned for a later day).

## ▶️ How to Run

```bash
python main.py                                   # demo on 12 labeled reviews
python chart.py                                  # generates sentiment_chart.svg
python -m unittest test_sentiment_analyzer -v    # 13 tests
```

Full output: [sample_output.txt](sample_output.txt)

## 📁 Project Structure

```text
day-03-sentiment-analyzer/
├── main.py                      # lexicon, tokenizer, rule engine, evaluation
├── test_sentiment_analyzer.py   # 13 unit tests
├── chart.py                     # SVG compound-score chart generator
├── sentiment_chart.svg          # generated chart
├── sample_output.txt            # real run output
├── LEARNINGS.md                 # build notes
├── requirements.txt             # no dependencies — stdlib only
└── README.md
```

## 💡 Learnings

- **Context beats counting** — negation and intensifiers flip or scale meaning;
  a word list alone cannot.
- Normalization design matters: `score / (|score| + 4)` keeps short and long
  reviews comparable.
- Returning **per-word evidence** turns a label into an explanation a stakeholder trusts.
- See [LEARNINGS.md](LEARNINGS.md) for the full build notes.

## 🎯 Interview Talking Points

- Rule-based vs ML sentiment: when each wins (cold start, explainability vs scale, sarcasm).
- How VADER-style normalization works and why bounded scores help dashboards.
- Honest evaluation: demo-set accuracy ≠ benchmark accuracy — and saying so.

## 🔭 Future Scope

- TF-IDF + logistic regression trained model with a real labeled dataset
- Aspect-based sentiment (battery vs camera vs price)
- Batch CSV review analysis with a summary dashboard

---

<div align="center">

[← All Daily Projects](../) · [Portfolio](https://hk6200492-code.github.io/harish9876-portfolio/) · [LinkedIn](https://www.linkedin.com/in/harishkumar-bda/) · [Email](mailto:hk6200492@gmail.com)

</div>
