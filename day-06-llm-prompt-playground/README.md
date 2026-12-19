<div align="center">

# Day 06 — LLM Prompt Playground

### Score, template and A/B-test prompts — offline-first, Ollama-ready

**By [Harish Kumar P](https://github.com/hk6200492-code)** · Final-year CSE (Big Data Analytics), SRM Institute of Science and Technology, Tiruchirappalli · Aspiring Data Analyst

![Python](https://img.shields.io/badge/Python-3_Stdlib_Only-3776AB?style=flat-square&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-15%2F15_Passing-success?style=flat-square)
![Score](https://img.shields.io/badge/Strong_Prompt-100%2F100-brightgreen?style=flat-square)
![Ollama](https://img.shields.io/badge/Ollama-Optional_Local_LLM-black?style=flat-square)

</div>

---

## The Problem

Everyone using an LLM writes prompts, but almost nobody **measures** them.
"tell me about sales" and a structured analyst prompt get wildly different
answers from the same model — prompt quality is the cheapest performance
lever in any LLM application, yet it is usually left to guesswork.

## The Solution

A zero-install prompt-engineering toolkit that turns "write a better prompt"
into a number you can improve:

| Component | What it does |
|---|---|
| `PromptScorer` | Grades any prompt **0–100** on a transparent rubric, with a fix-it tip for every lost point |
| `PromptTemplate` | Reusable templates with `{variables}` — missing values raise an error instead of silently breaking |
| `FewShotBuilder` | Builds few-shot prompts from labelled input/output examples |
| `compare_variants` | A/B two prompts and get the winner + margin |
| `MockLLM` / `OllamaLLM` | Runs offline anywhere; one flag swaps in a real local model via Ollama |

## Verified Results (real run, reproducible)

| Prompt | Score | Grade |
|---|---|---|
| Weak: *"tell me about sales"* | **0 / 100** | D — rewrite recommended |
| Strong: role + task + context + format + constraints + example | **100 / 100** | A — production-ready |
| Rendered data-summary template | **83 / 100** | B — solid, small gaps |

- **15/15 unit tests pass** (`python -m unittest test_prompt_playground -v`)
- A/B margin between weak and strong prompts: **100 points**

![Prompt score breakdown](prompt_score_chart.svg)

## The Scoring Rubric

| Signal | Points | Why it matters |
|---|---|---|
| Role ("You are a data analyst") | 15 | Sets expertise and tone |
| Task verb (summarize, extract…) | 15 | One clear job, not a vague wish |
| Context (audience, background) | 15 | The model cannot read your mind |
| Output format (JSON, table, bullets) | 20 | Parseable, presentable answers |
| Constraints (only, maximum, do not…) | 15 | Stops invented numbers and rambling |
| Example (few-shot) | 10 | Shows, not just tells |
| Healthy length (20–220 words) | 10 | Enough detail, no noise |

## How to Run

```bash
cd day-06-llm-prompt-playground
python main.py                                   # offline demo, no installs
python -m unittest test_prompt_playground -v     # 15 tests
python chart.py                                  # regenerate the SVG chart
python main.py --ollama llama3.2                 # optional: real local model
```

No API key, no downloads for the demo — the mock responder is honest about
being offline, and Ollama support uses only `urllib` from the standard library.

## Architecture

```mermaid
flowchart LR
    A[Prompt text] --> B[PromptScorer<br/>7-signal rubric]
    B --> C[Score + grade + tips]
    D[PromptTemplate] --> E[Rendered prompt]
    F[FewShotBuilder] --> E
    E --> B
    E --> G{Backend}
    G --> H[MockLLM<br/>offline]
    G --> I[OllamaLLM<br/>local model]
```

## What I Learned

- **A rubric beats an opinion** — every point is earned by a visible signal,
  so improving a prompt becomes a checklist, not an argument.
- **Output format is the highest-value signal (20 pts)** — it is the
  difference between prose you must re-read and data you can use.
- **Offline-first design** — a deterministic mock keeps demos and tests
  reproducible; the real model is a pluggable backend, not a dependency.

## Interview Talking Points

- Why prompt evaluation belongs in the same toolbox as model evaluation.
- Few-shot vs zero-shot: when examples earn their token cost.
- Designing for no-API-key environments (privacy, cost, reproducibility) —
  the same reason local LLMs like Ollama matter for data work.

## Future Scope

- Score against real model outputs (answer length, format compliance).
- Prompt library saved to JSON with version history.
- Token-cost estimator per prompt variant.

---

<div align="center">

**Day 06 of 30** · [All projects](../) · [Portfolio](https://hk6200492-code.github.io/harish9876-portfolio/) · [LinkedIn](https://www.linkedin.com/in/harishkumar-bda/)

*Consistency > intensity.*

</div>
