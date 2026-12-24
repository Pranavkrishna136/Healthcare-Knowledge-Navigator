import chromadb
import uuid
import re
from rank_bm25 import BM25Okapi
# Create persistent ChromaDB database
client = chromadb.PersistentClient(path="chroma_db")




collection = client.get_or_create_collection(
    name="healthcare_documents_with_sources"
)
def store_embeddings(chunks, embeddings, metadatas):

    document_id = str(uuid.uuid4())

    updated_metadatas = []

    for metadata in metadatas:
        updated_metadata = metadata.copy()
        updated_metadata["document_id"] = document_id
        updated_metadatas.append(updated_metadata)

    ids = [
        f"{document_id}_chunk_{i}"
        for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings.tolist(),
        metadatas=updated_metadatas
    )

    print("Documents stored successfully!")

    return document_id


def search_embeddings(query_embedding, n_results=5, document_id=None):

    where_filter = None

    if document_id:
        where_filter = {"document_id": document_id}

    total_documents = collection.count()

    if total_documents == 0:
        return {
            "documents": [[]],
            "metadatas": [[]]
        }

    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=min(n_results, total_documents),
        where=where_filter
    )

    return results


def get_all_documents():

    results = collection.get(include=["metadatas"])

    documents = {}

    for metadata in results["metadatas"]:

        if metadata:

            document_id = metadata.get("document_id")

            if document_id:

                if document_id not in documents:
                    documents[document_id] = {
                        "document_id": document_id,
                        "filename": metadata.get("source", "Unknown"),
                        "total_chunks": 0
                    }

                documents[document_id]["total_chunks"] += 1

    return list(documents.values())


def delete_document(document_id):

    results = collection.get(
        where={"document_id": document_id},
        include=["metadatas"]
    )

    if not results["ids"]:
        return False

    collection.delete(
        where={"document_id": document_id}
    )

    print("Document deleted successfully!")

    return True
def keyword_search(query, n_results=5, document_id=None):

    # Get stored document chunks
    if document_id:
        results = collection.get(
            where={"document_id": document_id},
            include=["documents", "metadatas"]
        )
    else:
        results = collection.get(
            include=["documents", "metadatas"]
        )

    documents = results["documents"]
    metadatas = results["metadatas"]

    if not documents:
        return []

    # Convert document chunks into individual words
    tokenized_documents = [
        re.findall(r"\b\w+\b", document.lower())
        for document in documents
    ]

    # Prepare BM25 keyword search
    bm25 = BM25Okapi(tokenized_documents)

    # Split the question into words
    tokenized_query = re.findall(r"\b\w+\b", query.lower())

    # Calculate keyword relevance scores
    scores = bm25.get_scores(tokenized_query)

    # Sort results by relevance
    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )

    keyword_results = []

    for index in ranked_indices[:n_results]:

        if scores[index] > 0:
            keyword_results.append({
                "text": documents[index],
                "metadata": metadatas[index],
                "score": float(scores[index])
            })

    return keyword_results