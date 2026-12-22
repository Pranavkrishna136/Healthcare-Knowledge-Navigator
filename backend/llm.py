
import os
from dotenv import load_dotenv
from groq import Groq

# Load API key from .env file
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

# Create Groq client
client = Groq(api_key=api_key)


def generate_answer(question, context):

    prompt = f"""
You are Healthcare Knowledge Navigator, a document-based
healthcare research assistant.

Your task is to answer the user's question using ONLY the
provided document context.

STRICT RULES:

1. Use only facts explicitly supported by the provided context.
2. Do not add information from your general knowledge.
3. Do not invent facts, statistics, explanations, or recommendations.
4. Do not assume that a recommendation is present in the
   document unless the context explicitly supports it.
5. If the context supports only part of the question, answer
   that part and clearly mention what information is missing.
6. If the context does not contain enough relevant information,
   say that the uploaded documents do not contain enough
   information to answer the question.
7. Do not provide medical diagnosis or treatment advice.
8. Do not present general suggestions as recommendations
   made by the uploaded document.
9. Use simple, clear language.
10. Keep the answer organized with headings and bullet points.

SOURCE REFERENCES:

- Use the page numbers provided in the context metadata.
- Mention the relevant page number alongside the information.
- Never invent page numbers or references.

DOCUMENT CONTEXT:

{context}

USER QUESTION:

{question}

Write a clear, accurate answer based strictly on the
document context.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1
    )

    return response.choices[0].message.content
