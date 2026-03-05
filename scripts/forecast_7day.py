#!/usr/bin/env python3
import argparse
import os
import csv

from flucast.infer import predict_next_week_with_temp_forecast


def main(region: str, artifacts_dir: str = "artifacts/prod"):
    res = predict_next_week_with_temp_forecast(region, artifacts_dir)
    if not res or "daily" not in res:
        raise SystemExit("No daily forecast available")
    weekly = float(res["wili_pred"]) if res.get("wili_pred") is not None else None
    out_dir = os.path.join(artifacts_dir, "forecasts")
    os.makedirs(out_dir, exist_ok=True)
    outp = os.path.join(out_dir, f"{region}_7day.csv")
    with open(outp, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "tavgC", "tminC", "tmaxC", "prcp_mm", "wili_pred_proxy"])
        for d in res["daily"]:
            # Proxy: use weekly predicted WILI as daily baseline
            w.writerow([d.get("date"), d.get("tavgC"), d.get("tminC"), d.get("tmaxC"), d.get("prcp_mm"), weekly])
    print("Saved ->", outp)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", required=True)
    ap.add_argument("--artifacts_dir", default="artifacts/prod")
    args = ap.parse_args()
    main(args.region, args.artifacts_dir)
