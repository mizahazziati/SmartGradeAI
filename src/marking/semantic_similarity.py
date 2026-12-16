#semantic_similarity.py
from sentence_transformers import (
    SentenceTransformer
)

from sklearn.metrics.pairwise import (
    cosine_similarity
)

# LOAD MODEL

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

# ====================================
# SIMILARITY
# ====================================

def calculate_similarity(
        reference_answer,
        student_answer
):

    embeddings = model.encode(

        [
            reference_answer,
            student_answer
        ]
    )

    similarity = cosine_similarity(

        [embeddings[0]],

        [embeddings[1]]

    )[0][0]

    similarity = max(0, similarity)
    return float(similarity)