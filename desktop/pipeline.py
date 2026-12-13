import os

import requests

from desktop.llm import parse_event
from desktop.ocr import extract_text


def _api_url() -> str:
    return os.getenv("SNAPDUE_API", "http://localhost:3000")


def save_event(ev, raw_text: str):
    """POST the parsed event to the Express API.

    Returns the saved event dict, or None if the server reports a duplicate.
    Raises on connection errors / other HTTP errors so the caller can notify.
    """
    r = requests.post(
        f"{_api_url()}/api/events",
        json={**ev.model_dump(), "rawText": raw_text},
        timeout=10,
    )
    if r.status_code == 409:  # duplicate
        return None
    r.raise_for_status()
    return r.json()


def process_image(image_path: str):
    """Returns the saved event dict, or None if OCR found nothing / duplicate."""
    raw = extract_text(image_path)
    if not raw.strip():
        return None
    ev = parse_event(raw)
    return save_event(ev, raw)


if __name__ == "__main__":
    import sys

    from dotenv import load_dotenv

    load_dotenv()
    for path in sys.argv[1:]:
        print(path, "->", process_image(path))