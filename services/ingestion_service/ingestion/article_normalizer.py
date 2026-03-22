import uuid
from datetime import datetime
from pydantic import BaseModel, HttpUrl, Field
from typing import Optional

class ArticleSchema(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: str  # news | tweet | reddit | transcript
    source: str
    title: Optional[str] = None
    content: str
    url: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    language: str = "en"

class ArticleNormalizer:
    @staticmethod
    def normalize(data: dict) -> dict:
        """
        Takes raw data from various sources and returns a validated dict
        following the ArticleSchema.
        """
        try:
            # Basic field mapping if needed
            if 'text' in data and 'content' not in data:
                data['content'] = data['text']
            
            # Use Pydantic to validate and set defaults
            article = ArticleSchema(**data)
            return article.model_dump()
        except Exception as e:
            # Log error or raise
            raise ValueError(f"Normalization failed: {e}")

normalizer = ArticleNormalizer()
