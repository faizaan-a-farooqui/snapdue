"""SnapDue entry point: system tray + global hotkey.

The dashboard and API now live in the MERN app (server/ + web/); this process
only handles capture, OCR + Gemini, and posting results to the API.

Threads:
  main thread     -> pystray icon loop
  hotkey listener -> pynput (just pushes a trigger onto a queue)
  capture thread  -> ALL Tk usage lives here (overlay for drag-select)
  worker thread   -> OCR + Gemini + POST to API, then desktop notification
"""
import logging
import os
import queue
import socket
import sys
import threading
import webbrowser
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv
from PIL import Image, ImageDraw
from plyer import notification
from pynput import keyboard
import pystray

load_dotenv()

from desktop.capture import capture_region  # noqa: E402
from desktop.pipeline import process_image  # noqa: E402

LOCK_HOST = "127.0.0.1"
LOCK_PORT = 48613  # single-instance guard
# Override with http://localhost:5173 when using the Vite dev server.
DASHBOARD_URL = os.getenv("SNAPDUE_DASHBOARD", "http://localhost:3000")
HOTKEY = "<shift>+s+d"
PROJECT_DIR = Path(__file__).resolve().parents[1]
CAPTURE_DIR = PROJECT_DIR / "data" / "captures"

log = logging.getLogger("snapdue")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

trigger_q: "queue.Queue[object]" = queue.Queue()   # hotkey/menu -> capture thread
process_q: "queue.Queue[object]" = queue.Queue()   # capture thread -> worker
capturing = threading.Event()                      # blocks double overlays
shutdown = threading.Event()


# ---------- helpers ----------
def notify(title: str, message: str) -> None:
    try:
        notification.notify(title=title, message=message[:250], app_name="SnapDue", timeout=6)
    except Exception:  # notifications are best-effort
        log.exception("notification failed")


def make_icon() -> Image.Image:
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((4, 4, 60, 60), radius=12, fill=(59, 130, 246, 255))
    d.rectangle((16, 22, 48, 46), outline="white", width=3)
    d.rectangle((16, 22, 48, 30), fill="white")
    return img


def acquire_single_instance() -> socket.socket | None:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind((LOCK_HOST, LOCK_PORT))
        s.listen(1)
        return s
    except OSError:
        return None


# ---------- capture thread (owns Tk) ----------
def capture_loop() -> None:
    CAPTURE_DIR.mkdir(parents=True, exist_ok=True)
    while not shutdown.is_set():
        try:
            item = trigger_q.get(timeout=0.5)
        except queue.Empty:
            continue
        if item is None:
            break
        if capturing.is_set():
            continue
        capturing.set()
        try:
            img = capture_region()  # PIL.Image or None if cancelled
            if img is None:
                continue
            path = CAPTURE_DIR / f"{datetime.now():%Y%m%d_%H%M%S}.png"
            img.save(path)
            process_q.put(str(path))
        except Exception:
            log.exception("capture failed")
            notify("SnapDue", "Capture failed - see console log.")
        finally:
            capturing.clear()


# ---------- worker thread (OCR + LLM + API) ----------
def worker_loop() -> None:
    while not shutdown.is_set():
        try:
            path = process_q.get(timeout=0.5)
        except queue.Empty:
            continue
        if path is None:
            break
        try:
            saved = process_image(path)
            if saved is None:
                notify("SnapDue", "Nothing saved (no text found or duplicate).")
            else:
                when = saved.get("time") or "no date found"
                notify(f"Saved: {saved['title']}", f"{when}\n{saved.get('summary', '')}")
        except requests.ConnectionError:
            log.exception("API unreachable")
            notify("SnapDue", "Can't reach the SnapDue server. Is it running?")
        except Exception:
            log.exception("processing failed")
            notify("SnapDue", "Processing failed (check API key / server log).")


# ---------- tray ----------
def open_dashboard(icon=None, item=None) -> None:
    webbrowser.open(DASHBOARD_URL)


def capture_now(icon=None, item=None) -> None:
    trigger_q.put(object())


def quit_app(icon, item=None) -> None:
    log.info("shutting down")
    shutdown.set()
    trigger_q.put(None)
    process_q.put(None)
    icon.stop()


def main() -> None:
    lock = acquire_single_instance()
    if lock is None:
        log.error("SnapDue is already running.")
        sys.exit(0)

    threading.Thread(target=capture_loop, daemon=True, name="capture").start()
    threading.Thread(target=worker_loop, daemon=True, name="worker").start()

    hotkeys = keyboard.GlobalHotKeys({HOTKEY: capture_now})
    hotkeys.start()

    menu = pystray.Menu(
        pystray.MenuItem("Capture now (Shift+S+D)", capture_now),
        pystray.MenuItem("Open Dashboard", open_dashboard, default=True),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit", quit_app),
    )
    icon = pystray.Icon("SnapDue", make_icon(), "SnapDue", menu)

    notify("SnapDue running", "Press Shift+S+D to capture an event.")
    try:
        icon.run()  # blocks on the main thread until Quit
    finally:
        hotkeys.stop()
        lock.close()


if __name__ == "__main__":
    main()