#!/usr/bin/env python3
import argparse
import json
import os

from flucast.config import settings
from flucast.infer import predict_next_week_with_temp_forecast


def main(regions=None, artifacts_dir="artifacts/prod"):
    if not regions:
        # Default to configured CITY_COORDS keys
        regions = list(settings.CITY_COORDS.keys())
    out = {}
    for r in regions:
        try:
            res = predict_next_week_with_temp_forecast(r, artifacts_dir)
            out[r] = res
        except Exception as e:
            out[r] = {"error": str(e)}
    os.makedirs(os.path.join(artifacts_dir, "forecasts"), exist_ok=True)
    with open(os.path.join(artifacts_dir, "forecasts", "summary.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("Saved ->", os.path.join(artifacts_dir, "forecasts", "summary.json"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--regions", default="")
    ap.add_argument("--artifacts_dir", default="artifacts/prod")
    args = ap.parse_args()
    regions = [r.strip() for r in args.regions.split(",") if r.strip()] if args.regions else None
    main(regions, args.artifacts_dir)
