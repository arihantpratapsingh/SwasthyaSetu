#!/usr/bin/env python3
"""Refusal handler module for SwasthyaSetu.

Responsible for checking if a chatbot response should include
a refusal based on evidence sufficiency and safety guidelines.
"""

import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


def check_refusal(
    evidence_status: str,
    answer: str,
    question: str,
    language: str = "English"
) -> Dict[str, Any]:
    """Check if the response should include a refusal.

    Determines whether the answer should be a refusal based on
    the evidence status and content of the response.

    Args:
        evidence_status: Status of evidence (e.g., "verified", "insufficient", "conflicting")
        answer: The generated answer text
        question: The user's original question
        language: User's language for refusal message

    Returns:
        Dictionary with refusal check results:
        - "should_refuse": Boolean indicating if refusal is needed
        - "refusal_reason": Why refusal is or isn't needed
        - "refusal_message": The refusal text if applicable
    """
    result = {
        "should_refuse": False,
        "refusal_reason": None,
        "refusal_message": None,
    }

    # Check if evidence is insufficient
    if evidence_status in ("insufficient", "error"):
        result["should_refuse"] = True
        result["refusal_reason"] = "insufficient_evidence"

        # Provide language-appropriate refusal message
        if language == "Hindi":
            result["refusal_message"] = (
                "मेरा नाम स्वास्थ्य सेतु है। मुझे आपके प्रश्न का उत्तर देने के लिए "
                "मेरा आधिकारिक स्वास्थ्य ज्ञान में पर्याप्त verified जानकारी नहीं मिली। "
                "कृपया एक योग्य स्वास्थ्य पेशेवर से परामर्श करें।"
            )
        elif language == "Punjabi":
            result["refusal_message"] = (
                "ਮੇਰਾ ਨਾਮ ਸਵਾਸਥ ਸੇਤੂ ਹੈ। ਮੇਰੇ ਜ਼ਬਾਨਗਲੀ ਸਭਕਾਰ ਵਿੱਚ ਤੁਹਾਡੇ "
                "ਸਵਾਲ ਦਾ ਉਤਰ ਲਈ ਮੇਰੇ ਅਧਿਕਾਰੀ ਸਿਹਤ gian ਵਿੱਚ ਕੁਪਰ ਮ reliable ਜਾਣਕਾਰੀ "
                "ਨਹੀ ਮਿਲੀ। ਕ੍ਰਪਾ ਕਰਕੇ ਕੋਈ ਪੂਰੀਸਲਾਹਤ ਛਤੁਕ ਸ਼ੁਖ਼ੀਵਰ ਸਲਾਹ ਨੂੰ ਲੀਏ।"
            )
        else:
            result["refusal_message"] = (
                "I couldn't find sufficient verified information in my official health "
                "knowledge base to answer this question reliably. Please consult a "
                "qualified healthcare professional."
            )

    # Check if answer contains prohibited medical content
    elif "diagnose" in answer.lower() or "prescribe" in answer.lower():
        result["should_refuse"] = True
        result["refusal_reason"] = "prohibited_medical_content"

        result["refusal_message"] = (
            "I cannot provide medical diagnoses or prescriptions. "
            "Please consult a qualified healthcare professional for personal medical advice."
        )

    # Check if evidence is conflicting
    elif evidence_status == "conflicting":
        result["should_refuse"] = True
        result["refusal_reason"] = "conflicting_evidence"
        result["refusal_message"] = (
            "I found conflicting information in my sources. "
            "Please consult a healthcare professional for clarification."
        )

    return result


def should_refuse_for_insufficient_evidence(
    evidence_status: str,
    language: str = "English"
) -> bool:
    """Quick check if a refusal should be shown based on evidence status.

    Args:
        evidence_status: Status of evidence from the RAG pipeline
        language: User's language for context

    Returns:
        True if a refusal message should be displayed
    """
    return evidence_status in ("insufficient", "error")


def get_refusal_message(
    evidence_status: str,
    language: str = "English"
) -> Optional[str]:
    """Get the refusal message for a given evidence status.

    Args:
        evidence_status: Status of evidence from the RAG pipeline
        language: User's language

    Returns:
        Refusal message string, or None if no refusal needed
    """
    if evidence_status in ("insufficient", "error"):
        if language == "Hindi":
            return "मेरा नाम स्वास्थ्य सेतु है। मुझे आपके प्रश्न का उत्तर देने के लिए मेरा आधिकारिक स्वास्थ्य ज्ञान में पर्याप्त verified जानकारी नहीं मिली। कृपया एक योग्य स्वास्थ्य पेशेवर से परामर्श करें।"
        elif language == "Punjabi":
            return "ਮੇਰਾ ਨਾਮ ਸਵਾਸਥ ਸੇਤੂ ਹੈ। ਮੇਰੇ ਜ਼ਬਾਨਗਲੀ ਸਭਕਾਰ ਵਿੱਚ ਤੁਹਾਡੇ ਸਵਾਲ ਦਾ ਉਤਰ ਲਈ ਮੇਰੇ ਅਧਿਕਾਰੀ ਸਿਹਤ gian ਵਿੱਚ ਕੁਪਰ ਮ reliable ਜਾਣਕਾਰੀ ਨਹੀ ਮਿਲੀ। ਕ੍ਰਪਾ ਕਰਕੇ ਕੋਈ ਪੂਰੀਸਲਾਹਤ ਛਤੁਕ ਸ਼ੁਖ਼ੀਵਰ ਸਲਾਹ ਨੂੰ ਲੀਏ।"
        else:
            return "I couldn't find sufficient verified information in my official health knowledge base to answer this question reliably. Please consult a qualified healthcare professional."

    return None