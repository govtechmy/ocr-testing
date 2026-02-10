from typing import Optional

from fastapi import FastAPI, File, UploadFile, HTTPException, Query, status

from .config import (
    DEFAULT_LANG,
    SUPPORTED_LANGS,
    UnsupportedLanguageError,
    normalize_language,
)
from .ocr_service import configure_pytesseract, get_available_languages, perform_ocr


app = FastAPI(title="OCR API", version="1.0.0")

_available_langs = []


@app.on_event("startup")
async def on_startup() -> None:
    global _available_langs
    configure_pytesseract()
    _available_langs = get_available_languages()


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "default_language": DEFAULT_LANG,
        "supported_languages": sorted(SUPPORTED_LANGS),
        "tesseract_languages": _available_langs,
    }


@app.post("/ocr")
async def ocr(
    file: UploadFile = File(...),
    lang: Optional[str] = Query(None, description="Language: eng, msa, or eng+msa"),
) -> dict:
    try:
        resolved_lang = normalize_language(lang)
    except UnsupportedLanguageError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    try:
        contents = await file.read()
        text = perform_ocr(contents, resolved_lang)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:  # unexpected OCR errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OCR failed: {exc}",
        ) from exc

    return {
        "filename": file.filename,
        "language": resolved_lang,
        "text": text,
    }
