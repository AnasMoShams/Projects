import re

import pandas as pd

# Each keyword is a small regex. Generic words (language, function, explain, learning) were removed because they caused wrong labels
# Match every entry with: re.search(rf"(?<!\w)(?:{entry})(?!\w)", text, re.IGNORECASE)
topic_categories = {
    "Programming & Technology": [
        "python", "programming", "coding", "code", "software",
        "javascript", "java", "debug", "algorithm", "database",
        "api", "machine learning", "artificial intelligence",
        "html", "css", "sql", "computer", "query",
        r"c\+\+",  # "+" is a special regex character, so escape it
    ],
    "Education & Science": [
        "homework", "exam", "university", "physics", "chemistry",
        "biology", "mathematics", "calculus", "theorem", "equation",
        "scientific", "experiment", "photosynthesis", "thermodynamics",
    ],
    "Writing & Content Creation": [
        "essay", "article", "blog post", "cover letter", "proofread",
        "paraphrase", "rewrite", "grammar", "paragraph", "headline",
        "press release", "product description",
        r"summari[sz]e",  # American and British spelling
    ],
    "General Knowledge": [
        "history", "geography", "capital of", "population of",
        "world war", "ancient", "invented", "discovered",
        "president", "empire", "world record",
    ],
    "Business": [
        "business", "marketing", "startup", "company", "investment",
        "revenue", "sales", "profit", "entrepreneur", "finance",
        "supply chain", "business plan", "swot analysis",
    ],
    "Health & Lifestyle": [
        "health", "symptoms", "disease", "medicine", "doctor",
        "diet", "nutrition", "workout", "exercise routine", "sleep",
        "mental health", "weight loss", "meal plan",
    ],
    "Creativity & Entertainment": [
        "story", "poem", "lyrics", "joke", "riddle", "movie",
        "music", "video game", "screenplay", "fan fiction",
        r"role[\s-]?play(?:ing)?",  # roleplay, role play, role-playing
    ],
    "Advice & Recommendations": [
        "advice", "suggestions", "pros and cons", "help me decide",
        "should i", "what would you do",
        r"recommend(?:ations?|ed)?",  # recommend, recommended, recommendations
        r"any (?:tips|ideas)",
    ],
    "Translation & Languages": [
        "translate", "translation", "how do you say", "vocabulary",
        "pronunciation", "synonym", "conjugation",
        r"(?:in|into|to) (?:english|arabic|french|spanish|german|chinese)",  # target language
    ],
}

all_categories = list(topic_categories) + ["Other"]

# Compile patterns once for better performace
PATTERNS = {
    category: re.compile(r"\b(?:" + "|".join(words) + r")s?\b")
    for category, words in topic_categories.items()
}


def normalize_text(text):
    if not isinstance(text, str):
        return ""
    text = re.sub(r"[^a-z0-9]+", " ", text.lower())
    return text.strip()

# get all matching topics or "Other" 
def classify_topic(text):
    text = normalize_text(text)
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

