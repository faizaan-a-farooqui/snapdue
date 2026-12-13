import db
from ocr import extract_text
from llm import parse_event


def process_image(image_path: str):
    """Returns the saved event dict, or None if OCR found nothing / duplicate."""
    raw = extract_text(image_path)
    if not raw.strip():
        return None
    ev = parse_event(raw)
    new_id = db.add_event(ev.title, ev.time, ev.summary, ev.tag, raw)
    if new_id is None:
        return None
    return {"id": new_id, **ev.model_dump()}


if __name__ == "__main__":
    import sys
    db.init_db()
    for path in sys.argv[1:]:
        print(path, "->", process_image(path))