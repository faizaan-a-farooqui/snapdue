from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import desktop.db as db

BASE = Path(__file__).resolve().parents[1]
app = FastAPI()
db.init_db()


class EventUpdate(BaseModel):
    title: Optional[str] = None
    time: Optional[str] = None
    summary: Optional[str] = None
    tag: Optional[Literal["academic", "recreational", "cocurricular", "none"]] = None


@app.get("/api/events")
def get_events():
    return db.list_events()


@app.patch("/api/events/{event_id}")
def patch_event(event_id: int, body: EventUpdate):
    # exclude_unset lets the client send time=null to clear a date
    db.update_event(event_id, body.model_dump(exclude_unset=True))
    return {"ok": True}


@app.delete("/api/events/{event_id}")
def remove_event(event_id: int):
    db.delete_event(event_id)
    return {"ok": True}


app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")


@app.get("/")
def index():
    return FileResponse(BASE / "static" / "index.html")