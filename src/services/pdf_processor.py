# src/services/pdf_processor.py
import PyPDF2
import re
from typing import List, Dict
from src.config import settings

SECTION_KEYWORDS = [
    "abstract", "introduction", "method", "related work",
    "experiment", "result", "conclusion", "reference", "background"
]

def extract_text_with_sections(pdf_path: str) -> List[Dict]:
    with open(pdf_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        pages = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            pages.append({"page": i+1, "text": text})

    chunks = []
    current_section = "Unknown"
    current_text = ""
    current_page = 1

    for page in pages:
        lines = page["text"].split("\n")
        page_num = page["page"]

        for line in lines:
            line_lower = line.lower().strip()
            if any(k in line_lower for k in SECTION_KEYWORDS):
                if current_text.strip():
                    chunks.append({
                        "text": current_text.strip(),
                        "section": current_section,
                        "page": current_page
                    })
                current_section = line.strip()
                current_text = ""
                current_page = page_num
            else:
                current_text += " " + line

    if current_text.strip():
        chunks.append({
            "text": current_text.strip(),
            "section": current_section,
            "page": current_page
        })

    return chunks

def chunk_text(text: str) -> List[str]:
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + settings.CHUNK_SIZE])
        chunks.append(chunk)
        i += settings.CHUNK_SIZE - settings.CHUNK_OVERLAP
    return chunks