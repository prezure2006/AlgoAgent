
from app.ai import generate_tutor_response

result = generate_tutor_response(
    topic="Arrays",
    task="Find the maximum element in an unsorted array.",
    student_reasoning="I will use binary search because it is faster.",
    memory_briefing="The student previously struggled to identify when binary search is applicable."
)

print("\n--- GEMINI RESPONSE ---")
for key, value in result.items():
    print(f"\n{key}: {value}")
