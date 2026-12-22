
from pdf_reader import extract_text_from_pdf
from text_chunker import split_text_into_chunks
from embeddings import generate_embeddings
from vector_store import store_embeddings

# Step 1: Extract text from PDF
text = extract_text_from_pdf("documents/sample.pdf")

# Step 2: Split text into chunks
chunks = split_text_into_chunks(text)

# Step 3: Generate embeddings
embeddings = generate_embeddings(chunks)

# Step 4: Store chunks and embeddings
store_embeddings(chunks, embeddings)

print("\nTotal chunks stored:", len(chunks))
print("Vector database setup successful!")
