#question_bank.py
import chromadb

client = chromadb.PersistentClient(
    path="chroma_db"
)

try:

    collection = client.get_collection(
        "generated_questions"
    )

except:

    collection = client.create_collection(
        "generated_questions"
    )

def save_question(
    question_id,
    topic,
    subtopic,
    question_type,
    question,
    reference_answer,
    context
):

    collection.add(

        ids=[question_id],

        documents=[context],

        metadatas=[

            {
                "topic": topic,
                "subtopic": subtopic,
                "type": question_type,
                "question": question,
                "reference_answer": reference_answer,
                "status": "approved"
            }
        ]
    )