# PDF extraction and document review

Two Python exercises using seven fictional, one-page documents. Run the commands
from the folder containing this README. The CSV files and example workbook are
included so you can inspect the results before running anything.

## 1. Extract fields from PDFs

    python3 pdf-extraction/extract.py

Uses Poppler (pdftotext and pdftoppm) and Tesseract with English language data.
On Linux the small ocr_engine.py helper can use the installed Tesseract shared
library when the command-line program is absent. Python 3.10+ is recommended.

Open samples/07-scan.pdf inside the pdf-extraction folder. Try selecting its text.
The script checks for embedded text first. If that returns nothing, it renders
the page in grayscale and runs OCR. It splits the labelled lines on their first
colon and writes one row per file to register.csv. Keep the method and filename
for each row so a reviewer can trace the result.

The example supports the included one-page template. It does not handle mixed
scans, variable layouts, or partially empty text layers. A missing OCR installation
produces a Failed row. Use the synthetic samples for practice.

## 2. Check the register

    python3 quality-report/check.py

This project needs only the Python standard library. It reads the included
register, counts references, checks required fields and dates, and marks OCR
results for manual verification. The two copies of REF-103 both need review.
A shared ID alone is not enough evidence to delete a document.

Open quality-report/review.csv in Excel. Filter column F for Review and use the
reason in column G to check each source. Two rows should be ready and five should
need review. The totals in summary.csv should reconcile with the seven input files.
Review_example.xlsx is a separate Excel practice workbook based on the sample run.
Its counts recalculate when you change a status. The Python script updates the
CSVs only.

## Try a change before discussing the projects

1. Check the reference, date and category in the scan against the extracted row.
2. In a copy of the workbook, change that row to Ready. The counts should become
   three ready and four for review. Check the COUNTIF formula.
3. In a copy of the register, give the incomplete row a category. Pass that copy
   to the checker with python3 quality-report/check.py your_copy.csv. Compare the
   output with the original. Run the checker again without arguments to reset.
4. As a coding exercise, flag any category outside Notice, Invoice and Letter.
   Test it with a misspelling and check the row's review reason.

## Credits and scope

These are AI-assisted practice implementations. The two GitHub references were
used to select the exercises. No upstream source files are bundled.

- https://github.com/mdSHash/pdf-to-excel demonstrates page-by-page OCR and Excel output.
  This version tries direct extraction first and records labelled fields.
- https://github.com/jkdgod/csv-quality-checker demonstrates CSV validation.
  This version groups by document reference and gives each row a review reason.
