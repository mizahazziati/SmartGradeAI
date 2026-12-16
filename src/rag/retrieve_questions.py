#retrieve.questions.py
import chromadb
import random

client = chromadb.PersistentClient(
    path="chroma_db"
)

collection = client.get_collection(
    "lecture_notes"
)

def retrieve_questions(
    topic,
    subtopic,
    question_type,
    n_questions=3
):

    results = collection.get()

    matching_records = []

    for i in range(
        len(results["documents"])
    ):

        metadata = (
            results["metadatas"][i]
        )

        if (

            metadata["topic"]
            .lower()

            ==

            topic.lower()

            and

            metadata["subtopic"]
            .lower()

            ==

            subtopic.lower()

            and

            metadata["type"]
            .lower()

            ==

            question_type.lower()

        ):

            matching_records.append(

                {
                    "context":
                        results["documents"][i],

                    "question":
                        metadata["question"],

                    "reference_answer":
                        metadata["reference_answer"]
                }
            )

    if len(
        matching_records
    ) == 0:

        return []

    random.shuffle(
        matching_records
    )

    return matching_records[
        :n_questions
    ]