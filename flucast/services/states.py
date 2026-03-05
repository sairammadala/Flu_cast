"""
Complete US state mappings and utilities for FluCast.
Provides FIPS codes, abbreviations, names, and representative cities for all 50 states + DC.
"""

# Complete US state data: FIPS code, abbreviation, full name, representative city
US_STATES = {
    "01": {"abbr": "AL", "name": "Alabama", "city": "Birmingham_AL"},
    "02": {"abbr": "AK", "name": "Alaska", "city": "Anchorage_AK"},
    "04": {"abbr": "AZ", "name": "Arizona", "city": "Phoenix_AZ"},
    "05": {"abbr": "AR", "name": "Arkansas", "city": "LittleRock_AR"},
    "06": {"abbr": "CA", "name": "California", "city": "LosAngeles_CA"},
    "08": {"abbr": "CO", "name": "Colorado", "city": "Denver_CO"},
    "09": {"abbr": "CT", "name": "Connecticut", "city": "Hartford_CT"},
    "10": {"abbr": "DE", "name": "Delaware", "city": "Wilmington_DE"},
    "11": {"abbr": "DC", "name": "District of Columbia", "city": "Washington_DC"},
    "12": {"abbr": "FL", "name": "Florida", "city": "Miami_FL"},
    "13": {"abbr": "GA", "name": "Georgia", "city": "Atlanta_GA"},
    "15": {"abbr": "HI", "name": "Hawaii", "city": "Honolulu_HI"},
    "16": {"abbr": "ID", "name": "Idaho", "city": "Boise_ID"},
    "17": {"abbr": "IL", "name": "Illinois", "city": "Chicago_IL"},
    "18": {"abbr": "IN", "name": "Indiana", "city": "Indianapolis_IN"},
    "19": {"abbr": "IA", "name": "Iowa", "city": "DesMoines_IA"},
    "20": {"abbr": "KS", "name": "Kansas", "city": "Wichita_KS"},
    "21": {"abbr": "KY", "name": "Kentucky", "city": "Louisville_KY"},
    "22": {"abbr": "LA", "name": "Louisiana", "city": "NewOrleans_LA"},
    "23": {"abbr": "ME", "name": "Maine", "city": "Portland_ME"},
    "24": {"abbr": "MD", "name": "Maryland", "city": "Baltimore_MD"},
    "25": {"abbr": "MA", "name": "Massachusetts", "city": "Boston_MA"},
    "26": {"abbr": "MI", "name": "Michigan", "city": "Detroit_MI"},
    "27": {"abbr": "MN", "name": "Minnesota", "city": "Minneapolis_MN"},
    "28": {"abbr": "MS", "name": "Mississippi", "city": "Jackson_MS"},
    "29": {"abbr": "MO", "name": "Missouri", "city": "KansasCity_MO"},
    "30": {"abbr": "MT", "name": "Montana", "city": "Billings_MT"},
    "31": {"abbr": "NE", "name": "Nebraska", "city": "Omaha_NE"},
    "32": {"abbr": "NV", "name": "Nevada", "city": "LasVegas_NV"},
    "33": {"abbr": "NH", "name": "New Hampshire", "city": "Manchester_NH"},
    "34": {"abbr": "NJ", "name": "New Jersey", "city": "Newark_NJ"},
    "35": {"abbr": "NM", "name": "New Mexico", "city": "Albuquerque_NM"},
    "36": {"abbr": "NY", "name": "New York", "city": "NewYork_NY"},
    "37": {"abbr": "NC", "name": "North Carolina", "city": "Raleigh_NC"},
    "38": {"abbr": "ND", "name": "North Dakota", "city": "Fargo_ND"},
    "39": {"abbr": "OH", "name": "Ohio", "city": "Columbus_OH"},
    "40": {"abbr": "OK", "name": "Oklahoma", "city": "OklahomaCity_OK"},
    "41": {"abbr": "OR", "name": "Oregon", "city": "Portland_OR"},
    "42": {"abbr": "PA", "name": "Pennsylvania", "city": "Philadelphia_PA"},
    "44": {"abbr": "RI", "name": "Rhode Island", "city": "Providence_RI"},
    "45": {"abbr": "SC", "name": "South Carolina", "city": "Charleston_SC"},
    "46": {"abbr": "SD", "name": "South Dakota", "city": "SiouxFalls_SD"},
    "47": {"abbr": "TN", "name": "Tennessee", "city": "Nashville_TN"},
    "48": {"abbr": "TX", "name": "Texas", "city": "Houston_TX"},
    "49": {"abbr": "UT", "name": "Utah", "city": "SaltLakeCity_UT"},
    "50": {"abbr": "VT", "name": "Vermont", "city": "Burlington_VT"},
    "51": {"abbr": "VA", "name": "Virginia", "city": "Richmond_VA"},
    "53": {"abbr": "WA", "name": "Washington", "city": "Seattle_WA"},
    "54": {"abbr": "WV", "name": "West Virginia", "city": "Charleston_WV"},
    "55": {"abbr": "WI", "name": "Wisconsin", "city": "Milwaukee_WI"},
    "56": {"abbr": "WY", "name": "Wyoming", "city": "Cheyenne_WY"},
}

# Reverse mappings for quick lookup
ABBR_TO_FIPS = {v["abbr"]: k for k, v in US_STATES.items()}
ABBR_TO_NAME = {v["abbr"]: v["name"] for v in US_STATES.values()}
ABBR_TO_CITY = {v["abbr"]: v["city"] for v in US_STATES.values()}
NAME_TO_ABBR = {v["name"].lower(): v["abbr"] for v in US_STATES.values()}

# Extended city coordinates (original 10 + major city for each remaining state)
ALL_CITY_COORDS = {
    # Original 10 regions (keep existing)
    "Baltimore_MD": (39.2904, -76.6122),
    "Washington_DC": (38.9072, -77.0369),
    "NewYork_NY": (40.7128, -74.0060),
    "Newark_NJ": (40.7357, -74.1724),
    "Wilmington_DE": (39.7391, -75.5398),
    "Charleston_WV": (38.3498, -81.6326),
    "Raleigh_NC": (35.7796, -78.6382),
    "Columbus_OH": (39.9612, -82.9988),
    "Philadelphia_PA": (39.9526, -75.1652),
    "Richmond_VA": (37.5407, -77.4360),
    
    # Additional 41 states
    "Birmingham_AL": (33.5186, -86.8104),
    "Anchorage_AK": (61.2181, -149.9003),
    "Phoenix_AZ": (33.4484, -112.0740),
    "LittleRock_AR": (34.7465, -92.2896),
    "LosAngeles_CA": (34.0522, -118.2437),
    "Denver_CO": (39.7392, -104.9903),
    "Hartford_CT": (41.7658, -72.6734),
    "Miami_FL": (25.7617, -80.1918),
    "Atlanta_GA": (33.7490, -84.3880),
    "Honolulu_HI": (21.3099, -157.8581),
    "Boise_ID": (43.6150, -116.2023),
    "Chicago_IL": (41.8781, -87.6298),
    "Indianapolis_IN": (39.7684, -86.1581),
    "DesMoines_IA": (41.5868, -93.6250),
    "Wichita_KS": (37.6872, -97.3301),
    "Louisville_KY": (38.2527, -85.7585),
    "NewOrleans_LA": (29.9511, -90.0715),
    "Portland_ME": (43.6591, -70.2568),
    "Boston_MA": (42.3601, -71.0589),
    "Detroit_MI": (42.3314, -83.0458),
    "Minneapolis_MN": (44.9778, -93.2650),
    "Jackson_MS": (32.2988, -90.1848),
    "KansasCity_MO": (39.0997, -94.5786),
    "Billings_MT": (45.7833, -108.5007),
    "Omaha_NE": (41.2565, -95.9345),
    "LasVegas_NV": (36.1699, -115.1398),
    "Manchester_NH": (42.9956, -71.4548),
    "Albuquerque_NM": (35.0844, -106.6504),
    "Fargo_ND": (46.8772, -96.7898),
    "OklahomaCity_OK": (35.4676, -97.5164),
    "Portland_OR": (45.5152, -122.6784),
    "Providence_RI": (41.8240, -71.4128),
    "Charleston_SC": (32.7765, -79.9311),
    "SiouxFalls_SD": (43.5460, -96.7313),
    "Nashville_TN": (36.1627, -86.7816),
    "Houston_TX": (29.7604, -95.3698),
    "SaltLakeCity_UT": (40.7608, -111.8910),
    "Burlington_VT": (44.4759, -73.2121),
    "Seattle_WA": (47.6062, -122.3321),
    "Milwaukee_WI": (43.0389, -87.9065),
    "Cheyenne_WY": (41.1400, -104.8202),
}


def get_state_by_abbr(abbr: str) -> dict:
    """Get state info by abbreviation (e.g., 'MD' -> full state dict)."""
    abbr = abbr.upper()
    fips = ABBR_TO_FIPS.get(abbr)
    if not fips:
        return None
    return {
        "fips": fips,
        "abbr": abbr,
        "name": US_STATES[fips]["name"],
        "city": US_STATES[fips]["city"],
        "coords": ALL_CITY_COORDS.get(US_STATES[fips]["city"]),
    }


def get_state_by_name(name: str) -> dict:
    """Get state info by name (case-insensitive)."""
    abbr = NAME_TO_ABBR.get(name.lower())
    if not abbr:
        return None
    return get_state_by_abbr(abbr)


def get_all_states() -> list:
    """Return list of all states with full info."""
    return [
        {
            "fips": fips,
            "abbr": data["abbr"],
            "name": data["name"],
            "city": data["city"],
            "coords": ALL_CITY_COORDS.get(data["city"]),
        }
        for fips, data in US_STATES.items()
    ]


def get_city_for_state(state_abbr: str) -> str:
    """Get representative city name for a state abbreviation."""
    return ABBR_TO_CITY.get(state_abbr.upper())


def get_coords_for_city(city: str) -> tuple:
    """Get (lat, lon) for a city key."""
    return ALL_CITY_COORDS.get(city)


if __name__ == "__main__":
    # Quick validation
    print(f"Total states: {len(US_STATES)}")
    print(f"Total city coords: {len(ALL_CITY_COORDS)}")
    print("\nSample lookup:")
    print(get_state_by_abbr("CA"))
    print(get_state_by_name("california"))
