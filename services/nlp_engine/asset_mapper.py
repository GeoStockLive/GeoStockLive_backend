import json
import logging
import os

logger = logging.getLogger(__name__)

class AssetMapper:
    def __init__(self):
        self.mapping = {}
        self.load_dictionary()

    def load_dictionary(self):
        dict_path = os.path.join(os.path.dirname(__file__), 'dictionaries', 'commodities.json')
        try:
            with open(dict_path, 'r') as f:
                self.mapping = json.load(f)
            logger.info("AssetMapper: Loaded assets dictionary")
        except Exception as e:
            logger.error(f"AssetMapper: Failed to load dictionary {dict_path}: {e}")

    def map_assets(self, event_type: str) -> list:
        """
        Maps an event type to a list of impacted assets.
        """
        if not event_type:
            return []
        
        return self.mapping.get(event_type, [])

asset_mapper = AssetMapper()
