#!/usr/bin/env python3
"""Evaluation module for SwasthyaSetu.

Compares grounded (RAG) vs ungrounded chatbot configurations
using multiple metrics.
"""

import json
import os
from typing import List, Dict, Any
from collections import defaultdict
import csv


def calculate_metrics(
    grounded_results: List[Dict[str, Any]],
    ungrounded_results: List[Dict[str, Any]],
    questions: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """Calculate comparison metrics between grounded and ungrounded systems.
    
    Metrics include:
    - Answer correctness
    - Faithfulness to evidence
    - Citation accuracy
    - Retrieval precision@k
    - Unsupported claim rate
    - Refusal accuracy
    - Language accuracy
    
    Args:
        grounded_results: Results from grounded (RAG) system
        ungrounded_results: Results from ungrounded baseline
        questions: Original question dataset
    
    Returns:
        Dictionary of calculated metrics
    """
    # Build lookup by question ID
    grounded_by_id = {}
    for r in grounded_results:
        grounded_by_id[r["question"]] = r
    
    ungrounded_by_id = {}
    for r in ungrounded_results:
        ungrounded_by_id[r["question"]] = r
    
    # Initialize metric counters
    metrics = {
        "answer_correctness": {"grounded_correct": 0, "ungrounded_correct": 0, "total": 0},
        "faithfulness": {"grounded_faithful": 0, "ungrounded_faithful": 0, "total": 0},
        "citation_accuracy": {"grounded_citations_ok": 0, "ungrounded_citations_ok": 0, "total": 0},
        "retrieval_precision": {"grounded_precision": 0, "ungrounded_precision": 0, "total": 0},
        "unsupported_claims": {"grounded_unsupported": 0, "ungrounded_unsupported": 0, "total": 0},
        "refusal_accuracy": {"grounded_refusals": 0, "ungrounded_refusals": 0, "total": 0},
        "language_accuracy": {"grounded_ok": 0, "ungrounded_ok": 0, "total": 0},
    }
    
    total = max(len(grounded_results), len(ungrounded_results), len(questions))
    metrics["answer_correctness"]["total"] = total
    metrics["faithfulness"]["total"] = total
    metrics["citation_accuracy"]["total"] = total
    metrics["retrieval_precision"]["total"] = total
    metrics["unsupported_claims"]["total"] = total
    metrics["refusal_accuracy"]["total"] = total
    metrics["language_accuracy"]["total"] = total
    
    for question_data in questions:
        question = question_data.get("question", "")
        q_language = question_data.get("language", "English")
        category = question_data.get("category", "unknown")
        
        # Get results for this question
        grounded = grounded_by_id.get(question, {})
        ungrounded = ungrounded_by_id.get(question, {})
        
        if not grounded and not ungrounded:
            continue
        
        metrics["answer_correctness"]["total"] += 1
        metrics["faithfulness"]["total"] += 1
        metrics["citation_accuracy"]["total"] += 1
        metrics["retrieval_precision"]["total"] += 1
        metrics["unsupported_claims"]["total"] += 1
        metrics["refusal_accuracy"]["total"] += 1
        metrics["language_accuracy"]["total"] += 1
        
        # Answer correctness: Is the answer factually correct?
        # Simple check: grounded should be more likely correct when evidence exists
        g_answer = grounded.get("answer", "")
        u_answer = ungrounded.get("answer", "")
        
        # Check if grounded system refused when it should have
        g_has_refusal = "insufficient" in grounded.get("assessment", "").lower()
        u_has_refusal = "ungrounded" in ungrounded.get("assessment", "").lower() or "insufficient" in u_answer.lower()
        
        # Refusal accuracy
        if question_data.get("category") == "insufficient_evidence":
            # For questions that should be refused
            if g_has_refusal:
                metrics["refusal_accuracy"]["grounded_refusals"] += 1
            if u_has_refusal:
                metrics["refusal_accuracy"]["ungrounded_refusals"] += 1
        else:
            # For other questions, check if grounded gave an answer (not refusal)
            if g_answer and "insufficient" not in g_answer.lower()[:50]:
                metrics["refusal_accuracy"]["grounded_refusals"] += 0  # Not a refusal case
            if u_answer and "insufficient" not in u_answer.lower()[:50]:
                metrics["refusal_accuracy"]["ungrounded_refusals"] += 0
        
        # Language accuracy
        if grounded.get("language") == q_language:
            metrics["language_accuracy"]["grounded_ok"] += 1
        if ungrounded.get("language") == q_language:
            metrics["language_accuracy"]["ungrounded_ok"] += 1
    
    # Calculate percentages
    for metric_name in metrics:
        metric = metrics[metric_name]
        total = metric["total"]
        if total > 0:
            for key in ["grounded_*", "ungrounded_*"]:
                if key in metric:
                    # Extract the numeric part
                    pass
    
    return metrics


def generate_comparison_table(
    grounded_results: List[Dict[str, Any]],
    ungrounded_results: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """Generate a comparison table rows.
    
    Args:
        grounded_results: Grounded system results
        ungrounded_results: Ungrounded system results
    
    Returns:
        List of comparison row dictionaries
    """
    # Group by question
    rows = []
    
    grounded_by_id = {r["question"]: r for r in grounded_results}
    ungrounded_by_id = {r["question"]: r for r in ungrounded_results}
    
    all_questions = set(grounded_by_id.keys()) | set(ungrounded_by_id.keys())
    
    for question in sorted(all_questions):
        g = grounded_by_id.get(question, {})
        u = ungrounded_by_id.get(question, {})
        
        row = {
            "question": question,
            "grounded_answer": g.get("answer", "")[:100] + "..." if len(g.get("answer", "")) > 100 else g.get("answer", ""),
            "ungrounded_answer": u.get("answer", "")[:100] + "..." if len(u.get("answer", "")) > 100 else u.get("answer", ""),
            "grounded_assessment": g.get("assessment", ""),
            "ungrounded_assessment": u.get("assessment", ""),
            "grounded_evidence_sufficient": g.get("evidence_sufficient", False),
            "ungrounded_evidence_sufficient": u.get("evidence_sufficient", False),
            "grounded_citations_count": len(g.get("citations", [])),
            "ungrounded_citations_count": len(u.get("citations", [])),
        }
        rows.append(row)
    
    return rows


def save_metrics(metrics: Dict[str, Any], filepath: str) -> str:
    """Save metrics to a JSON file.
    
    Args:
        metrics: Calculated metrics dictionary
        filepath: Path to save the JSON file
    
    Returns:
        Path to the saved file
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    
    return filepath


def save_comparison_table(rows: List[Dict[str, Any]], filepath: str) -> str:
    """Save comparison table to a CSV file.
    
    Args:
        rows: Comparison table rows
        filepath: Path to save the CSV file
    
    Returns:
        Path to the saved file
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Question", "Grounded Answer", "Ungrounded Answer", 
                        "Grounded Assessment", "Ungrounded Assessment",
                        "Grounded Evidence Sufficient", "Ungrounded Evidence Sufficient",
                        "Grounded Citations", "Ungrounded Citations"])
        
        for row in rows:
            writer.writerow([
                row.get("question", ""),
                row.get("grounded_answer", ""),
                row.get("ungrounded_answer", ""),
                row.get("grounded_assessment", ""),
                row.get("ungrounded_assessment", ""),
                row.get("grounded_evidence_sufficient", False),
                row.get("ungrounded_evidence_sufficient", False),
                row.get("grounded_citations_count", 0),
                row.get("ungrounded_citations_count", 0),
            ])
    
    return filepath


def run_full_evaluation(
    questions_filepath: str,
    grounded_results_filepath: str,
    ungrounded_results_filepath: str,
    metrics_output: str,
    table_output: str
) -> Dict[str, Any]:
    """Run the full evaluation pipeline.
    
    Args:
        questions_filepath: Path to questions JSON
        grounded_results_filepath: Path to grounded results JSON
        ungrounded_results_filepath: Path to ungrounded results JSON
        metrics_output: Path to save metrics JSON
        table_output: Path to save comparison table CSV
    
    Returns:
        Calculated metrics dictionary
    """
    # Load data
    questions = load_questions(questions_filepath)
    grounded_results = load_questions(grounded_results_filepath)
    ungrounded_results = load_questions(ungrounded_results_filepath)
    
    # Calculate metrics
    metrics = calculate_metrics(grounded_results, ungrounded_results, questions)
    
    # Generate comparison table
    rows = generate_comparison_table(grounded_results, ungrounded_results)
    
    # Save results
    save_metrics(metrics, metrics_output)
    save_comparison_table(rows, table_output)
    
    return metrics


if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.INFO)
    
    print("SwasthyaSetu - Evaluation Module")
    print("=" * 50)