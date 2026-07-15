import logging

# Mapping dictionary: Alias -> Official Globe Name (ne_110m_admin_0_countries.geojson)
COUNTRY_MAP = {
    # North America
    "USA": "United States of America",
    "U.S.": "United States of America",
    "United States": "United States of America",
    "U.S.A.": "United States of America",
    "US": "United States of America",
    "CAN": "Canada",
    "MEX": "Mexico",

    # Eurasia/Europe
    "UK": "United Kingdom",
    "U.K.": "United Kingdom",
    "Britain": "United Kingdom",
    "Great Britain": "United Kingdom",
    "RUS": "Russia",
    "Russian Federation": "Russia",
    "GER": "Germany",
    "FRA": "France",
    "ITA": "Italy",
    "ESP": "Spain",
    "UKR": "Ukraine",

    # Asia
    "PRC": "China",
    "People's Republic of China": "China",
    "CHN": "China",
    "JPN": "Japan",
    "KOR": "South Korea",
    "Republic of Korea": "South Korea",
    "IND": "India",
    "ISR": "Israel",
    "ISR": "Israel",
    "UAE": "United Arab Emirates",
    "SA": "Saudi Arabia",
    "KSA": "Saudi Arabia",

    # Other common aliases
    "DRC": "Dem. Rep. Congo",
    "Congo": "Dem. Rep. Congo",
    "South Africa": "South Africa"
}

logger = logging.getLogger(__name__)

def standardize_country(name: str) -> str:
    """
    Normalizes a country name/alias to the official name used by the 3D Globe GeoJSON.
    Defaults to the same name (capitalized) if no mapping exists.
    """
    if not name:
        return name
    
    clean_name = name.strip()
    
    # Check direct mapping
    if clean_name in COUNTRY_MAP:
        return COUNTRY_MAP[clean_name]
    
    # Check uppercase mapping
    upper_name = clean_name.upper()
    if upper_name in COUNTRY_MAP:
        return COUNTRY_MAP[upper_name]
    
    # Return capitalized original if no luck
    return clean_name.title()

def standardize_country_list(countries: list) -> list:
    """
    Standardizes a list of country names and removes duplicates.
    """
    if not countries:
        return []
    
    standardized = [standardize_country(c) for c in countries]
    return list(set(filter(None, standardized)))
