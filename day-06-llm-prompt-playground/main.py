"""
Day 06: LLM Prompt Playground (Ollama-ready, offline-first)
=============================================================
A prompt-engineering toolkit that works with zero installs and no API key:

* PromptTemplate  - reusable templates with {variables} and validation
* PromptScorer    - grades a prompt 0-100 on a transparent rubric
                    (role, task verb, context, output format,
                     constraints, examples, healthy length)
* FewShotBuilder  - builds few-shot prompts from input/output examples
* MockLLM         - deterministic offline responder, so the playground
                    runs anywhere; swap in Ollama with one flag when a
                    local model is available (urllib, stdlib only)
* compare_variants- A/B two prompts and see which one scores higher

Why this matters: prompt quality is the cheapest performance lever in
any LLM app. Scoring it makes "write a better prompt" measurable instead
of guesswork - exactly what a data analyst does with any metric.

Author: Harish Kumar P | Day 06 of the 30-day AI project challenge
"""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field

TASK_VERBS = {"summarize", "explain", "classify", "extract", "generate",
              "list", "compare", "translate", "rewrite", "analyze",
              "analyse", "predict", "write", "create", "identify"}
FORMAT_HINTS = ("json", "table", "bullet", "list", "markdown", "csv",
                "one line", "paragraph", "format")
CONSTRAINT_HINTS = ("only", "must", "do not", "don't", "maximum", "max",
                    "limit", "exactly", "at most", "no more than", "avoid")


@dataclass
class PromptTemplate:
    """A reusable prompt with {placeholders} that must all be filled."""
    name: str
    template: str

    @property
    def variables(self) -> list[str]:
        return sorted(set(re.findall(r"\{(\w+)\}", self.template)))

    def render(self, **values: str) -> str:
        missing = [v for v in self.variables if v not in values]
        if missing:
            raise ValueError(f"Missing variables: {', '.join(missing)}")
        return self.template.format(**values)


@dataclass
class ScoreReport:
    total: int
    breakdown: dict[str, int]
    tips: list[str] = field(default_factory=list)

    def grade(self) -> str:
        if self.total >= 85: return "A - production-ready"
        if self.total >= 65: return "B - solid, small gaps"
        if self.total >= 45: return "C - usable, needs structure"
        return "D - rewrite recommended"


class PromptScorer:
    """Transparent rubric: every point is earned by a visible signal."""

    WEIGHTS = {"role": 15, "task_verb": 15, "context": 15,
               "output_format": 20, "constraints": 15,
               "examples": 10, "length": 10}

    def score(self, prompt: str) -> ScoreReport:
        text = prompt.strip()
        low = text.lower()
        words = re.findall(r"[a-z']+", low)
        b: dict[str, int] = {}
        tips: list[str] = []

        b["role"] = 15 if re.search(r"you are|act as|as an? \w+", low) else 0
        if not b["role"]: tips.append("Add a role, e.g. 'You are a data analyst.'")

        b["task_verb"] = 15 if TASK_VERBS & set(words) else 0
        if not b["task_verb"]: tips.append("Start the task with a clear verb (summarize, extract, classify...).")

        b["context"] = 15 if len(words) >= 25 else (8 if len(words) >= 12 else 0)
        if b["context"] < 15: tips.append("Give context: audience, background, and why you need the answer.")

        b["output_format"] = 20 if any(h in low for h in FORMAT_HINTS) else 0
        if not b["output_format"]: tips.append("Specify the output format (JSON, table, bullets...).")

        b["constraints"] = 15 if any(h in low for h in CONSTRAINT_HINTS) else 0
        if not b["constraints"]: tips.append("Add constraints: length limit, what to avoid, what to include only.")

        b["examples"] = 10 if ("example" in low or "e.g." in low or "input:" in low) else 0
        if not b["examples"]: tips.append("Add one example input/output pair (few-shot) for tricky tasks.")

        n = len(words)
        b["length"] = 10 if 20 <= n <= 220 else (5 if 10 <= n < 20 or 220 < n <= 400 else 0)
        if b["length"] < 10: tips.append("Aim for 20-220 words: enough detail, no rambling.")

        return ScoreReport(total=sum(b.values()), breakdown=b, tips=tips)


class FewShotBuilder:
    """Build a few-shot prompt from labelled examples."""

    def __init__(self, instruction: str):
        self.instruction = instruction.strip()
        self.examples: list[tuple[str, str]] = []

    def add(self, input_text: str, output_text: str) -> "FewShotBuilder":
        self.examples.append((input_text, output_text))
        return self

    def build(self, query: str) -> str:
        parts = [self.instruction, ""]
        for inp, out in self.examples:
            parts += [f"Input: {inp}", f"Output: {out}", ""]
        parts += [f"Input: {query}", "Output:"]
        return "\n".join(parts)


class MockLLM:
    """Deterministic offline stand-in so the playground runs anywhere.

    It echoes a structured acknowledgement of the prompt instead of
    pretending to be a real model - honest output, zero downloads.
    """
    name = "mock-offline"

    def generate(self, prompt: str) -> str:
        first = prompt.strip().splitlines()[0][:80] if prompt.strip() else ""
        return (f"[mock-offline] Received a {len(prompt.split())}-word prompt. "
                f"Opening: '{first}...' "
                "Connect Ollama (--ollama) for a real local model response.")


class OllamaLLM:
    """Optional real local model via Ollama's HTTP API (stdlib urllib)."""
    def __init__(self, model: str = "llama3.2", host: str = "http://localhost:11434"):
        self.model, self.host, self.name = model, host, f"ollama:{model}"

    def generate(self, prompt: str) -> str:
        payload = json.dumps({"model": self.model, "prompt": prompt,
                              "stream": False}).encode()
        req = urllib.request.Request(f"{self.host}/api/generate", data=payload,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.loads(resp.read())["response"].strip()
        except (urllib.error.URLError, TimeoutError, KeyError) as exc:
            return f"[ollama unavailable: {exc}] Start Ollama and pull {self.model}, or use the offline mock."


def compare_variants(a: str, b: str, scorer: PromptScorer | None = None) -> dict:
    scorer = scorer or PromptScorer()
    sa, sb = scorer.score(a), scorer.score(b)
    winner = "A" if sa.total > sb.total else ("B" if sb.total > sa.total else "tie")
    return {"score_a": sa.total, "score_b": sb.total, "winner": winner,
            "margin": abs(sa.total - sb.total)}


SAMPLE_PROMPTS = {
    "weak": "tell me about sales",
    "strong": (
        "You are a senior data analyst. Analyze the monthly sales data for a "
        "retail store in Tamil Nadu and summarize the top 3 trends for a "
        "non-technical manager. Output format: a markdown table with columns "
        "Trend, Evidence, Action. Use only the numbers given, maximum 150 words, "
        "and do not invent figures. Example row: Trend | Festival spike | Stock early."
    ),
}

TEMPLATES = [
    PromptTemplate("data-summary",
                   "You are a data analyst. Summarize {dataset} for {audience}. "
                   "Output format: {format}. Use only the given numbers, maximum {max_words} words."),
    PromptTemplate("sql-helper",
                   "You are a SQL expert. Write a {dialect} query to {task} from table {table}. "
                   "Output only the SQL, no explanation."),
]


def demo() -> str:
    scorer = PromptScorer()
    lines = ["=" * 64, "DAY 06 - LLM PROMPT PLAYGROUND (offline-first, Ollama-ready)", "=" * 64, ""]
    for label, prompt in SAMPLE_PROMPTS.items():
        r = scorer.score(prompt)
        lines.append(f"[{label.upper()}] score {r.total}/100  grade: {r.grade()}")
        lines.append(f"  prompt: {prompt[:90]}...")
        lines.append(f"  breakdown: {r.breakdown}")
        for tip in r.tips:
            lines.append(f"  tip: {tip}")
        lines.append("")
    cmp = compare_variants(SAMPLE_PROMPTS["weak"], SAMPLE_PROMPTS["strong"])
    lines.append(f"A/B compare weak vs strong -> winner {cmp['winner']} "
                 f"({cmp['score_a']} vs {cmp['score_b']}, margin {cmp['margin']})")
    lines.append("")
    rendered = TEMPLATES[0].render(dataset="720 orders, Rs 34.26 lakh revenue",
                                   audience="a store manager", format="3 bullets",
                                   max_words="80")
    lines.append("Rendered template:")
    lines.append(f"  {rendered}")
    lines.append(f"  score: {scorer.score(rendered).total}/100")
    lines.append("")
    few = (FewShotBuilder("Classify the review sentiment as Positive or Negative.")
           .add("Delivery was fast and quality is superb", "Positive")
           .add("Product broke in two days, very disappointed", "Negative"))
    few_prompt = few.build("Average product, nothing special but works")
    lines.append("Few-shot prompt built:")
    lines.append("\n".join("  " + ln for ln in few_prompt.splitlines()))
    lines.append("")
    lines.append("Mock LLM response:")
    lines.append(f"  {MockLLM().generate(rendered)}")
    lines.append("")
    lines.append("Run with a real local model:  python main.py --ollama llama3.2")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    if "--ollama" in sys.argv:
        idx = sys.argv.index("--ollama")
        model = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else "llama3.2"
        prompt = SAMPLE_PROMPTS["strong"]
        print(f"Score: {PromptScorer().score(prompt).total}/100")
        print(OllamaLLM(model).generate(prompt))
    else:
        print(demo())
