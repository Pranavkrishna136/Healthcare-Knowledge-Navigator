
from embeddings import generate_embeddings

# Sample text chunks
text_chunks = [
    "Diabetes is a chronic metabolic condition.",
    "Type 1 diabetes occurs when the body produces little or no insulin.",
    "Type 2 diabetes involves problems with insulin production or insulin action."
]

# Generate embeddings
embeddings = generate_embeddings(text_chunks)

# Display results
print("EMBEDDINGS GENERATED SUCCESSFULLY!")
print("----------------------------------")
print("Number of text chunks:", len(embeddings))
print("Vector dimensions:", embeddings.shape)
print("First embedding:")
print(embeddings[0])
