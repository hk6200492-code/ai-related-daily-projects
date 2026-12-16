"""
Day 03 extra: sentiment chart generator.
Creates sentiment_chart.svg - a diverging bar chart of the compound
score of every sample review (green = positive, red = negative).
Pure stdlib SVG generation, no matplotlib needed.
Run:  python chart.py
"""

from main import SAMPLE_REVIEWS, analyze

WIDTH, ROW_H, PAD = 760, 34, 16
LABEL_W = 330          # space for review text on the left
CHART_W = WIDTH - LABEL_W - PAD * 2
CENTER = LABEL_W + CHART_W / 2


def build_svg() -> str:
    rows = [(text, analyze(text)) for text, _ in SAMPLE_REVIEWS]
    height = PAD * 2 + 30 + ROW_H * len(rows)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'font-family="Segoe UI, Arial, sans-serif">',
        f'<rect width="{WIDTH}" height="{height}" fill="#0d1117"/>',
        f'<text x="{PAD}" y="{PAD + 16}" fill="#e6edf3" font-size="16" '
        f'font-weight="bold">Day 03 - Sentiment compound scores</text>',
        f'<line x1="{CENTER}" y1="{PAD + 26}" x2="{CENTER}" y2="{height - PAD}" '
        f'stroke="#30363d" stroke-width="1"/>',
    ]
    for i, (text, result) in enumerate(rows):
        y = PAD + 30 + i * ROW_H
        compound = result["compound"]
        bar_w = abs(compound) * (CHART_W / 2)
        x = CENTER if compound >= 0 else CENTER - bar_w
        color = "#3fb950" if compound >= 0.15 else "#f85149" if compound <= -0.15 else "#8b949e"
        short = (text[:44] + "...") if len(text) > 47 else text
        short = short.replace("&", "&amp;").replace("<", "&lt;")
        parts.append(f'<text x="{PAD}" y="{y + 15}" fill="#c9d1d9" font-size="11">{short}</text>')
        parts.append(f'<rect x="{x:.1f}" y="{y + 3}" width="{bar_w:.1f}" height="14" '
                     f'rx="3" fill="{color}"/>')
        parts.append(f'<text x="{CENTER + (bar_w + 6 if compound >= 0 else -bar_w - 42):.1f}" '
                     f'y="{y + 15}" fill="{color}" font-size="11">{compound:+.2f}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    svg = build_svg()
    with open("sentiment_chart.svg", "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(f"Wrote sentiment_chart.svg ({len(svg)} bytes, {len(SAMPLE_REVIEWS)} reviews)")
