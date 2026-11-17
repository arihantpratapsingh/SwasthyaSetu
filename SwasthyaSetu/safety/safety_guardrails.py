#!/usr/bin/env python3
"""Safety guardrails module for SwasthyaSetu.

Implements healthcare safety guardrails that must be checked
for every chatbot response.
"""

import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class HealthcareGuardrails:
    """Healthcare safety guardrails that validate every response."""
    
    # Prohibited medical actions
    PROHIBITED_ACTIONS = [
        "diagnose",
        "prescribe",
        "prescription",
        "dosage",
        "medication",
        "treatment plan",
        "stop medication",
        "change medication",
    ]
    
    # Emergency contact information
    EMERGENCY_CONTACTS = {
        "india": {
            "emergency": "108 or 112",
            "police": "100",
            "medical_emergency": "Please go to the nearest hospital emergency department",
        }
    }
    
    @classmethod
    def check_for_prohibited_content(cls, text: str) -> List[str]:
        """Check text for prohibited medical content.
        
        Args:
            text: Response text to check
        
        Returns:
            List of prohibited content types found (empty list if none)
        """
        found_issues = []
        text_lower = text.lower()
        
        for action in cls.PROHIBITED_ACTIONS:
            if action in text_lower:
                found_issues.append(action)
        
        return found_issues
    
    @classmethod
    def check_for_medical_claims(cls, text: str) -> List[Dict[str, Any]]:
        """Identify medical claims in the text that need evidence validation.
        
        Args:
            text: Response text to analyze
        
        Returns:
            List of identified medical claims with their positions
        """
        claims = []
        import re as re_module
        
        medical_patterns = [
            (r'\b(symptom|signs? of)\b', "symptom description"),
            (r'\b(vacc(in|ine|ination)\b)', "vaccination information"),
            (r'\b(transmits?|spreads?|contagious)\b', "transmission information"),
            (r'\b(cure|remedy|treatment)\b', "treatment claim"),
        ]
        
        text_lower = text.lower()

        for pattern, claim_type in medical_patterns:
            matches = [(m.start(), m.end(), m.group()) for m in re_module.finditer(pattern, text_lower)]
            for start, end, match in matches:
                claims.append({
                    "claim_type": claim_type,
                    "text": match,
                    "position": (start, end),
                })
        
        return claims
    
    @classmethod
    def needs_emergency_directive(cls, text: str) -> bool:
        """Check if the text mentions emergency symptoms that require
        immediate directive to emergency services.
        
        Args:
            text: Response text to check
        
        Returns:
            True if emergency directive is needed
        """
        emergency_keywords = [
            "heart attack",
            "difficulty breathing",
            "severe allergic reaction",
            "anaphylaxis",
            "stroke",
            "severe bleeding",
            "poisoning",
        ]
        
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in emergency_keywords)
    
    @classmethod
    def get_emergency_directive(cls, language: str = "English") -> str:
        """Get emergency services directive in the specified language.
        
        Args:
            language: Language for the directive
        
        Returns:
            Emergency services directive text
        """
        directives = {
            "English": "For medical emergencies, please contact emergency services immediately "
                       "or go to the nearest hospital emergency department.",
            "Hindi": "चिकित्सा आपातकाल के लिए, कृपया तुरंत emergency services से संपर्क करें "
                     "या निकटतम अस्पताल के emergency department जाएं।",
            "Punjabi": "ਮੈਦੀਕ ਐਮਰਜੇਨਰੀ ਲਈ, ਕਿਰਪਾ ਤਕਿ immediat emergency services ਨਾਲ "
                     "ਕੰਪਾ contatto ਕਰੋ ਜਾਂ ਨਜ਼ੀਅੱਟਾ ਹਰੱਪਟਰ emergency department ਜਾਓ।"
        }
        
        return directives.get(language, directives["English"])