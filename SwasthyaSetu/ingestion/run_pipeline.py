#!/usr/bin/env python3
"""End-to-end ingestion driver for SwasthyaSetu.

The individual ingestion modules expose functions but have no __main__ block,
and their data shapes don't line up (extraction emits 'full_text', chunking
expects 'text'). This script runs the whole chain:

    extract -> clean -> chunk -> embed -> build vector store

Usage:
    python ingestion/run_pipeline.py
    python ingestion/run_pipeline.py --raw-dir data/raw --persist-dir chroma_data
"""

import argparse
import os
import sys
import time

# Make sibling modules importable when run as a file
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from extract_documents import batch_extract_documents
from clean_data import clean_extracted_results
from chunk_documents import batch_chunk_documents
from generate_embeddings import enrich_chunks_with_embeddings
from build_vectorstore import rebuild_vectorstore

# filename -> (organization, human title, source url)
SOURCE_INFO = {
    "india_vector_borne_disease_fact_sheets.pdf": (
        "WHO India / NVBDCP",
        "Fact Sheets on Vector-Borne Diseases in India",
        "https://cdn.who.int/media/docs/default-source/searo/india/health-topic-pdf/vbd-fact-sheets.pdf",
    ),
    "india_dengue_clinical_management_2023.pdf": (
        "NCVBDC, MoHFW",
        "National Guidelines for Clinical Management of Dengue Fever 2023",
        "https://ncvbdc.mohfw.gov.in/Doc/National%20Guidelines%20for%20Clinical%20Management%20of%20Dengue%20Fever%202023.pdf",
    ),
    "india_drug_resistant_tb_guidelines.pdf": (
        "Central TB Division, MoHFW",
        "National Guidelines for Management of Drug Resistant TB",
        "https://tbcindia.mohfw.gov.in/guidelines/",
    ),
    "india_airborne_infection_tb_guidelines_2026.pdf": (
        "Central TB Division, MoHFW",
        "National Guidelines on Prevention and Control of Airborne Infections Including Tuberculosis",
        "https://tbcindia.mohfw.gov.in/guidelines/",
    ),
    "india_immunization_handbook_health_workers.pdf": (
        "NHM, MoHFW",
        "Immunization Handbook for Health Workers",
        "https://nhm.gov.in/index1.php?lang=1&level=3&lid=378&sublinkid=944",
    ),
    "india_immunization_faq_parents.pdf": (
        "NHM, MoHFW",
        "Frequently Asked Questions on Immunization for Parents",
        "https://nhm.gov.in/index1.php?lang=1&level=3&lid=378&sublinkid=944",
    ),
    "india_national_vaccine_policy.pdf": (
        "MoHFW, Government of India",
        "National Vaccine Policy",
        "https://nhm.gov.in/images/pdf/programmes/immunization/Guidelines/National_Vaccine_Policy.pdf",
    ),
    "india_np_ncd_operational_guidelines_2023_2030.pdf": (
        "MoHFW, Government of India",
        "National Programme for Prevention and Control of Non-Communicable Diseases Operational Guidelines 2023-2030",
        "https://www.mohfw-dohfw.gov.in/",
    ),
    "malaria_fact_sheet.html": (
        "WHO",
        "Malaria Fact Sheet",
        "https://www.who.int/news-room/fact-sheets/detail/malaria",
    ),
}

TOPIC_NAMES = {
    "who_malaria.html": "Malaria",
    "who_dengue.html": "Dengue and severe dengue",
    "who_tuberculosis.html": "Tuberculosis",
    "who_diabetes.html": "Diabetes",
    "who_hypertension.html": "Hypertension",
    "who_maternal_mortality.html": "Maternal mortality",
    "who_measles.html": "Measles",
    "who_polio.html": "Poliomyelitis",
    "who_diarrhoeal_disease.html": "Diarrhoeal disease",
    "who_anaemia.html": "Anaemia",
    "who_malnutrition.html": "Malnutrition",
    "who_obesity_overweight.html": "Obesity and overweight",
    "who_mental_disorders.html": "Mental disorders",
    "who_snakebite.html": "Snakebite envenoming",
    "who_hepatitis_b.html": "Hepatitis B",
    "who_lymphatic_filariasis.html": "Lymphatic filariasis",
    "who_leprosy.html": "Leprosy",
    "who_hiv_aids.html": "HIV and AIDS",
    "who_tetanus.html": "Tetanus",
}


def title_for(filename):
    if filename in TOPIC_NAMES:
        return TOPIC_NAMES[filename]
    if filename in SOURCE_INFO:
        return SOURCE_INFO[filename][1]
    return os.path.splitext(filename)[0].replace("_", " ").title()


def org_and_url_for(filename):
    if filename in SOURCE_INFO:
        return SOURCE_INFO[filename][0], SOURCE_INFO[filename][2]
    if filename.startswith("who_"):
        slug = filename[len("who_"):].replace(".html", "").replace("_", "-")
        return "WHO", "https://www.who.int/news-room/fact-sheets/detail/" + slug
    return "Official health source", ""


def main():
    parser = argparse.ArgumentParser(description="Run the full SwasthyaSetu ingestion pipeline")
    parser.add_argument("--raw-dir", default="data/raw", help="directory of source documents")
    parser.add_argument("--persist-dir", default="chroma_data", help="ChromaDB persist directory")
    parser.add_argument("--collection", default="swasthya_setu", help="ChromaDB collection name")
    parser.add_argument("--chunk-size", type=int, default=500)
    parser.add_argument("--chunk-overlap", type=int, default=50)
    args = parser.parse_args()

    started = time.time()

    # ---- 1. Extract ----------------------------------------------------
    print("[1/5] Extracting text from %s" % args.raw_dir)
    results = batch_extract_documents(args.raw_dir)
    successes = [r for r in results if r.get("success")]
    print("      extracted %d/%d documents" % (len(successes), len(results)))

    if not successes:
        print("No documents were extracted - aborting.")
        return 1

    # ---- 2. Clean ------------------------------------------------------
    print("[2/5] Cleaning text")
    cleaned = clean_extracted_results(results)

    # ---- 3. Chunk ------------------------------------------------------
    print("[3/5] Chunking")
    documents = []
    for result in cleaned:
        if not result.get("success"):
            continue
        text = result.get("full_text") or ""
        if not text.strip():
            continue

        filepath = result.get("filepath", "")
        filename = os.path.basename(filepath)
        org, url = org_and_url_for(filename)

        documents.append({
            "text": text,
            "title": title_for(filename),
            "metadata": {
                "source_name": filename,
                "organization": org,
                "original_url": url,
                "publication_date": "",
                "retrieval_date": time.strftime("%Y-%m-%d"),
            },
        })

    chunks = batch_chunk_documents(
        documents,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
    )
    print("      %d chunks from %d documents" % (len(chunks), len(documents)))

    if not chunks:
        print("No chunks produced - aborting.")
        return 1

    # ---- 4. Embed ------------------------------------------------------
    print("[4/5] Generating embeddings (this is the slow step)")
    chunks = enrich_chunks_with_embeddings(chunks)
    with_embeddings = [c for c in chunks if c.get("embedding") is not None]
    print("      %d/%d chunks embedded" % (len(with_embeddings), len(chunks)))

    if not with_embeddings:
        print("No embeddings generated - aborting.")
        return 1

    # ---- 5. Build vector store ----------------------------------------
    print("[5/5] Writing to ChromaDB at %s" % args.persist_dir)
    collection = rebuild_vectorstore(
        chunks=with_embeddings,
        collection_name=args.collection,
        persist_dir=args.persist_dir,
    )

    if collection is None:
        print("Failed to build vector store.")
        return 1

    total = collection.count()
    elapsed = time.time() - started
    print("")
    print("Done in %.1fs" % elapsed)
    print("Collection '%s' now holds %d chunks" % (args.collection, total))
    return 0 if total > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
