"""End-to-end: generate -> ETL -> analytics -> dashboard. Run: python main.py"""
import json
from generate_data import generate
from pipeline import run_etl
from analytics import analyse
from dashboard import build_dashboard

if __name__ == "__main__":
    print("1/4 Generating 120,000-row raw sales dataset (with dirty data)...")
    generate()
    print("2/4 Running chunked ETL pipeline...")
    quality = run_etl()
    print("   Data-quality report:", json.dumps(quality, indent=2))
    print("3/4 Running analytics + forecast...")
    res = analyse()
    print("   KPIs:", json.dumps(res["kpis"], indent=2))
    print("   Segments:", res["segments"])
    print("   Forecast:", res["forecast"])
    print("4/4 Building dashboard.html ...")
    print("Done:", build_dashboard(res, quality))
