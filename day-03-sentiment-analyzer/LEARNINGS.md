# Day 03 — What I learned

**Project:** Sentiment Analyzer (lexicon-based NLP, from scratch)

## Key learnings

1. **Negation is the hardest part of simple NLP.** Counting "good" words
   fails on "not good". Checking a 3-word window before each sentiment
   word and flipping polarity fixes most everyday cases — including
   contractions like "don't" / "isn't".

2. **Intensity words matter.** "very good" > "good" > "slightly good".
   Small multipliers (intensifiers ×1.3–1.8, diminishers ×0.5–0.8) make
   scores feel human instead of binary.

3. **Normalize the score.** Raw scores grow with review length, so a
   long review always looks "more emotional". The VADER-style squash
   `score / (|score| + 4)` maps everything into −1…+1 and makes reviews
   comparable — the same idea as feature scaling in ML.

4. **Explainability is easy if you design for it.** Returning the
   per-word evidence list costs nothing and makes every prediction
   debuggable. In data jobs, "why did the model say this?" is always
   the next question.

5. **Honest evaluation.** 12/12 on my own hand-written reviews proves
   the logic works, not that it generalizes. Next step for a real
   version: a labeled dataset + TF-IDF + logistic regression, measured
   with precision/recall instead of raw accuracy.

## Where this is used in real data jobs

Review monitoring for e-commerce, support-ticket triage, brand
sentiment dashboards, and as a feature in churn models (Day 02!) —
negative review sentiment is a strong churn signal.
