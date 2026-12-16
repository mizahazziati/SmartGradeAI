"""
evaluation.py
-------------
Stores feedback evaluation cases for future RAGAS evaluation.
"""

from datetime import datetime
from models import db, FeedbackEvaluation


def save_evaluation_case(
    assessment_name,
    topic,
    subtopic,
    question,
    student_answer,
    reference_answer,
    retrieved_context,
    feedback_data,
    score,
    max_marks
):

    try:

        # Convert retrieved context list into one string
        if isinstance(retrieved_context, list):
            retrieved_context = "\n\n".join(retrieved_context)

        case = FeedbackEvaluation(

            assessment_name=assessment_name,

            topic=topic,

            subtopic=subtopic,

            question=question,

            student_answer=student_answer,

            reference_answer=reference_answer,

            retrieved_context=retrieved_context,

            explanation="",

            additional_learning="",

            generated_feedback=feedback_data.get(
                "feedback",
                ""
            ),

            score=score,

            max_marks=max_marks,

            timestamp=datetime.utcnow()

        )

        db.session.add(case)
        db.session.commit()

        print("Evaluation case saved successfully.")

    except Exception as e:

        print(f"Evaluation Save Error: {e}")
        db.session.rollback()