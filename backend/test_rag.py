
from rag_pipeline import ask_question

question = "What is diabetes?"

answer = ask_question(question)

print("\nHEALTHCARE KNOWLEDGE NAVIGATOR")
print("--------------------------------")
print("Question:", question)
print("\nAnswer:", answer)
