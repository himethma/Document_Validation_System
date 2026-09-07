import os
import re
from typing import List, Literal
import ollama
from pydantic import BaseModel, Field
from text_extractor import extract_text

# ---------------------------------------------------------------------------
# Pydantic Schemas for Strict JSON Output
# ---------------------------------------------------------------------------
class SectionAudit(BaseModel):
    section_name: str = Field(description="The exact name of the section from the reference template.")
    status: Literal["ACCEPT", "INCOMPLETE", "MISSING"] = Field(description="The evaluation status of the section.")
    score: int = Field(description="Content quality score for this section from 0 to 100.")
    missing_details: str = Field(description="Specific, actionable feedback on what is missing or needs improvement.")

class ValidationResult(BaseModel):
    predicted_category: str = Field(description="Your genuine best guess at the document's real type.")
    overall_decision: Literal["ACCEPT", "REJECT"] = Field(description="Final binary decision on the document.")
    confidence_score: int = Field(description="Overall confidence in the decision from 0 to 100.")
    structure_score: int = Field(description="Score based strictly on the presence of required sections (0-100).")
    content_score: int = Field(description="Average quality score of the present sections (0-100).")
    summary_reason: str = Field(description="One-sentence summary of overall quality and the reason for the decision.")
    sections_audit: List[SectionAudit] = Field(description="Detailed, section-by-section gap analysis.")

# ---------------------------------------------------------------------------
# Reference Document Caching
# ---------------------------------------------------------------------------
REFERENCE_DIR = "references"
TEMPLATE_FILENAME_PATTERN = re.compile(r"^(.+)_Template\.(pdf|docx)$", re.IGNORECASE)
REFERENCE_FILES = {}
_reference_cache = {}

def discover_references():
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
    discover_references()
    _reference_cache.clear()
    for category, filename in REFERENCE_FILES.items():
        path = os.path.join(REFERENCE_DIR, filename)
        text = extract_text(path, filename.lower())
        if text:
            _reference_cache[category] = text
            print(f"[reference] Loaded {category} reference ({filename})")

def get_reference_text(category: str) -> str:
    return _reference_cache.get(category, "")

def is_supported(category: str) -> bool:
    return category in _reference_cache

def supported_categories():
    return sorted(_reference_cache.keys())

# ---------------------------------------------------------------------------
# Validation Engine (Local Gemma)
# ---------------------------------------------------------------------------
LOCAL_MODEL = "gemma2:2b"

def validate_document(selected_category: str, extracted_text: str):
    if not is_supported(selected_category):
        return {
            "predicted_category": "N/A",
            "overall_decision": "REJECT",
            "confidence_score": 0,
            "structure_score": 0,
            "content_score": 0,
            "summary_reason": f"The '{selected_category}' category is not supported yet.",
            "sections_audit": []
        }

    reference_text = get_reference_text(selected_category)

    prompt = f"""You are a strict QA auditor for software engineering documentation.
Compare the USER DOCUMENT against the REQUIRED REFERENCE TEMPLATE for a {selected_category}.

REFERENCE TEMPLATE ({selected_category}):
{reference_text[:12000]}

USER SUBMISSION:
{extracted_text[:12000]}

CRITICAL SCORING INSTRUCTIONS:
1. SCORING IS MANDATORY. You MUST assign a realistic integer between 1 and 100 for `confidence_score`, `structure_score`, and `content_score`.
2. For each SectionAudit, you MUST calculate and assign a `score` between 1 and 100.
3. DO NOT output 0 for any score unless the document is literally completely blank. Evaluate the quality of the text and assign a logical number (e.g., 85, 40, 95).
4. Return the results strictly adhering to the JSON schema.
"""

    try:
        response = ollama.chat(
            model=LOCAL_MODEL,
            messages=[{'role': 'user', 'content': prompt}],
            format=ValidationResult.model_json_schema(),
            options={
                'temperature': 0.1,
                'seed': 42,
                'num_thread': 8
            }
        )
        
        result_obj = ValidationResult.model_validate_json(response['message']['content'])
        return result_obj.model_dump()

    except Exception as exc:
        print(f"[Local Inference Error]: {exc}")
        return {
            "predicted_category": "N/A",
            "overall_decision": "REJECT",
            "confidence_score": 0,
            "structure_score": 0,
            "content_score": 0,
            "summary_reason": "Validation failed due to local inference timeout or error.",
            "sections_audit": []
        }