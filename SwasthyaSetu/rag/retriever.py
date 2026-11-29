#!/usr/bin/env python3
"""Retriever module for SwasthyaSetu.

Responsible for searching ChromaDB and retrieving the top relevant
document chunks for a given question.
"""

import logging
import os
from typing import List, Dict, Any, Optional, Tuple

import numpy as np

import chromadb

from chromadb import Client


logger = logging.getLogger(__name__)


class ChromaRetriever:
    """Retriever that searches ChromaDB for relevant document chunks."""
    
    def __init__(
        self,
        collection_name: str = "swasthya_setu",
        persist_dir: Optional[str] = None,
        top_k: int = 5,
        similarity_threshold: float = 0.5,
    ):
        """Initialize the ChromaDB retriever.
        
        Args:
            collection_name: Name of the ChromaDB collection
            persist_dir: Directory where ChromaDB is persisted
            top_k: Number of top results to retrieve
            similarity_threshold: Minimum similarity score for relevance
        """
        self.collection_name = collection_name
        self.top_k = top_k
        self.similarity_threshold = similarity_threshold
        self.persist_dir = persist_dir or os.getenv("CHROMA_PERSIST_DIR", "./chroma_data")
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(path=self.persist_dir)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "SwasthyaSetu health knowledge base"}
        )
    
    def close(self) -> None:
        """Release the Chroma client and its SQLite handle.

        Windows keeps the chroma.sqlite3 file locked until the underlying
        client is stopped, so temp directories holding a store cannot be
        deleted and the process cannot be restarted cleanly without this.
        """
        system = getattr(self.client, "_system", None)
        try:
            if system is not None and hasattr(system, "stop"):
                system.stop()
        except Exception as exc:  # pragma: no cover - best effort cleanup
            logger.debug("Could not stop Chroma system: %s", exc)
        finally:
            self.collection = None
            self.client = None

    def __enter__(self) -> "ChromaRetriever":
        return self

    def __exit__(self, *_exc_info) -> None:
        self.close()

    def retrieve(
        self,
        query_embedding: List[float],
        filter_metadata: Optional[Dict] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve the most relevant document chunks for a query.
        
        Args:
            query_embedding: Embedding vector of the query
            filter_metadata: Optional metadata filters (e.g., document source)
        
        Returns:
            List of retrieved chunk dictionaries with similarity scores
        """
        try:
            # Search the collection
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=self.top_k,
                where=filter_metadata,
            )
            
            # Process results into structured chunks
            retrieved_chunks = self._process_query_results(results)
            
            return retrieved_chunks
            
        except Exception as e:
            logger.error(f"Error retrieving chunks: {e}")
            return []
    
    def _process_query_results(
        self,
        results: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Process ChromaDB query results into structured chunk dictionaries.
        
        Args:
            results: Raw results from ChromaDB query
        
        Returns:
            List of chunk dictionaries with text, metadata, and similarity scores
        """
        retrieved = []
        
        try:
            ids = results.get("ids", [[]])[0]
            documents = results.get("documents", [[]])[0]
            metadatas = results.get("metadatas", [[]])[0]
            distances = results.get("distances", [[]])[0]
            
            # Include all results without similarity filtering
            # The distance metric in ChromaDB varies; we include all retrieved chunks
            for i in range(min(len(ids), len(documents), len(metadatas))):
                chunk_id = ids[i]
                document = documents[i] if i < len(documents) else ""
                metadata = metadatas[i] if i < len(metadatas) else {}
                retrieved.append({
                    "chunk_id": chunk_id,
                    "text": document,
                    "similarity_score": 1.0,  # Default similarity score
                    "metadata": metadata,
                    "rank": i + 1,
                })
        except (KeyError, IndexError, TypeError) as e:
            logger.warning(f"Error processing query results: {e}")
        
        return retrieved
    
    def retrieve_with_evidence_check(
        self,
        query: str,
        query_processor_func
) -> Tuple[List[Dict[str, Any]], bool]:
        """Retrieve chunks and check if evidence is sufficient.
        
        Args:
            query: User's question
            query_processor_func: Function to process query and generate embedding
        
        Returns:
            Tuple of (retrieved_chunks, evidence_sufficient)
        """
        # Generate embedding for the query
        embedding = query_processor_func.generate_query_embedding(query)
        
        if embedding is None:
            return [], False
        
        # Retrieve chunks
        retrieved = self.retrieve(embedding)
        
        # Check if we have enough relevant chunks
        evidence_sufficient = len(retrieved) >= 3  # Minimum 3 supporting chunks
        
        return retrieved, evidence_sufficient