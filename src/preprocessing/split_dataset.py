import pandas as pd

from sklearn.model_selection import train_test_split

# =====================================
# LOAD DATA
# =====================================

df = pd.read_csv(
    "data/processed/t5_dataset.csv"
)

# SPLIT

train_df, temp_df = train_test_split(
    df,
    test_size=0.2,
    random_state=42
)

valid_df, test_df = train_test_split(
    temp_df,
    test_size=0.5,
    random_state=42
)

# =====================================
# SAVE
# =====================================

train_df.to_csv(
    "data/splits/train.csv",
    index=False
)

valid_df.to_csv(
    "data/splits/valid.csv",
    index=False
)

test_df.to_csv(
    "data/splits/test.csv",
    index=False
)

print("\nDataset Split Complete")

print(f"Train: {len(train_df)}")
print(f"Valid: {len(valid_df)}")
print(f"Test : {len(test_df)}")