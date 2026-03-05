"""
Geocoding service with dual provider support (Google Maps / Nominatim)
and aggressive caching to respect rate limits.
"""
import json
import os
import time
from pathlib import Path
from typing import Optional
from cachetools import TTLCache
import requests

# Environment variables
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")
USE_GOOGLE = bool(GOOGLE_MAPS_API_KEY)

# File cache
CACHE_DIR = Path(".cache")
CACHE_DIR.mkdir(exist_ok=True)
GEOCODE_CACHE_FILE = CACHE_DIR / "geocoding.json"

# Memory cache: 1000 entries, 7-day TTL
_memory_cache = TTLCache(maxsize=1000, ttl=604800)

# File-based persistent cache
_file_cache = {}
if GEOCODE_CACHE_FILE.exists():
    try:
        _file_cache = json.loads(GEOCODE_CACHE_FILE.read_text())
    except Exception:
        _file_cache = {}


def _save_file_cache():
    """Persist memory cache to disk."""
    try:
        GEOCODE_CACHE_FILE.write_text(json.dumps(_file_cache, indent=2))
    except Exception:
        pass


def _cache_key(query: str, reverse: bool = False) -> str:
    """Generate cache key."""
    prefix = "rev" if reverse else "fwd"
    return f"{prefix}:{query.lower().strip()}"


def geocode_google(query: str) -> Optional[dict]:
    """Geocode using Google Maps Geocoding API."""
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {"address": query, "key": GOOGLE_MAPS_API_KEY}
    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
        if data.get("status") != "OK" or not data.get("results"):
            return None
        
        result = data["results"][0]
        loc = result["geometry"]["location"]
        address_components = result.get("address_components", [])
        
        # Extract components
        city = None
        state_abbr = None
        zip_code = None
        country = None
        
        for comp in address_components:
            types = comp.get("types", [])
            if "locality" in types:
                city = comp.get("long_name")
            elif "administrative_area_level_1" in types:
                state_abbr = comp.get("short_name")
            elif "postal_code" in types:
                zip_code = comp.get("long_name")
            elif "country" in types:
                country = comp.get("short_name")
        
        return {
            "query": query,
            "lat": loc["lat"],
            "lon": loc["lng"],
            "city": city,
            "state_abbr": state_abbr if country == "US" else None,
            "zip": zip_code,
            "formatted_address": result.get("formatted_address"),
            "provider": "google",
        }
    except Exception as e:
        print(f"Google geocode error: {e}")
        return None


def geocode_nominatim(query: str) -> Optional[dict]:
    """Geocode using Nominatim (OpenStreetMap). Rate limit: 1 req/sec."""
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": query,
        "format": "json",
        "addressdetails": 1,
        "limit": 1,
        "countrycodes": "us",  # US only
    }
    headers = {"User-Agent": "FluCast/1.0 (flu forecasting research tool)"}
    
    try:
        # Respect rate limit
        time.sleep(1.1)
        r = requests.get(url, params=params, headers=headers, timeout=10)
        r.raise_for_status()
        results = r.json()
        
        if not results:
            return None
        
        result = results[0]
        address = result.get("address", {})
        
        # Extract components
        city = address.get("city") or address.get("town") or address.get("village")
        state_abbr = address.get("state")
        zip_code = address.get("postcode")
        
        # Convert state name to abbreviation if needed
        if state_abbr and len(state_abbr) > 2:
            from flucast.services.states import NAME_TO_ABBR
            state_abbr = NAME_TO_ABBR.get(state_abbr.lower())
        
        return {
            "query": query,
            "lat": float(result["lat"]),
            "lon": float(result["lon"]),
            "city": city,
            "state_abbr": state_abbr,
            "zip": zip_code,
            "formatted_address": result.get("display_name"),
            "provider": "nominatim",
        }
    except Exception as e:
        print(f"Nominatim geocode error: {e}")
        return None


def geocode(query: str, use_cache: bool = True) -> Optional[dict]:
    """
    Geocode a query (ZIP code or place name) to lat/lon.
    Uses Google Maps if API key available, otherwise Nominatim.
    Aggressive caching (7 days in memory + file persistence).
    """
    key = _cache_key(query)
    
    # Check memory cache
    if use_cache and key in _memory_cache:
        return _memory_cache[key]
    
    # Check file cache
    if use_cache and key in _file_cache:
        result = _file_cache[key]
        _memory_cache[key] = result
        return result
    
    # Perform geocoding
    result = None
    if USE_GOOGLE:
        result = geocode_google(query)
    
    if not result:
        result = geocode_nominatim(query)
    
    # Cache result
    if result:
        _memory_cache[key] = result
        _file_cache[key] = result
        _save_file_cache()
    
    return result


def reverse_geocode(lat: float, lon: float, use_cache: bool = True) -> Optional[dict]:
    """
    Reverse geocode lat/lon to address.
    Uses Google Maps if API key available, otherwise Nominatim.
    """
    query = f"{lat:.4f},{lon:.4f}"
    key = _cache_key(query, reverse=True)
    
    # Check memory cache
    if use_cache and key in _memory_cache:
        return _memory_cache[key]
    
    # Check file cache
    if use_cache and key in _file_cache:
        result = _file_cache[key]
        _memory_cache[key] = result
        return result
    
    # Perform reverse geocoding
    result = None
    
    if USE_GOOGLE:
        try:
            url = "https://maps.googleapis.com/maps/api/geocode/json"
            params = {"latlng": f"{lat},{lon}", "key": GOOGLE_MAPS_API_KEY}
            r = requests.get(url, params=params, timeout=10)
            r.raise_for_status()
            data = r.json()
            
            if data.get("status") == "OK" and data.get("results"):
                res = data["results"][0]
                address_components = res.get("address_components", [])
                
                city = None
                state_abbr = None
                zip_code = None
                
                for comp in address_components:
                    types = comp.get("types", [])
                    if "locality" in types:
                        city = comp.get("long_name")
                    elif "administrative_area_level_1" in types:
                        state_abbr = comp.get("short_name")
                    elif "postal_code" in types:
                        zip_code = comp.get("long_name")
                
                result = {
                    "lat": lat,
                    "lon": lon,
                    "city": city,
                    "state_abbr": state_abbr,
                    "zip": zip_code,
                    "formatted_address": res.get("formatted_address"),
                    "provider": "google",
                }
        except Exception as e:
            print(f"Google reverse geocode error: {e}")
    
    # Fallback to Nominatim
    if not result:
        try:
            time.sleep(1.1)
            url = "https://nominatim.openstreetmap.org/reverse"
            params = {"lat": lat, "lon": lon, "format": "json", "addressdetails": 1}
            headers = {"User-Agent": "FluCast/1.0 (flu forecasting research tool)"}
            r = requests.get(url, params=params, headers=headers, timeout=10)
            r.raise_for_status()
            data = r.json()
            
            address = data.get("address", {})
            city = address.get("city") or address.get("town")
            state_abbr = address.get("state")
            zip_code = address.get("postcode")
            
            if state_abbr and len(state_abbr) > 2:
                from flucast.services.states import NAME_TO_ABBR
                state_abbr = NAME_TO_ABBR.get(state_abbr.lower())
            
            result = {
                "lat": lat,
                "lon": lon,
                "city": city,
                "state_abbr": state_abbr,
                "zip": zip_code,
                "formatted_address": data.get("display_name"),
                "provider": "nominatim",
            }
        except Exception as e:
            print(f"Nominatim reverse geocode error: {e}")
    
    # Cache result
    if result:
        _memory_cache[key] = result
        _file_cache[key] = result
        _save_file_cache()
    
    return result


if __name__ == "__main__":
    # Test
    print("Testing geocoding...")
    result = geocode("21227")
    print(f"ZIP 21227: {result}")
    
    result2 = geocode("New York, NY")
    print(f"NYC: {result2}")
    
    result3 = reverse_geocode(39.29, -76.61)
    print(f"Reverse: {result3}")
