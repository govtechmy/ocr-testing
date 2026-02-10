from typing import Optional


TESSERACT_CMD = "/usr/bin/tesseract"
TESSDATA_PREFIX = "/usr/share/tessdata"

SUPPORTED_LANGS = {"eng", "msa", "eng+msa"}
DEFAULT_LANG = "eng+msa"


class UnsupportedLanguageError(ValueError):
    pass


def normalize_language(requested: Optional[str]) -> str:
    if requested is None or requested.strip() == "":
        return DEFAULT_LANG

    requested = requested.strip()
    if requested in SUPPORTED_LANGS:
        return requested

    raise UnsupportedLanguageError(
        f"Unsupported language '{requested}'. Allowed: {', '.join(sorted(SUPPORTED_LANGS))}."
    )
