import numpy as np
import pandas as pd

from topic_classifier import all_categories

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Written from the labeling guide (the same definitions used for the hand labels).
# The model compares each conversation with these sentences by meaning
topic_descriptions = {
    "Programming & Technology": "Programming, writing or debugging code, software, computers, databases and technology questions.",
    "Education & Science": "Explaining science, mathematics, physics, chemistry, biology and other academic concepts.",
    "Writing & Content Creation": "Writing, editing, rewriting or summarizing text such as emails, essays, articles and reports.",
    "General Knowledge": "Factual questions about people, places, history, geography and how the world works.",
    "Business": "Business, marketing, finance, companies, startups, investment and management.",
    "Health & Lifestyle": "Health, medical questions, fitness, diet, nutrition, sleep and everyday lifestyle.",
    "Creative & Entertainment": "Creative stories, poems, jokes, role-play, games, movies and music.",
    "Advice & Recommendations": "Asking for advice, recommendations, opinions or help deciding between options.",
    "Translation & Languages": "Translating text between languages, grammar, vocabulary and learning languages.",
    "Other": "Greetings, small talk, test messages, questions about the assistant itself, or anything that fits none of the other topics.",
}

# Same category names and order as the keyword classifier
assert list(topic_descriptions) == all_categories


def load_model():
    # Imported here so the tests below run without installing the library
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL_NAME)


def assign_topics(scores, labels, margin):
    # A topic is kept if its score is close to the best one (multi-label)
    topics = []
    for row in scores:
        best = row.max()
        chosen = [label for label, score in zip(labels, row) if score >= best - margin]

        # "Other" next to a real topic would contradict itself
        if len(chosen) > 1 and "Other" in chosen:
            chosen.remove("Other")
        topics.append(chosen)
    return topics


def classify_dataset_embedding(data, model, text_column="user_text", margin=0.05, max_chars=1000):
    # The margin is a first guess and was not tuned on the labeled data
    labels = list(topic_descriptions)

    # Long pasted code does not help to find the topic, and it slows the model down
    texts = data[text_column].fillna("").str[:max_chars].tolist()

    # normalize_embeddings=True makes the dot product equal to cosine similarity
    label_vectors = model.encode([topic_descriptions[label] for label in labels],
                                 normalize_embeddings=True)
    text_vectors = model.encode(texts, batch_size=64, normalize_embeddings=True,
                                show_progress_bar=True)

    scores = text_vectors @ label_vectors.T

    # Same output columns as the keyword classifier, so evaluation works unchanged
    result = data.copy()
    result["topics"] = assign_topics(scores, labels, margin)
    result["num_topics"] = result["topics"].apply(len)
    result["is_multi_topic"] = result["num_topics"] > 1
    return result


# Runs only with "python src/embedding_classifier.py": checks the logic without the real model
if __name__ == "__main__":
    labels = ["A", "B", "Other"]
    scores = np.array([[0.9, 0.1, 0.2],      # clear winner
                       [0.50, 0.48, 0.1],    # two close topics
                       [0.30, 0.1, 0.29]])   # "Other" is close, but a real topic wins
    assert assign_topics(scores, labels, 0.05) == [["A"], ["A", "B"], ["A"]]

    class FakeModel:
        # Gives each text a one-hot vector based on its first word
        def encode(self, texts, **kwargs):
            vectors = np.zeros((len(texts), len(topic_descriptions)))
            names = list(topic_descriptions)
            for i, text in enumerate(texts):
                first = text.split()[0].strip(",.") if text.split() else ""
                for j, name in enumerate(names):
                    if first == name.split()[0]:
                        vectors[i, j] = 1
            return vectors

    data = pd.DataFrame({"conversation_id": ["1", "2"],
                         "user_text": ["Programming help", "Business plan"]})
    result = classify_dataset_embedding(data, FakeModel())
    assert result["topics"].tolist() == [["Programming & Technology"], ["Business"]]
    print("All tests passed")

