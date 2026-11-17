#!/usr/bin/env python3
"""Vector store building module for SwasthyaSetu.

Responsible for storing embeddings in ChromaDB alongside source metadata.
"""

import sys
import os
import chromadb
import uuid

# Import embedding generator - use the same package context
try:
    from generate_embeddings import generate_embedding
except ModuleNotFoundError:
    # Fallback: try importing from parent package
    sys.path.insert(0, os.path.dirname(__file__))
    from generate_embeddings import generate_embedding


def get_chroma_client(persist_dir: Optional[str] = None):
    """Initialize or get ChromaDB client.
    
    Args:
        persist_dir: Directory to persist the vector store. 
                     If None, uses default or creates temporary.
    
    Returns:
        ChromaDB client instance
    """
    if persist_dir is None:
        persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_data")
    
    os.makedirs(persist_dir, exist_ok=True)
    
    client = chromadb.PersistentClient(path=persist_dir)
    return client


def create_collection(
    client,
    collection_name: str = "swasthya_setu",
    metadata: Optional[Dict] = None
):
    """Create a ChromaDB collection.
    
    Args:
        client: ChromaDB client
        collection_name: Name of the collection
        metadata: Optional collection metadata
    
    Returns:
        ChromaDB collection object
    """
    try:
        coll = client.get_or_create_collection(
            name=collection_name,
            metadata=metadata or {"description": "SwasthyaSetu health knowledge base"}
        )
        return coll
    except Exception as e:
        print(f"Error creating collection: {e}")
        return None


def prepare_chroma_documents(
    chunks: List[Dict[str, Any]]
) -> Dict[str, List]:
    """Prepare chunks for ChromaDB storage.
    
    Extracts the data needed for ChromaDB addition:
    - IDs
    - Documents (text content)
    - Embeddings
    - Metadatas (source information)
    
    Args:
        chunks: List of chunk dictionaries with embeddings and metadata
    
    Returns:
        Dictionary with 'ids', 'documents', 'embeddings', 'metadatas' lists
    """
    ids = []
    documents = []
    embeddings = []
    metadatas = []
    
    for chunk in chunks:
        chunk_id = str(uuid.uuid4())
        
        # Chunk text as the document
        doc_text = chunk.get("chunk_text", "")
        if not doc_text.strip():
            continue
        
        ids.append(chunk_id)
        documents.append(doc_text)
        
        # Embedding
        embedding = chunk.get("embedding")
        if embedding is not None:
            embeddings.append(embedding)
        else:
            # Generate embedding if not present
            print(f"Generating embedding for chunk {chunk_id}")
            embedding = generate_embedding(doc_text)
            if embedding is not None:
                embeddings.append(embedding)
            else:
                # Skip chunks without embeddings
                continue
        
        # Metadata - source information
        metadata = {
            "chunk_id": chunk.get("chunk_id"),
            "document_title": chunk.get("document_title", "Unknown"),
            "heading": chunk.get("heading", ""),
            "chunk_id_num": chunk.get("chunk_id"),
        }
        
        # Add source metadata if available
        chunk_metadata = chunk.get("metadata", {})
        if chunk_metadata:
            # Include key source metadata fields
            source_fields = ["source_name", "organization", "original_url", 
                           "retrieval_date", "publication_date"]
            for field in source_fields:
                if field in chunk_metadata:
                    metadata[field] = chunk_metadata[field]
        
        metadatas.append(metadata)
    
    return {
        "ids": ids,
        "documents": documents,
        "embeddings": embeddings,
        "metadatas": metadatas
    }


def add_chunks_to_vectorstore(
    chunks: List[Dict[str, Any]],
    collection_name: str = "swasthya_setu",
    persist_dir: Optional[str] = None
) -> Optional[Any]:
    """Add document chunks to ChromaDB vector store.
    
    Args:
        chunks: List of chunk dictionaries with text and embeddings
        collection_name: Name of the ChromaDB collection
        persist_dir: Directory to persist the vector store
    
    Returns:
        ChromaDB collection object, or None on failure
    """
    client = get_chroma_client(persist_dir)
    collection = create_collection(client, collection_name)
    
    if collection is None:
        return None
    
    # Prepare data for ChromaDB
    chroma_data = prepare_chroma_documents(chunks)
    
    if not chroma_data["ids"]:
        print("No chunks to add to vector store")
        return collection
    
    try:
        collection.add(
            ids=chroma_data["ids"],
            documents=chroma_data["documents"],
            embeddings=chroma_data["embeddings"],
            metadatas=chroma_data["metadatas"]
        )
        print(f"Added {len(chroma_data['ids'])} chunks to collection '{collection_name}'")
        return collection
    except Exception as e:
        print(f"Error adding chunks to vector store: {e}")
        return collection


def rebuild_vectorstore(
    chunks: List[Dict[str, Any]],
    collection_name: str = "swasthya_setu",
    persist_dir: Optional[str] = None
) -> Optional[Any]:
    """Rebuild the vector store from chunks (clear and re-add).
    
    Args:
        chunks: List of chunk dictionaries
        collection_name: Name of the ChromaDB collection
        persist_dir: Directory to persist the vector store
    
    Returns:
        ChromaDB collection object
    """
    client = get_chroma_client(persist_dir)
    
    # Delete existing collection
    try:
        client.delete_collection(name=collection_name)
        print(f"Deleted existing collection '{collection_name}'")
    except Exception as e:
        print(f"Could not delete collection: {e}")
    
    # Create new collection and add chunks
    collection = create_collection(client, collection_name)
    collection = add_chunks_to_vectorstore(chunks, collection_name, persist_dir)
    
    return collection