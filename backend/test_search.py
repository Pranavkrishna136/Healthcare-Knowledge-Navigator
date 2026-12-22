
from embeddings import generate_embeddings
from vector_store import search_embeddings

# User's question
question = "What is diabetes?"

# Convert question into an embedding
query_embedding = generate_embeddings([question])[0]

# Search ChromaDB
results = search_embeddings(query_embedding, n_results=1)

# Display retrieved information
print("\nSEARCH RESULTS")
print("----------------------------")

for document in results["documents"][0]:
    print(document)

print("\nSearch completed successfully!")
