from pathlib import Path
import pandas as pd


root = Path(__file__).resolve().parents[1]
raw_path = root / "data" / "raw" / "sample.parquet"
clean_path = root / "data" / "processed" / "clean.parquet"


def join_turns(conversation, role):

    texts = [(turn["content"] or "").strip() for turn in conversation if turn["role"] == role]
    return "\n".join(text for text in texts if text)


def clean_data(df):

    df = df.drop_duplicates(subset="conversation_id").copy()

    df["user_text"] = df["conversation"].apply(join_turns, role="user")
    df["assistant_text"] = df["conversation"].apply(join_turns, role="assistant")

    df = df[(df["user_text"] != "") & (df["assistant_text"] != "")]

    df["is_repeated_prompt"] = df["user_text"].duplicated(keep=False)

    return df.reset_index(drop=True)


def main():
    raw = pd.read_parquet(raw_path)
    clean = clean_data(raw)

    # These numbers go into the Data section of the report
    print("Raw rows:", len(raw))
    print("Clean rows:", len(clean))
    print("Removed:", len(raw) - len(clean))
    print("Repeated prompts:", clean["is_repeated_prompt"].sum())

    clean_path.parent.mkdir(parents=True, exist_ok=True)
    clean.to_parquet(clean_path, index=False)


if __name__ == "__main__":
    main()