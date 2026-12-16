#clean_dataset.py
import pandas as pd

# =====================================
# LOAD DATASET
# =====================================

df = pd.read_excel(
    "data/raw/lecture_notes.xlsx"
)

print("Original Shape:")
print(df.shape)

# REMOVE DUPLICATES

df = df.drop_duplicates()


# REMOVE EMPTY ROWS

required_columns = [
    "topic",
    "subtopic",
    "input_text",
    "question",
    "reference_answer",
    "type"
]

df = df.dropna(
    subset=required_columns
)

# =====================================
# CLEAN TEXT
# =====================================

for col in required_columns:

    df[col] = (
        df[col]
        .astype(str)
        .str.strip()
        .str.replace(
            r"\s+",
            " ",
            regex=True
        )
    )

# =====================================
# VALIDATE TYPE
# =====================================

valid_types = [
    "short",
    "long"
]

df = df[
    df["type"]
    .str.lower()
    .isin(valid_types)
]

# =====================================
# SAVE
# =====================================

df.to_csv(
    "data/processed/cleaned_dataset.csv",
    index=False
)

print("\nCleaned Shape:")
print(df.shape)

print(
    "\nSaved:"
)

print(
    "data/processed/cleaned_dataset.csv"
)