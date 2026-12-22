
from pypdf import PdfReader


def extract_pages_from_pdf(file_path):

    reader = PdfReader(file_path)

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text()

        if text and text.strip():
            pages.append({
                "page": page_number,
                "text": text
            })

    return pages


def extract_text_from_pdf(file_path):

    pages = extract_pages_from_pdf(file_path)

    return "\n".join(page["text"] for page in pages)
