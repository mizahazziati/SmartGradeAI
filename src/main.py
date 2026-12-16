from rag.retrieve_questions import (
    retrieve_questions
)

from marking.semantic_similarity import (
    calculate_similarity
)

from marking.scoring import (
    calculate_marks
)

from feedback.generate_feedback import (
    generate_feedback
)

from feedback.overall_feedback import (
    generate_overall_feedback
)

# =====================================
# MAIN
# =====================================

def main():

    print(
        "\nSMARTGRADE AI"
    )

    topic = input(
        "\nEnter Topic: "
    )

    subtopic = input(
        "Enter Subtopic: "
    )

    qtype = input(
        "Enter Type (short/long): "
    )

    num_questions = int(

        input(
            "Number of Questions: "
        )
    )

    max_marks = float(

        input(
            "Marks per Question: "
        )
    )

    questions = retrieve_questions(

        topic,

        subtopic,

        qtype,

        num_questions
    )

    if len(
        questions
    ) == 0:

        print(
            "\nNo questions found."
        )

        return

    results_summary = ""

    total_score = 0

    total_marks = (
        num_questions
        *
        max_marks
    )

    for i, item in enumerate(
        questions,
        start=1
    ):

        print("\n")
        print("=" * 40)

        print(
            f"QUESTION {i}"
        )

        print("=" * 40)

        print(
            "\n",
            item["question"]
        )

        student_answer = input(
            "\nYour Answer:\n"
        )

        similarity = (
            calculate_similarity(

                item[
                    "reference_answer"
                ],

                student_answer
            )
        )

        score = (
            calculate_marks(

                similarity,

                max_marks
            )
        )

        total_score += score

        feedback_data = (
            generate_feedback(

                question=
                item["question"],

                student_answer=
                student_answer,

                reference_answer=
                item[
                    "reference_answer"
                ],

                score=
                score,

                max_marks=
                max_marks,

                context=
                item["context"]
            )
        )

        print("\n")
        print("=" * 40)

        print(
            "FEEDBACK"
        )

        print("=" * 40)

        print(
            f"\nScore: {score}/{max_marks}"
        )

        print(
            "\nReference Answer:"
        )

        print(
            item[
                "reference_answer"
            ]
        )

        print(
            "\n"
        )

        print(
            feedback_data["full_feedback"]
        )

        results_summary += f"""

Question:
{item['question']}

Score:
{score}/{max_marks}

"""

    overall_feedback = (
        generate_overall_feedback(

            total_score,

            total_marks,

            results_summary
        )
    )

    print("\n")
    print("=" * 50)

    print(
        "OVERALL PERFORMANCE"
    )

    print("=" * 50)

    print(
        f"\nTotal Score: "
        f"{total_score:.2f}"
        f"/{total_marks}"
    )

    print("\n")

    print(
        overall_feedback
    )

# =====================================

if __name__ == "__main__":

    main()