import numpy as np
import pandas as pd

from topic_classifier import all_categories

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Keys must match topic_categories exactly; "Other" is the fallback
topic_descriptions = {
    "Programming & Technology": "Questions related to programming, coding, software, computers and technology.",
    "Education & Science": "Questions related to studying, mathematics, science, academic subjects and research.",
    "Writing & Content Creation": "Requests related to writing, editing, proofreading, summarizing and creating content.",
    "General Knowledge": "Questions related to history, geography, facts, famous people and world events.",
    "Business": "Questions related to business, marketing, finance, startups, sales and management.",
    "Health & Lifestyle": "Questions related to health, medicine, nutrition, fitness, sleep and daily habits.",
    "Creativity & Entertainment": "Requests related to stories, poetry, jokes, games, movies, music and role-play.",
    "Advice & Recommendations": "Requests for advice, suggestions, recommendations and help with decisions.",
    "Translation & Languages": "Questions related to translation, vocabulary, pronunciation and language learning.",
    "Other": "Discussion topics that do not fit into any of the major categories.",
}

if list(topic_descriptions) != all_categories:
    raise AssertionError("topic_descriptions must equal all_categories")

def load_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL_NAME)


def assign_topics(scores, labels, margin):
    topics = []
    for row in scores:
        best = row.max()
        chosen = [label for label, score in zip(labels, row) if score >= best - margin]

        if len(chosen) > 1 and "Other" in chosen:
            chosen.remove("Other")
        topics.append(chosen)
    return topics


def classify_dataset_embedding(data, model, text_column="user_text", margin=0.05, max_chars=1000):

    labels = list(topic_descriptions)

    texts = data[text_column].fillna("").str[:max_chars].tolist()

    # normalize_embeddings
    label_vectors = model.encode([topic_descriptions[label] for label in labels],
                                 normalize_embeddings=True)
    text_vectors = model.encode(texts, batch_size=64, normalize_embeddings=True,
                                show_progress_bar=True)

    scores = text_vectors @ label_vectors.T

    result = data.copy()
    result["topics"] = assign_topics(scores, labels, margin)
    result["num_topics"] = result["topics"].apply(len)
    result["is_multi_topic"] = result["num_topics"] > 1
    return result

# ------------------------------------------
# Test: chakes the logic without real model
# ------------------------------------------

if __name__ == "__main__":

    labels = ["A", "B", "Other"]
    scores = np.array([
        [0.9, 0.1, 0.2],
        [0.50, 0.48, 0.1],
        [0.30, 0.1, 0.29]
    ])

    if assign_topics(scores, labels, 0.05) != [["A"], ["A", "B"], ["A"]]:
        raise AssertionError("assign_topics failed")

    class FakeModel:
        def encode(self, texts, **kwargs):
            vectors = np.zeros((len(texts), len(topic_descriptions)))

            for i, text in enumerate(texts):
                if text.startswith("Programming"):
                    vectors[i, 0] = 1
                elif text.startswith("Business"):
                    vectors[i, 4] = 1
                elif "programming, coding" in text:
                    vectors[i, 0] = 1
                elif "business, marketing" in text:  
                    vectors[i, 4] = 1
                else:
                    vectors[i, -1] = 1

            return vectors

    data = pd.DataFrame({"user_text": ["Programming help", "Business plan"]})

    result = classify_dataset_embedding(data, FakeModel())

    if result["topics"].tolist() != [["Programming & Technology"], ["Business"]]:
        raise AssertionError("Classification failed")

    print("All tests passed!")