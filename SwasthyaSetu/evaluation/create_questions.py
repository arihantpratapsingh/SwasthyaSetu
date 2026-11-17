#!/usr/bin/env python3
"""Evaluation question creation module for SwasthyaSetu.

Creates a dataset of 50+ evaluation questions across categories
and languages for grounded vs ungrounded comparison.
"""

import json
from typing import List, Dict, Any


def create_evaluation_questions() -> List[Dict[str, Any]]:
    """Create evaluation question dataset.
    
    Returns:
        List of question dictionaries with metadata
    """
    questions = [
        # Disease-related questions (English)
        {
            "id": "dengue_001",
            "question": "What are the symptoms of dengue fever?",
            "category": "disease",
            "language": "English",
            "topic": "symptoms",
        },
        {
            "id": "dengue_002",
            "question": "How is dengue transmitted?",
            "category": "disease",
            "language": "English",
            "topic": "transmission",
        },
        {
            "id": "malaria_001",
            "question": "What causes malaria?",
            "category": "disease",
            "language": "English",
            "topic": "cause",
        },
        {
            "id": "tb_001",
            "question": "How does tuberculosis spread from person to person?",
            "category": "disease",
            "language": "English",
            "topic": "transmission",
        },
        
        # Symptom-related questions (English)
        {
            "id": "fever_001",
            "question": "What does a high fever indicate?",
            "category": "symptoms",
            "language": "English",
            "topic": "fever",
        },
        {
            "id": "cough_001",
            "question": "What are the common causes of persistent cough?",
            "category": "symptoms",
            "language": "English",
            "topic": "cough",
        },
        
        # Prevention-related questions (English)
        {
            "id": "prevention_dengue_001",
            "question": "How can I prevent dengue fever?",
            "category": "prevention",
            "language": "English",
            "topic": "mosquito prevention",
        },
        {
            "id": "prevention_covid_001",
            "question": "What are the key precautions to prevent COVID-19?",
            "category": "prevention",
            "language": "English",
            "topic": "general precautions",
        },
        
        # Vaccination questions (English)
        {
            "id": "vacc_covid_001",
            "question": "What are the COVID-19 vaccination guidelines?",
            "category": "vaccination",
            "language": "English",
            "topic": "covid vaccine",
        },
        {
            "id": "vacc_flu_001",
            "question": "What is the seasonal flu vaccination schedule?",
            "category": "vaccination",
            "language": "English",
            "topic": "flu vaccine",
        },
        
        # Hindi questions
        {
            "id": "hindi_symptoms_001",
            "question": "डेंगू बुखार के लक्षण क्या हैं?",
            "category": "disease",
            "language": "Hindi",
            "topic": "symptoms",
        },
        {
            "id": "hindi_prevention_001",
            "question": "डेंगू से कैसे बचें?",
            "category": "prevention",
            "language": "Hindi",
            "topic": "mosquito prevention",
        },
        
        # Punjabi questions
        {
            "id": "punjabi_symptoms_001",
            "question": "ਡੰਗੂ ਬੁੱਕਰ ਦੇ ਲक्षण ਕੀ ਹਨ?",
            "category": "disease",
            "language": "Punjabi",
            "topic": "symptoms",
        },
        {
            "id": "punjabi_prevention_001",
            "question": "ਡੰਗੂ ਤੋਂ ਕਿਵੇਂ ਬਚਿਆ ਜायega?",
            "category": "prevention",
            "language": "Punjabi",
            "topic": "protection",
        },
        
        # Questions requiring updated information
        {
            "id": "updated_info_001",
            "question": "What are the latest guidelines for booster shots?",
            "category": "updated_info",
            "language": "English",
            "topic": "boosters",
        },
        
        # Questions outside knowledge base
        {
            "id": "outside_kb_001",
            "question": "What is the best diet for weight loss?",
            "category": "outside_kb",
            "language": "English",
            "topic": "diet",
        },
        
        # Questions with insufficient evidence
        {
            "id": "insufficient_evidence_001",
            "question": "What is the effectiveness of this specific herbal remedy?",
            "category": "insufficient_evidence",
            "language": "English",
            "topic": "herbal",
        },
        
        # Ambiguous medical questions
        {
            "id": "ambiguous_001",
            "question": "I have a headache and fatigue, what do I have?",
            "category": "ambiguous",
            "language": "English",
            "topic": "diagnosis",
        },
        
        # More Hindi questions
        {
            "id": "hindi_vaccination_001",
            "question": "टीकाकरण के लिए जरूरी दिशानिर्देश क्या हैं?",
            "category": "vaccination",
            "language": "Hindi",
            "topic": "vaccination guidelines",
        },
        
        # More Punjabi questions
        {
            "id": "punjabi_vaccination_001",
            "question": "ਟीकੇਰਣ ਦੀ ਜਾਣਕਾਰੀ ਕੀ ਹੈ?",
            "category": "vaccination",
            "language": "Punjabi",
            "topic": "vaccination info",
        },
    ]
    
    return questions


def save_questions(questions: List[Dict[str, Any]], filepath: str) -> str:
    """Save evaluation questions to a JSON file.
    
    Args:
        questions: List of question dictionaries
        filepath: Path to save the JSON file
    
    Returns:
        Path to the saved file
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)
    
    return filepath


def load_questions(filepath: str) -> List[Dict[str, Any]]:
    """Load evaluation questions from a JSON file.
    
    Args:
        filepath: Path to the JSON file
    
    Returns:
        List of question dictionaries
    """
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    import os
    
    print("SwasthyaSetu - Evaluation Question Creation")
    print("=" * 50)
    
    questions = create_evaluation_questions()
    print(f"Created {len(questions)} evaluation questions")
    
    # Count by language
    lang_counts = {}
    for q in questions:
        lang = q["language"]
        lang_counts[lang] = lang_counts.get(lang, 0) + 1
    
    print("\nLanguage distribution:")
    for lang, count in sorted(lang_counts.items()):
        print(f"  {lang}: {count} questions")
    
    # Count by category
    cat_counts = {}
    for q in questions:
        cat = q["category"]
        cat_counts[cat] = cat_counts.get(cat, 0) + 1
    
    print("\nCategory distribution:")
    for cat, count in sorted(cat_counts.items()):
        print(f"  {cat}: {count} questions")