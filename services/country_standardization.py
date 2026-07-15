COUNTRY_ALIASES = {
    # USA
    "usa": "United States of America",
    "united states": "United States of America",
    "us": "United States of America",
    "u.s.": "United States of America",
    "u.s.a.": "United States of America",
    "america": "United States of America",
    "the united states": "United States of America",
    "the united states of america": "United States of America",
    
    # UK
    "uk": "United Kingdom",
    "u.k.": "United Kingdom",
    "great britain": "United Kingdom",
    "britain": "United Kingdom",
    "england": "United Kingdom",
    "the united kingdom": "United Kingdom",
    "the u.k.": "United Kingdom",

    # Russia
    "russian federation": "Russia",
    "russia": "Russia",
    
    # China
    "prc": "China",
    "china": "China",
    "people's republic of china": "China",
    "the people's republic of china": "China",
    
    # Others in Seed Data
    "uae": "United Arab Emirates",
    "u.a.e.": "United Arab Emirates",
    "united arab emirates": "United Arab Emirates",
    
    "south korea": "South Korea",
    "republic of korea": "South Korea",
    
    "north korea": "North Korea",
    "dprk": "North Korea",
    "democratic people's republic of korea": "North Korea",

    "israel": "Israel",
    "the state of israel": "Israel",
    "iran": "Iran",
    "the islamic republic of iran": "Iran",
    "islamic republic of iran": "Iran",
    "taiwan": "Taiwan",
    "roc": "Taiwan",
    "taiwan, province of china": "Taiwan",
    "germany": "Germany",
    "saudi arabia": "Saudi Arabia",
    "india": "India",
    "bharat": "India",
    "japan": "Japan",
    "europe": "Europe",
    "eu": "EU",
    "european union": "EU"
}

def standardize_country_name(name):
    """Standardizes a single country name string."""
    if not name:
        return name
    normalized = name.strip().lower()
    return COUNTRY_ALIASES.get(normalized, name.strip().title())

def standardize_country_list(countries):
    """Standardizes a query list or seed list of country names."""
    if not countries:
        return []
    # If it's already a list, iterate; if it's a string, wrap it.
    if isinstance(countries, str):
        countries = [countries]
    return list(set(standardize_country_name(c) for c in countries if c))
