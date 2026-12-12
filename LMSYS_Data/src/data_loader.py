from datasets import load_dataset
import os

def main(limit=20000, seed=42):
    # Load dataset
    source = load_dataset("lmsys/lmsys-chat-1m", split="train")
    
    english = source.filter(lambda x: x["language"] == "English")

    subset = english.shuffle(seed=seed).select(range(limit))
    
    os.makedirs(r"E:\project_DS\LMSYS_Data\data\raw", exist_ok=True)
    subset.to_parquet(r"E:\project_DS\LMSYS_Data\data\raw\sample.parquet")
    print("download done")


if __name__ == "__main__":
    main()
