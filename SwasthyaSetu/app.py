#!/usr/bin/env python3
"""SwasthyaSetu - Public Health Awareness Chatbot

A multilingual public health awareness chatbot that answers questions using
ONLY verified information retrieved from official government and WHO documents.
"""

import streamlit as st
import os
from rag.query_processor import process_query
from rag.evidence_validator import EvidenceValidator
from safety.refusal_handler import check_refusal
from safety.medical_disclaimer import get_disclaimer

# Create evidence validator instance
evidence_validator = EvidenceValidator()

def main():
    st.set_page_config(
        page_title="SwasthyaSetu",
        page_icon="🏥",
        layout="centered",
        initial_sidebar_state="expanded",
    )

    # Custom CSS for accessibility and healthcare theme
    st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton button {
        width: 100%;
        margin-top: 0.5rem;
    }
    .stTextInput > div > div > input {
        padding: 1rem;
        font-size: 1rem;
    }
    h1, h2, h3 {
        color: #2c3e50;
    }
    .disclaimer {
        font-size: 0.8rem;
        color: #666;
        margin-top: 1rem;
    }
    .source-citation {
        font-size: 0.75rem;
        color: #555;
        margin-top: 0.25rem;
        display: block;
    }
    </style>
    """, unsafe_allow_html=True)

    # Header area
    st.title("🏥 SwasthyaSetu")
    st.markdown("#### Public Health Awareness Chatbot")
    st.markdown("General public health information based on verified official sources")

    # Language selection
    lang = st.radio(
        "Select language / भाषा / ਪੰਜਾਬੀ ਚੁਣੋ:",
        options=["English", "Hindi", "Punjabi"],
        index=0,
        horizontal=True,
    )

    # Initialize session state for chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Suggested health questions
    st.markdown("#### Suggested questions")
    suggested_questions = [
        "What are the symptoms of malaria?",
        "How to prevent dengue fever?",
        "COVID-19 vaccination guidelines",
        "What is tuberculosis and how does it spread?",
    ]
    for question in suggested_questions:
        if st.button(question, key=f"suggest_{question}", use_container_width=True):
            # Process the suggested question
            with st.spinner("Retrieving information..."):
                answer_result = process_query(question, lang)
            st.session_state.messages.append({"role": "user", "content": question})
            st.session_state.messages.append({"role": "assistant", "content": answer_result["answer"]})
            st.rerun()

    # Chat input
    if prompt := st.chat_input("Ask a health question..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Retrieving verified information..."):
                answer_result = process_query(prompt, lang)
            st.markdown(answer_result["answer"])
            # Display sources
            if answer_result.get("sources"):
                with st.expander("View sources"):
                    for src in answer_result["sources"]:
                        st.markdown(f"- **{src['title']}** — {src['organization']} ({src['publication_date']})")
            # Display evidence status
            if answer_result.get("evidence_status"):
                st.info(f"Evidence status: {answer_result['evidence_status']}")
            # Display disclaimer
            st.markdown(get_disclaimer())

        st.session_state.messages.append({"role": "assistant", "content": answer_result["answer"]})

    # Clear chat button
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


if __name__ == "__main__":
    main()