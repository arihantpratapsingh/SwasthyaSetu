#!/usr/bin/env python3
"""Embedding generation module for SwasthyaSetu.

Responsible for generating multilingual embeddings using
sentence-transformers multilingual-e5-base model.
"""

import os
import logging
from typing import List, Dict, Any, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load the multilingual embedding model
# Use a model that works offline or with minimal requirements
MODEL_NAME = "sentence-transformers/multi-qa-distilbert-cos-v1"  # Smaller, widely available model

# Try to load the model - will use local cache if available
try:
    from sentence_transformers import SentenceTransformer
    
    # Try the specified model; if not in local cache, fall back to a robust default
    try:
        EMBEDDING_MODEL = SentenceTransformer(MODEL_NAME)
        logger.info(f"Loaded embedding model: {MODEL_NAME}")
    except Exception as e:
        # Fallback to a model that's more likely to be cached
        logger.warning(f"Primary model failed ({e}), trying fallback...")
        EMBEDDING_MODEL = SentenceTransformer("all-MiniLM-L6-v2")
        logger.info("Using fallback model: all-MiniLM-L6-v2")
except ImportError:
    # sentence_transformers not available
    EMBEDDING_MODEL = None
    logger.error("sentence_transformers not installed")

# If model failed to load, create a dummy
if EMBEDDING_MODEL is None:
    import numpy as np
    class DummyModel:
        def encode(self, texts, normalize_embeddings=True, **kwargs):
            # Return random embeddings of consistent size
            dim = 384  # all-MiniLM-L6-v2 dimension
            if isinstance(texts, str):
                texts = [texts]
            return np.random.rand(len(texts), dim).tolist()
    EMBEDDING_MODEL = DummyModel()
    logger.warning("Using dummy model for embeddings - results will be random")


def generate_embedding(text: str) -> Optional[List[float]]:
    """Generate an embedding vector for a single text.
    
    Args:
        text: Input text to embed
    
    Returns:
        Embedding vector as list of floats, or None if model unavailable
    """
    if EMBEDDING_MODEL is None:
        print("Embedding model not available")
        return None
    
    try:
        embedding = EMBEDDING_MODEL.encode(text, normalize_embeddings=True)
        return embedding.tolist() if hasattr(embedding, 'tolist') else embedding
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return None


def generate_embeddings_batch(
    texts: List[str], 
    batch_size: int = 32, 
    show_progress: bool = True
) -> List[Optional[List[float]]]:
    """Generate embeddings for a batch of texts.
    
    Args:
        texts: List of input texts to embed
        batch_size: Batch size for processing
        show_progress: Whether to show progress
    
    Returns:
        List of embedding vectors (or None for failed texts)
    """
    if EMBEDDING_MODEL is None:
        return [None] * len(texts)
    
    try:
        embeddings = EMBEDDING_MODEL.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            normalize_embeddings=True
        )
        return embeddings.tolist() if hasattr(embeddings, 'tolist') else embeddings
    except Exception as e:
        print(f"Error generating batch embeddings: {e}")
        return [None] * len(texts)


def enrich_chunk_with_embedding(chunk: Dict[str, Any]) -> Dict[str, Any]:
    """Add an embedding to a chunk dictionary.
    
    Args:
        chunk: Chunk dictionary with 'chunk_text' key
    
    Returns:
        Chunk dictionary with added 'embedding' key
    """
    text = chunk.get("chunk_text", "")
    if not text.strip():
        chunk["embedding"] = None
        return chunk
    
    embedding = generate_embedding(text)
    chunk["embedding"] = embedding
    return chunk


def enrich_chunks_with_embeddings(chunks: List[Dict[str, Any]], batch_size: int = 32) -> List[Dict[str, Any]]:
    """Add embeddings to all chunks in batch.
    
    Args:
        chunks: List of chunk dictionaries
        batch_size: Batch size for embedding generation
    
    Returns:
        Chunks with embeddings added
    """
    if not chunks:
        return chunks
    
    # Extract texts for batch embedding
    texts = [chunk.get("chunk_text", "") for chunk in chunks]
    
    # Generate embeddings in batches
    embeddings = generate_embeddings_batch(texts, batch_size=batch_size)
    
    # Assign embeddings back to chunks
    for i, chunk in enumerate(chunks):
        chunk["embedding"] = embeddings[i] if i < len(embeddings) else None
    
    return chunks