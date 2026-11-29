"""SwasthyaSetu Application Configuration"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Google Gemini API
GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found in environment variables")

# Model configuration
# Must be a model the key can still reach: gemini-1.5-flash was retired and
# now returns 404 "is not found for API version v1beta". Override with the
# GEMINI_MODEL env var if the account gains access to a newer model.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
TEMPERATURE = 0.0  # Deterministic output for factual information

# RAG pipeline configuration
RAG_TOP_K = 5  # Number of document chunks to retrieve
SIMILARITY_THRESHOLD = 0.5  # Minimum similarity score for relevance

# Chunking configuration
CHUNK_SIZE = 500  # Approximately 400-600 tokens
CHUNK_OVERLAP = 50  # Overlap between chunks for context preservation

# Language configuration
SUPPORTED_LANGUAGES = ["English", "Hindi", "Punjabi"]
DEFAULT_LANGUAGE = "English"

# Evidence validation
EVIDENCE_SUFFICIENCY_THRESHOLD = 3  # Minimum number of supporting chunks needed

# Healthcare safety
REFUSAL_MESSAGE = (
    "I couldn't find sufficient verified information in my official health knowledge base "
    "to answer this question reliably. Please consult a qualified healthcare professional."
)

DISCLAIMER_TEXT = (
    "This chatbot provides general public health information and does not replace "
    "professional medical advice."
)

# Document storage
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_PATH", "./chroma_data")