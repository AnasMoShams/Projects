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

def run_tests():
    assert parse_topics(" Business ; Other;") == ["Business", "Other"]

    # Topic evaluation (the last row is not annotated)
    annotated = pd.DataFrame({
        "conversation_id": [1, 2, 3, 4],
        "true_topics": ["Business", "Business; Health & Lifestyle", "Other", ""],
    })
    predicted = pd.DataFrame({
        "conversation_id": [1, 2, 3, 4],
        "topics": [["Business"], ["Business"], ["Health & Lifestyle"], ["Other"]],
    })
    table, exact_match, total = evaluate_topics(annotated, predicted)
    table = table.set_index("topic")
    assert total == 3 and exact_match == 0.333
    assert table.loc["Business", ["support", "precision", "recall", "f1"]].tolist() == [2, 1, 1, 1]
    assert table.loc["Health & Lifestyle", ["precision", "recall"]].tolist() == [0, 0]

    # Confidence interval
    assert wilson_interval(8, 10) == (0.49, 0.943)
    assert wilson_interval(0, 0) == (None, None)

    # Behavior evaluation (the last row is not reviewed)
    reviews = pd.DataFrame({
        "behavior": ["sycophancy"] * 4,
        "source": ["assistant"] * 4,
        "is_correct": [1, 0, 1, ""],
    })
    row = evaluate_behaviors(reviews).iloc[0]
    assert (row["reviewed"], row["correct"], row["precision"]) == (3, 2, 0.667)
    assert (row["ci_low"], row["ci_high"]) == wilson_interval(2, 3)

    # Invalid value must raise an error
    try:
        evaluate_behaviors(reviews.assign(is_correct=2))
    except ValueError:
        pass
    else:
        raise AssertionError("ValueError was not raised")

    print("All tests passed")


if __name__ == "__main__":
    run_tests()