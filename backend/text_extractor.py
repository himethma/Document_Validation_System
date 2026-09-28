import pymupdf4llm
from docx import Document


def extract_text(file_path: str, filename: str) -> str:
    """
    Extracts structured text from documents.
    PDFs are converted to layout-aware Markdown via PyMuPDF4LLM to preserve 
    hierarchies and tables for the local Gemma model's context window.
    """
    file_ext = filename.lower()
    
    if file_ext.endswith(".pdf"):
        try:
            return pymupdf4llm.to_markdown(file_path).strip()
        except Exception:
            return ""

    if file_ext.endswith(".docx"):
        try:
            doc = Document(file_path)
            return "\n".join([p.text for p in doc.paragraphs]).strip()
        except Exception:
            return ""

    return ""