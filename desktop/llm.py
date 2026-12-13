import os
from datetime import datetime
from typing import Literal

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()
client: genai.Client | None = None

class Event(BaseModel):
    title: str
    time: str | None  # ISO 8601, null if no date found
    summary: str
    tag: Literal["academic", "recreational", "cocurricular", "none"]

def parse_event(raw_text: str) -> Event:
    global client
    if client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set.")
        client = genai.Client(api_key=api_key)

    today = datetime.now().strftime("%A, %Y-%m-%d %H:%M")
    prompt = (
        f"Today is {today}. Below is OCR text from a screenshot of an event or task "
        "(hackathon, assignment, notes submission, workshop, etc). Ignore menus, ads "
        "and irrelevant text. Extract the main event: a short title, its date/time as "
        "ISO 8601 (null if none), a 1-2 sentence summary, and a tag: academic, "
        "recreational, cocurricular, or none. Use none when no category fits."
        "If there are multiple dates for multiple stages of the event, only output the earliest given date.\n\n"
        f"OCR TEXT:\n{raw_text}"
    )
    resp = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Event,
        ),
    )
    return Event.model_validate_json(resp.text)

if __name__ == "__main__":
    import sys
    from desktop.ocr import extract_text
    print(parse_event(extract_text(sys.argv[1])).model_dump_json(indent=2))