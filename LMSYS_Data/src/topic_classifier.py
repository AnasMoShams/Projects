import re

import pandas as pd

# Each keyword is a small regex. Generic words (language, function, explain,
# learning) were removed because they caused wrong labels
topic_categories = {
    "Programming & Technology": [
        "python", "programming", "coding", "code", "software", "javascript",
        "java", "debug", "algorithm", "database", "api", "machine learning",
        "artificial intelligence", "html", "css", "sql", "computer", "query",
    ],
    "Education & Science": [
        "science", "math", "mathematics", "physics", "chemistry", "biology",
        "research", "theory", "education", "experiment", "newton", "gravity",
    ],
    "Writing & Content Creation": [
        # Also matches "write me a short email", not only "write an email"
        r"write (?:me )?(?:a |an )?(?:\w+ )?(?:essay|email|article|report|summary|letter)",
        "blog post", "rewrite", "paraphrase", "summarize", "proofread",
    ],
    "General Knowledge": [
        "history", "geography", "capital of", "general knowledge", "who invented",
        "when did", "where is", "population of", "historical event",
    ],
    "Business": [
        "business", "marketing", "finance", "financial", "economy", "company",
        "investment", "startup", "management", "accounting", "profit", "revenue",
    ],
    "Health & Lifestyle": [
        "health", "fitness", "diet", "exercise", "sleep", "gym", "nutrition",
        "food", "weight loss", "medical", "workout",
    ],
    "Creative & Entertainment": [
        "creative writing", "story", "poem", "poetry", "fiction", "joke",
        "funny", "movie", "film", "music", "song", "game", "gaming", "roleplay",
    ],
    "Advice & Recommendations": [
        "recommend", "recommendation", "should i", "help me decide", "advice",
        "suggestion", "pros and cons", "best option", "which is better",
    ],
    "Translation & Languages": [
        "translate", "translation", "grammar", "vocabulary", "pronunciation",
        "english to", "foreign language", "linguistic", "punctuation",
    ],
}

all_categories = list(topic_categories) + ["Other"]

# Compile once: much faster than rebuilding the patterns for every conversation.
# "s?" also catches plurals (poems, recommendations)
PATTERNS = {
    category: re.compile(r"\b(?:" + "|".join(words) + r")s?\b")
    for category, words in topic_categories.items()
}


def normalize_text(text):
    if not isinstance(text, str):
        return ""
    text = re.sub(r"[^a-z0-9]+", " ", text.lower())
    return text.strip()


def classify_topic(text):
    text = normalize_text(text)
    # A conversation can belong to more than one topic
    topics = [category for category, pattern in PATTERNS.items() if pattern.search(text)]
    return topics or ["Other"]


def classify_dataset(data, text_column="user_text"):
    if text_column not in data.columns:
        raise ValueError(f"Column '{text_column}' was not found")

    result = data.copy()
    result["topics"] = result[text_column].apply(classify_topic)
    result["num_topics"] = result["topics"].apply(len)
    result["is_multi_topic"] = result["num_topics"] > 1
    return result


def validate_dataset_integrity(original, classified):
    # Classification must only add columns, never change the data
    return {
        "same_rows": len(original) == len(classified),
        "same_ids": original["conversation_id"].equals(classified["conversation_id"]),
        "same_text": original["user_text"].equals(classified["user_text"]),
    }


def get_classification_summary(data):
    counts = data["topics"].explode().value_counts().reindex(all_categories, fill_value=0)

    summary = pd.DataFrame({
        "Topic": counts.index,
        "Frequency": counts.values,
        "Percentage": (counts.values / max(len(data), 1) * 100).round(2),
    })
    return summary.sort_values("Frequency", ascending=False, ignore_index=True)

