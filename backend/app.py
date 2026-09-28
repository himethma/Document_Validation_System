import os
import shutil
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware

from text_extractor import extract_text
from validator import validate_document, load_references, supported_categories


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Cache reference templates in memory during server startup."""
    load_references()
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/supported-categories")
async def get_supported_categories():
    """Returns a list of document categories that have an active reference template."""
    return {"supported_categories": supported_categories()}


@app.post("/validate-document")
async def validate_uploaded_document(
    category: str = Form(...),
    file: UploadFile = File(...),
):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    extracted_text = extract_text(file_path, file.filename)

    if not extracted_text:
        return {
            "predicted_category": "N/A",
            "overall_decision": "REJECT",
            "confidence_score": 0,
            "structure_score": 0,
            "content_score": 0,
            "summary_reason": "No extractable text found. File may be empty, image-based, corrupted, or password-protected.",
            "sections_audit": []
        }

    return validate_document(category, extracted_text)