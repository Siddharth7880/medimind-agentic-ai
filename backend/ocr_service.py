"""
ocr_service.py
Handles OCR extraction from lab report images and parses raw text
into structured medical values using regex-based pattern matching.
"""

import re
import pytesseract
from PIL import Image
import io


def extract_text_from_image(image_bytes: bytes) -> str:
    """
    Runs Tesseract OCR on an uploaded image and returns raw extracted text.
    """
    image = Image.open(io.BytesIO(image_bytes))

    # Convert to grayscale — improves OCR accuracy on scanned documents
    image = image.convert("L")

    raw_text = pytesseract.image_to_string(image)
    return raw_text


# Each entry: (display name, regex pattern to find "<label> <number>"), unit, normal range
LAB_VALUE_PATTERNS = {
    "hemoglobin": {
        "regex": r"h(?:a)?emoglobin\s*[:\-]?\s*(\d+\.?\d*)",
        "unit": "g/dL",
        "normal_range": (13.0, 17.0),
    },
    "glucose": {
        "regex": r"glucose\s*(?:\(fasting\))?\s*[:\-]?\s*(\d+\.?\d*)",
        "unit": "mg/dL",
        "normal_range": (70.0, 100.0),
    },
    "wbc_count": {
        "regex": r"(?:wbc|white blood cell)\s*(?:count)?\s*[:\-]?\s*(\d+\.?\d*)",
        "unit": "x10^3/uL",
        "normal_range": (4.0, 11.0),
    },
    "platelet_count": {
        "regex": r"platelet\s*(?:count)?\s*[:\-]?\s*(\d+\.?\d*)",
        "unit": "x10^3/uL",
        "normal_range": (150.0, 450.0),
    },
    "cholesterol": {
        "regex": r"(?:total\s*)?cholesterol\s*[:\-]?\s*(\d+\.?\d*)",
        "unit": "mg/dL",
        "normal_range": (0.0, 200.0),
    },
}


def parse_lab_values(raw_text: str) -> dict:
    """
    Scans raw OCR text for known lab-value patterns and extracts
    structured (value, unit, is_abnormal) entries.
    """
    text_lower = raw_text.lower()
    results = {}

    for key, config in LAB_VALUE_PATTERNS.items():
        match = re.search(config["regex"], text_lower)
        if match:
            value = float(match.group(1))
            low, high = config["normal_range"]
            is_abnormal = not (low <= value <= high)
            results[key] = {
                "value": value,
                "unit": config["unit"],
                "normal_range": f"{low}-{high}",
                "is_abnormal": is_abnormal,
            }

    return results
