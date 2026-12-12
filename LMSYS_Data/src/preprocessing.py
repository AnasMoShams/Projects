from pathlib import Path
import pandas as pd

base_dir = Path(__file__).resolve().parents[1]
src_file = base_dir / "data" / "raw" / "sample.parquet"
dest_file = base_dir / "data" / "processed" / "clean.parquet"

def extract_text(messages, who):
    # Pull out all messages from the specified role
    chunks = []
    for msg in messages:
        content = msg.get("content")
        if content and msg.get("role") == who:
            chunks.append(content.strip())
    return " ".join(chunks)

def clean_data(table):
    # Remove exact duplicates first
    table = table.drop_duplicates(subset="conversation_id").copy()
    
    # Split conversation into user/bot parts
    table["user_msg"] = table["conversation"].apply(lambda c: extract_text(c, "user"))
    table["bot_msg"] = table["conversation"].apply(lambda c: extract_text(c, "assistant"))
    
    # Filter out empty interactions
    table = table[(table["user_msg"] != "") & (table["bot_msg"] != "")]
    
    # Flag repeated user prompts (allows multi-turn with same prompt)
    table["dup_flag"] = table["user_msg"].duplicated(keep=False)
    
    return table.reset_index(drop=True)

def main():
    raw_table = pd.read_parquet(src_file)
    clean_table = clean_data(raw_table)
    
    # Stats
    print(f"Raw rows: {len(raw_table)}")
    print(f"Clean rows: {len(clean_table)}")
    print(f"Removed: {len(raw_table) - len(clean_table)}")
    print(f"Repeated prompts: {clean_table['dup_flag'].sum()}")
    
    # Write output
    dest_file.parent.mkdir(parents=True, exist_ok=True)
    clean_table.to_parquet(dest_file, index=False)

if __name__ == "__main__":
    main()