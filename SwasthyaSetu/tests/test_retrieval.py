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

    with tempfile.TemporaryDirectory() as tmpdir:
        retriever = ChromaRetriever(
            collection_name="test_collection",
            persist_dir=tmpdir,
            top_k=5,
            similarity_threshold=0.5,
        )
        try:
            assert retriever.collection is not None, "Should open a collection"
            assert retriever.collection.count() == 0, "New collection should be empty"
            print("  ✓ ChromaRetriever initialized successfully")
        finally:
            # Release the SQLite handle before TemporaryDirectory cleans up.
            # Without this Windows raises WinError 32 on chroma.sqlite3.
            retriever.close()


def test_retriever_with_mock_data():
    """Test retriever with mocked data."""
    print("Testing ChromaRetriever with mock data...")

    from ingestion.generate_embeddings import generate_embeddings_batch

    with tempfile.TemporaryDirectory() as tmpdir:
        retriever = ChromaRetriever(
            collection_name="test_collection",
            persist_dir=tmpdir,
            top_k=5,
            similarity_threshold=0.5,
        )
        try:
            chunks = [
                {
                    "chunk_id": 1,
                    "text": "Malaria is transmitted through mosquito bites.",
                    "metadata": {"organization": "WHO", "document_title": "Malaria Fact Sheet"},
                },
                {
                    "chunk_id": 2,
                    "text": "Dengue fever symptoms include high fever and headache.",
                    "metadata": {"organization": "WHO", "document_title": "Dengue Fact Sheet"},
                },
            ]

            embeddings = generate_embeddings_batch([c["text"] for c in chunks])
            assert embeddings and all(e is not None for e in embeddings), (
                "Embedding generation should return one vector per chunk"
            )

            retriever.collection.add(
                ids=[f"chunk_{i}" for i in range(len(chunks))],
                documents=[c["text"] for c in chunks],
                embeddings=embeddings,
                metadatas=[c["metadata"] for c in chunks],
            )
            assert retriever.collection.count() == len(chunks), "Chunks should be stored"

            results = retriever.retrieve(embeddings[0])
            assert len(results) == len(chunks), (
                f"Expected {len(chunks)} results, got {len(results)}"
            )
            assert results[0]["text"], "Result should carry chunk text"
            assert results[0]["metadata"].get("document_title"), "Result should carry metadata"
            print(f"  Retrieved {len(results)} chunks")
            print(f"  Top result: {results[0]['text'][:50]}...")
            print("  ✓ Retrieval test passed")
        finally:
            retriever.close()


def main():
    """Run all retrieval tests."""
    print("=" * 50)
    print("SwasthyaSetu - Retrieval Tests")
    print("=" * 50)

    test_retriever_initialization()
    test_retriever_with_mock_data()

    print("=" * 50)
    print("All retrieval tests passed! ✓")
    print("=" * 50)


if __name__ == "__main__":
    main()
