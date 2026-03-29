import sys
import os

# Add the project root to sys.path
sys.path.append(os.getcwd())

try:
    from services.processing_service.cleaner import clean_text
    from services.processing_service.language_detector import detect_language
    from services.processing_service.translator import translator
    from services.processing_service.tokenizer import tokenizer
    from services.processing_service.metadata_extractor import extract_metadata
    
    print("All components imported successfully!")
    
    # Test Data
    test_article = {
        "id": "test-123",
        "content": "<html><body><h1>Hello World</h1><p>Russia and Ukraine are in conflict since 2022-02-24.</p></body></html>"
    }
    
    # 1. Cleaner
    cleaned = clean_text(test_article)
    print(f"Cleaned: {cleaned}")
    
    # 2. Language Detection
    lang = detect_language(cleaned)
    print(f"Language: {lang}")
    
    # 3. Tokenizer
    tokens = tokenizer.tokenize(cleaned)
    print(f"Tokens check: {len(tokens)} tokens found.")
    
    # 4. Metadata
    metadata = extract_metadata(cleaned)
    print(f"Metadata: {metadata}")
    
    print("SMOKE TEST PASSED!")
except Exception as e:
    print(f"SMOKE TEST FAILED: {e}")
    sys.exit(1)
