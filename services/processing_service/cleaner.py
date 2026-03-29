from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

def clean_text(article: dict) -> str:
    """
    Cleans the article content by removing HTML tags and stripping whitespace.
    """
    content = article.get('content', '')
    if not content:
        logger.warning(f"Article {article.get('id')} has no content.")
        return ""
    
    try:
        soup = BeautifulSoup(content, 'html.parser')
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
            
        cleaned_text = soup.get_text(separator=' ')
        # Basic whitespace normalization
        cleaned_text = ' '.join(cleaned_text.split())
        
        return cleaned_text
    except Exception as e:
        logger.error(f"Error cleaning text for article {article.get('id')}: {e}")
        return content # Return original if cleaning fails
