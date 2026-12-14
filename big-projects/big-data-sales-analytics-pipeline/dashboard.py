"""Self-contained dashboard.html — inline SVG/CSS, zero external dependencies."""

def _bars(rows, key, color="#e08a3c"):
    mx = max(r["revenue"] for r in rows) or 1
    out = []
    for r in rows:
        pct = 100 * r["revenue"] / mx
        out.append(f'<div class="bar-row"><span class="bar-label">{r[key]}</span>'
                   f'<div class="bar-track"><div class="bar" style="width:{pct:.1f}%;background:{color}"></div></div>'
                   f'<span class="bar-val">₹{r["revenue"]/1e7:.2f} Cr</span></div>')
    return "\n".join(out)

def _trend_svg(monthly, forecast):
    vals = [r["revenue"] for r in monthly] + [f["forecast_revenue"] for f in forecast]
    mx, mn, W, H = max(vals), min(vals), 900, 260
    def pts(series, offset):
        return " ".join(f"{30+i*(W-60)/(len(vals)-1):.0f},{H-30-(v-mn)/(mx-mn+1)*(H-60):.0f}"
                        for i, v in enumerate(series, start=offset))
    hist = pts([r["revenue"] for r in monthly], 0)
    fc = pts([monthly[-1]["revenue"]] + [f["forecast_revenue"] for f in forecast], len(monthly)-1)
    return (f'<svg viewBox="0 0 {W} {H}" class="chart">'
            f'<polyline points="{hist}" fill="none" stroke="#e08a3c" stroke-width="3"/>'
            f'<polyline points="{fc}" fill="none" stroke="#4cc3ff" stroke-width="3" stroke-dasharray="7 5"/>'
            f'<text x="30" y="20" fill="#f3e9dc">Monthly revenue (solid) · 6-month forecast (dashed)</text></svg>')

def build_dashboard(res, quality, path="dashboard.html"):
    k = res["kpis"]
    seg = "".join(f'<div class="kpi"><div class="kpi-num">{v:,}</div><div class="kpi-label">{s}</div></div>'
                  for s, v in res["segments"].items())
    fc_rows = "".join(f'<tr><td>{f["month"]}</td><td>₹{f["forecast_revenue"]/1e7:.2f} Cr</td></tr>'
                      for f in res["forecast"])
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Big Data Sales Analytics — Dashboard</title><style>
body{{background:#171310;color:#f3e9dc;font-family:system-ui,sans-serif;margin:0;padding:32px}}
h1{{color:#e8a04c}} .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px}}
.kpi{{background:#241d17;border:1px solid #4a3826;border-radius:14px;padding:18px}}
.kpi-num{{font-size:28px;font-weight:700;color:#f0b269}} .kpi-label{{opacity:.75;font-size:13px}}
section{{margin-top:36px}} .chart{{width:100%;background:#241d17;border-radius:14px}}
.bar-row{{display:flex;align-items:center;gap:12px;margin:8px 0}}
.bar-label{{width:130px}} .bar-track{{flex:1;background:#33291f;border-radius:6px;height:20px}}
.bar{{height:100%;border-radius:6px}} .bar-val{{width:110px;text-align:right}}
table{{border-collapse:collapse}} td{{padding:6px 18px 6px 0;border-bottom:1px solid #4a3826}}
</style></head><body>
<h1>📊 Big Data Sales Analytics Dashboard</h1>
<p>By Harish Kumar P · {quality.get('rows_out',0):,} clean orders from {quality.get('rows_in',0):,} raw rows</p>
<div class="grid">
<div class="kpi"><div class="kpi-num">₹{k['total_revenue']/1e7:.1f} Cr</div><div class="kpi-label">Total Revenue</div></div>
<div class="kpi"><div class="kpi-num">₹{k['total_profit']/1e7:.1f} Cr</div><div class="kpi-label">Total Profit ({k['margin_pct']}%)</div></div>
<div class="kpi"><div class="kpi-num">{k['total_orders']:,}</div><div class="kpi-label">Orders</div></div>
<div class="kpi"><div class="kpi-num">₹{k['avg_order_value']:,.0f}</div><div class="kpi-label">Avg Order Value</div></div>
<div class="kpi"><div class="kpi-num">{k['customers']:,}</div><div class="kpi-label">Customers</div></div>
<div class="kpi"><div class="kpi-num">{k['top_category']}</div><div class="kpi-label">Top Category · {k['top_region']} region</div></div>
</div>
<section><h2>Revenue Trend &amp; Forecast</h2>{_trend_svg(res['monthly'], res['forecast'])}</section>
<section><h2>Revenue by Category</h2>{_bars(res['category'],'category')}</section>
<section><h2>Revenue by Region</h2>{_bars(res['region'],'region','#4cc3ff')}</section>
<section><h2>Customer Segments (RFM)</h2><div class="grid">{seg}</div></section>
<section><h2>Next 6 Months Forecast</h2><table>{fc_rows}</table></section>
</body></html>"""
    with open(path, "w") as f: f.write(html)
    return path
