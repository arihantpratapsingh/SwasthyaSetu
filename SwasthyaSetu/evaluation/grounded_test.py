#!/usr/bin/env python3
"""Grounded (RAG) system test module for SwasthyaSetu.

Tests the grounded chatbot system that uses the RAG pipeline
with retrieved official documents.
"""

import json
import os
from typing import List, Dict, Any

from rag.query_processor import format_question_for_retrieval
from rag.retriever import ChromaRetriever
from rag.evidence_validator import EvidenceValidator
from rag.generator import AnswerGenerator


def run_grounded_test(
    questions: List[Dict[str, Any]],
    retriever: ChromaRetriever,
    evidence_validator: EvidenceValidator,
    answer_generator: AnswerGenerator,
    language: str = "English"
) -> List[Dict[str, Any]]:
    """Run the grounded (RAG) system on a list of questions.
    
    Args:
        questions: List of question dictionaries
        retriever: ChromaDB retriever instance
        evidence_validator: Evidence validator instance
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
        
        # Step 1: Process the query
        formatted = format_question_for_retrieval(question, q_language)
        
        # Step 2: Generate embedding and retrieve chunks
        # For now, we'll use a simple approach
        try:
            # Generate embedding for the question
            from rag.generate_embeddings import generate_embedding
            embedding = generate_embedding(formatted["processed_question"])
            
            if embedding is None:
                print(f"  ⚠ Could not generate embedding, skipping")
                results.append({
                    "question": question,
                    "language": q_language,
                    "answer": "Embedding generation failed",
                    "evidence_sufficient": False,
                    "citations": [],
                    "status": "error"
                })
                continue
            
            # Retrieve chunks
            retrieved_chunks = retriever.retrieve(embedding)
            
            # Step 3: Validate evidence
            validation = evidence_validator.validate_evidence(retrieved_chunks, question)
            
            # Step 4: Generate answer if evidence is sufficient
            if validation["evidence_sufficient"]:
                gen_result = answer_generator.generate_answer(
                    question, retrieved_chunks, q_language
                )
                answer = gen_result["answer"]
                citations = gen_result["citations"]
            else:
                answer = answer_generator._get_refusal_response(question, q_language)
                citations = []
            
            result = {
                "question": question,
                "language": q_language,
                "answer": answer,
                "evidence_sufficient": validation["evidence_sufficient"],
                "assessment": validation["assessment"],
                "citations": citations,
                "supporting_chunks": len(validation.get("supporting_chunks", [])),
                "status": "success" if validation["evidence_sufficient"] or "insufficient" in validation.get("assessment", "") else "refusal"
            }
            
        except Exception as e:
            logger.error(f"Error processing question: {e}")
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
    
    print("SwasthyaSetu - Grounded Test (RAG Pipeline)")
    print("=" * 50)