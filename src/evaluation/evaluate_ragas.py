import os
import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import create_engine

from datasets import Dataset

from ragas import evaluate

from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall
)

from langchain_community.chat_models import ChatOllama

from ragas.llms import LangchainLLMWrapper

from langchain_community.embeddings import HuggingFaceEmbeddings
from ragas.embeddings import LangchainEmbeddingsWrapper

# =====================================
# ENVIRONMENT
# =====================================

load_dotenv()

MYSQL_USER = os.getenv("MYSQL_USER")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
MYSQL_HOST = os.getenv("MYSQL_HOST")
MYSQL_PORT = os.getenv("MYSQL_PORT")
MYSQL_DB = os.getenv("MYSQL_DB")

engine = create_engine(

    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
    f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"

)


# LOAD DATA
query = """
SELECT

question,
reference_answer,
retrieved_context,
generated_feedback

FROM feedback_evaluation

WHERE generated_feedback IS NOT NULL
AND generated_feedback <> ''
"""

df = pd.read_sql(query, engine)

print(f"\nEvaluation Records : {len(df)}")

if len(df) == 0:
    exit()

# =====================================
# REMOVE DUPLICATE CONTEXTS
# =====================================

def clean_context(context):

    if pd.isna(context):
        return ""

    chunks = str(context).split("\n\n")

    chunks = list(dict.fromkeys(chunks))

    return "\n\n".join(chunks)


df["retrieved_context"] = df["retrieved_context"].apply(clean_context)

# =====================================
# LLM
# =====================================

ollama_llm = LangchainLLMWrapper(

    ChatOllama(

        model="qwen2.5:3b",

        temperature=0

    )
)

embedding_model = LangchainEmbeddingsWrapper(

    HuggingFaceEmbeddings(

        model_name="sentence-transformers/all-MiniLM-L6-v2"

    )
)

# =====================================
# EVALUATE
# =====================================

all_results = []
for i in range(len(df)):
    print("=" * 60)
    print(f"Evaluating Record {i+1}/{len(df)}")
    sample = df.iloc[i]
    dataset = Dataset.from_dict({
        "question":[sample["question"]],
        "answer":[sample["generated_feedback"]],
        "contexts":[
            [sample["retrieved_context"]]
        ],
        "ground_truth":[sample["reference_answer"]]
    })

    try:
        result = evaluate(
            dataset,
            metrics=[
                faithfulness,
                answer_relevancy,
                context_precision,
                context_recall
            ],
            llm=ollama_llm,
            embeddings=embedding_model
        )
        
        row = result.to_pandas()
        all_results.append(row)

        pd.concat(
            all_results,
            ignore_index=True
        ).to_csv(
            "ragas_results.csv",
            index=False
        )

        print("✓ Success")

    except Exception as e:

        print(f"✗ Failed : {e}")

        failed = pd.DataFrame({

            "faithfulness":[None],

            "answer_relevancy":[None],

            "context_precision":[None],

            "context_recall":[None]

        })

        all_results.append(failed)

        pd.concat(
            all_results,
            ignore_index=True
        ).to_csv(
            "ragas_results.csv",
            index=False
        )

# =====================================
# FINAL RESULTS
# =====================================

result_df = pd.concat(
    all_results,
    ignore_index=True
)

print("\n")
print("=" * 60)
print("Top-k  = 20 RAGAS RESULTS")
print("=" * 60)

for metric in [

    "faithfulness",

    "answer_relevancy",

    "context_precision",

    "context_recall"

]:

    valid = result_df[metric].dropna()

    if len(valid):

        print(f"{metric:<20}: {valid.mean():.4f}")

    else:

        print(f"{metric:<20}: NaN")

print("\nSaved to ragas_results.csv")