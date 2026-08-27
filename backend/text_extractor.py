import pymupdf4llm
from docx import Document

def extract_text(file_path: str, filename: str) -> str:
    # 1. Handle PDFs using layout-aware Markdown extraction
    if filename.endswith(".pdf"):
        try:
            # Converts the entire PDF into a single Markdown string preserving tables/headings
            md_text = pymupdf4llm.to_markdown(file_path)
            return md_text.strip()
        except Exception as e:
            print(f"[PDF Extraction Error]: {e}")
            return ""

    # 2. Handle Word Documents
    if filename.endswith(".docx"):
        try:
            doc = Document(file_path)
            return "\n".join([p.text for p in doc.paragraphs]).strip()
        except Exception as e:
            print(f"[DOCX Extraction Error]: {e}")
            return ""

    return ""