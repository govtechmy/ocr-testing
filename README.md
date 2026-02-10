# OCR HTTP API (Alpine + Tesseract + pytesseract)

Single-container OCR service running on Alpine Linux. Exposes an HTTP API to extract text from uploaded images using Tesseract via pytesseract.

- Languages: English (`eng`) and Malay (`msa`)
- Default per-request language: `eng+msa`

## Project layout

- [Dockerfile](Dockerfile) – Alpine image with Python, Tesseract, and app
- [docker-compose.yml](docker-compose.yml) – service definition
- [requirements.txt](requirements.txt) – Python dependencies
- [app/config.py](app/config.py) – language config and validation
- [app/ocr_service.py](app/ocr_service.py) – OCR logic using pytesseract
- [app/api.py](app/api.py) – FastAPI app exposing `/health` and `/ocr`

## Build and run

From the project root:

```bash
docker compose up --build ocr-api
```

The API will listen on:

- `http://localhost:8000`

## Endpoints

### GET /health

Health and configuration info.

Example:

```bash
curl http://localhost:8000/health
```

Expected JSON (shape):

```json
{
  "status": "ok",
  "default_language": "eng+msa",
  "supported_languages": ["eng", "eng+msa", "msa"],
  "tesseract_languages": ["eng", "msa", "..."]
}
```

### POST /ocr

Upload an image, get back extracted text.

- Request: multipart/form-data
  - Field `file`: image file (PNG/JPEG/etc.)
  - Optional field or query param `lang`: `eng`, `msa`, or `eng+msa` (default)

Examples:

```bash
# Default languages (eng+msa)
curl -F "file=@/path/to/image.png" \
  http://localhost:8000/ocr

# English only
curl -F "file=@/path/to/english.png" \
  -F "lang=eng" \
  http://localhost:8000/ocr

# Malay only
curl -F "file=@/path/to/malay.png" \
  -F "lang=msa" \
  http://localhost:8000/ocr
```

Response (shape):

```json
{
  "filename": "image.png",
  "language": "eng+msa",
  "text": "... OCR result ..."
}
```

## Alpine and Tesseract notes

- The Dockerfile currently installs:
  - `tesseract-ocr`
  - `tesseract-ocr-data-eng`
  - `tesseract-ocr-data-msa`
- If build fails because a package name is not found:
  1. Start a temporary Alpine container:

     ```bash
     docker run --rm -it python:3.11-alpine sh
     ```

  2. Inside it, inspect available Tesseract packages:

     ```sh
     apk update
     apk search 'tesseract-ocr*'
     ```

  3. Adjust the package names in the Dockerfile to match what your Alpine repo provides.

After the image builds successfully, verify inside a running container:

```bash
docker compose run --rm ocr-api sh
# inside the container
tesseract --version
tesseract --list-langs
```

You should see `eng` and `msa` in the language list.
