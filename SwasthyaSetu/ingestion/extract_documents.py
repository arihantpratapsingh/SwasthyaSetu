#!/usr/bin/env python3
"""Document extraction module for SwasthyaSetu.

Responsible for extracting text from PDF, HTML, CSV and JSON files.
"""

import os
import json
from typing import List, Dict, Optional, Any
from pathlib import Path

import fitz  # PyMuPDF
from bs4 import BeautifulSoup
import pandas as pd


def extract_pdf_text(filepath: str) -> Dict[str, Any]:
    """Extract text and metadata from a PDF file.
    
    Args:
        filepath: Path to the PDF file
    
    Returns:
        Dictionary with extracted text, page count, and per-page text
    """
    try:
        doc = fitz.open(filepath)
        total_pages = len(doc)
        full_text = ""
        page_texts = []
        
        for page_num in range(total_pages):
            page = doc[page_num]
            text = page.get_text("text")
            page_texts.append({
                "page_number": page_num + 1,  # 1-indexed
                "text": text.strip()
            })
            full_text += text
        
        doc.close()
        
        return {
            "success": True,
            "total_pages": total_pages,
            "full_text": full_text.strip(),
            "page_texts": page_texts,
            "filepath": filepath
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "filepath": filepath
        }


def extract_html_text(filepath: str) -> Dict[str, Any]:
    """Extract text from an HTML file using BeautifulSoup.
    
    Args:
        filepath: Path to the HTML file
    
    Returns:
        Dictionary with extracted text and title
    """
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            soup = BeautifulSoup(f.read(), "html.parser")
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Get title
        title = soup.title.string.strip() if soup.title else "No title"
        
        # Get main text
        full_text = soup.get_text(separator=" ")
        lines = (line.strip() for line in full_text.split("\n"))
        chunks = (phrase.strip() for phrase in lines if phrase)
        full_text = " ".join(chunks)
        
        return {
            "success": True,
            "title": title,
            "full_text": full_text,
            "filepath": filepath
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "filepath": filepath
        }


def extract_csv_text(filepath: str) -> Dict[str, Any]:
    """Extract text from a CSV file.
    
    Args:
        filepath: Path to the CSV file
    
    Returns:
        Dictionary with extracted text and structure
    """
    try:
        df = pd.read_csv(filepath)
        
        # Convert to text representation
        full_text = df.to_string(index=False)
        
        # Also extract column headers and sample rows
        headers = df.columns.tolist()
        
        return {
            "success": True,
            "full_text": full_text,
            "headers": headers,
            "rows": len(df),
            "filepath": filepath
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "filepath": filepath
        }


def extract_json_text(filepath: str) -> Dict[str, Any]:
    """Extract text from a JSON file.
    
    Args:
        filepath: Path to the JSON file
    
    Returns:
        Dictionary with extracted text and structure
    """
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # Convert JSON to readable text
        full_text = json.dumps(data, indent=2, ensure_ascii=False)
        
        return {
            "success": True,
            "full_text": full_text,
            "filepath": filepath
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "filepath": filepath
        }


def extract_document(filepath: str) -> Dict[str, Any]:
    """Extract text from a document based on its file type.
    
    Args:
        filepath: Path to the document file
    
    Returns:
        Dictionary with extracted text and metadata
    """
    ext = Path(filepath).suffix.lower()
    
    if ext == ".pdf":
        return extract_pdf_text(filepath)
    elif ext in [".html", ".htm"]:
        return extract_html_text(filepath)
    elif ext == ".csv":
        return extract_csv_text(filepath)
    elif ext in [".json"]:
        return extract_json_text(filepath)
    else:
        return {
            "success": False,
            "error": f"Unsupported file type: {ext}",
            "filepath": filepath
        }


def batch_extract_documents(directory: str) -> List[Dict]:
    """Extract text from all supported documents in a directory.
    
    Args:
        directory: Path to directory containing documents
    
    Returns:
        List of extraction results
    """
    results = []
    directory = Path(directory)
    
    if not directory.exists():
        print(f"Directory not found: {directory}")
        return results
    
    for filepath in directory.rglob("*"):
        if filepath.is_file():
            ext = filepath.suffix.lower()
            if ext in [".pdf", ".html", ".htm", ".csv", ".json"]:
                result = extract_document(str(filepath))
                results.append(result)
                if result["success"]:
                    print(f"Extracted: {filepath.name}")
                else:
                    print(f"Failed: {filepath.name} - {result.get('error', 'unknown error')}")
    
    return results