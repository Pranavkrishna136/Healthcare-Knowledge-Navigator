from backend.database import (
    create_table,
    save_document,
    get_all_saved_documents,
    get_document_by_id,
    delete_document_record
)
import os
import shutil
import uuid

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.rag_pipeline import ask_question
from backend.document_processor import process_pdf
from backend.vector_store import get_all_documents,delete_document

app = FastAPI(
    title="Healthcare Knowledge Navigator",
    description="An AI-powered healthcare document knowledge assistant",
    version="1.0.0"
)
create_table()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "http://127.0.0.1:5501",
    "http://localhost:5501"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


class QuestionRequest(BaseModel):
    question: str
    document_id: str | None = None


@app.get("/")
def home():
    return {
        "message": "Welcome to Healthcare Knowledge Navigator!",
        "status": "Backend is running successfully"
    }



@app.post("/ask")
def ask(request: QuestionRequest):

    result = ask_question(
        request.question,
        document_id=request.document_id
    )

    return {
        "question": request.question,
        "document_id": request.document_id,
        "answer": result["answer"],
        "sources": result["sources"]
    }


@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):

    try:
        # Check file extension
        if not file.filename or not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed."
            )

        # Read file with a maximum size of 10 MB
        content = await file.read(10 * 1024 * 1024 + 1)

        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="File size must not exceed 10 MB."
            )

        # Check whether the file is actually a PDF
        if not content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file."
            )

        # Create documents folder
        os.makedirs("documents", exist_ok=True)

        # Generate a unique and safe filename
        original_filename = os.path.basename(
            file.filename.replace("\\", "/")
        )

        unique_filename = f"{uuid.uuid4().hex}_{original_filename}"

        file_path = os.path.join("documents", unique_filename)

        try:
            # Save PDF
            with open(file_path, "wb") as buffer:
                buffer.write(content)

            # Process PDF
            processing_result = process_pdf(
    file_path,
    original_filename=original_filename
)
            save_document(
    document_id=processing_result["document_id"],
    original_filename=original_filename,
    stored_filename=unique_filename,
    total_chunks=processing_result["total_chunks"]
)

            total_chunks = processing_result["total_chunks"]
            document_id = processing_result["document_id"]

            return {
    "message": "PDF uploaded and processed successfully!",
    "filename": original_filename,
    "document_id": document_id,
    "total_chunks": total_chunks
}

        except ValueError as error:
            if os.path.exists(file_path):
                os.remove(file_path)

            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        except Exception:
            if os.path.exists(file_path):
                os.remove(file_path)

            raise HTTPException(
                status_code=500,
                detail="An error occurred while processing the PDF."
            )

    finally:
        await file.close()

@app.get("/documents")
def get_documents():

    documents = get_all_saved_documents()

    return {
        "total_documents": len(documents),
        "documents": documents
    }


@app.delete("/documents/{document_id}")
def remove_document(document_id: str):

    # Find document details in SQLite
    document = get_document_by_id(document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found in SQLite."
        )

    # Get the stored PDF filename
    stored_filename = document["stored_filename"]

    # Delete embeddings from ChromaDB
    deleted = delete_document(document_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Document embeddings not found."
        )

    # Delete the stored PDF file
    documents_folder = os.path.abspath("documents")
    file_path = os.path.abspath(
        os.path.join(documents_folder, stored_filename)
    )

    # Prevent deleting files outside the documents folder
    if os.path.commonpath([documents_folder, file_path]) != documents_folder:
        raise HTTPException(
            status_code=400,
            detail="Invalid file path."
        )

    if os.path.exists(file_path):
        os.remove(file_path)

    # Delete document record from SQLite
    delete_document_record(document_id)

    return {
        "message": "Document, PDF file, and embeddings deleted successfully!",
        "document_id": document_id
    }
