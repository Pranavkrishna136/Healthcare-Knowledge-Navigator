from pdf_reader import extract_text_from_pdf
from text_chunker import split_text_into_chunks

pdf_path = "documents/sample.pdf"

# Step 1: Extract text from PDF
text = extract_text_from_pdf(pdf_path)

print("PDF TEXT EXTRACTED SUCCESSFULLY")

# Step 2: Split extracted text into chunks
chunks = split_text_into_chunks(text)

print("\nTEXT CHUNKING COMPLETED")
print("Total number of chunks:", len(chunks))

# Step 3: Display each chunk
for i, chunk in enumerate(chunks):
    print(f"\nCHUNK {i + 1}")
    print(chunk)