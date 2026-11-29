#!/usr/bin/env python3
"""Answer generation module for SwasthyaSetu.

Responsible for generating answers using Gemini API with
source-constrained generation (only using retrieved evidence).
"""

import os
import json
import logging
import threading
from typing import List, Dict, Any, Optional

import google.generativeai as genai

logger = logging.getLogger(__name__)

# Hindi and Punjabi refusal messages (simple, non-medical)
ENGLISH_REFUSAL_PREFIX = "i couldn't find sufficient verified information"

HINDI_REFUSAL = "मेरा नाम स्वास्थ्य सेतु है। मुझे आपके प्रश्न का उत्तर देने के लिए मेरा आधिकारिक स्वास्थ्य ज्ञान में पर्याप्त verified जानकारी नहीं मिली। कृपया एक योग्य स्वास्थ्य पेशेवर से परामर्श करें."
PUNJABI_REFUSAL = "ਮੇਰਾ ਨਾਮ ਸਵਾਸਥ ਸੇਤੂ ਹੈ। ਮੇਰੇ ਜ਼ਬਾਨਗਲੀ ਸਭਕਾਰ ਵਿੱਚ ਤੁਹਾਡੇ ਸਵਾਲ ਦਾ ਉਤਰ ਲਈ ਮੇਰੇ ਅਧਿਕਾਰੀ ਸਿਹਤ gian ਵਿੱਚ ਕੁਪਰ ਮ reliable ਜਾਣਕਾਰੀ ਨਹੀ ਮਿਲੀ। ਕ੍ਰਪਾ ਕਰਕੇ ਕੋਈ ਪੂਰੀਸਲਾਹਤ ਛਤੁਕ ਸ਼ੁਖ਼ੀਵਰ ਸਲਾਹ ਨੂੰ ਲੀਏ."


def _default_model_name() -> str:
    """Read the configured model, falling back to a currently available one.

    Imported lazily so this module can be used without GOOGLE_API_KEY set
    (the tests construct AnswerGenerator directly).
    """
    try:
        from config.settings import GEMINI_MODEL

        return GEMINI_MODEL
    except Exception:
        return "gemini-3.5-flash-lite"


class AnswerGenerator:
    """Generator that creates answers using Gemini API with evidence constraints."""

    def __init__(self, api_key: str = None, model_name: str = None):
        """Initialize the answer generator.

        Args:
            api_key: Google Gemini API key
            model_name: Gemini model to use (defaults to config.settings.GEMINI_MODEL)
        """
        model_name = model_name or _default_model_name()
        if api_key:
            genai.configure(api_key=api_key)

        self.model_name = model_name
        self.model = genai.GenerativeModel(model_name)

    def generate_answer(
        self,
        question: str,
        evidence_chunks: List[Dict[str, Any]],
        language: str = "English",
    ) -> Dict[str, Any]:
        """Generate an answer using Gemini API with evidence constraints.

        The key principle: only use the provided evidence chunks.
        Never rely on the model's pretrained knowledge.

        Args:
            question: User's question
            evidence_chunks: List of retrieved and validated evidence chunks
            language: User's language for the answer

        Returns:
            Dictionary with generated answer and citation information
        """
        # Prepare the evidence text
        evidence_text = self._prepare_evidence_text(evidence_chunks)

        # Prepare the prompt with evidence constraints
        prompt = self._build_prompt(question, evidence_text, language)

        # Generate answer with timeout (threading-based, works on Windows and Unix)
        generation_result = {"success": False, "answer": "", "exception": None}

        def timeout_func():
            generation_result["exception"] = TimeoutError(
                "Gemini API call timed out after 20 seconds"
            )
            generation_result["success"] = False

        timer = threading.Timer(20.0, timeout_func)
        timer.daemon = True
        timer.start()

        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.0,  # Deterministic for factual info
                    max_output_tokens=1024,
                ),
                # Hard network deadline so a stalled API call can't hang forever
                request_options={"timeout": 25},
            )
            timer.cancel()

            if generation_result["exception"] is None:
                answer = response.text if response else ""

                # The prompt asks for the refusal in the user's language, but the
                # model sometimes returns the English sentence verbatim. Never
                # answer a Hindi or Punjabi question with an English refusal.
                if language != "English" and answer.strip().lower().startswith(
                    ENGLISH_REFUSAL_PREFIX
                ):
                    answer = self._get_refusal_response(question, language)

                # Extract citations from the answer
                citations = self._extract_citations(answer, evidence_chunks)

                return {
                    "answer": answer,
                    "citations": citations,
                    "evidence_used": len(evidence_chunks),
                    "generation_successful": True,
                }
        except TimeoutError as e:
            generation_result["exception"] = e
        except Exception as e:
            logger.error(f"Error generating answer: {e}")
            generation_result["exception"] = e

        timer.cancel()

        # Return refusal response when generation fails
        return {
            "answer": self._get_refusal_response(question, language),
            "citations": [],
            "evidence_used": 0,
            "generation_successful": False,
        }

    def translate_to_english(self, text: str) -> str:
        """Translate a question into English for retrieval.

        The knowledge base is written in English and the embedding model
        (multi-qa-distilbert-cos-v1) is English-only, so a Hindi or Punjabi
        question retrieves unrelated chunks. Translating only the *query* keeps
        retrieval accurate while the answer is still generated in the user's
        language.

        Returns the original text unchanged if translation fails, so a broken
        API call degrades to the previous behaviour instead of an error.
        """
        if not text or not text.strip():
            return text

        prompt = (
            "Translate this public health question into English. "
            "Reply with the translation only - no quotes, no explanation.\n\n"
            f"{text}"
        )
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.0,
                    max_output_tokens=200,
                ),
                request_options={"timeout": 15},
            )
            translated = (response.text or "").strip().strip('"').strip()
            if not translated:
                return text
            logger.info("Translated retrieval query: %r -> %r", text, translated)
            return translated
        except Exception as exc:
            logger.warning("Could not translate the query for retrieval: %s", exc)
            return text

    def _prepare_evidence_text(
        self,
        evidence_chunks: List[Dict[str, Any]],
    ) -> str:
        """Prepare evidence text from retrieved chunks for the prompt.

        Args:
            evidence_chunks: List of retrieved and validated evidence chunks

        Returns:
            Formatted evidence text string
        """
        if not evidence_chunks:
            return "No verified evidence available."

        evidence_parts = []
        for i, chunk in enumerate(evidence_chunks, 1):
            text = chunk.get("text", "")
            source = chunk.get("metadata", {})
            title = source.get("document_title", f"Source {i}")
            url = source.get("original_url", "")

            # Include source attribution in the evidence
            evidence_part = f"[{i}] {title}"
            if url:
                evidence_part += f" ({url})"
            evidence_part += f": {text}"
            evidence_parts.append(evidence_part)

        return "\n\n".join(evidence_parts)

    def _build_prompt(
        self,
        question: str,
        evidence_text: str,
        language: str,
    ) -> str:
        """Build the constrained generation prompt.

        The prompt enforces that answers must come from the provided evidence
        only, and refuses to answer if evidence is insufficient.

        Args:
            question: User's question
            evidence_text: Formatted evidence from retrieved chunks
            language: User's language

        Returns:
            Constructed prompt string
        """
        language_instructions = {
            "English": "Answer in English.",
            "Hindi": "उत्तर हिंदी में दें। (Answer in Hindi.)",
            "Punjabi": "ਪੰਜਾਬੀ ਵਿੱਚ ਜਵਾਬ ਦਿਓ। (Answer in Punjabi.)",
        }

        lang_instruction = language_instructions.get(
            language, language_instructions["English"]
        )

        prompt = f"""{lang_instruction}

You are SwasthyaSetu, a public health awareness chatbot.
Your core principle is: **No verified evidence = No generated medical answer.**

IMPORTANT RULES:
1. Answer ONLY using the provided official evidence below.
2. Never rely on your pretrained knowledge or training data.
3. If the evidence is insufficient or does not support a claim,
   clearly state that and provide a refusal.
4. Never invent medical information, symptoms, vaccination schedules,
   or treatment recommendations.
5. Never prescribe medicines or dosages.
6. Never diagnose a user based on symptoms.
7. Clearly distinguish general health education from personal medical advice.
8. Include source citations for all medical claims using the format
   [Source: Document Title].
9. If evidence is insufficient, use this exact refusal:
   "I couldn't find sufficient verified information in my official health
    knowledge base to answer this question reliably. Please consult a
    qualified healthcare professional."

QUESTION: {question}

OFFICIAL EVIDENCE (use this as your ONLY source for the answer):
{evidence_text}

ANSWER:
"""

        return prompt

    def _extract_citations(
        self,
        answer: str,
        evidence_chunks: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Extract and validate citations from the generated answer.

        Args:
            answer: The generated answer text
            evidence_chunks: The evidence chunks used for generation

        Returns:
            List of citation dictionaries with validated information
        """
        citations = []

        if not answer or not evidence_chunks:
            return citations

        # For each evidence chunk, create a citation
        for i, chunk in enumerate(evidence_chunks, 1):
            metadata = chunk.get("metadata", {})
            citation = {
                "source_number": i,
                "title": metadata.get("document_title", f"Source {i}"),
                "organization": metadata.get("organization", ""),
                "publication_date": metadata.get("publication_date", ""),
                "url": metadata.get("original_url", ""),
                "page_number": metadata.get("page_number", ""),
                "supporting_text": chunk.get("text", "")[:200],  # First 200 chars
            }
            citations.append(citation)

        return citations

    def _get_refusal_response(
        self,
        question: str,
        language: str,
    ) -> str:
        """Generate a refusal response when evidence is insufficient.

        Args:
            question: The original question
            language: User's language

        Returns:
            Refusal message in the user's language
        """
        # Use language-appropriate refusal message
        if language == "Hindi":
            return HINDI_REFUSAL
        elif language == "Punjabi":
            return PUNJABI_REFUSAL
        else:
            return "I couldn't find sufficient verified information in my official health knowledge base to answer this question reliably. Please consult a qualified healthcare professional."