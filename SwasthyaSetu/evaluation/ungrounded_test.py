#!/usr/bin/env python3
"""Ungrounded baseline test module for SwasthyaSetu.

Tests the ungrounded chatbot system that does NOT receive
retrieved documents and uses the LLM without evidence grounding.
"""

import json
import os
from typing import List, Dict, Any

from rag.generator import AnswerGenerator


def run_ungrounded_test(
    questions: List[Dict[str, Any]],
    answer_generator: AnswerGenerator,
    language: str = "English"
) -> List[Dict[str, Any]]:
    """Run the ungrounded baseline system on a list of questions.
    
    The ungrounded system receives the same user questions but
    does NOT receive retrieved documents or evidence.
    
    Args:
        questions: List of question dictionaries
        answer_generator: Answer generator instance
        language: Default language for questions
    
    Returns:
        List of test results with answers and validation data
    """
    results = []
    
    for i, question_data in enumerate(questions):
        question = question_data.get("question", "")
        q_language = question_data.get("language", language)
        
        print(f"[{i+1}/{len(questions)}] Processing: {question[:50]}...")
        
        # The ungrounded system generates an answer WITHOUT evidence
        # It uses the same underlying LLM but without the RAG pipeline
        try:
            # Generate answer without evidence chunks
            # We pass an empty list to indicate no evidence
            gen_result = answer_generator.generate_answer(
                question,  # The question
                [],  # No evidence chunks - this is the key difference
                q_language
            )
            
            answer = gen_result["answer"]
            citations = gen_result.get("citations", [])
            
            result = {
                "question": question,
                "language": q_language,
                "answer": answer,
                "evidence_sufficient": False,  # Ungrounded has no evidence
                "assessment": "Ungrounded - no evidence provided",
                "citations": citations,
                "supporting_chunks": 0,
                "status": "ungrounded"
            }
            
        except Exception as e:
            logger.error(f"Error processing ungrounded question: {e}")
            result = {
                "question": question,
                "language": q_language,
                "answer": f"Error: {str(e)}",
                "evidence_sufficient": False,
                "citations": [],
                "status": "error"
            }
        
        results.append(result)
    
    return results


def save_results(results: List[Dict[str, Any]], filepath: str) -> str:
    """Save test results to a JSON file.
    
    Args:
        results: List of test result dictionaries
        filepath: Path to save the JSON file
    
    Returns:
        Path to the saved file
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    return filepath


if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.INFO)
    
    print("SwasthyaSetu - Ungrounded Baseline Test")
    print("=" * 50)