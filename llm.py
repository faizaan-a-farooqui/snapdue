import os
from datetime import datetime
from typing import Literal

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

class Event(BaseModel):
    title: str
    time: str | None  # ISO 8601, null if no date found
    summary: str
    tag: Literal["academic", "recreational", "cocurricular"]

def parse_event(raw_text: str) -> Event:
    today = datetime.now().strftime("%A, %Y-%m-%d %H:%M")
    prompt = (
        f"Today is {today}. Below is OCR text from a screenshot of an event or task "
        "(hackathon, assignment, notes submission, workshop, etc). Ignore menus, ads "
        "and irrelevant text. Extract the main event: a short title, its date/time as "
        "ISO 8601 (null if none), a 1-2 sentence summary, and a tag(Academic / Recreational / Co-Curricular / None)."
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
    from ocr import extract_text
    print(parse_event(extract_text(sys.argv[1])).model_dump_json(indent=2))