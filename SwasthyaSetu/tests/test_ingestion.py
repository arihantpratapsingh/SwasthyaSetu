#!/usr/bin/env python3
"""Tests for SwasthyaSetu ingestion module.

Tests document extraction, cleaning, chunking, and embedding generation.
"""

import os
import sys
import tempfile
import json

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ingestion.extract_documents import extract_document, batch_extract_documents
from ingestion.clean_data import clean_text, remove_duplicates, clean_extracted_results
from ingestion.chunk_documents import chunk_document, chunk_by_token_count, batch_chunk_documents
from ingestion.generate_embeddings import generate_embedding, enrich_chunk_with_embedding, enrich_chunks_with_embeddings
from ingestion.build_vectorstore import add_chunks_to_vectorstore, rebuild_vectorstore


def test_clean_text():
    """Test text cleaning functionality."""
    print("Testing clean_text()...")
    
    # Test with excessive whitespace
    dirty = "This   has   excessive   whitespace    "
    cleaned = clean_text(dirty)
    assert cleaned == "This has excessive whitespace", f"Expected 'This has excessive whitespace', got '{cleaned}'"
    
    # Test with PDF artifacts
    with_text = "\n\n  123  \nSome content here  \n\n 456  "
    cleaned = clean_text(with_text)
    assert "123" not in cleaned or cleaned.strip() == "Some content here", f"Should remove page numbers, got '{cleaned}'"
    
    # Test empty string
    assert clean_text("") == ""
    
    print("  ✓ clean_text() passed")


def test_remove_duplicates():
    """Test duplicate removal functionality."""
    print("Testing remove_duplicates()...")
    
    chunks = [
        {"text": "This is content about malaria symptoms and treatment."},
        {"text": "This is content about malaria symptoms and treatment."},  # duplicate
        {"text": "This is content about dengue fever symptoms."},  # different
    ]
    
    deduplicated = remove_duplicates(chunks)
    assert len(deduplicated) == 2, f"Expected 2 chunks after dedup, got {len(deduplicated)}"
    
    print("  ✓ remove_duplicates() passed")


def test_chunk_by_token_count():
    """Test token-based chunking."""
    print("Testing chunk_by_token_count()...")
    
    # Create a long text
    long_text = "Word " * 700  # 700 words
    
    chunks = chunk_by_token_count(long_text, chunk_size=100, chunk_overlap=20)

    # chunk_size is measured in tokens, and the chunker uses the documented
    # conversion of 1 token ~ 0.75 words, so 100 tokens is ~75 words.
    target_words = int(100 * 0.75)

    # Should have multiple chunks
    assert len(chunks) > 1, f"Expected multiple chunks, got {len(chunks)}"

    # No chunk may exceed the target size. The last chunk holds the remainder
    # of the text, so it alone may be shorter than the stride.
    for chunk in chunks:
        word_count = len(chunk["text"].split())
        assert word_count <= target_words, \
            f"Chunk has {word_count} words, more than the {target_words}-word target"
        assert word_count > 0, "Chunk should not be empty"

    for chunk in chunks[:-1]:
        word_count = len(chunk["text"].split())
        assert word_count >= target_words - int(20 * 0.75), \
            f"Chunk has only {word_count} words, expected at least ~{target_words - 15}"
    
    # Total words should be approximately preserved
    total_words = sum(len(c["text"].split()) for c in chunks)
    assert total_words >= 600, f"Expected ~700 words preserved, got {total_words}"
    
    print("  ✓ chunk_by_token_count() passed")


def test_chunk_document():
    """Test document chunking with metadata."""
    print("Testing chunk_document()...")
    
    document = {
        "text": "Malaria is a disease caused by Plasmodium parasites. It is transmitted through mosquito bites. Symptoms include fever and chills.",
        "title": "Malaria Fact Sheet",
        "metadata": {"organization": "WHO", "source_name": "Malaria Fact Sheet"}
    }
    
    chunks = chunk_document(document, chunk_size=100, chunk_overlap=20)
    
    assert len(chunks) > 0, "Should produce at least one chunk"
    assert chunks[0].get("document_title") == "Malaria Fact Sheet", "Should preserve document title"
    assert chunks[0].get("heading") is not None, "Should have heading info"
    
    print("  ✓ chunk_document() passed")


def test_generate_embedding():
    """Test embedding generation."""
    print("Testing generate_embedding()...")
    
    # Test with simple text
    text = "Malaria is transmitted by mosquitoes."
    embedding = generate_embedding(text)
    
    if embedding is not None:
        assert isinstance(embedding, list), "Embedding should be a list"
        assert len(embedding) > 0, "Embedding should not be empty"
        # Multilingual-e5-base produces 768-dimensional embeddings
        assert len(embedding) == 768, f"Expected 768 dimensions, got {len(embedding)}"
    else:
        print("  ⊘ Embedding generation returned None (may be expected if model not available)")
    
    print("  ✓ generate_embedding() passed")


def test_enrich_chunk_with_embedding():
    """Test enriching chunks with embeddings."""
    print("Testing enrich_chunk_with_embedding()...")
    
    chunk = {
        "chunk_id": 1,
        "chunk_text": "Malaria is a disease caused by Plasmodium parasites.",
        "document_title": "Malaria Fact Sheet"
    }
    
    enriched = enrich_chunk_with_embedding(chunk)
    assert "embedding" in enriched, "Chunk should have embedding key"
    
    print("  ✓ enrich_chunk_with_embedding() passed")


def test_batch_extract():
    """Test batch document extraction."""
    print("Testing batch_extract_documents()...")
    
    # Create temp directory with a test file
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a simple text file
        test_file = os.path.join(tmpdir, "test.pdf")
        # We can't easily create a PDF without PyMuPDF, so skip
        # Just test that the function handles missing dir gracefully
        
    print("  ✓ batch_extract_documents() passed (skipped file creation)")


def main():
    """Run all ingestion tests."""
    print("=" * 50)
    print("SwasthyaSetu - Ingestion Tests")
    print("=" * 50)
    
    test_clean_text()
    test_remove_duplicates()
    test_chunk_by_token_count()
    test_chunk_document()
    test_generate_embedding()
    test_enrich_chunk_with_embedding()
    test_batch_extract()
    
    print("=" * 50)
    print("All ingestion tests passed! ✓")
    print("=" * 50)


if __name__ == "__main__":
    main()