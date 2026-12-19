# Day 06 — Learnings: LLM Prompt Playground

## Key takeaways
1. **Measure the prompt, not just the model.** A 7-signal rubric (role, task
   verb, context, format, constraints, examples, length) turned a vague
   "good prompt" feeling into a 0 vs 100 score with actionable tips.
2. **Format specification carries the most weight (20/100).** In data work,
   an answer you cannot parse is an answer you cannot use.
3. **Templates need validation.** Raising on missing `{variables}` catches
   broken prompts at build time instead of sending half-filled text to a model.
4. **Offline-first is a feature.** A deterministic mock LLM makes tests and
   demos reproducible anywhere; Ollama plugs in behind the same interface
   (`generate(prompt) -> str`) when a real local model is available.
5. **Few-shot structure is simple but powerful** — consistent
   `Input:` / `Output:` pairs teach the task format better than long prose.

## Mistakes / decisions
- Kept the scorer rule-based and transparent instead of using another LLM to
  judge prompts — no cost, no API key, and every point is explainable.
- The weak example honestly scores 0/100; that contrast is the lesson.

## Next
Day 07 rotates to computer vision: Image Color Palette Extractor.
