  
from pathlib import Path

from datasets import load_dataset


RAW_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "sample.parquet"


def main(sample_size=20_000, seed=42):
    
    ds = load_dataset("lmsys/lmsys-chat-1m", split="train")

    english = ds.filter(lambda row: row["language"] == "English")

    # Fixed seed gives the same sample every run
    sample = english.shuffle(seed=seed).select(range(sample_size))

    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    sample.to_parquet(str(RAW_PATH))


if __name__ == "__main__":
    main()