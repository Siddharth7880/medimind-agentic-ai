# MediMind — Medical Report Processing System

A full-stack app that takes a photo/scan of a lab report, extracts the text via OCR,
parses it into structured medical values, and generates a rule-based health score
with risk flags for abnormal results.

## Architecture

```
Image upload (React) --> FastAPI /analyze endpoint
                              |
                        OCR (Tesseract via pytesseract)
                              |
                    Regex-based value extraction (ocr_service.py)
                              |
                    Rule-based scoring (health_score.py)
                              |
                        JSON response --> React results table
```

## Backend Setup (FastAPI)

1. Install Tesseract OCR engine on your system:
   - **Ubuntu/Debian:** `sudo apt-get install tesseract-ocr`
   - **Mac:** `brew install tesseract`
   - **Windows:** download installer from https://github.com/UB-Mannheim/tesseract/wiki

2. Install Python dependencies:
   ```
   cd backend
   pip install -r requirements.txt
   ```

3. Run the server:
   ```
   uvicorn main:app --reload --port 8000
   ```

4. Test it's running: open http://localhost:8000/health — should return `{"status":"ok"}`

## Frontend Setup (React)

1. Install dependencies:
   ```
   cd frontend
   npm install
   ```

2. Run the dev server:
   ```
   npm start
   ```

3. Open http://localhost:3000 in your browser.

## How It Works

- **`ocr_service.py`** — runs Tesseract on the uploaded image, then uses regex patterns
  to find known lab values (hemoglobin, glucose, WBC count, platelets, cholesterol)
  and checks each against a normal reference range.
- **`health_score.py`** — deterministic rule-based scoring: starts at 100, deducts
  points per abnormal value found, and generates human-readable risk flag messages.
- **`main.py`** — FastAPI app exposing `/extract` (raw OCR text only) and `/analyze`
  (full pipeline) endpoints.
- **`App.js`** — React frontend: file upload, image preview, calls `/analyze`,
  renders results in a table with abnormal values highlighted.

## Extending This Project

Ideas to build on this foundation:
- Add more lab value patterns (liver enzymes, thyroid panel, etc.) in `LAB_VALUE_PATTERNS`
- Store analysis history in a database (e.g., add MySQL + SQLAlchemy)
- Add user accounts so patients can track reports over time
- Improve OCR accuracy with image preprocessing (deskewing, contrast enhancement)
- Support PDF uploads in addition to images
