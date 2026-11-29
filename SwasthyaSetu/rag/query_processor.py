#!/usr/bin/env python3
"""Query processor module for SwasthyaSetu."""

import re
import logging
import chromadb
from typing import List, Dict, Any, Optional

# Set up logging
logger = logging.getLogger(__name__)

# Language detection patterns
HINDI_PATTERNS = [
    re.compile(r'[\u0900-\u097F]'),  # Devanagari
    re.compile(r'[\u0980-\u09FF]'),
]

PUNJABI_PATTERNS = [
    re.compile(r'[\u0A00-\u0A7F]'),  # Gurmukhi
    re.compile(r'[\u0A80-\u0AFF]'),
]

# Import RAG pipeline modules
try:
    from rag.retriever import ChromaRetriever
    from rag.evidence_validator import EvidenceValidator
    from rag.generator import AnswerGenerator
    IMPORTS_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Some RAG modules not available: {e}")
    IMPORTS_AVAILABLE = False

# Global instances (lazy-initialized)
_retriever = None
_validator = None
_generator = None
_embedding_model = None
_embedding_model_failed = False


def get_embedding_model():
    """Load and cache the sentence-transformer used for query embeddings.

    Loading this model takes several seconds. Building it inside
    process_query meant every single question re-read the model weights from
    disk, which is why answers felt like they were buffering.
    """
    global _embedding_model, _embedding_model_failed

    if _embedding_model is not None or _embedding_model_failed:
        return _embedding_model

    try:
        from sentence_transformers import SentenceTransformer

        try:
            _embedding_model = SentenceTransformer(
                "sentence-transformers/multi-qa-distilbert-cos-v1"
            )
        except Exception as primary_error:
            logger.warning(
                "Primary embedding model unavailable (%s); falling back to all-MiniLM-L6-v2",
                primary_error,
            )
            _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

        return _embedding_model
    except Exception as exc:
        logger.error("Could not load any embedding model: %s", exc)
        _embedding_model_failed = True
        return None


def get_retriever():
    """Get or create the ChromaDB retriever instance."""
    global _retriever
    if _retriever is None:
        if IMPORTS_AVAILABLE:
            import os

            # Resolve relative to this file so the path works no matter which
            # directory the app is started from. A hardcoded "SwasthyaSetu/..."
            # path silently picks up a stale nested store when run from inside
            # the project folder.
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            persist_dir = os.getenv(
                "CHROMA_PERSIST_PATH",
                os.path.join(project_root, "chroma_data"),
            )
            if not os.path.isabs(persist_dir):
                persist_dir = os.path.join(project_root, persist_dir)
            _retriever = ChromaRetriever(persist_dir=persist_dir)
        else:
            _retriever = None
    return _retriever


def get_validator():
    """Get or create the Evidence Validator instance."""
    global _validator
    if _validator is None:
        _validator = EvidenceValidator()
    return _validator


def get_generator():
    """Get or create the Answer Generator instance."""
    global _generator
    if _generator is None:
        try:
            from dotenv import load_dotenv
            import os
            env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
            load_dotenv(env_path)
            api_key = os.getenv("GOOGLE_API_KEY")
        except Exception:
            api_key = None
        # Model comes from config/settings.py so there is one place to change it.
        _generator = AnswerGenerator(api_key=api_key)
    return _generator


def detect_language(text: str) -> str:
    """Detect the language of a user's question."""
    hindi_count = 0
    punjabi_count = 0
    english_count = 0

    for pattern in HINDI_PATTERNS:
        matches = len(pattern.findall(text))
        hindi_count += matches

    for pattern in PUNJABI_PATTERNS:
        matches = len(pattern.findall(text))
        punjabi_count += matches

    # Rough English character check (ASCII letters)
    ascii_letters = len(re.findall(r'[a-zA-Z]', text))

    # Simple heuristic
    if hindi_count > punjabi_count and hindi_count > ascii_letters // 2:
        return "Hindi"
    elif punjabi_count > hindi_count and punjabi_count > ascii_letters // 2:
        return "Punjabi"
    elif ascii_letters > hindi_count * 2 and ascii_letters > punjabi_count * 2:
        return "English"
    else:
        return "Mixed"


def preprocess_question(text: str, target_language: str = "English") -> str:
    """Preprocess a user question without changing its meaning."""
    if not text:
        return text

    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)

    # Strip leading/trailing whitespace
    text = text.strip()

    # Remove common chat prefixes that don't change meaning
    prefixes_to_remove = [
        r'^hey\s+',
        r'^hi\s+',
        r'^hello\s+',
        r'^hola\s+',
    ]
    for prefix in prefixes_to_remove:
        text = re.sub(prefix, '', text, flags=re.IGNORECASE)

    return text


def format_question_for_retrieval(question: str, language: str = "auto") -> Dict[str, Any]:
    """Format a question for the RAG pipeline retrieval."""
    if language == "auto":
        language = detect_language(question)

    return {
        "original_question": question,
        "processed_question": preprocess_question(question),
        "language": language,
        "language_detected": detect_language(question) if language == "auto" else language,
    }


def process_query(question: str, language: str = "English") -> Dict[str, Any]:
    """Process a user question through the full RAG pipeline."""
    try:
        # Step 1: Preprocess the question
        processed = preprocess_question(question)

        # Step 2: Detect language (override if user specified)
        detected_lang = detect_language(processed) if language == "auto" else language

        # Step 3: Get the answer generator
        generator = get_generator()

        # Step 4: Get the retriever
        retriever = get_retriever()

        # Step 5: Get the evidence validator
        validator = get_validator()

        # Step 6: Generate embedding for the query
        embedding_model = get_embedding_model()

        if embedding_model is None:
            return {
                "answer": "I'm sorry, I'm having trouble processing your question right now. Please try again.",
                "sources": [],
                "evidence_status": "error",
            }

        # The vector store and embedding model are English, so an Indic question
        # is translated for retrieval only; the answer stays in the asked language.
        retrieval_query = processed
        if detected_lang in ("Hindi", "Punjabi"):
            retrieval_query = generator.translate_to_english(processed)

        query_embedding = embedding_model.encode(retrieval_query).tolist()

        # Step 7: Retrieve relevant chunks
        try:
            retrieved_chunks = retriever.retrieve(query_embedding)
        except Exception as e:
            logger.error(f"Retrieval failed: {e}")
            retrieved_chunks = []

        # Step 8: Validate evidence
        validation_result = validator.validate_evidence(retrieved_chunks, processed)

        # Step 9: Generate answer if evidence is sufficient
        if validation_result.get("evidence_sufficient", False) and validation_result.get("supporting_chunks"):
            # Use top 3+ supporting chunks as evidence
            evidence_chunks = validation_result["supporting_chunks"][:3]

            try:
                # Try to generate answer using Gemini API with timeout
                import threading

                # Threading timeout for Gemini API call (30 second max)
                _generation_failed = False

                def _timeout_func():
                    nonlocal _generation_failed
                    _generation_failed = True

                timer = threading.Timer(30.0, _timeout_func)
                timer.daemon = True
                timer.start()

                try:
                    answer_result = generator.generate_answer(
                        question=processed,
                        evidence_chunks=evidence_chunks,
                        language=detected_lang,
                    )
                    timer.cancel()

                    # If answer generation was successful, return the answer
                    if answer_result.get("generation_successful", False):
                        # Format sources for response
                        sources = []
                        for chunk in evidence_chunks:
                            metadata = chunk.get("metadata", {})
                            sources.append({
                                "title": metadata.get("document_title", "Unknown Source"),
                                "organization": metadata.get("organization", ""),
                                "publication_date": metadata.get("publication_date", ""),
                                "url": metadata.get("original_url", ""),
                            })

                        return {
                            "answer": answer_result.get("answer", "Answer generated"),
                            "sources": sources,
                            "evidence_status": validation_result.get("assessment", "verified"),
                        }
                    else:
                        # Answer generation failed (e.g., no API key, API slow), but evidence exists
                        # Return the evidence status with a note about the limitation
                        sources = []
                        for chunk in evidence_chunks:
                            metadata = chunk.get("metadata", {})
                            sources.append({
                                "title": metadata.get("document_title", "Unknown Source"),
                                "organization": metadata.get("organization", ""),
                                "publication_date": metadata.get("publication_date", ""),
                                "url": metadata.get("original_url", ""),
                            })
                        return {
                            "answer": "I found verified information about this topic in my knowledge base, but I'm currently unable to generate a detailed answer. Please consult a qualified healthcare professional for medical advice.",
                            "sources": sources if 'sources' in locals() else [],
                            "evidence_status": validation_result.get("assessment", "verified"),
                        }
                except Exception as e:
                    timer.cancel()
                    logger.error(f"Generation timed out or failed: {e}")
                    # Generation timed out but evidence exists - return knowledge base message
                    sources = []
                    for chunk in evidence_chunks:
                        metadata = chunk.get("metadata", {})
                        sources.append({
                            "title": metadata.get("document_title", "Unknown Source"),
                            "organization": metadata.get("organization", ""),
                            "publication_date": metadata.get("publication_date", ""),
                            "url": metadata.get("original_url", ""),
                        })
                    return {
                        "answer": "I found verified information about this topic in my knowledge base, but I'm currently unable to generate a detailed answer. Please consult a qualified healthcare professional for medical advice.",
                        "sources": sources if 'sources' in locals() else [],
                        "evidence_status": validation_result.get("assessment", "verified"),
                    }
            except Exception as e:
                logger.error(f"Answer generation failed: {e}")
                # Answer generation failed but evidence exists - return what we have
                sources = []
                for chunk in evidence_chunks:
                    metadata = chunk.get("metadata", {})
                    sources.append({
                        "title": metadata.get("document_title", "Unknown Source"),
                        "organization": metadata.get("organization", ""),
                        "publication_date": metadata.get("publication_date", ""),
                        "url": metadata.get("original_url", ""),
                    })
                return {
                    "answer": "I found verified information about this topic in my knowledge base, but I'm currently unable to generate a detailed answer. Please consult a qualified healthcare professional for medical advice.",
                    "sources": sources if 'sources' in locals() else [],
                    "evidence_status": validation_result.get("assessment", "verified"),
                }
        else:
            # Insufficient evidence - return language-appropriate refusal
            if detected_lang == "Hindi":
                refusal = "मेरा नाम स्वास्थ्य सेतु है। मुझे आपके प्रश्न का उत्तर देने के लिए मेरा आधिकारिक स्वास्थ्य ज्ञान में पर्याप्त verified जानकारी नहीं मिली। कृपया एक योग्य स्वास्थ्य पेशेवर से परामर्श करें."
            elif detected_lang == "Punjabi":
                refusal = "ਮੇरा ਨਾਮ ਸਵਾਸਥ ਸੇਤੂ ਹੈ। ਮੇਰੇ ਜ਼ਬਾਨਗਲੀ ਸਭਕਾਰ ਵਿੱਚ ਤੁਹਾਡੇ ਸਵਾਲ ਦਾ ਉਤਰ ਲਈ ਮੇਰੇ ਅਧਿਕਾਰੀ ਸਿਹਤ gian ਵਿੱਚ ਕੁਪਰ ਮ reliable ਜਾਣਕਾਰੀ ਨਹੀ ਮਿਲੀ। ਕ੍ਰਪਾ ਕਰਕੇ ਕੋਈ ਪੂਰੀਸਲਾਹਤ ਛਤੁਕ ਸ਼ੁਖ਼ੀਵਰ ਸਲਾਹ ਨੂੰ ਲੀਏ।"
            else:
                refusal = "I couldn't find sufficient verified information in my official health knowledge base to answer this question reliably. Please consult a qualified healthcare professional."

            return {
                "answer": refusal,
                "sources": [],
                "evidence_status": validation_result.get("assessment", "insufficient"),
            }

    except Exception as e:
        logger.error(f"Unexpected error in process_query: {e}", exc_info=True)
        return {
            "answer": "I'm sorry, I'm experiencing technical difficulties. Please try again later.",
            "sources": [],
            "evidence_status": "error",
        }