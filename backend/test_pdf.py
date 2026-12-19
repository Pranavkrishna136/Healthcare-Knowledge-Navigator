from pdf_reader import extract_text_from_pdf

pdf_path = "documents/sample.pdf"

text = extract_text_from_pdf(pdf_path)

print("PDF TEXT EXTRACTION SUCCESSFUL")
print("--------------------------------")

print(text[:2000])