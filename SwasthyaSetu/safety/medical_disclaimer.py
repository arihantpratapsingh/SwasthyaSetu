#!/usr/bin/env python3
"""Medical disclaimer module for SwasthyaSetu.

Provides the standardized medical disclaimer text used
in all chatbot responses.
"""

# Standardized medical disclaimer
DISCLAIMER_TEXT = (
    "This chatbot provides general public health information and does not "
    "replace professional medical advice."
)

# Extended disclaimer with more details
EXTENDED_DISCLAIMER = (
    "This chatbot provides general public health information based on "
    "verified official sources. It does not provide professional medical "
    "advice, diagnosis, or treatment recommendations. For personal health "
    "concerns, always consult a qualified healthcare professional. In case "
    "of medical emergencies, please contact emergency services immediately. "
    "Do not stop or change any prescribed medication without consulting "
    "your doctor."
)

# Short disclaimer for space-constrained areas
SHORT_DISCLAIMER = "Health information only; consult a healthcare professional."


def get_disclaimer() -> str:
    """Get the standard medical disclaimer text.
    
    Returns:
        Standard disclaimer string
    """
    return DISCLAIMER_TEXT


def get_extended_disclaimer() -> str:
    """Get the extended medical disclaimer with more details.
    
    Returns:
        Extended disclaimer string
    """
    return EXTENDED_DISCLAIMER


def get_short_disclaimer() -> str:
    """Get the short medical disclaimer.
    
    Returns:
        Short disclaimer string
    """
    return SHORT_DISCLAIMER


def disclaimer_in_language(language: str = "English") -> str:
    """Get the disclaimer text in the specified language.
    
    Args:
        language: Language code ("English", "Hindi", "Punjabi")
    
    Returns:
        Disclaimer text in the requested language
    """
    disclaimers = {
        "English": DISCLAIMER_TEXT,
        "Hindi": "यह चैटबॉट सामान्य जन स्वास्थ्य जानकारी प्रदान करता है और "
                 "पेशेवर चिकित्सा सलाह का विकल्प नहीं है।",
        "Punjabi": "ਇਹ ਚੈਟਬੋਟ ਆਮ ਆਰੋਗ ਜਾਣਕਾਰੀ ਪ੍ਰਦਾਨ ਕਰਦਾ ਹੈ ਅਤੇ "
                   "ਪੈਰਫੈਸ਼ਨਲ ਮdicਲ ਸਲਾਹ ਦਾ विकਲਪ ਨਹੀਂ ਹੈ।"
    }
    
    return disclaimers.get(language, DISCLAIMER_TEXT)