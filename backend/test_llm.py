
from llm import generate_answer

question = "What is diabetes?"

context = """
Diabetes Mellitus is a chronic metabolic condition
characterized by elevated blood glucose levels.
"""

answer = generate_answer(question, context)

print("\nAI GENERATED ANSWER")
print("-------------------------")
print(answer)
