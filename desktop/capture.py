import sys

# Must run before Tk is created, or Windows display scaling (125%/150%)
# makes the selection rectangle not match the pixels mss captured.
if sys.platform == "win32":
    import ctypes
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass

import tkinter as tk

import mss
from PIL import Image, ImageEnhance, ImageTk

MIN_SIZE = 10  # ignore accidental clicks smaller than this (pixels)


def capture_region() -> Image.Image | None:
    """Freeze the primary screen, let the user drag a box, return the cropped
    PIL image. Returns None if cancelled (Esc / right-click / tiny selection)."""
    with mss.mss() as sct:
        mon = sct.monitors[1]  # primary monitor
        shot = sct.grab(mon)
    full = Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
    dimmed = ImageEnhance.Brightness(full).enhance(0.45)

    root = tk.Tk()
    root.overrideredirect(True)  # no title bar
    root.geometry(f"{shot.width}x{shot.height}+{mon['left']}+{mon['top']}")
    root.attributes("-topmost", True)

    canvas = tk.Canvas(root, width=shot.width, height=shot.height,
                       highlightthickness=0, cursor="crosshair")
    canvas.pack()
    bg = ImageTk.PhotoImage(dimmed, master=root)  # keep a reference alive
    canvas.create_image(0, 0, image=bg, anchor="nw")

    state = {"x0": 0, "y0": 0, "rect": None, "box": None}

    def on_press(e):
        state["x0"], state["y0"] = e.x, e.y
        state["rect"] = canvas.create_rectangle(
            e.x, e.y, e.x, e.y, outline="#00e5ff", width=2)

    def on_drag(e):
        if state["rect"]:
            canvas.coords(state["rect"], state["x0"], state["y0"], e.x, e.y)

    def on_release(e):
        x0, y0 = state["x0"], state["y0"]
        box = (min(x0, e.x), min(y0, e.y), max(x0, e.x), max(y0, e.y))
        if box[2] - box[0] >= MIN_SIZE and box[3] - box[1] >= MIN_SIZE:
            state["box"] = box
        root.quit()

    canvas.bind("<ButtonPress-1>", on_press)
    canvas.bind("<B1-Motion>", on_drag)
    canvas.bind("<ButtonRelease-1>", on_release)
    canvas.bind("<Button-3>", lambda e: root.quit())  # right-click cancels
    root.bind("<Escape>", lambda e: root.quit())

    root.focus_force()
    root.mainloop()
    root.destroy()

    return full.crop(state["box"]) if state["box"] else None


if __name__ == "__main__":
    img = capture_region()
    if img:
        img.save("samples/capture_test.png")
        print("saved samples/capture_test.png", img.size)
    else:
        print("cancelled")