from semantic_similarity import (
    calculate_similarity
)

from scoring import (
    calculate_marks
)

reference_answer = """
Artificial Intelligence is a branch
of computer science that develops
intelligent systems.
"""

student_answer = """
AI is a field of computer science
that creates intelligent systems.
"""

similarity = calculate_similarity(

    reference_answer,

    student_answer
)

marks = calculate_marks(

    similarity,

    max_marks=5
)

print(
    "\nSimilarity:",
    similarity
)

print(
    "Marks:",
    marks,
    "/5"
)