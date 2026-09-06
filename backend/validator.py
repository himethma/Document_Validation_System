import os
import re
import json
import ollama
from pydantic import BaseModel
from typing import List, Literal
from dotenv import load_dotenv

from text_extractor import extract_text

load_dotenv()

# Initialize Ollama Client (default port: 11434)
client = ollama.Client(host=os.getenv("OLLAMA_HOST", "http://localhost:11434"))
MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3.2:3b")


# Structured JSON schema definition for Ollama response output
class ValidationResponse(BaseModel):
    predicted_category: str
    confidence: int
    structure_score: int
    content_score: int
    decision: Literal["ACCEPT", "REJECT"]
    reason: str
    missing_sections: List[str]
    is_spam_or_irrelevant: bool


REFERENCE_DIR = "references"
TEMPLATE_FILENAME_PATTERN = re.compile(r"^(.+)_Template\.(pdf|docx)$", re.IGNORECASE)

REFERENCE_FILES = {}
_reference_cache = {}


def discover_references():
    """Scan references/ and build the category -> filename map from filenames."""
    REFERENCE_FILES.clear()

    if not os.path.isdir(REFERENCE_DIR):
        print(f"[reference] WARNING: reference directory not found: {REFERENCE_DIR}")
        return

    for filename in sorted(os.listdir(REFERENCE_DIR)):
        match = TEMPLATE_FILENAME_PATTERN.match(filename)
        if not match:
            continue
        category = match.group(1)
        REFERENCE_FILES[category] = filename


def load_references():
    """Discover template files, then extract + cache their text once at startup."""
    discover_references()
    _reference_cache.clear()

    for category, filename in REFERENCE_FILES.items():
        path = os.path.join(REFERENCE_DIR, filename)
        text = extract_text(path, filename.lower())
        if text:
            _reference_cache[category] = text
            print(f"[reference] Loaded {category} reference ({filename}): {len(text)} chars")
        else:
            print(f"[reference] WARNING: could not extract text for {category} ({filename})")

    loaded = ", ".join(sorted(_reference_cache.keys())) or "none"
    print(f"[reference] {len(_reference_cache)} template(s) ready: {loaded}")


def get_reference_text(category: str) -> str:
    return _reference_cache.get(category, "")


def is_supported(category: str) -> bool:
    return category in _reference_cache


def supported_categories():
    """Categories that currently have a loaded reference template."""
    return sorted(_reference_cache.keys())


def validate_document(selected_category: str, extracted_text: str):
    if not is_supported(selected_category):
        return {
            "predicted_category": "N/A",
            "confidence": 0,
            "structure_score": 0,
            "content_score": 0,
            "decision": "NOT_SUPPORTED",
            "reason": (
                f"The '{selected_category}' category is not supported yet. "
                f"Reference-based comparison is currently available for: "
                f"{', '.join(supported_categories())}."
            ),
            "missing_sections": [],
            "is_spam_or_irrelevant": False,
        }

    reference_text = get_reference_text(selected_category)

    if not reference_text:
        return {
            "predicted_category": "N/A",
            "confidence": 0,
            "structure_score": 0,
            "content_score": 0,
            "decision": "REJECT",
            "reason": (
                f"No reference document is loaded for '{selected_category}'. "
                f"Please contact the administrator."
            ),
            "missing_sections": [],
            "is_spam_or_irrelevant": False,
        }

    # Context window truncated to 6000 chars to fit 8GB RAM performance limits
    prompt = f"""
You are a strict document Quality-Assurance auditor. Evaluate the USER'S UPLOADED DOCUMENT against the REFERENCE TEMPLATE.

REFERENCE {selected_category} TEMPLATE:
{reference_text[:6000]}

USER'S UPLOADED DOCUMENT:
{extracted_text[:6000]}

INSTRUCTIONS:
1. Check if the user document is an unfilled template or generic placeholder (e.g., "[Insert...]", "TODO", empty tables). If yes, return decision = REJECT, is_spam_or_irrelevant = true, confidence = 0.
2. Determine actual document type (predicted_category).
3. Compute structure_score (0-100) based on present required sections.
4. Compute content_score (0-100) based on section quality.
5. Compute confidence = round((structure_score * 0.5) + (content_score * 0.5)).
6. Decision MUST be "ACCEPT" if confidence >= 75, else "REJECT".

Return pure JSON conforming strictly to the schema structure.
"""

    try:
        response = client.chat(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            format=ValidationResponse.model_json_schema(),
            options={"temperature": 0},
        )

        result = json.loads(response.message.content)

        if result.get("decision") not in ("ACCEPT", "REJECT"):
            result["decision"] = "REJECT"

        return result

    except Exception as e:
        print(f"[ollama error] Document validation failed: {e}")
        return {
            "predicted_category": "Error",
            "confidence": 0,
            "structure_score": 0,
            "content_score": 0,
            "decision": "REJECT",
            "reason": f"Ollama execution error: {str(e)}",
            "missing_sections": [],
            "is_spam_or_irrelevant": False,
        }
