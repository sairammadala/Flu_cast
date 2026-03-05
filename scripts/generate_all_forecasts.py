"""
Generate next-week forecasts for all 51 US states + DC.
Run this periodically (e.g., weekly) to update the forecast cache.
"""
import json
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from flucast.services.states import get_all_states
from flucast.infer import predict_next_week_with_temp_forecast, load_artifacts

def main():
    """Generate forecasts for all 51 states and save to artifacts/prod/forecasts/"""
    print("🚀 Generating forecasts for all 51 US jurisdictions...")
    
    # Load artifacts once
    try:
        _, _, thr, meta = load_artifacts("artifacts/prod")
        print(f"✓ Loaded model artifacts (trained through epiweek {meta['epi_to']})")
    except Exception as e:
        print(f"❌ Failed to load artifacts: {e}")
        return 1
    
    all_states = get_all_states()
    print(f"✓ Processing {len(all_states)} states...")
    
    forecasts = []
    errors = []
    
    for i, state_info in enumerate(all_states, 1):
        state_abbr = state_info["abbr"]
        region = state_info["city"]
        
        try:
            print(f"  [{i}/{len(all_states)}] {state_abbr} ({region})...", end=" ")
            
            forecast = predict_next_week_with_temp_forecast(
                region=region,
                artifacts_dir="artifacts/prod"
            )
            
            if forecast:
                print(f"✓ Risk: {forecast['risk']}, %WILI: {forecast['wili_pred']:.2f}")
                forecasts.append({
                    "state_abbr": state_abbr,
                    "state_name": state_info["name"],
                    "city": region,
                    "wili_pred": forecast["wili_pred"],
                    "risk": forecast["risk"],
                    "epiweek": forecast["epiweek"],
                })
            else:
                print("⚠️  No forecast generated")
                errors.append(f"{state_abbr}: No forecast returned")
                
        except Exception as e:
            print(f"❌ Error: {e}")
            errors.append(f"{state_abbr}: {str(e)}")
    
    # Save summary
    out_dir = Path("artifacts/prod/forecasts")
    out_dir.mkdir(parents=True, exist_ok=True)
    
    summary_file = out_dir / "summary.json"
    with open(summary_file, "w") as f:
        json.dump({
            "total_states": len(all_states),
            "successful": len(forecasts),
            "failed": len(errors),
            "forecasts": forecasts,
            "errors": errors,
        }, f, indent=2)
    
    print(f"\n✓ Summary saved to {summary_file}")
    print(f"  Success: {len(forecasts)}/{len(all_states)}")
    print(f"  Failed: {len(errors)}")
    
    if errors:
        print("\n⚠️  Errors:")
        for err in errors[:10]:  # Show first 10
            print(f"    {err}")
    
    return 0 if len(forecasts) > 0 else 1

if __name__ == "__main__":
    sys.exit(main())
