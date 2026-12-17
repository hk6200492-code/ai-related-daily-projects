"""Actual vs predicted price scatter chart as SVG (no matplotlib needed).

Run: python3 chart.py  ->  writes price_chart.svg next to this file.
Points near the diagonal = accurate predictions.
"""
import os

from main import train_model


def build_svg(points, size=520, pad=55):
    lo = min(min(a, b) for a, b in points) - 5
    hi = max(max(a, b) for a, b in points) + 5

    def xy(v):
        return pad + (v - lo) / (hi - lo) * (size - 2 * pad)

    def yy(v):
        return size - pad - (v - lo) / (hi - lo) * (size - 2 * pad)

    dots = "\n".join(
        f'<circle cx="{xy(a):.1f}" cy="{yy(b):.1f}" r="4" fill="#f59e0b" opacity="0.85"/>'
        for a, b in points
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
<rect width="100%" height="100%" fill="#1c1917"/>
<text x="{size/2}" y="30" fill="#fef3c7" font-family="sans-serif" font-size="17" text-anchor="middle">House Price: Actual vs Predicted (lakh Rs)</text>
<line x1="{xy(lo):.1f}" y1="{yy(lo):.1f}" x2="{xy(hi):.1f}" y2="{yy(hi):.1f}" stroke="#a8a29e" stroke-dasharray="5,4"/>
{dots}
<text x="{size/2}" y="{size-12}" fill="#d6d3d1" font-family="sans-serif" font-size="13" text-anchor="middle">Actual price</text>
<text x="16" y="{size/2}" fill="#d6d3d1" font-family="sans-serif" font-size="13" text-anchor="middle" transform="rotate(-90 16 {size/2})">Predicted price</text>
</svg>
'''


def main():
    model, _, test, X_test, _, _ = train_model()
    points = list(zip([h["price_lakh"] for h in test], model.predict(X_test)))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "price_chart.svg")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(build_svg(points))
    print(f"Wrote {out} with {len(points)} test houses")


if __name__ == "__main__":
    main()
