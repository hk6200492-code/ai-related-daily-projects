"""Generate an SVG bar chart of prompt-score breakdown (weak vs strong). No dependencies."""
from main import PromptScorer, SAMPLE_PROMPTS

def build_svg(path="prompt_score_chart.svg"):
    scorer = PromptScorer()
    weak = scorer.score(SAMPLE_PROMPTS["weak"])
    strong = scorer.score(SAMPLE_PROMPTS["strong"])
    cats = list(PromptScorer.WEIGHTS)
    W, H, left, top, row_h = 760, 70 + len(cats) * 44, 150, 60, 44
    max_w = W - left - 90
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Segoe UI, Arial, sans-serif">',
           f'<rect width="{W}" height="{H}" fill="#0f172a"/>',
           f'<text x="{left}" y="32" fill="#f8fafc" font-size="19" font-weight="bold">Prompt Score Breakdown - Weak ({weak.total}/100) vs Strong ({strong.total}/100)</text>']
    for i, cat in enumerate(cats):
        y = top + i * row_h
        wmax = PromptScorer.WEIGHTS[cat]
        out.append(f'<text x="{left-10}" y="{y+16}" fill="#cbd5e1" font-size="13" text-anchor="end">{cat.replace("_"," ")}</text>')
        for j, (rep, color) in enumerate([(weak, "#f87171"), (strong, "#34d399")]):
            bw = max(2, max_w * rep.breakdown[cat] / 20)
            yy = y + j * 16
            out.append(f'<rect x="{left}" y="{yy}" width="{bw:.0f}" height="12" rx="3" fill="{color}"/>')
            out.append(f'<text x="{left+bw+6:.0f}" y="{yy+11}" fill="#e2e8f0" font-size="11">{rep.breakdown[cat]}/{wmax}</text>')
    out.append(f'<text x="{left}" y="{H-14}" fill="#94a3b8" font-size="12">Red = weak prompt  |  Green = strong prompt  |  Day 06 - LLM Prompt Playground</text>')
    out.append("</svg>")
    open(path, "w").write("\n".join(out))
    return path

if __name__ == "__main__":
    print("Wrote", build_svg())
