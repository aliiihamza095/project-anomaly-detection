"""Run the whole pipeline from the project root:  python scripts/run_pipeline.py"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.pipeline import run

if __name__ == "__main__":
    out = run()
    r = out["results"]
    print("tuned:", json.dumps(r["tuned"]))
    for name in ("statistical", "iforest", "combined"):
        m = r[name]
        print(f"{name:12s} precision={m['precision']} recall={m['recall']} f1={m['f1']} fp%={m['fp_pct_of_normal']}")
    print("risk levels:", r["risk_levels"])
