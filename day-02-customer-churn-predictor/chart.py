"""
Day 02 add-on: churn drivers chart.
Trains the churn model and writes churn_drivers.svg — a horizontal bar
chart of standardized feature weights (red = increases churn risk,
green = decreases it). Pure stdlib SVG, no plotting library needed.
Run: python chart.py
"""
from main import FEATURES, LogisticRegressionScratch, generate_customers


def build_svg(weights, path="churn_drivers.svg"):
    items = sorted(zip(FEATURES, weights), key=lambda x: -abs(x[1]))
    max_abs = max(abs(w) for _, w in items) or 1.0
    row_h, width, label_w, bar_max = 34, 720, 190, 420
    height = 70 + row_h * len(items)
    mid = label_w + bar_max // 2
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'font-family="sans-serif">',
        f'<rect width="{width}" height="{height}" fill="#0f172a"/>',
        '<text x="24" y="36" fill="#f8fafc" font-size="20" font-weight="bold">'
        'What drives customer churn?</text>',
        '<text x="24" y="56" fill="#94a3b8" font-size="12">'
        'Standardized logistic-regression weights · red increases risk · green decreases risk</text>',
        f'<line x1="{mid}" y1="66" x2="{mid}" y2="{height - 12}" stroke="#334155"/>',
    ]
    for i, (name, w) in enumerate(items):
        y = 78 + i * row_h
        bar = int(abs(w) / max_abs * (bar_max // 2))
        x = mid if w > 0 else mid - bar
        color = "#f87171" if w > 0 else "#4ade80"
        parts.append(f'<text x="{label_w - 10}" y="{y + 15}" fill="#e2e8f0" '
                     f'font-size="13" text-anchor="end">{name}</text>')
        parts.append(f'<rect x="{x}" y="{y}" width="{bar}" height="18" rx="4" fill="{color}"/>')
        tx = mid + bar + 8 if w > 0 else mid - bar - 8
        anchor = "start" if w > 0 else "end"
        parts.append(f'<text x="{tx}" y="{y + 15}" fill="{color}" font-size="12" '
                     f'text-anchor="{anchor}">{w:+.3f}</text>')
    parts.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(parts))
    return path


def main():
    df = generate_customers()
    model = LogisticRegressionScratch().fit(
        df[FEATURES].to_numpy(float), df["churn"].to_numpy(float))
    out = build_svg(model.weights)
    print(f"Wrote {out}")
    for name, w in sorted(zip(FEATURES, model.weights), key=lambda x: -abs(x[1])):
        print(f"  {name:<18} {w:+.3f}")


if __name__ == "__main__":
    main()
