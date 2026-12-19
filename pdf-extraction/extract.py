"""Extract three labelled fields from the one-page sample PDFs."""
import csv
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from ocr_engine import read_image

ROOT = Path(__file__).resolve().parent
FIELDS = ("reference", "date", "category")


def read_page(path):
    text = subprocess.check_output(
        ["pdftotext", "-enc", "UTF-8", str(path), "-"], encoding="utf-8", timeout=30
    )
    if text.strip():
        return text, "Text"
    with TemporaryDirectory() as folder:
        image = Path(folder) / "page"
        subprocess.run(
            ["pdftoppm", "-singlefile", "-gray", "-r", "250", str(path), str(image)],
            check=True, timeout=30,
        )
        return read_image(image.with_suffix(".pgm")), "OCR"


def extract_fields(text):
    fields = dict.fromkeys(FIELDS, "")
    for line in text.splitlines():
        label, separator, value = line.partition(":")
        field = label.strip().lower()
        if separator and field in fields:
            fields[field] = value.strip()
    return fields


def main():
    rows = []
    for path in sorted((ROOT / "samples").glob("*.pdf")):
        try:
            text, method = read_page(path)
        except (subprocess.SubprocessError, RuntimeError, OSError, ValueError) as exc:
            print(f"{path.name}: {exc}")
            text, method = "", "Failed"
        rows.append({"filename": path.name, "method": method, **extract_fields(text)})
    with (ROOT / "register.csv").open("w", newline="", encoding="utf-8-sig") as output:
        writer = csv.DictWriter(output, fieldnames=["filename", "method", *FIELDS])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to register.csv")


if __name__ == "__main__":
    main()
