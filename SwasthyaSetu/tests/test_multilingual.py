#!/usr/bin/env python3
"""Tests for SwasthyaSetu multilingual support.

Tests Hindi, Punjabi, and English question handling.
"""

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.query_processor import detect_language, preprocess_question, format_question_for_retrieval
from rag.generator import AnswerGenerator


def test_language_detection():
    """Test language detection functionality."""
    print("Testing language detection...")
    
    english_text = "What are the symptoms of dengue fever?"
    hindi_text = "डेंगू बुखार के लक्षण क्या हैं?"
    punjabi_text = "ਡੰਗੂ ਬੁੱਕਰ ਦੇ ਲक्षण ਕੀ hain?"
    
    english_lang = detect_language(english_text)
    hindi_lang = detect_language(hindi_text)
    punjabi_lang = detect_language(punjabi_text)
    
    print(f"  English text detected as: {english_lang}")
    print(f"  Hindi text detected as: {hindi_lang}")
    print(f"  Punjabi text detected as: {punjabi_lang}")
    
    # English should detect as English
    assert english_lang in ["English", "Mixed"], f"Expected English or Mixed, got {english_lang}"
    
    print("  ✓ Language detection test passed")


def test_question_preprocessing():
    """Test question preprocessing."""
    print("Testing question preprocessing...")
    
    # Test English preprocessing
    english_question = "  What   are  the  symptoms  of  dengue?  "
    preprocessed = preprocess_question(english_question, "English")
    assert preprocessed == preprocessed.strip(), "Should strip whitespace"
    assert len(preprocessed) <= len(english_question) + 10, "Should not increase length dramatically"
    
    # Test Hindi preprocessing
    hindi_question = "  डेंगू के लक्षण क्या हैं  "
    preprocessed_hindi = preprocess_question(hindi_question, "Hindi")
    assert preprocessed_hindi.strip() == preprocessed_hindi, "Should strip whitespace"
    
    print("  ✓ Question preprocessing test passed")


def test_multilingual_format():
    """Test question formatting for different languages."""
    print("Testing multilingual question formatting...")
    
    questions = [
        {"question": "What are symptoms?", "language": "English"},
        {"question": "लक्षण क्या हैं?", "language": "Hindi"},
        {"question": "ਲक्षण ਕੀ ਹਨ?", "language": "Punjabi"},
    ]
    
    for q in questions:
        formatted = format_question_for_retrieval(q["question"], q["language"])
        assert formatted["processed_question"] == preprocess_question(
            q["question"], q["language"]
        ), "Should preprocess correctly"
        assert formatted["language"] == q["language"], "Should preserve language"
    
    print("  ✓ Multilingual formatting test passed")


def main():
    """Run all multilingual tests."""
    print("=" * 50)
    print("SwasthyaSetu - Multilingual Tests")
    print("=" * 50)
    
    test_language_detection()
    test_question_preprocessing()
    test_multilingual_format()
    
    print("=" * 50)
    print("All multilingual tests passed! ✓")
    print("=" * 50)


if __name__ == "__main__":
    main()