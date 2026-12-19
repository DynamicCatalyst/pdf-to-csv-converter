"""Read an English page with the Tesseract CLI or the local Linux library."""

import ctypes as ct
from ctypes.util import find_library
import shutil
import subprocess


def read_image(image_path):
    if shutil.which("tesseract"):
        return subprocess.check_output(
            ["tesseract", str(image_path), "stdout", "-l", "eng", "--psm", "6"],
            encoding="utf-8", timeout=60,
        )

    # Some Linux desktops provide the engine and language data without a CLI.
    library = find_library("tesseract")
    if not library:
        raise RuntimeError("Install Tesseract with English language data.")
    api = ct.CDLL(library)
    api.TessBaseAPICreate.restype = ct.c_void_p
    api.TessBaseAPIGetUTF8Text.restype = ct.c_void_p
    engine = ct.c_void_p(api.TessBaseAPICreate())
    if not engine:
        raise RuntimeError("Cannot create OCR engine")
    try:
        if api.TessBaseAPIInit3(engine, None, b"eng"):
            raise RuntimeError("Cannot load English Tesseract data")
        pixels, width, height = read_grayscale(image_path)
        api.TessBaseAPISetImage(engine, pixels, width, height, 1, width)
        api.TessBaseAPISetPageSegMode(engine, 6)
        text = ct.c_void_p(api.TessBaseAPIGetUTF8Text(engine))
        if not text:
            raise RuntimeError("OCR failed")
        try:
            return ct.string_at(text).decode("utf-8")
        finally:
            api.TessDeleteText(text)
    finally:
        api.TessBaseAPIDelete(engine)


def read_grayscale(image_path):
    """Read an 8-bit PGM file produced by pdftoppm."""
    with image_path.open("rb") as image:
        if image.readline().strip() != b"P5":
            raise ValueError("Expected binary grayscale image")
        width, height = map(int, image.readline().split())
        if image.readline().strip() != b"255":
            raise ValueError("Expected 8-bit pixels")
        pixels = image.read()
        if len(pixels) != width * height:
            raise ValueError("Incomplete image")
        return pixels, width, height
