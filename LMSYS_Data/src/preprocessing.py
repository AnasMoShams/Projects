import pandas as pd
import numpy as np
import re

# Load the datasets
train_df = pd.read_csv(r"E:\project_DS\LMSYS_Data\data\rew\train.csv")
test_df = pd.read_csv(r"E:\project_DS\LMSYS_Data\data\rew\test.csv")
submission_df = pd.read_csv(r"E:\project_DS\LMSYS_Data\data\rew\sample_submission.csv")

datasets = {
    "train": train_df,
    "test": test_df,
    "submission": submission_df
    }

# Data Cleaning Analysis

def analyze_data(df, name):
    print(f"\n ------ {name} --------")
    print("\nShape:", df.shape)
  
    print("\nMissing values:\n", df.isnull().sum())

    if "id" in df.columns:
        print("\nDuplicate IDs:\n", df["id"].duplicated().sum())

    print("\nDuplicate Rows:\n", df.duplicated().sum())

    text_columns = ["prompt", "response_a", "response_b"]

    for col in text_columns:
        if col in df.columns:
            empty_count = (df[col].isna() |df[col].astype(str).str.strip().eq("")).sum()
            print(f"\nEmpty values in '{col}': {empty_count}")    
    print("\nData Types:")
    print(df.dtypes)

for name, df in datasets.items():
    analyze_data(df, name)
# ------------------------------------------------------------------------

# Text Analysis
def analyze_text(df, name):
    print(f"\n--------TEXT ANALYSIS: {name} --------")

    text_columns = ["prompt", "response_a", "response_b"]

    for col in text_columns:
        if col not in df.columns:
            continue

        text = df[col].dropna().astype(str)

        leading_spaces = text.apply(lambda x: x != x.lstrip()).sum()

        trailing_spaces = text.apply(lambda x: x != x.rstrip()).sum()

        newlins = text.str.contains(r"\n", regex=False).sum()

        tabs = text.str.contains(r"\t", regex=False).sum()

        unicode_count = text.apply(lambda x: any(ord(c) > 127 for c in x)).sum()

        # Special characters
        special_chars = text.apply(lambda x: any(not c.isalnum() and not c.isspace() for c in x)).sum()

    print(f"\nColumn: {col}")
    print("Leading Spaces:", leading_spaces)
    print("Trailing Spaces:", trailing_spaces)
    print("Newlines:", newlins)
    print("Tabs:", tabs)
    print("Unicode Characters:", unicode_count)
    print("Special Characters:", special_chars)

analyze_text(train_df, "TRAIN")
analyze_text(test_df, "TEST")   

# ------------------------------------------------------------------------
# Data Cleaning
def clean_data(df, name):
    df= df.copy()
    print(f"\n ------ Cleaning {name} --------")

    df = df.drop_duplicates()

    if "id" in df.columns:
        df = df.drop_duplicates(subset=["id"], keep="first")

    text_columns = ["prompt", "response_a", "response_b"]

    for col in text_columns:
        if col in df.columns:
            df[col] =  df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
            df[col] = df[col].replace( r"^\s*$",np.nan,regex=True)
    essential_columns = [col for col in text_columns if col in df.columns]
    if essential_columns:
        df = df.dropna(subset=essential_columns)

    winner_columns = ["winner_model_a", "winner_model_b", "winner_tie"] 
    if all(col in df.columns for col in winner_columns):

        valid_values = df[winner_columns].isin([0, 1]).all(axis=1)

        valid_sum = df[winner_columns].sum(axis=1) == 1

        valid_labels = valid_values & valid_sum

        print("\nInvalid winner labels:", (~valid_labels).sum())

    print("\nFinal shape:", df.shape)
    print(df.isnull().sum())

    return df


train_clean = clean_data(train_df, "train")
test_clean = clean_data(test_df, "test")

# Dat Integrity 
def check_integrity(original, cleand, name):
    print(f"\n------ Data Integrity Check: {name} --------")

    print("Original Rows:", len(original))
    print("Cleaned Rows:", len(cleand))
    print("Rows Removed:", len(original) - len(cleand))

    ids_preserved = original["id"].tolist() == cleand["id"].tolist()
    print("IDs Preserved:", ids_preserved)

    text_columns = [col for col in ["prompt", "response_a", "response_b"] if col in original.columns]

    for col in text_columns:
        print(f"{col} Complete Match:", original[col].equals(cleand[col]))

check_integrity(train_df, train_clean, "TRAIN")
check_integrity(test_df, test_clean, "TEST")

# save cleaned datasets
train_clean.to_csv(r"E:\project_DS\LMSYS_Data\data\processed\train_clean.csv", index=False)
test_clean.to_csv(r"E:\project_DS\LMSYS_Data\data\processed\test_clean.csv", index=False)
print("Saved cleaned datasets to 'data/processed/' directory")          