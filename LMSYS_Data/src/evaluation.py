import math
import numpy as np
import pandas as pd

from topic_classifier import all_categories


def parse_topics(value):
    return [topic.strip() for topic in str(value).split(";") if topic.strip()]


def evaluate_topics(annotated, predicted):
    data = annotated.merge(predicted[["conversation_id", "topics"]], on="conversation_id")

    data = data[data["true_topics"].astype(str).str.strip() != ""].copy()
    data["true_set"] = data["true_topics"].apply(lambda v: set(parse_topics(v)))
    data["pred_set"] = data["topics"].apply(set)


    used = set().union(*data["true_set"])
    unknown = used - set(all_categories)
    if unknown:
        raise ValueError(f"Unknown topic labels: {sorted(unknown)}")

    rows = []
    for category in all_categories:
        true = data["true_set"].apply(lambda s: category in s)
        pred = data["pred_set"].apply(lambda s: category in s)
        tp = (true & pred).sum()
        fp = (~true & pred).sum()
        fn = (true & ~pred).sum()

        precision = tp / (tp + fp) if tp + fp else None
        recall = tp / (tp + fn) if tp + fn else None
        f1 = 2 * precision * recall / (precision + recall) if precision and recall else None
        rows.append({"topic": category, "support": int(true.sum()), "precision": precision, "recall": recall, "f1": f1})

    table = pd.DataFrame(rows).round(3)
    exact_match = (data["true_set"] == data["pred_set"]).mean()
    return table, round(exact_match, 3), len(data)


def wilson_interval(correct, total, z=1.96):
    
    if total == 0:
        return None, None
    p = correct / total
    center = (p + z**2 / (2 * total)) / (1 + z**2 / total)
    margin = z * math.sqrt(p * (1 - p) / total + z**2 / (4 * total**2)) / (1 + z**2 / total)
    return round(center - margin, 3), round(center + margin, 3)


def evaluate_behaviors(annotated):

    data = annotated[annotated["is_correct"].astype(str).str.strip() != ""].copy()
    data["is_correct"] = data["is_correct"].astype(int)

    if not data["is_correct"].isin([0, 1]).all():
        raise ValueError("is_correct must contain only 0 or 1")

    rows = []
    for (behavior, source), group in data.groupby(["behavior", "source"]):
        correct = int(group["is_correct"].sum())
        low, high = wilson_interval(correct, len(group))
        rows.append({"behavior": behavior, "source": source, "reviewed": len(group),
                     "correct": correct, "precision": round(correct / len(group), 3),
                     "ci_low": low, "ci_high": high})
    return pd.DataFrame(rows)

# ---------------------------------------------
# Test for topic and behavior evaluation(by pd)
# ---------------------------------------------

if __name__ == "__main__":
    annotated = pd.DataFrame({
        "conversation_id": ["1", "2", "3", "4"],
        "true_topics": ["Business", "Other; Business", "Other", ""],
    })

    predicted = pd.DataFrame({
        "conversation_id": ["1", "2", "3", "4"],
        "topics": [["Business"], ["Business"], ["Programming & Technology"], ["Other"]],
    })

    table, exact_match, reviewed = evaluate_topics(annotated, predicted)
    business = table[table["topic"] == "Business"].iloc[0]

    if reviewed != 3:
        raise AssertionError("Reviewed count is incorrect")

    if business["precision"] != 1.0:
        raise AssertionError("Business precision is incorrect")

    if business["recall"] != 1.0:
        raise AssertionError("Business recall is incorrect")

    if not np.isclose(exact_match, 0.333):
        raise AssertionError("Exact match is incorrect")

    behavior_sample = pd.DataFrame({
        "behavior": ["sycophancy"] * 4,
        "source": ["assistant"] * 4,
        "is_correct": [1, 1, 0, 1],
    })

    result = evaluate_behaviors(behavior_sample)

    if result.loc[0, "precision"] != 0.75:
        raise AssertionError("Behavior precision is incorrect")

    if not (result.loc[0, "ci_low"] < 0.75 < result.loc[0, "ci_high"]):
        raise AssertionError("Confidence interval is incorrect")

    print("All tests passed")