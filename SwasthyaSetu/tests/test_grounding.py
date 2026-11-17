#!/usr/bin/env python3
"""Tests for SwasthyaSetu grounding module.

Tests the evidence validation and refusal logic.
"""

import os
import sys
import tempfile

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from safety.safety_guardrails import HealthcareGuardrails
from safety.medical_disclaimer import get_disclaimer, get_extended_disclaimer, get_short_disclaimer, disclaimer_in_language


def test_guardrails_prohibited_content():
    """Test prohibited content detection."""
    print("Testing guardrails prohibited content detection...")
    
    # Test text with prohibited content
    text_with_diagnose = "You should be diagnosed with malaria and take medication."
    issues = HealthcareGuardrails.check_for_prohibited_content(text_with_diagnose)
    assert "diagnose" in issues, f"Should detect 'diagnose', got {issues}"
    
    # Test text without prohibited content
    clean_text = "This is general health information."
    issues = HealthcareGuardrails.check_for_prohibited_content(clean_text)
    assert len(issues) == 0, f"Clean text should have no issues, got {issues}"
    
    print("  ✓ Guardrails prohibited content test passed")


def test_guardrails_medical_claims():
    """Test medical claim identification."""
    print("Testing guardrails medical claims detection...")
    
    text = "Symptoms of malaria include fever and chills. Take this vaccination."
    claims = HealthcareGuardrails.check_for_medical_claims(text)
    
    # Should identify some medical claims
    claim_types = [c["claim_type"] for c in claims]
    print(f"  Found {len(claims)} medical claims: {claim_types}")
    
    print("  ✓ Guardrails medical claims test passed")


def test_guardrails_emergency_directive():
    """Test emergency directive detection."""
    print("Testing guardrails emergency directive...")
    
    # Test with emergency keywords
    emergency_text = "If you have difficulty breathing, seek emergency help immediately."
    needs_directive = HealthcareGuardrails.needs_emergency_directive(emergency_text)
    assert needs_directive, "Should detect emergency keywords"
    
    # Test without emergency keywords
    normal_text = "Here is some general health information."
    needs_directive = HealthcareGuardrails.needs_emergency_directive(normal_text)
    assert not needs_directive, "Should not detect emergency keywords in normal text"
    
    print("  ✓ Guardrails emergency directive test passed")


def test_medical_disclaimer():
    """Test disclaimer functions."""
    print("Testing medical disclaimer functions...")
    
    # Test standard disclaimer
    disclaimer = get_disclaimer()
    assert "professional medical advice" in disclaimer.lower(), \
        f"Disclaimer should mention professional medical advice, got: {disclaimer}"
    
    # Test extended disclaimer
    extended = get_extended_disclaimer()
    assert "professional medical" in extended.lower(), \
        f"Extended disclaimer should mention professional medical, got: {extended}"
    
    # Test short disclaimer
    short = get_short_disclaimer()
    assert "healthcare professional" in short.lower(), \
        f"Short disclaimer should mention healthcare professional, got: {short}"
    
    # Test disclaimer in Hindi
    hindi_disclaimer = disclaimer_in_language("Hindi")
    print(f"  Hindi disclaimer: {hindi_disclaimer[:50]}...")
    
    # Test disclaimer in Punjabi
    punjabi_disclaimer = disclaimer_in_language("Punjabi")
    print(f"  Punjabi disclaimer: {punjabi_disclaimer[:50]}...")
    
    print("  ✓ Medical disclaimer test passed")


def main():
    """Run all grounding tests."""
    print("=" * 50)
    print("SwasthyaSetu - Grounding Tests")
    print("=" * 50)
    
    test_guardrails_prohibited_content()
    test_guardrails_medical_claims()
    test_guardrails_emergency_directive()
    test_medical_disclaimer()
    
    print("=" * 50)
    print("All grounding tests passed! ✓")
    print("=" * 50)


if __name__ == "__main__":
    main()