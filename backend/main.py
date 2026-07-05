"""
main.py
FastAPI application exposing MediMind's REST API:
  POST /extract   -> raw OCR text only
  POST /analyze    -> full pipeline: OCR -> parse -> health score
  GET  /health      -> simple liveness check
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from ocr_service import extract_text_from_image, parse_lab_values
from health_score import compute_health_score

app = FastAPI(title="MediMind API", version="1.0")

# Allow the React frontend (running on a different port) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your frontend's actual origin in production
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/extract")
async def extract_report(file: UploadFile = File(...)):
    """Returns raw OCR text extracted from an uploaded lab report image."""
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload an image file (PNG/JPG).")

    image_bytes = await file.read()
    raw_text = extract_text_from_image(image_bytes)
    return {"raw_text": raw_text}


@app.post("/analyze")
async def analyze_report(file: UploadFile = File(...)):
    """
    Full pipeline: OCR extraction -> structured parsing -> health score.
    This is the main endpoint the frontend will call.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload an image file (PNG/JPG).")

    image_bytes = await file.read()
    raw_text = extract_text_from_image(image_bytes)
    parsed_values = parse_lab_values(raw_text)
    health_result = compute_health_score(parsed_values)

    return {
        "parsed_values": parsed_values,
        "health_score": health_result["score"],
        "risk_flags": health_result["risk_flags"],
        "message": health_result["message"],
    }
