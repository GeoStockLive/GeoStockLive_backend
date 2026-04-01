import re
import logging

logger = logging.getLogger(__name__)

# List of common countries for regex matching (simplified example as per PDF)
# In production, this would be a more comprehensive list or use NER.
COUNTRIES_REGEX = r'\b(USA|UK|India|China|Russia|Iran|Israel|Ukraine|Germany|France|Japan|Taiwan|South Korea|North Korea|Australia|Canada|Brazil)\b'
DATE_REGEX = r'\b(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}|[A-Z][a-z]+ \d{1,2}, \d{4})\b'

def extract_metadata(text: str) -> dict:
    """
    Extracts basic metadata like countries and dates from text.
    """
    countries = list(set(re.findall(COUNTRIES_REGEX, text, re.IGNORECASE)))
    dates = list(set(re.findall(DATE_REGEX, text)))
    
    return {
        "countries": countries,
        "dates": dates
    }
