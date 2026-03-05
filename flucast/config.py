from dataclasses import dataclass
from flucast.services.states import ALL_CITY_COORDS, ABBR_TO_CITY, get_all_states


@dataclass
class Settings:
    # Toggle offline synthetic data mode
    OFFLINE_DEMO: bool = False

    # Default states and city mapping (original 10 for backward compatibility)
    STATES = ("MD", "DC", "VA", "PA", "NY", "NJ", "DE", "WV", "NC", "OH")
    STATE_TO_CITY = {
        "MD": "Baltimore_MD",
        "DC": "Washington_DC",
        "VA": "Richmond_VA",
        "PA": "Philadelphia_PA",
        "NY": "NewYork_NY",
        "NJ": "Newark_NJ",
        "DE": "Wilmington_DE",
        "WV": "Charleston_WV",
        "NC": "Raleigh_NC",
        "OH": "Columbus_OH",
    }

    # All 50 states + DC abbreviations (for API support)
    ALL_STATES = tuple(ABBR_TO_CITY.keys())

    # Cities and coordinates for weather (now covers all 51 states)
    CITY_COORDS = ALL_CITY_COORDS

    # Default epiweek range (YYYYWW)
    EPIWEEK_START: int = 201640
    EPIWEEK_END: int = 202545


settings = Settings()
