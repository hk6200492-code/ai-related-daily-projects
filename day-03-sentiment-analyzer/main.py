"""
Day 03: Sentiment Analyzer (NLP)
=================================
A lexicon-based sentiment analyzer built from scratch in pure Python.

It scores product reviews as Positive / Negative / Neutral and handles
the tricky parts that break naive word-counting:
  * Negation      -> "not good" flips polarity, "not bad" flips too
  * Intensifiers  -> "very good" scores higher than "good"
  * Diminishers   -> "slightly slow" scores lower than "slow"
  * Capitalization / exclamation -> "AMAZING!!!" scores higher

No downloads, no API keys, no external packages. Run:  python main.py
"""

import re
from collections import Counter

# ---------------------------------------------------------------- lexicon
# word -> polarity score (positive words > 0, negative words < 0)
LEXICON = {
    # positive
    "amazing": 3.0, "awesome": 3.0, "excellent": 3.0, "fantastic": 3.0,
    "great": 2.5, "love": 2.5, "loved": 2.5, "best": 2.5, "perfect": 3.0,
    "good": 2.0, "nice": 1.8, "happy": 2.0, "fast": 1.5, "smooth": 1.8,
    "easy": 1.5, "helpful": 1.8, "recommend": 2.0, "worth": 1.5,
    "impressed": 2.2, "reliable": 2.0, "beautiful": 2.2, "enjoy": 2.0,
    "satisfied": 2.0, "brilliant": 2.8, "superb": 2.8, "pleasant": 1.8,
    "quick": 1.2, "clear": 1.2, "comfortable": 1.8, "durable": 1.8,
    # negative
    "terrible": -3.0, "awful": -3.0, "worst": -3.0, "hate": -2.8,
    "bad": -2.0, "poor": -2.0, "slow": -1.5, "broken": -2.5,
    "useless": -2.8, "disappointed": -2.5, "disappointing": -2.5,
    "waste": -2.5, "horrible": -3.0, "annoying": -2.0, "buggy": -2.0,
    "crash": -2.2, "crashes": -2.2, "expensive": -1.2, "difficult": -1.5,
    "confusing": -1.8, "boring": -1.8, "ugly": -2.0, "weak": -1.5,
    "problem": -1.5, "problems": -1.5, "fail": -2.2, "failed": -2.2,
    "regret": -2.5, "avoid": -2.0, "dirty": -1.8, "rude": -2.2,
}

NEGATORS = {"not", "no", "never", "n't", "cannot", "can't", "don't",
            "doesn't", "isn't", "wasn't", "won't", "hardly", "barely"}
INTENSIFIERS = {"very": 1.5, "really": 1.4, "extremely": 1.8,
                "absolutely": 1.6, "so": 1.3, "totally": 1.5}
DIMINISHERS = {"slightly": 0.5, "somewhat": 0.6, "a bit": 0.6,
               "kind of": 0.6, "fairly": 0.8}


def tokenize(text: str) -> list[str]:
    """Lowercase word tokens, keeping contractions like don't intact."""
    return re.findall(r"[a-z]+(?:'[a-z]+)?", text.lower())


def analyze(text: str) -> dict:
    """Return sentiment label, raw score, normalized score and evidence."""
    tokens = tokenize(text)
    raw_words = re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", text)
    score = 0.0
    evidence = []

    for i, token in enumerate(tokens):
        if token not in LEXICON:
            continue
        value = LEXICON[token]
        window = tokens[max(0, i - 3):i]          # previous 3 words
        # intensifier / diminisher directly before the sentiment word
        if i > 0 and tokens[i - 1] in INTENSIFIERS:
            value *= INTENSIFIERS[tokens[i - 1]]
        if i > 0 and tokens[i - 1] in DIMINISHERS:
            value *= DIMINISHERS[tokens[i - 1]]
        # negation anywhere in the window flips polarity (dampened)
        if any(w in NEGATORS or w.endswith("n't") for w in window):
            value = -value * 0.85
        # ALL-CAPS emphasis in the original text
        if i < len(raw_words) and len(raw_words[i]) > 2 and raw_words[i].isupper():
            value *= 1.3
        score += value
        evidence.append((token, round(value, 2)))

    # exclamation marks add emphasis in the direction of the score
    bangs = min(text.count("!"), 3)
    if score != 0:
        score *= 1 + 0.1 * bangs

    # squash to a friendly -1..+1 compound score (like VADER)
    compound = score / (abs(score) + 4.0)
    if compound >= 0.15:
        label = "Positive"
    elif compound <= -0.15:
        label = "Negative"
    else:
        label = "Neutral"
    return {"label": label, "score": round(score, 2),
            "compound": round(compound, 3), "evidence": evidence}


# ------------------------------------------------------------ sample data
SAMPLE_REVIEWS = [
    ("This phone is absolutely amazing, the camera is superb!", "Positive"),
    ("Terrible battery life, it crashes every day. Worst purchase.", "Negative"),
    ("The delivery was fast and the packaging was nice.", "Positive"),
    ("Not good at all. The screen is slow and confusing.", "Negative"),
    ("It is not bad for the price, fairly comfortable to use.", "Positive"),
    ("The product arrived on Tuesday in a brown box.", "Neutral"),
    ("I love the smooth performance, highly recommend it!", "Positive"),
    ("Very disappointing. Broke in one week, total waste of money.", "Negative"),
    ("Customer support was helpful and quick to respond.", "Positive"),
    ("The app is slightly slow but the design is beautiful.", "Positive"),
    ("Horrible experience, rude staff and dirty tables.", "Negative"),
    ("Good value, easy to set up and reliable so far.", "Positive"),
]


def evaluate(reviews=SAMPLE_REVIEWS) -> dict:
    """Accuracy + label distribution on the labeled sample reviews."""
    correct = 0
    distribution = Counter()
    rows = []
    for text, expected in reviews:
        result = analyze(text)
        distribution[result["label"]] += 1
        correct += result["label"] == expected
        rows.append((text, expected, result))
    return {"accuracy": correct / len(reviews), "correct": correct,
            "total": len(reviews), "distribution": dict(distribution),
            "rows": rows}


def main() -> None:
    print("=" * 64)
    print("Day 03: Sentiment Analyzer  (lexicon NLP, from scratch)")
    print("=" * 64)
    report = evaluate()
    for text, expected, result in report["rows"]:
        mark = "OK " if result["label"] == expected else "MISS"
        print(f"[{mark}] {result['label']:<8} compound={result['compound']:+.3f}  {text}")
    print("-" * 64)
    print(f"Accuracy on {report['total']} labeled reviews: "
          f"{report['correct']}/{report['total']} = {report['accuracy']:.0%}")
    print(f"Label distribution: {report['distribution']}")
    print()
    print("Try the tricky cases:")
    for text in ["This is good", "This is not good", "This is VERY good!!!",
                 "This is not bad", "Slightly slow, but beautiful"]:
        r = analyze(text)
        print(f"  {text!r:<38} -> {r['label']:<8} compound={r['compound']:+.3f}  {r['evidence']}")


if __name__ == "__main__":
    main()
