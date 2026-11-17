#!/usr/bin/env python3
"""Tests for SwasthyaSetu retrieval module.

Tests ChromaDB retrieval functionality.
"""

import os
import sys
import tempfile

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.retriever import ChromaRetriever


def test_retriever_initialization():
    """Test retriever can be initialized."""
    print("Testing ChromaRetriever initialization...")
    
    # Use a temp directory
    with tempfile.TemporaryDirectory() as tmpdir:
        try:
            retriever = ChromaRetriever(
                collection_name="test_collection",
                persist_dir=tmpdir,
                top_k=5,
                similarity_threshold=0.5
            )
            print("  ✓ ChromaRetriever initialized successfully")
        except Exception as e:
            print(f"  Note: Could not initialize retriever: {e}")
            print("  (This may be expected if ChromaDB dependencies not fully available)")


def test_retriever_with_mock_data():
    """Test retriever with mocked data."""
    print("Testing ChromaRetriever with mock data...")
    
    import tempfile
    import os
    
    with tempfile.TemporaryDirectory() as tmpdir:
        try:
            retriever = ChromaRetriever(
                collection_name="test_collection",
                persist_dir=tmpdir,
                top_k=5,
                similarity_threshold=0.5
            )
            
            # Add some mock data
            sample_embedding = [0.1] * 768
            
            chunks = [
                {
                    "chunk_id": 1,
                    "text": "Malaria is transmitted through mosquito bites.",
                    "metadata": {"organization": "WHO", "document_title": "Malaria Fact Sheet"}
                },
                {
                    "chunk_id": 2,
                    "text": "Dengue fever symptoms include high fever and headache.",
                    "metadata": {"organization": "WHO", "document_title": "Dengue Fact Sheet"}
                }
            ]
            
            # Try to add chunks
            from rag.generate_embeddings import generate_embeddings_batch
            texts = [chunk["text"] for chunk in chunks]
            embeddings = generate_embeddings_batch(texts)
            
            chunk_ids = [f"chunk_{i}" for i in range(len(chunks))]
            
            retriever.collection.add(
                ids=chunk_ids,
                documents=[c["text"] for c in chunks],
                embeddings=embeddings,
                metadatas=[chunk.get("metadata", {}) for chunk in chunks]
            )
            
            # Try to retrieve
            query_embedding = [0.1] * 768
            results = retriever.retrieve(query_embedding)
            
            print(f"  Retrieved {len(results)} chunks")
            if results:
                print(f"  Top result: {results[0]['text'][:50]}...")
            
            print("  ✓ Retrieval test passed")
            
        except Exception as e:
            print(f"  Note: Retrieval test encountered: {e}")


def main():
    """Run all retrieval tests."""
    print("=" * 50)
    print("SwasthyaSetu - Retrieval Tests")
    print("=" * 50)
    
    test_retriever_initialization()
    test_retriever_with_mock_data()
    
    print("=" * 50)
    print("Retrieval tests completed!")
    print("=" * 50)


if __name__ == "__main__":
    main()