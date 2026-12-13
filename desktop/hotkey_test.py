import queue
import threading
from datetime import datetime
from pathlib import Path

from pynput import keyboard

import desktop.db as db
from desktop.capture import capture_region
from desktop.pipeline import process_image

HOTKEY = "<shift>+s+d"
CAPTURES = Path(__file__).parent / "data" / "captures"
CAPTURES.mkdir(parents=True, exist_ok=True)

trigger_q = queue.Queue()   # hotkey -> capture thread
process_q = queue.Queue()   # capture thread -> OCR/LLM thread
capturing = threading.Event()


def on_hotkey():
    if capturing.is_set():  # overlay already open, ignore repeats
        return
    capturing.set()
    trigger_q.put(1)


def capture_worker():
    # All Tk usage stays in this one thread.
    while True:
        trigger_q.get()
        try:
            img = capture_region()
            if img is None:
                print("capture cancelled")
                continue
            path = CAPTURES / f"{datetime.now():%Y%m%d_%H%M%S}.png"
            img.save(path)
            process_q.put(path)
        except Exception as e:
            print("capture error:", e)
        finally:
            capturing.clear()


def process_worker():
    # OCR + network call live here so the hotkey never blocks.
    while True:
        path = process_q.get()
        try:
            result = process_image(str(path))
            print("saved:" if result else "skipped (empty or duplicate):", result)
        except Exception as e:
            print("processing error:", e)


if __name__ == "__main__":
    db.init_db()
    threading.Thread(target=capture_worker, daemon=True).start()
    threading.Thread(target=process_worker, daemon=True).start()
    print(f"Listening. Press {HOTKEY} to capture. Ctrl+C to quit.")
    with keyboard.GlobalHotKeys({HOTKEY: on_hotkey}) as h:
        h.join()