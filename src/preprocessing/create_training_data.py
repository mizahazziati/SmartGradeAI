#create_training_data.py
import pandas as pd

# =====================================
# LOAD CLEAN DATA
# =====================================

df = pd.read_csv(
    "data/processed/cleaned_dataset.csv"
)

# =====================================
# CREATE INPUT
# =====================================

def build_input(row):

    return f"""
Generate a {row['type']} question.

Topic:
{row['topic']}

Subtopic:
{row['subtopic']}

Context:
{row['input_text']}

Question:
""".strip()


df["input"] = df.apply(
    build_input,
    axis=1
)

df["target"] = df[
    "question"
]

# =====================================
# SAVE
# =====================================

df.to_csv(
    "data/processed/t5_dataset.csv",
    index=False
)

print(
    "T5 dataset created."
)