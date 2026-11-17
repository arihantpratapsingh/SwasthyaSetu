#!/usr/bin/env python3
"""Bulk downloader for SwasthyaSetu source documents.

Downloads the verified WHO / MoHFW / NHM documents listed in SOURCES into
data/raw/ with clean, descriptive filenames that the downstream extraction
step (extract_documents.py) understands.

Usage:
    python ingestion/download_sources.py            # download everything
    python ingestion/download_sources.py --force    # re-download existing files
"""

import argparse
import os
import sys

import requests

# (filename, organization, title, url)
SOURCES = [
    # ---------------- India official PDFs ----------------
    (
        "india_vector_borne_disease_fact_sheets.pdf",
        "WHO India / NVBDCP",
        "Fact Sheets on Vector-Borne Diseases in India",
        "https://cdn.who.int/media/docs/default-source/searo/india/health-topic-pdf/vbd-fact-sheets.pdf?sfvrsn=c1908b04_2",
    ),
    (
        "india_dengue_clinical_management_2023.pdf",
        "NCVBDC, MoHFW",
        "National Guidelines for Clinical Management of Dengue Fever 2023",
        "https://ncvbdc.mohfw.gov.in/Doc/National%20Guidelines%20for%20Clinical%20Management%20of%20Dengue%20Fever%202023.pdf",
    ),
    (
        "india_drug_resistant_tb_guidelines.pdf",
        "Central TB Division, MoHFW",
        "National Guidelines for Management of Drug Resistant TB",
        "https://tbcindia.mohfw.gov.in/wp-content/uploads/2025/01/National-Guidelines-for-Management-of-DR-TB_Final.pdf",
    ),
    (
        "india_airborne_infection_tb_guidelines_2026.pdf",
        "Central TB Division, MoHFW",
        "National Guidelines on Prevention and Control of Airborne Infections Including Tuberculosis",
        "https://tbcindia.mohfw.gov.in/wp-content/uploads/2026/03/National-AIC-Guidelines-2026.pdf",
    ),
    (
        "india_immunization_handbook_health_workers.pdf",
        "NHM, MoHFW",
        "Immunization Handbook for Health Workers (English)",
        "https://nhm.gov.in/New_Updates_2018/NHM_Components/Immunization/Guildelines_for_immunization/Immunization_Handbook_for_Health_Workers-English.pdf",
    ),
    (
        "india_immunization_faq_parents.pdf",
        "NHM, MoHFW",
        "Frequently Asked Questions on Immunization for Parents",
        "https://nhm.gov.in/New_Updates_2018/NHM_Components/Immunization/Guildelines_for_immunization/FAQ_on_Immunization_for_Parents-English.pdf",
    ),
    (
        "india_national_vaccine_policy.pdf",
        "MoHFW, Government of India",
        "National Vaccine Policy",
        "https://nhm.gov.in/images/pdf/programmes/immunization/Guidelines/National_Vaccine_Policy.pdf",
    ),
    (
        "india_np_ncd_operational_guidelines_2023_2030.pdf",
        "MoHFW, Government of India",
        "National Programme for Prevention and Control of Non-Communicable Diseases Operational Guidelines 2023-2030",
        "https://www.mohfw-dohfw.gov.in/static/uploads/2025/11/e69c5e28bff4da319ea13d2956def528.pdf",
    ),
    # ---------------- WHO fact sheets (HTML) ----------------
    ("who_malaria.html", "WHO", "Malaria fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/malaria"),
    ("who_dengue.html", "WHO", "Dengue and severe dengue fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue"),
    ("who_tuberculosis.html", "WHO", "Tuberculosis fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/tuberculosis"),
    ("who_diabetes.html", "WHO", "Diabetes fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/diabetes"),
    ("who_hypertension.html", "WHO", "Hypertension fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/hypertension"),
    ("who_maternal_mortality.html", "WHO", "Maternal mortality fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/maternal-mortality"),
    ("who_measles.html", "WHO", "Measles fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/measles"),
    ("who_polio.html", "WHO", "Poliomyelitis fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/poliomyelitis"),
    ("who_diarrhoeal_disease.html", "WHO", "Diarrhoeal disease fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/diarrhoeal-disease"),
    ("who_anaemia.html", "WHO", "Anaemia fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/anaemia"),
    ("who_malnutrition.html", "WHO", "Malnutrition fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/malnutrition"),
    ("who_obesity_overweight.html", "WHO", "Obesity and overweight fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/obesity-and-overweight"),
    ("who_mental_disorders.html", "WHO", "Mental disorders fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/mental-disorders"),
    ("who_snakebite.html", "WHO", "Snakebite envenoming fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/snakebite-envenoming"),
    ("who_hepatitis_b.html", "WHO", "Hepatitis B fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/hepatitis-b"),
    ("who_lymphatic_filariasis.html", "WHO", "Lymphatic filariasis fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/lymphatic-filariasis"),
    ("who_leprosy.html", "WHO", "Leprosy fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/leprosy"),
    ("who_hiv_aids.html", "WHO", "HIV and AIDS fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/hiv-aids"),
    ("who_tetanus.html", "WHO", "Tetanus fact sheet",
     "https://www.who.int/news-room/fact-sheets/detail/tetanus"),
]

HEADERS = {
    # Government / WHO servers reject the default python-requests user agent.
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept": "text/html,application/pdf,application/xhtml+xml,*/*;q=0.8",
}

MIN_BYTES = 5000  # anything smaller is an error page, not a real document


def download(filename, url, dest_dir, force=False):
    filepath = os.path.join(dest_dir, filename)

    if os.path.exists(filepath) and not force:
        size = os.path.getsize(filepath)
        if size >= MIN_BYTES:
            return "skip", size

    try:
        resp = requests.get(url, headers=HEADERS, timeout=90, allow_redirects=True)
        resp.raise_for_status()
    except requests.RequestException as exc:
        return "fail", str(exc)

    if len(resp.content) < MIN_BYTES:
        return "fail", "response too small (%d bytes), likely an error page" % len(resp.content)

    with open(filepath, "wb") as f:
        f.write(resp.content)

    return "ok", len(resp.content)


def main():
    parser = argparse.ArgumentParser(description="Download SwasthyaSetu source documents")
    parser.add_argument("--force", action="store_true", help="re-download files that already exist")
    parser.add_argument(
        "--dest",
        default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "raw"),
        help="destination directory (default: data/raw)",
    )
    args = parser.parse_args()

    os.makedirs(args.dest, exist_ok=True)

    counts = {"ok": 0, "skip": 0, "fail": 0}
    failures = []

    for filename, org, title, url in SOURCES:
        status, info = download(filename, url, args.dest, force=args.force)
        counts[status] += 1

        if status == "ok":
            print("[OK]   %-45s %7.1f KB  (%s)" % (filename, info / 1024.0, org))
        elif status == "skip":
            print("[SKIP] %-45s already present" % filename)
        else:
            print("[FAIL] %-45s %s" % (filename, info))
            failures.append((filename, url, info))

    print("")
    print("Downloaded: %d   Skipped: %d   Failed: %d" % (counts["ok"], counts["skip"], counts["fail"]))
    print("Saved to: %s" % args.dest)

    if failures:
        print("")
        print("Failed downloads:")
        for filename, url, info in failures:
            print("  - %s" % filename)
            print("    %s" % url)
            print("    reason: %s" % info)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
