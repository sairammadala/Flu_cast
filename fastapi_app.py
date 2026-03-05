import os
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from cachetools import TTLCache
import json

from flucast.infer import (
    load_artifacts,
    predict_next_week,
    predict_next_week_with_temp_forecast,
)
from flucast.services.geocoding import geocode, reverse_geocode
from flucast.services.hospitals import find_nearby_hospitals
from flucast.services.ai_guidance import get_health_guidance
from flucast.services.states import (
    get_state_by_abbr,
    get_state_by_name,
    get_all_states,
    get_city_for_state,
)
from flucast.config import settings

# Load environment variables
load_dotenv()

app = FastAPI(
    title="FluCast API", 
    version="2.0.0",
    description="Production-ready flu forecasting API covering all 50 US states + DC"
)

# CORS for local dev and typical hosts
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Batch forecast cache (10 minutes)
_batch_cache = TTLCache(maxsize=10, ttl=600)


# Request models
class ForecastRequest(BaseModel):
    """Flexible forecast request supporting multiple input types."""
    region: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    use_forecast_temps: bool = True


class BatchForecastRequest(BaseModel):
    """Batch forecast request for multiple states."""
    states: Optional[List[str]] = None  # If None, returns all 51 states
    use_forecast_temps: bool = False


class AIGuidanceRequest(BaseModel):
    """AI guidance request."""
    risk: str
    wili_pred: float
    location: dict
    audience: Optional[str] = "adult"
    temperature_context: Optional[str] = None


@app.get("/api/health")
def health():
    """Health check endpoint."""
    return {"ok": True, "version": "2.0.0"}


@app.get("/api/diagnostics/model")
def model_diagnostics():
    """
    Model diagnostics: metrics, training window, sample predictions for QA.
    Returns backtest summary and 10 random prediction samples.
    """
    import hashlib
    import random
    
    try:
        booster, feature_cols, thr, meta = load_artifacts("artifacts/prod")
        
        # Load metrics
        metrics_data = {}
        try:
            with open("artifacts/metrics.json") as f:
                metrics_data = json.load(f)
        except:
            pass
        
        # Generate artifact version hash
        model_hash = hashlib.md5(open("artifacts/prod/model_xgb.json", "rb").read()).hexdigest()[:8]
        
        # Load summary forecasts to get sample predictions
        sample_rows = []
        try:
            with open("artifacts/prod/forecasts/summary.json") as f:
                summary = json.load(f)
                forecasts = summary.get("forecasts", [])
                # Get 10 random samples
                samples = random.sample(forecasts, min(10, len(forecasts)))
                for s in samples:
                    sample_rows.append({
                        "state": s["state_abbr"],
                        "epiweek": s["epiweek"],
                        "y_pred": round(s["wili_pred"], 4),
                        "risk": s["risk"],
                        "note": "current forecast"
                    })
        except:
            pass
        
        return {
            "latest_epiweek": meta.get("epi_to"),
            "training_window": {
                "from": meta.get("epi_from"),
                "to": meta.get("epi_to")
            },
            "artifact_version": model_hash,
            "feature_count": len(feature_cols),
            "features": feature_cols[:10] if len(feature_cols) > 10 else feature_cols,
            "risk_thresholds": thr,
            "backtest_summary": {
                "xgb": metrics_data.get("reg", {}).get("xgb", {}),
                "classification": metrics_data.get("cls", {}).get("xgb", {})
            },
            "sample_predictions": sample_rows,
            "status": "healthy" if metrics_data else "metrics_unavailable"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.on_event("startup")
def _load():
    """Validate artifacts on startup (non-fatal if missing)."""
    try:
        load_artifacts("artifacts/prod")
        print("✓ Production artifacts loaded successfully")
    except Exception as e:
        print(f"⚠ Warning: Could not load artifacts: {e}")


@app.get("/api/metadata")
def get_metadata():
    """
    Get metadata about the model and supported regions.
    Returns meta.json + list of all supported states + last trained epiweek.
    """
    try:
        # Load meta.json
        meta_path = "artifacts/prod/meta.json"
        with open(meta_path) as f:
            meta = json.load(f)
        
        # Get all states
        all_states = get_all_states()
        
        # Load metrics if available
        try:
            with open("artifacts/metrics.json") as f:
                metrics = json.load(f)
        except Exception:
            metrics = None
        
        return {
            "model_info": meta,
            "supported_regions": len(settings.CITY_COORDS),
            "supported_states": len(all_states),
            "states": [{"abbr": s["abbr"], "name": s["name"], "city": s["city"]} for s in all_states],
            "last_trained_epiweek": meta.get("epi_to"),
            "metrics": metrics.get("reg", {}).get("xgb") if metrics else None,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load metadata: {str(e)}")


@app.post("/api/forecast")
def api_forecast(req: ForecastRequest):
    """
    Enhanced forecast endpoint supporting multiple input types:
    - { "region": "Baltimore_MD" } → direct lookup
    - { "state": "MD" } → resolve to representative city
    - { "zip": "21227" } → geocode → resolve state → forecast
    - { "lat": 39.25, "lon": -76.71 } → reverse geocode → forecast
    """
    try:
        region = None
        resolved_location = None
        
        # Case 1: Direct region lookup
        if req.region:
            region = req.region
        
        # Case 2: State abbreviation or name
        elif req.state:
            from flucast.features.geo import STATE_COORDS
            
            state_info = get_state_by_abbr(req.state)
            if not state_info:
                state_info = get_state_by_name(req.state)
            if not state_info:
                raise HTTPException(status_code=404, detail=f"State '{req.state}' not found")
            region = state_info["city"]
            
            # Get coordinates from STATE_COORDS
            coords = STATE_COORDS.get(state_info["abbr"])
            resolved_location = {
                "state_abbr": state_info["abbr"],
                "state_name": state_info["name"],
                "city": coords["city"] if coords else region,
                "lat": coords["lat"] if coords else None,
                "lon": coords["lon"] if coords else None,
            }
        
        # Case 3: ZIP code
        elif req.zip:
            geo = geocode(req.zip)
            if not geo or not geo.get("state_abbr"):
                raise HTTPException(status_code=404, detail=f"Could not geocode ZIP '{req.zip}'")
            state_info = get_state_by_abbr(geo["state_abbr"])
            if not state_info:
                raise HTTPException(status_code=404, detail=f"State '{geo['state_abbr']}' not supported")
            region = state_info["city"]
            resolved_location = {
                "zip": req.zip,
                "lat": geo["lat"],
                "lon": geo["lon"],
                "city": geo.get("city"),
                "state_abbr": geo["state_abbr"],
                "formatted_address": geo.get("formatted_address"),
            }
        
        # Case 4: Lat/lon
        elif req.lat is not None and req.lon is not None:
            geo = reverse_geocode(req.lat, req.lon)
            if not geo or not geo.get("state_abbr"):
                raise HTTPException(status_code=404, detail="Could not resolve location to US state")
            state_info = get_state_by_abbr(geo["state_abbr"])
            if not state_info:
                raise HTTPException(status_code=404, detail=f"State '{geo['state_abbr']}' not supported")
            region = state_info["city"]
            resolved_location = {
                "lat": req.lat,
                "lon": req.lon,
                "city": geo.get("city"),
                "state_abbr": geo["state_abbr"],
                "formatted_address": geo.get("formatted_address"),
            }
        
        else:
            raise HTTPException(status_code=400, detail="Must provide region, state, zip, or lat/lon")
        
        # Get forecast
        _, _, thr, _ = load_artifacts("artifacts/prod")
        if req.use_forecast_temps:
            out = predict_next_week_with_temp_forecast(region=region, artifacts_dir="artifacts/prod")
        else:
            out = predict_next_week(region=region, artifacts_dir="artifacts/prod")
        
        if not out:
            raise HTTPException(status_code=404, detail=f"No forecast data available for {region}")
        
        # Add resolved location info
        if resolved_location:
            out["resolved_location"] = resolved_location
        
        # Ensure daily array exists
        if req.use_forecast_temps and "daily" not in out:
            out["daily"] = []
        
        # Align weekly_weather keys
        ww = out.get("weekly_weather")
        if isinstance(ww, dict):
            ww_c = {
                "tavgC": ww.get("tavg"),
                "tminC": ww.get("tmin"),
                "tmaxC": ww.get("tmax"),
                "prcp_mm": ww.get("prcp"),
            }
            out["weekly_weather"] = ww_c
        
        # Include thresholds and risk percentage
        out["risk_thresholds"] = {"low_hi": thr.get("low_hi"), "med_hi": thr.get("med_hi")}
        
        try:
            y = float(out.get("wili_pred", 0.0))
            a = float(thr.get("low_hi", 2.0) or 2.0)
            b = float(thr.get("med_hi", 4.0) or 4.0)
            pct = 0.0
            if y <= a:
                pct = 33.0 * max(0.0, y) / max(a, 1e-6)
            elif y <= b:
                pct = 33.0 + 33.0 * (y - a) / max(b - a, 1e-6)
            else:
                pct = 66.0 + 34.0 * (y - b) / max(b, 1e-6)
            out["risk_score_pct"] = int(max(0.0, min(100.0, round(pct))))
        except Exception:
            out["risk_score_pct"] = None
        
        # Add last_updated_epiweek
        out["last_updated_epiweek"] = out.get("meta_epi_to") or out.get("epiweek")
        
        # Add temp_context if weekly_weather available
        ww = out.get("weekly_weather")
        if isinstance(ww, dict) and ww.get("tavgC") is not None:
            temp_context = {
                "avg_c": round(ww["tavgC"], 1) if ww.get("tavgC") else None,
                "min_c": round(ww["tminC"], 1) if ww.get("tminC") else None,
                "max_c": round(ww["tmaxC"], 1) if ww.get("tmaxC") else None,
                "avg_f": round(ww["tavgC"] * 9/5 + 32, 1) if ww.get("tavgC") else None,
                "min_f": round(ww["tminC"] * 9/5 + 32, 1) if ww.get("tminC") else None,
                "max_f": round(ww["tmaxC"] * 9/5 + 32, 1) if ww.get("tmaxC") else None,
            }
            out["temp_context"] = temp_context
        
        return out
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/regions")
def api_regions():
    """
    Get list of all supported regions with coordinates.
    Returns 51 entries (50 states + DC).
    """
    items = []
    for key, (lat, lon) in settings.CITY_COORDS.items():
        # Derive display name and state from key like "Baltimore_MD"
        if "_" in key:
            name = key.replace("_", ", ")
            state = key.split("_")[-1]
        else:
            name = key
            state = ""
        items.append({
            "key": key,
            "name": name,
            "lat": lat,
            "lon": lon,
            "state": state,
        })
    return items


@app.post("/api/batch_forecast")
def api_batch_forecast(req: BatchForecastRequest):
    """
    Batch forecast for multiple states or all 51 states.
    Reads from pre-generated forecasts in artifacts/prod/forecasts/summary.json
    Input: { "states": ["MD", "VA", "PA", ...] } or {} for all states
    Output: Array of { state_abbr, state_name, wili_pred, risk, risk_score_pct }
    Cached for 10 minutes to improve map load performance.
    """
    cache_key = f"batch_{','.join(sorted(req.states or []))}"
    
    # Check cache
    if cache_key in _batch_cache:
        return _batch_cache[cache_key]
    
    try:
        _, _, thr, _ = load_artifacts("artifacts/prod")
        
        # Load pre-generated forecasts from summary.json
        summary_path = "artifacts/prod/forecasts/summary.json"
        if not os.path.exists(summary_path):
            raise HTTPException(
                status_code=503,
                detail="Forecasts not available. Run: python scripts/generate_all_forecasts.py"
            )
        
        with open(summary_path) as f:
            summary = json.load(f)
        
        all_forecasts = summary.get("forecasts", [])
        
        # Filter by requested states if specified
        if req.states:
            requested = set(s.upper() for s in req.states)
            forecasts = [f for f in all_forecasts if f["state_abbr"] in requested]
        else:
            forecasts = all_forecasts
        
        # Add risk_score_pct and location to each forecast
        from flucast.features.geo import STATE_COORDS
        
        results = []
        for forecast in forecasts:
            y = float(forecast.get("wili_pred", 0.0))
            a = float(thr.get("low_hi", 2.0) or 2.0)
            b = float(thr.get("med_hi", 4.0) or 4.0)
            pct = 0.0
            if y <= a:
                pct = 33.0 * max(0.0, y) / max(a, 1e-6)
            elif y <= b:
                pct = 33.0 + 33.0 * (y - a) / max(b - a, 1e-6)
            else:
                pct = 66.0 + 34.0 * (y - b) / max(b, 1e-6)
            risk_score_pct = int(max(0.0, min(100.0, round(pct))))
            
            # Add location data from state coordinates
            state_abbr = forecast.get("state_abbr")
            location_data = STATE_COORDS.get(state_abbr)
            resolved_location = None
            if location_data:
                resolved_location = {
                    "city": location_data["city"],
                    "state_abbr": state_abbr,
                    "lat": location_data["lat"],
                    "lon": location_data["lon"],
                }
            
            results.append({
                **forecast,
                "risk_score_pct": risk_score_pct,
                "resolved_location": resolved_location,
            })
        
        # Cache result
        _batch_cache[cache_key] = results
        
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/hospitals")
def api_hospitals(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
    radius_km: float = Query(25, description="Search radius in kilometers")
):
    """
    Find nearby hospitals and medical facilities.
    Query params: lat, lon, radius_km (default 25)
    Returns: List of facilities sorted by distance with name, type, address, phone
    """
    try:
        facilities = find_nearby_hospitals(lat, lon, radius_km)
        return {"count": len(facilities), "facilities": facilities}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Hospital search failed: {str(e)}")


@app.get("/api/search")
def api_search(q: str = Query(..., description="ZIP code or place name")):
    """
    Geocode a ZIP code or place name.
    Returns: { query, lat, lon, city, state_abbr, zip, formatted_address }
    """
    try:
        result = geocode(q)
        if not result:
            raise HTTPException(status_code=404, detail=f"Could not geocode '{q}'")
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Geocoding failed: {str(e)}")


@app.post("/api/ai/guidance")
def api_ai_guidance(req: AIGuidanceRequest):
    """
    Get personalized AI health guidance based on risk level and context.
    Input: { risk, wili_pred, location: {city?, state_abbr}, audience?, temperature_context? }
    Output: { guidance: markdown text, disclaimer, source: 'openai'|'rule-based' }
    """
    try:
        result = get_health_guidance(
            risk=req.risk,
            wili_pred=req.wili_pred,
            location=req.location,
            audience=req.audience or "adult",
            temperature_context=req.temperature_context,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI guidance failed: {str(e)}")
