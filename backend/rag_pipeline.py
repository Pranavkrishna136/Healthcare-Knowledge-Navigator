
from backend.embeddings import generate_embeddings
from backend.vector_store import search_embeddings, keyword_search
from backend.llm import generate_answer


def ask_question(question, document_id=None):

    # STEP 1: Semantic search
    query_embedding = generate_embeddings([question])[0]

    semantic_results = search_embeddings(
        query_embedding,
        n_results=10,
        document_id=document_id
    )
    print("\n========== SEMANTIC SEARCH ==========")
    print("Distances:", semantic_results.get("distances"))

    semantic_documents = semantic_results.get("documents", [[]])[0]
    semantic_metadatas = semantic_results.get("metadatas", [[]])[0]
    semantic_distances = semantic_results.get("distances", [[]])[0]
        # Check whether semantic search found a reasonably close result
    best_semantic_distance = min(semantic_distances) if semantic_distances else None

    print("Best semantic distance:", best_semantic_distance)

    # STEP 2: Keyword search
    keyword_results = keyword_search(
        question,
        n_results=10,
        document_id=document_id
    )
        # Check the strongest keyword match
    best_keyword_score = max(
        (result["score"] for result in keyword_results),
        default=0
    )

    print("Best BM25 score:", best_keyword_score)
        # STEP: Check retrieval relevance
    if (
        best_semantic_distance is None
        or best_semantic_distance >= 0.8
        or best_keyword_score < 20
    ):
        return {
            "answer": (
                "The uploaded documents do not contain enough "
                "relevant information to answer this question."
            ),
            "sources": []
        }
    print("\n========== KEYWORD SEARCH ==========")

    for index, result in enumerate(keyword_results, start=1):
        print(f"\nResult {index}")
        print("BM25 Score:", result["score"])
        print("Page:", result["metadata"].get("page"))
        print("Content:", result["text"][:300])

    # STEP 3: Combine results using RRF
    combined_results = {}

    def add_result(doc, metadata, rank):

        key = (
            metadata.get("document_id", ""),
            metadata.get("page", ""),
            doc
        )

        if key not in combined_results:
            combined_results[key] = {
                "text": doc,
                "metadata": metadata,
                "score": 0
            }

        combined_results[key]["score"] += 1 / (60 + rank)

    for rank, (doc, metadata) in enumerate(
        zip(semantic_documents, semantic_metadatas),
        start=1
    ):
        add_result(doc, metadata, rank)

    for rank, result in enumerate(keyword_results, start=1):
        add_result(
            result["text"],
            result["metadata"],
            rank
        )

    # STEP 4: Select top five results
    ranked_results = sorted(
        combined_results.values(),
        key=lambda item: item["score"],
        reverse=True
    )[:5]

    if not ranked_results:
        return {
            "answer": "No relevant information was found in the uploaded documents.",
            "sources": []
        }

    documents = [item["text"] for item in ranked_results]
    metadatas = [item["metadata"] for item in ranked_results]

    # STEP 5: Prepare context with source information
    context_parts = []

    for doc, metadata in zip(documents, metadatas):

        filename = metadata.get("source", "Unknown")
        page = metadata.get("page", "Unknown")

        context_parts.append(
            f"Source: {filename}\n"
            f"Page: {page}\n"
            f"Content:\n{doc}"
        )

    context = "\n\n".join(context_parts)

    # STEP 6: Display retrieval results and scores
    print("\n========== HYBRID RETRIEVAL RESULTS ==========")

    for index, item in enumerate(ranked_results, start=1):

        print(f"\nCHUNK {index}")
        print("Filename:", item["metadata"].get("source", "Unknown"))
        print("Page:", item["metadata"].get("page", "Unknown"))
        print("RRF Score:", item["score"])
        print("Content:", item["text"][:500])

    print("\n==============================================\n")

    # STEP 7: Generate answer
    answer = generate_answer(question, context)

    # STEP 8: Prepare source citations
    sources = []

    for metadata in metadatas:

        source = {
            "filename": metadata.get("source", "Unknown"),
            "page": metadata.get("page", "Unknown"),
            "document_id": metadata.get("document_id", "Unknown")
        }

        if source not in sources:
            sources.append(source)

    return {
        "answer": answer,
        "sources": sources
    }
