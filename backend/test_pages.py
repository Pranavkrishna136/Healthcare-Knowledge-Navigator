
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.pdf_reader import extract_pages_from_pdf

pages = extract_pages_from_pdf("documents/sample.pdf")

print("\nPDF PAGE EXTRACTION")
print("-------------------------")

for page in pages:
    print("Page number:", page["page"])
    print("Text:", page["text"])
    print("-------------------------")

print("Total pages extracted:", len(pages))
