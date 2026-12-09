import pandas as pd
import re
import json


# Topic categories
topic_categories = {

    "Programming & Technology": [
        "python", "programming", "coding", "code",
        "software", "javascript", "java", "debug",
        "function", "algorithm", "database", "api",
        "machine learning", "artificial intelligence",
        "html", "css", "sql", "computer", "technology"
    ],

    "Education & Science": [
        "science", "math", "mathematics", "physics",
        "chemistry", "biology", "research", "theory",
        "explain", "education", "experiment",
        "newton", "gravity", "learning"
    ],

    "Writing & Content Creation": [
        "write an essay", "write an email",
        "write an article", "write a report",
        "write a summary", "blog post",
        "rewrite", "paraphrase", "summarize",
        "proofread", "grammar correction"
    ],

    "General Knowledge": [
        "history", "geography", "capital of",
        "general knowledge", "who invented",
        "when did", "where is", "population of",
        "famous person", "historical event"
    ],

    "Business": [
        "business", "marketing", "finance",
        "financial", "economy", "company",
        "investment", "startup", "management",
        "accounting", "profit", "revenue"
    ],

    "Health & Lifestyle": [
        "health", "fitness", "diet", "exercise",
        "sleep", "gym", "nutrition", "food",
        "weight loss", "mental health",
        "medical", "workout"
    ],

    "Creative & Entertainment": [
        "creative writing", "short story",
        "poem", "poetry", "fiction",
        "joke", "funny", "movie", "film",
        "music", "song", "game", "gaming",
        "roleplay", "fantasy story"
    ],

    "Advice & Recommendations": [
        "recommend", "recommendation",
        "should i", "what should i",
        "help me decide", "advice",
        "suggestion", "pros and cons",
        "best option", "which is better"
    ],

    "Translation & Languages": [
        "translate", "translation",
        "language", "grammar", "vocabulary",
        "pronunciation", "english to",
        "translate into", "translate to",
        "linguistic", "punctuation"
    ]
}


all_categories = list(topic_categories.keys())
all_categories.append("Other")


# Extract text from prompt
def extract_prompt_text(prompt):

    if prompt is None:
        return ""

    if isinstance(prompt, float) and pd.isna(prompt):
        return ""

    prompt = str(prompt).strip()

    if prompt == "":
        return ""

    try:
        data = json.loads(prompt)

        if isinstance(data, list):
            text = ""

            for item in data:
                if isinstance(item, dict):
                    text += " " + str(item.get("content", ""))
                else:
                    text += " " + str(item)

            return text

        elif isinstance(data, str):
            return data

    except:
        return prompt

    return prompt


# Clean the text
def normalize_text(text):

    text = extract_prompt_text(text)

    text = text.lower()

    text = re.sub(r"[^a-z0-9\s]", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# Check if prompt is empty
def handle_empty_prompt(prompt):

    text = normalize_text(prompt)

    if text == "":
        return True

    return False


# Classify one prompt
def classify_topic(prompt):

    if handle_empty_prompt(prompt):
        return ["Other"]

    text = normalize_text(prompt)

    topics = []

    for category in topic_categories:

        keywords = topic_categories[category]

        for word in keywords:

            word = normalize_text(word)

            pattern = r"(?<![a-z0-9])" + re.escape(word) + r"(?![a-z0-9])"

            if re.search(pattern, text):

                topics.append(category)

                break

    if len(topics) == 0:
        topics.append("Other")

    return topics


# Check if prompt has more than one topic
def detect_multiple_topics(topics):

    if len(topics) > 1:
        return True

    return False


# Check if topics are valid
def validate_topics(topics):

    new_topics = []

    for topic in topics:

        if topic in all_categories:

            if topic not in new_topics:
                new_topics.append(topic)

    if len(new_topics) == 0:
        return ["Other"]

    if len(new_topics) > 1 and "Other" in new_topics:
        new_topics.remove("Other")

    return new_topics


# Classify a full dataset
def classify_dataset(data, prompt_column="prompt"):

    if prompt_column not in data.columns:
        raise ValueError("Prompt column was not found")

    result = data.copy()

    result["topics"] = result[prompt_column].apply(classify_topic)

    result["topics"] = result["topics"].apply(validate_topics)

    result["num_topics"] = result["topics"].apply(len)

    result["is_multi_topic"] = result["topics"].apply(
        detect_multiple_topics
    )

    return result


# Check if original data is still the same
def validate_dataset_integrity(original, classified):

    checks = {}

    checks["same_rows"] = len(original) == len(classified)

    if "id" in original.columns:
        checks["same_ids"] = original["id"].equals(classified["id"])

    if "prompt" in original.columns:
        checks["same_prompts"] = original["prompt"].equals(
            classified["prompt"]
        )

    checks["no_empty_topics"] = classified["topics"].apply(
        lambda x: len(x) > 0
    ).all()

    checks["valid_categories"] = classified["topics"].apply(
        lambda x: all(topic in all_categories for topic in x)
    ).all()

    checks["no_duplicates"] = classified["topics"].apply(
        lambda x: len(x) == len(set(x))
    ).all()

    checks["correct_multi_topic"] = classified.apply(
        lambda row: row["is_multi_topic"] == (row["num_topics"] > 1),
        axis=1
    ).all()

    return checks


# Get topic summary
def get_classification_summary(data):

    counts = {}

    for topics in data["topics"]:

        for topic in set(topics):

            if topic not in counts:
                counts[topic] = 0

            counts[topic] += 1

    summary_data = []

    for topic in all_categories:

        frequency = counts.get(topic, 0)

        if len(data) > 0:
            percentage = round((frequency / len(data)) * 100, 2)
        else:
            percentage = 0

        summary_data.append({
            "Topic": topic,
            "Frequency": frequency,
            "Percentage": percentage
        })

    summary = pd.DataFrame(summary_data)

    summary = summary.sort_values(
        by="Frequency",
        ascending=False
    )

    return summary.reset_index(drop=True)
