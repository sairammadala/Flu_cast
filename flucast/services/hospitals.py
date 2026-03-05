"""
Hospital and medical facility finder with Google Places API (primary) and OSM Overpass (fallback).
Includes 24-hour caching to respect API limits.
"""
import json
import time
import os
from pathlib import Path
from typing import List, Optional
from cachetools import TTLCache
import requests
import math

# Google Places API key (optional - falls back to OSM if not set)
GOOGLE_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")

# File cache
CACHE_DIR = Path(".cache")
CACHE_DIR.mkdir(exist_ok=True)
HOSPITAL_CACHE_FILE = CACHE_DIR / "hospitals.json"

# Memory cache: 500 entries, 24-hour TTL
_memory_cache = TTLCache(maxsize=500, ttl=86400)

# File-based persistent cache
_file_cache = {}
if HOSPITAL_CACHE_FILE.exists():
    try:
        _file_cache = json.loads(HOSPITAL_CACHE_FILE.read_text())
    except Exception:
        _file_cache = {}


def _save_file_cache():
    """Persist cache to disk."""
    try:
        HOSPITAL_CACHE_FILE.write_text(json.dumps(_file_cache, indent=2))
    except Exception:
        pass


def _cache_key(lat: float, lon: float, radius_km: float) -> str:
    """Generate cache key with rounded coordinates."""
    return f"{round(lat, 3)}_{round(lon, 3)}_{radius_km}"


def _haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points in kilometers."""
    R = 6371.0  # Earth radius in km
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c


def _find_via_google_places(lat: float, lon: float, radius_km: float) -> List[dict]:
    """Find facilities using Google Places API (premium, reliable)."""
    if not GOOGLE_API_KEY:
        print("⚠️  Google Maps API key not set - falling back to OSM")
        return []
    
    try:
        radius_m = min(radius_km * 1000, 50000)  # Google Places max is 50km
        url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
        
        # Search for hospitals, pharmacies, and doctors
        all_facilities = []
        
        for place_type in ["hospital", "pharmacy", "doctor"]:
            params = {
                "location": f"{lat},{lon}",
                "radius": radius_m,
                "type": place_type,
                "key": GOOGLE_API_KEY,
                "rankby": "prominence",  # Get most relevant results
            }
            
            print(f"🔍 Searching Google Places for {place_type} near ({lat}, {lon})...")
            
            r = requests.get(url, params=params, timeout=10)
            r.raise_for_status()
            data = r.json()
            
            if data.get("status") != "OK":
                continue
            
            for place in data.get("results", []):
                loc = place.get("geometry", {}).get("location", {})
                place_lat = loc.get("lat")
                place_lon = loc.get("lng")
                
                if not (place_lat and place_lon):
                    continue
                
                distance = _haversine_distance(lat, lon, place_lat, place_lon)
                
                all_facilities.append({
                    "name": place.get("name", "Unnamed Facility"),
                    "type": place_type,
                    "lat": place_lat,
                    "lon": place_lon,
                    "distance_km": round(distance, 2),
                    "address": place.get("vicinity"),
                    "rating": place.get("rating"),
                    "user_ratings_total": place.get("user_ratings_total"),
                    "place_id": place.get("place_id"),
                    "open_now": place.get("opening_hours", {}).get("open_now"),
                })
        
        # Remove duplicates, sort by distance
        seen_names = set()
        unique_facilities = []
        for f in sorted(all_facilities, key=lambda x: x["distance_km"]):
            if f["name"] not in seen_names:
                seen_names.add(f["name"])
                unique_facilities.append(f)
        
        return unique_facilities[:20]
        
    except Exception as e:
        print(f"Google Places API error: {e}")
        return []


def find_nearby_hospitals(
    lat: float, 
    lon: float, 
    radius_km: float = 25, 
    use_cache: bool = True
) -> List[dict]:
    """
    Find nearby hospitals and medical facilities.
    Uses Google Places API (premium) if available, falls back to OSM Overpass.
    
    Args:
        lat: Latitude
        lon: Longitude
        radius_km: Search radius in kilometers (default 25km)
        use_cache: Whether to use cache (default True)
    
    Returns:
        List of facilities with name, lat, lon, distance_km, tags (address, phone, etc.)
    """
    key = _cache_key(lat, lon, radius_km)
    
    # Check memory cache
    if use_cache and key in _memory_cache:
        return _memory_cache[key]
    
    # Check file cache
    if use_cache and key in _file_cache:
        result = _file_cache[key]
        _memory_cache[key] = result
        return result
    
    # Try Google Places first (if API key available)
    if GOOGLE_API_KEY:
        facilities = _find_via_google_places(lat, lon, radius_km)
        if facilities:
            _memory_cache[key] = facilities
            _file_cache[key] = facilities
            _save_file_cache()
            return facilities
    
    # Query Overpass API
    radius_m = radius_km * 1000
    overpass_url = "https://overpass-api.de/api/interpreter"
    
    # Query for multiple amenity types
    query = f"""
    [out:json][timeout:25];
    (
      node["amenity"="hospital"](around:{radius_m},{lat},{lon});
      node["amenity"="clinic"](around:{radius_m},{lat},{lon});
      node["amenity"="doctors"](around:{radius_m},{lat},{lon});
      node["amenity"="urgent_care"](around:{radius_m},{lat},{lon});
      node["amenity"="pharmacy"](around:{radius_m},{lat},{lon});
      way["amenity"="hospital"](around:{radius_m},{lat},{lon});
      way["amenity"="clinic"](around:{radius_m},{lat},{lon});
      way["amenity"="doctors"](around:{radius_m},{lat},{lon});
    );
    out center;
    """
    
    try:
        r = requests.post(overpass_url, data={"data": query}, timeout=30)
        r.raise_for_status()
        data = r.json()
        
        facilities = []
        seen_coords = set()
        
        for element in data.get("elements", []):
            # Extract coordinates
            if element.get("type") == "node":
                elem_lat = element.get("lat")
                elem_lon = element.get("lon")
            elif element.get("type") == "way" and "center" in element:
                elem_lat = element["center"].get("lat")
                elem_lon = element["center"].get("lon")
            else:
                continue
            
            # Skip duplicates (same location)
            coord_key = (round(elem_lat, 5), round(elem_lon, 5))
            if coord_key in seen_coords:
                continue
            seen_coords.add(coord_key)
            
            tags = element.get("tags", {})
            name = tags.get("name", tags.get("operator", "Unnamed Facility"))
            amenity_type = tags.get("amenity", "unknown")
            
            # Build address
            address_parts = []
            if tags.get("addr:housenumber"):
                address_parts.append(tags["addr:housenumber"])
            if tags.get("addr:street"):
                address_parts.append(tags["addr:street"])
            if tags.get("addr:city"):
                address_parts.append(tags["addr:city"])
            if tags.get("addr:state"):
                address_parts.append(tags["addr:state"])
            if tags.get("addr:postcode"):
                address_parts.append(tags["addr:postcode"])
            
            address = ", ".join(address_parts) if address_parts else None
            
            # Calculate distance
            distance = _haversine_distance(lat, lon, elem_lat, elem_lon)
            
            facilities.append({
                "name": name,
                "type": amenity_type,
                "lat": elem_lat,
                "lon": elem_lon,
                "distance_km": round(distance, 2),
                "address": address,
                "phone": tags.get("phone") or tags.get("contact:phone"),
                "website": tags.get("website") or tags.get("contact:website"),
            })
        
        # Sort by distance
        facilities.sort(key=lambda x: x["distance_km"])
        
        # Limit to top 20
        facilities = facilities[:20]
        
        # Cache result
        _memory_cache[key] = facilities
        _file_cache[key] = facilities
        _save_file_cache()
        
        return facilities
        
    except Exception as e:
        print(f"Overpass API error: {e}")
        return []


if __name__ == "__main__":
    # Test: Baltimore area
    print("Testing hospital search near Baltimore...")
    results = find_nearby_hospitals(39.29, -76.61, radius_km=10)
    print(f"Found {len(results)} facilities")
    for i, facility in enumerate(results[:5], 1):
        print(f"{i}. {facility['name']} ({facility['type']}) - {facility['distance_km']}km")
        if facility.get('address'):
            print(f"   {facility['address']}")
