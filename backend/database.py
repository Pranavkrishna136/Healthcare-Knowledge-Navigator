
import sqlite3
from datetime import datetime

DATABASE_PATH = "healthcare_documents.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_table():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            document_id TEXT PRIMARY KEY,
            original_filename TEXT NOT NULL,
            stored_filename TEXT NOT NULL,
            total_chunks INTEGER NOT NULL,
            uploaded_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_document(document_id, original_filename, stored_filename, total_chunks):

    connection = get_connection()

    connection.execute("""
        INSERT INTO documents
        (document_id, original_filename, stored_filename, total_chunks, uploaded_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        document_id,
        original_filename,
        stored_filename,
        total_chunks,
        datetime.now().isoformat()
    ))

    connection.commit()
    connection.close()


def get_all_saved_documents():

    connection = get_connection()

    documents = connection.execute(
        "SELECT * FROM documents"
    ).fetchall()

    connection.close()

    return [dict(document) for document in documents]

def get_document_by_id(document_id):

    connection = get_connection()

    document = connection.execute(
        "SELECT * FROM documents WHERE document_id = ?",
        (document_id,)
    ).fetchone()

    connection.close()

    if document:
        return dict(document)

    return None

def delete_document_record(document_id):

    connection = get_connection()

    cursor = connection.execute(
        "DELETE FROM documents WHERE document_id = ?",
        (document_id,)
    )

    connection.commit()
    connection.close()

    return cursor.rowcount > 0