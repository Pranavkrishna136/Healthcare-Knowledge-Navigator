
import os

from backend.pdf_reader import extract_pages_from_pdf
from backend.text_chunker import split_text_into_chunks
from backend.embeddings import generate_embeddings
from backend.vector_store import store_embeddings


def process_pdf(file_path, original_filename=None):

    pages = extract_pages_from_pdf(file_path)

    all_chunks = []
    metadatas = []

    filename = original_filename or os.path.basename(file_path)

    for page in pages:

        page_chunks = split_text_into_chunks(page["text"])

        for chunk in page_chunks:

            all_chunks.append(chunk)

            metadatas.append({
                "source": filename,
                "stored_filename": os.path.basename(file_path),
                "page": page["page"]
            })

    if not all_chunks:
        raise ValueError("No readable text found in PDF.")

    embeddings = generate_embeddings(all_chunks)

    document_id = store_embeddings(
        all_chunks,
        embeddings,
        metadatas
    )

    return {
        "document_id": document_id,
        "total_chunks": len(all_chunks)
    }
