#!/usr/bin/env python3
"""Document chunking module for SwasthyaSetu.

Responsible for splitting documents into meaningful chunks with
preserved headings and contextual relationships.
"""

import re
from typing import List, Dict, Any, Optional


def split_by_sentences(text: str) -> List[str]:
    """Split text into sentences.
    
    Args:
        text: Text to split
    
    Returns:
        List of sentences
    """
    # Simple sentence splitting - handle common abbreviations
    sentences = re.split(r'(?<=[.!?])\s+', text)
    # Filter out empty strings
    sentences = [s.strip() for s in sentences if s.strip()]
    return sentences


def split_by_paragraphs(text: str) -> List[str]:
    """Split text into paragraphs.
    
    Args:
        text: Text to split
    
    Returns:
        List of paragraphs
    """
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    return paragraphs


def split_by_headings(text: str) -> List[Dict[str, Any]]:
    """Split text by document headings, preserving heading context.
    
    Looks for common heading patterns (ALL CAPS, numbered, H1-H6 style).
    
    Args:
        text: Text to split by headings
    
    Returns:
        List of dictionaries with 'heading' and 'content' keys
    """
    # Pattern for headings: ALL CAPS, or lines starting with #
    heading_pattern = re.compile(
        r'^(#{1,6})\s+(.+)$|'  # Markdown H1-H6
        r'^(=[A-Za-z0-9\s]+$)|'  # Setext-style underline
        r'^([A-Z][A-Z\s]{10,})$|'  # ALL CAPS
        r'^(\d+\.\s+.+)$',  # Numbered
        re.MULTILINE
    )
    
    parts = []
    current_heading = None
    current_content = []
    
    for line in text.split("\n"):
        match = heading_pattern.match(line)
        if match:
            # Save previous section
            if current_content:
                parts.append({
                    "heading": current_heading or "Introduction",
                    "content": " ".join(current_content)
                })
            current_heading = line.strip()
            current_content = []
        else:
            current_content.append(line)
    
    # Save last section
    if current_content:
        parts.append({
            "heading": current_heading or "Introduction",
            "content": " ".join(current_content)
        })
    
    return parts


def chunk_by_token_count(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50
) -> List[Dict[str, Any]]:
    """Split text into chunks of approximately chunk_size tokens.
    
    Uses a rough token estimate of 1 token ≈ 0.75 words for English.
    
    Args:
        text: Text to chunk
        chunk_size: Target chunk size in tokens
        chunk_overlap: Number of tokens to overlap between chunks
    
    Returns:
        List of chunk dictionaries with 'text', 'chunk_id', and 'char_start' keys
    """
    # Rough word-to-token conversion
    words_per_token = 0.75
    target_words = int(chunk_size * words_per_token)
    overlap_words = int(chunk_overlap * words_per_token)
    
    # Split into words
    words = text.split()
    
    if len(words) <= target_words:
        # Text is small enough for one chunk
        return [{
            "chunk_id": 1,
            "text": " ".join(words),
            "char_start": 0,
            "char_end": len(text),
            "token_count": max(1, len(words) / words_per_token)
        }]
    
    chunks = []
    chunk_index = 0
    start = 0
    
    while start < len(words):
        end = min(start + target_words, len(words))
        chunk_words = words[start:end]
        chunk_index += 1
        
        chunk_text = " ".join(chunk_words)
        
        chunks.append({
            "chunk_id": chunk_index,
            "text": chunk_text,
            "char_start": sum(len(w) + 1 for w in words[:start]),
            "char_end": sum(len(w) + 1 for w in words[:end]),
            "token_count": max(1, len(chunk_words) / words_per_token)
        })
        
        # Move start forward with overlap
        start = end - overlap_words
        if start < 0:
            start = 0
        if end >= len(words):
            break
    
    return chunks


def chunk_document(
    document: Dict[str, Any],
    chunk_size: int = 500,
    chunk_overlap: int = 50
) -> List[Dict[str, Any]]:
    """Chunk a document into smaller pieces for embedding.
    
    Preserves document headings and contextual relationships.
    
    Args:
        document: Document dictionary with 'text', 'title', 'metadata' keys
        chunk_size: Target chunk size in tokens
        chunk_overlap: Number of tokens to overlap between chunks
    
    Returns:
        List of chunk dictionaries
    """
    text = document.get("text", "")
    title = document.get("title", "Unknown")
    metadata = document.get("metadata", {})
    
    if not text.strip():
        return []
    
    # First, try to split by headings to preserve context
    heading_sections = split_by_headings(text)
    
    all_chunks = []
    chunk_counter = 0
    
    for section in heading_sections:
        heading = section.get("heading", "Section")
        content = section.get("content", "")
        
        if not content.strip():
            continue
        
        # Combine heading with content for context
        full_section_text = f"{heading}: {content}"
        
        # Chunk by token count
        sections_chunks = chunk_by_token_count(
            full_section_text,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        
        for chunk in sections_chunks:
            chunk_counter += 1
            
            # Enrich chunk with metadata
            enriched_chunk = {
                "chunk_id": chunk_counter,
                "document_title": title,
                "chunk_text": chunk["text"],
                "heading": heading,
                "char_start": chunk["char_start"],
                "char_end": chunk["char_end"],
                "token_count": chunk["token_count"],
                "metadata": metadata  # Preserve source metadata
            }
            all_chunks.append(enriched_chunk)
    
    # If no headings were found, fall back to simple token-based chunking
    if not all_chunks:
        simple_chunks = chunk_by_token_count(text, chunk_size, chunk_overlap)
        for chunk in simple_chunks:
            chunk_counter += 1
            enriched_chunk = {
                "chunk_id": chunk_counter,
                "document_title": title,
                "chunk_text": chunk["text"],
                "heading": "Main content",
                "char_start": chunk["char_start"],
                "char_end": chunk["char_end"],
                "token_count": chunk["token_count"],
                "metadata": metadata
            }
            all_chunks.append(enriched_chunk)
    
    return all_chunks


def batch_chunk_documents(
    documents: List[Dict[str, Any]],
    chunk_size: int = 500,
    chunk_overlap: int = 50
) -> List[Dict[str, Any]]:
    """Chunk multiple documents.
    
    Args:
        documents: List of document dictionaries
        chunk_size: Target chunk size in tokens
        chunk_overlap: Number of tokens to overlap between chunks
    
    Returns:
        List of all chunks from all documents
    """
    all_chunks = []
    for i, doc in enumerate(documents):
        chunks = chunk_document(doc, chunk_size, chunk_overlap)
        print(f"Document {i+1}: {len(chunks)} chunks generated")
        all_chunks.extend(chunks)
    
    return all_chunks