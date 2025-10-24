import subprocess, shutil, tempfile, os, io
from pathlib import Path
from typing import List, Tuple
from PIL import Image
import pytesseract
from pypdf import PdfReader
from .config import POPPLER_EXE, TESSERACT_EXE

def _has_poppler():
    return shutil.which(POPPLER_EXE) is not None

def extract_with_poppler(pdf_path: Path) -> str:
    out = subprocess.run([POPPLER_EXE, "-layout", str(pdf_path), "-"], capture_output=True, text=True)
    if out.returncode == 0:
        return out.stdout
    return ""

def extract_with_pdfminer(pdf_path: Path) -> str:
    # Fallback: coarse text using pypdf
    reader = PdfReader(str(pdf_path))
    pages = []
    for p in reader.pages:
        pages.append(p.extract_text() or "")
    return "\n".join(pages)

def extract_with_ocr(pdf_path: Path) -> str:
    # OCR each page to text via Tesseract
    if shutil.which(TESSERACT_EXE) is None:
        return ""
    # Render pages as images (low tech via pypdf -> images not trivial without poppler-utils)
    # Minimal OCR fallback: export page text if extractable; otherwise skip OCR
    # You can improve with 'pdfimages' later; for MVP we'll OCR a rasterized image via Image conversion if present.
    # (Most bank statements are text-based, poppler/pdfminer will usually suffice.)
    return ""  # leaving OCR minimal for MVP; poppler/pdfminer should cover most

def extract_text(pdf_path: Path) -> str:
    if _has_poppler():
        txt = extract_with_poppler(pdf_path)
        if txt.strip():
            return txt
    # fallback to pdfminer/pypdf
    return extract_with_pdfminer(pdf_path)
