import pandas as pd
import chromadb
from sentence_transformers import SentenceTransformer

# ====================================
# LOAD DATASET
# ====================================

df = pd.read_csv(
    "data/processed/cleaned_dataset.csv"
)

print(f"\nTraining Dataset Rows : {len(df)}")

knowledge_df = (
    df
    .drop_duplicates(
        subset=[
            "topic",
            "subtopic",
            "input_text"
        ]
    )
    .reset_index(drop=True)
)

print(
    f"Knowledge Base Documents : {len(knowledge_df)}"
)

# ====================================
# LOAD SBERT EMBEDDING MODEL
# ====================================

print("\nLoading SBERT embedding model...")

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

print("SBERT model loaded successfully.")

# ====================================
# CHROMADB CLIENT
# ====================================

client = chromadb.PersistentClient(
    path="chroma_db"
)

try:
    client.delete_collection(
        "lecture_notes"
    )
    print("Old collection deleted.")
except Exception:
    pass

collection = client.create_collection(
    name="lecture_notes"
)

# ====================================
# PREPARE DOCUMENTS
# ====================================

documents = knowledge_df[
    "input_text"
].astype(str).tolist()

# ====================================
# GENERATE EMBEDDINGS
# ====================================

print("\nGenerating embeddings...")

embeddings = embedding_model.encode(
    documents,
    show_progress_bar=True,
    convert_to_numpy=True
).tolist()

print("Embeddings generated successfully.")

# ====================================
# METADATA
# ====================================

metadatas = []

for _, row in knowledge_df.iterrows():

    metadatas.append({

        "topic": str(row["topic"]),

        "subtopic": str(row["subtopic"]),

        "type": str(row["type"]),

        "reference_answer": str(
            row["reference_answer"]
        ),

        "question": (
            str(row["question"])
            if "question" in row
            else ""
        )

    })

# ====================================
# INSERT INTO CHROMADB
# ====================================

print("\nAdding documents to ChromaDB...")

collection.add(

    ids=[
        str(idx)
        for idx in range(len(documents))
    ],

    documents=documents,

    embeddings=embeddings,

    metadatas=metadatas

)

print("\nVector Database Built Successfully!")

print(
    f"Total Indexed Documents : "
    f"{knowledge_df.shape[0]}"
)

print(
    f"Embedding Dimension : "
    f"{len(embeddings[0])}"
)