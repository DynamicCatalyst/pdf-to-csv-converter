"""Flag records for review and produce two CSV reports."""
from collections import Counter
import csv
from datetime import date
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
COLUMNS = ["filename", "method", "reference", "date", "category"]


def check_row(row, counts):
    issues = []
    if row["method"] == "Failed":
        return "Extraction failed"
    if row["method"] == "OCR":
        issues.append("Verify OCR")
    for field in ("reference", "date", "category"):
        if not row[field]:
            issues.append(f"Missing {field}")
    if row["reference"] and counts[row["reference"]] > 1:
        issues.append("Duplicate reference")
    if row["date"]:
        try:
            parsed = date.fromisoformat(row["date"])
            if parsed.isoformat() != row["date"]:
                issues.append("Use YYYY-MM-DD")
        except ValueError:
            issues.append("Invalid date")
    return " / ".join(issues)


def report(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        missing = set(COLUMNS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
        rows = [{field: (row[field] or "").strip() for field in COLUMNS} for row in reader]

    counts = Counter(row["reference"] for row in rows)
    totals = Counter()
    with (ROOT / "review.csv").open("w", newline="", encoding="utf-8-sig") as output:
        writer = csv.DictWriter(output, fieldnames=COLUMNS + ["status", "reason"])
        writer.writeheader()
        for row in rows:
            reason = check_row(row, counts)
            status = "Review" if reason else "Ready"
            writer.writerow({**row, "status": status, "reason": reason})
            totals[status] += 1

    with (ROOT / "summary.csv").open("w", newline="", encoding="utf-8-sig") as output:
        writer = csv.writer(output)
        writer.writerow(["Status", "Documents"])
        for status in ("Ready", "Review"):
            writer.writerow([status, totals[status]])
        writer.writerow(["Total", len(rows)])
    print(f"{len(rows)} documents: {totals['Ready']} ready, {totals['Review']} for review")


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "pdf-extraction" / "register.csv"
    report(source)
