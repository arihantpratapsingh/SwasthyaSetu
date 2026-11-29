#!/usr/bin/env python3
"""Data cleaning module for SwasthyaSetu.

Responsible for cleaning extracted text and removing duplicate content.
"""

import re
from typing import List, Dict, Any, Set


def clean_text(text: str) -> str:
    """Clean and normalize extracted text.
    
    Steps:
    1. Remove excessive whitespace
    2. Normalize unicode characters
    3. Remove page headers/footers patterns
    4. Fix common OCR errors where applicable
    
    Args:
        text: Raw extracted text
    
    Returns:
        Cleaned and normalized text
    """
    if not text:
        return text

    # Remove common PDF artifact patterns *before* collapsing whitespace.
    # Collapsing first turns a page number on its own line into an inline
    # number that can no longer be recognised ("1 2 3 text 4 5 6").
    # Page numbers / roman numerals alone on a line.
    text = re.sub(r'^[ \t]*(?:-?\s?\d{1,4}\s?-?|iv|vi{0,3}|ix|xi{0,3})[ \t]*$', '', text, flags=re.IGNORECASE | re.MULTILINE)

    # Repeated running headers such as "Page 3 of 20".
    text = re.sub(r'^[ \t]*page\s+\d+(\s+of\s+\d+)?[ \t]*$', '', text, flags=re.IGNORECASE | re.MULTILINE)

    # Remove excessive whitespace (multiple spaces, tabs → single space)
    text = re.sub(r'\s+', ' ', text)
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    # Remove excessive dots (....)
    text = re.sub(r'\.{3,}', '', text)
    
    # Remove single characters surrounded by spaces (common OCR artifacts)
    text = re.sub(r'\s+[a-zA-Z]\s+', ' ', text)
    
    # Normalize multiple spaces again after cleanup
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text


def remove_duplicates(
    chunks: List[Dict[str, Any]],
    similarity_threshold: float = 0.8
) -> List[Dict[str, Any]]:
    """Remove duplicate or near-duplicate chunks.
    
    Uses simple text similarity based on shared words.
    
    Args:
        chunks: List of chunk dictionaries with 'text' key
        similarity_threshold: Threshold for considering chunks duplicates
    
    Returns:
        Deduplicated list of chunks
    """
    if not chunks:
        return chunks
    
    # Simple dedup: compare chunks by their normalized text
    seen_texts: Set[str] = set()
    deduplicated = []
    
    for chunk in chunks:
        cleaned = clean_text(chunk["text"])
        # Create a simple hash-like key from the first 50 words
        words = cleaned.split()[:50]
        key = " ".join(words).lower()
        
        if key not in seen_texts:
            seen_texts.add(key)
            deduplicated.append(chunk)
    
    return deduplicated


def clean_chunk_text(chunk: Dict[str, Any]) -> Dict[str, Any]:
    """Clean the text within a chunk document.
    
    Args:
        chunk: Chunk dictionary with 'text' key
    
    Returns:
        Cleaned chunk dictionary
    """
    if chunk.get("success") and "text" in chunk:
        chunk["text"] = clean_text(chunk["text"])
    return chunk


def clean_extracted_results(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Clean all extracted document results.
    
    Args:
        results: List of extraction results
    
    Returns:
        List of cleaned results
    """
    cleaned = []
    for result in results:
        if result.get("success"):
            # Clean the full text
            if "full_text" in result:
                result["full_text"] = clean_text(result["full_text"])
            
            # Clean page texts
            if "page_texts" in result:
                for page in result["page_texts"]:
                    page["text"] = clean_text(page["text"])
            
            cleaned.append(result)
        else:
            # Keep failed results as-is
            cleaned.append(result)
    
    return cleaned