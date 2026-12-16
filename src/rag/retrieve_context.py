import chromadb
import random

client = chromadb.PersistentClient(
    path="chroma_db"
)

collection = client.get_collection(
    "lecture_notes"
)


def retrieve_context(topic, subtopic, question_type):

    results = collection.get()

    matching_records = []

    for i in range(len(results["documents"])):

        metadata = results["metadatas"][i]

        if (
            metadata.get("topic", "").strip().lower() == topic.strip().lower()
            and metadata.get("subtopic", "").strip().lower() == subtopic.strip().lower()
            and metadata.get("type", "").strip().lower() == question_type.strip().lower()
        ):

            matching_records.append(
                {
                    "context": results["documents"][i],
                    "reference_answer": metadata.get("reference_answer", "")
                }
            )

    if not matching_records:
        return None

    return random.choice(matching_records)