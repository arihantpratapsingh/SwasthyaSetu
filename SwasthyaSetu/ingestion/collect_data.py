#!/usr/bin/env python3
"""Data collection module for SwasthyaSetu.

Responsible for collecting official documents from verified sources.
"""

import os
import json
import datetime
import requests
from typing import List, Dict, Optional

# Official sources for public health data
OFFICIAL_SOURCES = [
    {
        "name": "WHO Disease Outbreak News",
        "base_url": "https://www.who.int/emergencies/disease-outbreak-news",
        "type": "html",
        "description": "WHO daily disease outbreak news"
    },
    {
        "name": "WHO Health Topics",
        "base_url": "https://www.who.int/health-topics",
        "type": "html",
        "description": "WHO health topics index"
    },
    {
        "name": "Ministry of Health and Family Welfare",
        "base_url": "https://mohfw.gov.in",
        "type": "html",
        "description": "Government of India Ministry of Health"
    },
    {
        "name": "National Health Mission",
        "base_url": "https://nhm.gov.in",
        "type": "html",
        "description": "National Health Mission India"
    },
    {
        "name": "Data.gov.in",
        "base_url": "https://data.gov.in",
        "type": "csv_json",
        "description": "Indian government open data portal"
    }
]


def download_document(url: str, dest_dir: str, filename: Optional[str] = None) -> Optional[str]:
    """Download a document from a URL and save it to the destination directory.
    
    Args:
        url: The URL to download from
        dest_dir: Directory to save the document to
        filename: Optional filename; if not provided, derived from URL
    
    Returns:
        Path to the downloaded file, or None if download failed
    """
    os.makedirs(dest_dir, exist_ok=True)
    
    if filename is None:
        # Derive filename from URL
        from urllib.parse import urlparse
        parsed = urlparse(url)
        filename = os.path.basename(parsed.path) or "document"
    
    filepath = os.path.join(dest_dir, filename)
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        with open(filepath, "wb") as f:
            f.write(response.content)
        
        return filepath
    except requests.RequestException as e:
        print(f"Failed to download from {url}: {e}")
        return None


def collect_source_metadata(
    source_name: str,
    document_type: str,
    url: str,
    organization: str,
    retrieval_date: Optional[str] = None
) -> Dict:
    """Create metadata record for a collected source.
    
    Args:
        source_name: Name of the source/document
        document_type: Type of document (pdf, html, csv, json)
        url: Original source URL
        organization: Issuing organization
        retrieval_date: Date when document was retrieved (defaults to now)
    
    Returns:
        Metadata dictionary
    """
    if retrieval_date is None:
        retrieval_date = datetime.datetime.now().strftime("%Y-%m-%d")
    
    return {
        "source_name": source_name,
        "document_type": document_type,
        "original_url": url,
        "organization": organization,
        "retrieval_date": retrieval_date,
        "version": "initial"
    }


def save_metadata(metadata: Dict, dest_dir: str) -> str:
    """Save source metadata to a JSON file.
    
    Args:
        metadata: Metadata dictionary to save
        dest_dir: Directory to save the metadata file to
    
    Returns:
        Path to the saved metadata file
    """
    os.makedirs(dest_dir, exist_ok=True)
    
    # Create filename from source name
    safe_name = metadata["source_name"].replace(" ", "_").replace("/", "_")
    metadata_path = os.path.join(dest_dir, f"{safe_name}_metadata.json")
    
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    return metadata_path


def collect_all_sources(raw_data_dir: str = "data/raw") -> List[Dict]:
    """Collect metadata for all official sources.
    
    This function documents the available official sources and their metadata.
    Actual document downloading may require additional implementation depending
    on source accessibility and licensing.
    
    Returns:
        List of metadata dictionaries for all documented sources
    """
    metadata_records = []
    
    for source in OFFICIAL_SOURCES:
        metadata = collect_source_metadata(
            source_name=source["name"],
            document_type=source["type"],
            url=source["base_url"],
            organization=source["name"]
        )
        metadata_path = save_metadata(metadata, raw_data_dir)
        metadata_records.append(metadata)
        print(f"Documented source: {source['name']} -> {metadata_path}")
    
    return metadata_records


if __name__ == "__main__":
    print("SwasthyaSetu - Data Collection Module")
    print("=" * 50)
    records = collect_all_sources()
    print(f"\nCollected metadata for {len(records)} sources")
    for record in records:
        print(f"  - {record['source_name']}: {record['original_url']}")