# Mapping of countries to regions
REGION_MAPPING = {
    'Ukraine': 'Eastern Europe',
    'Russia': 'Eastern Europe',
    'Iran': 'Middle East',
    'USA': 'North America',
    'China': 'East Asia',
    'Taiwan': 'East Asia',
    'Israel': 'Middle East',
    'Saudi Arabia': 'Middle East',
}

# Regional baseline risk (optional, can be expanded)
REGION_BASELINES = {
    'Middle East': 0.6,
    'Eastern Europe': 0.7,
    'North America': 0.2,
    'East Asia': 0.4,
}

def get_region_for_country(country: str) -> str:
    return REGION_MAPPING.get(country, 'Global')

def calculate_region_risk(country: str, country_risk_score: float) -> float:
    """
    Aggregates risk score based on regional factors.
    For this implementation, it adjusts the country score by the regional baseline.
    """
    region = get_region_for_country(country)
    baseline = REGION_BASELINES.get(region, 0.3)
    
    # Simple aggregation: 70% country risk + 30% regional baseline
    aggregated_risk = (country_risk_score * 0.7) + (baseline * 0.3)
    
    return round(min(1.0, aggregated_risk), 2)
