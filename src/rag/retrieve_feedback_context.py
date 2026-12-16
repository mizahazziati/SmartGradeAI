#retrieve_feedback_context.py
import chromadb

client = chromadb.PersistentClient(
    path="chroma_db"
)

collection = client.get_collection(
    "lecture_notes"
)


def retrieve_feedback_context(
    question,
    topic,
    subtopic,
    top_k=3
):

    try:
        results = collection.query(
            query_texts=[
                question
            ],
            n_results=top_k
        )

    except Exception as e:
        print(
            f"Metadata filtering failed: {e}"
        )
        print(
            "Using semantic search only..."
        )

        results = collection.query(
            query_texts=[
                question
            ],
            n_results=top_k
        )

    documents = results["documents"][0]
    if not documents:

        return []

    # ====================================
    # REMOVE DUPLICATE CONTEXTS
    # ====================================

    unique_documents = list(
        dict.fromkeys(documents)
    )

    print(
        f"Retrieved {len(unique_documents)} unique context chunk(s)."
    )

    return unique_documents