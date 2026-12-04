from io import BytesIO

import mss
import pytesseract
from PIL import Image


def capture_screen() -> dict:
    with mss.mss() as capture:
        frame = capture.grab(capture.monitors[1])
        image = Image.frombytes("RGB", frame.size, frame.bgra, "raw", "BGRX")
        buffer = BytesIO()
        image.save(buffer, format="PNG")
    return {"image": buffer.getvalue(), "size": image.size}


def read_screen() -> dict:
    captured = capture_screen()
    image = Image.open(BytesIO(captured["image"]))
    text = pytesseract.image_to_string(image).strip()
    return {"text": text, "size": captured["size"]}
