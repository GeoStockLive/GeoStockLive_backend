import json
import logging
import os

logger = logging.getLogger(__name__)

class CountryMapper:
    def __init__(self):
        self.countries = {}
        self.leaders = {}
        self.load_dictionaries()

    def load_dictionaries(self):
        base_path = os.path.join(os.path.dirname(__file__), 'dictionaries')
        
        try:
            with open(os.path.join(base_path, 'countries.json'), 'r') as f:
                self.countries = json.load(f)
            with open(os.path.join(base_path, 'leaders.json'), 'r') as f:
                self.leaders = json.load(f)
            logger.info("CountryMapper: Loaded dictionaries")
        except Exception as e:
            logger.error(f"CountryMapper: Failed to load dictionaries: {e}")

    def get_region(self, country: str) -> str:
        """
        Returns the region for a given country.
        """
        return self.countries.get(country, "Global")

    def map_leader_to_country(self, leader: str) -> str:
        """
        Maps a leader name to their country.
        """
        return self.leaders.get(leader, "unknown")

country_mapper = CountryMapper()
