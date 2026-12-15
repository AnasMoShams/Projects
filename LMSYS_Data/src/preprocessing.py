from pathlib import Path
import pandas as pd


def extract_text(messages, who):
    
    chunks = []
    for msg in messages:
        content = msg.get("content")
        if content and msg.get("role") == who:
            chunks.append(content.strip())
    return " ".join(chunks)


def clean_data(table):
    # Remove duplicate conversations first
    table = table.drop_duplicates(subset="conversation_id").copy()

    # Names must match what the other files expect(user_text, assistant_text)
    table["user_text"] = table["conversation"].apply(lambda c: extract_text(c, "user"))
    table["assistant_text"] = table["conversation"].apply(lambda c: extract_text(c, "assistant"))

    # Filter out empty interactions
    table = table[(table["user_text"] != "") & (table["assistant_text"] != "")]

    # Flag repeated user prompts instead of deleting them
    table["is_repeated_prompt"] = table["user_text"].duplicated(keep=False)

    return table.reset_index(drop=True)


def main():
    raw_table = pd.read_parquet(r"E:\project_DS\LMSYS_Data\data\raw\sample.parquet")
    clean_table = clean_data(raw_table)

    
    print(f"Raw rows: {len(raw_table)}")
    print(f"Clean rows: {len(clean_table)}")
    print(f"Removed: {len(raw_table) - len(clean_table)}")
    print(f"Repeated prompts: {clean_table['is_repeated_prompt'].sum()}")

    
    clean_table.to_parquet(r"E:\project_DS\LMSYS_Data\data\processed\clean.parquet", index=False)


if __name__ == "__main__":
    main()