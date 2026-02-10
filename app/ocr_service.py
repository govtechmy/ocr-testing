import io
import os
from typing import List

import pytesseract
from PIL import Image

from .config import TESSERACT_CMD, TESSDATA_PREFIX


def configure_pytesseract() -> None:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD
    os.environ.setdefault("TESSDATA_PREFIX", TESSDATA_PREFIX)


def get_available_languages() -> List[str]:
    try:
        # pytesseract has get_languages in recent versions
        langs = pytesseract.get_languages(config="")
    except Exception:
        langs = []
    return sorted(langs)


def perform_ocr(image_bytes: bytes, lang: str) -> str:
    if not image_bytes:
        raise ValueError("Empty image data")

    try:
        image = Image.open(io.BytesIO(image_bytes))
    except Exception as exc:
        raise ValueError(f"Could not open image: {exc}") from exc

    text = pytesseract.image_to_string(image, lang=lang)
    return text
