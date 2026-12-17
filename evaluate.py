"""Evaluate held-out examples and write aggregate metrics and error identifiers."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import random

from extraction_cases import CASES
from extract import extract
from lexicon import FILM_NEGATIVE, FILM_POSITIVE, LEXICON
from sentiment import analyze


def ratio(a, b):
    return a / b if b else 0.


def extraction_scores():
    scores, failures = {}, []
    for category, samples in CASES.items():
        tp = fp = fn = 0
        for text, expected in samples:
            predictions = extract(text)[category]
            expected = [] if expected is None else [expected]
            canon = lambda items: Counter(json.dumps(x, sort_keys=True, ensure_ascii=False) for x in items)
            actual, target = canon(predictions), canon(expected)
            tp += sum((actual & target).values())
            fp += sum((actual - target).values())
            fn += sum((target - actual).values())
            if actual != target:
                failures.append({"category": category, "text": text, "expected": expected, "found": predictions})
        scores[category] = {"n": len(samples), "tp": tp, "fp": fp, "fn": fn,
                            "precision": ratio(tp, tp+fp), "recall": ratio(tp, tp+fn)}
    return scores, failures


def sentiment_scores(path):
    pools = {"0": [], "1": []}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE):
            if row.get("label") in pools and row.get("document", "").strip():
                pools[row["label"]].append((row["id"], row["document"]))
    rng = random.Random(42)
    samples = [(id_, text, "positive" if key == "1" else "negative")
               for key, group in pools.items() for id_, text in rng.sample(group, 200)]
    results, failures = {}, []
    for mode, rules in (("lexicon_only", False), ("with_rules", True)):
        counts = Counter()
        for id_, text, truth in samples:
            prediction = analyze(text, rules)
            label = prediction["label"]
            counts[truth, label] += 1
            if rules and label != truth:
                failures.append({"id": id_, "gold": truth, "prediction": label, "score": prediction["score"],
                                 "terms": [entry["lexeme"] for entry in prediction["matches"]]})
        classes = ["negative", "positive"]
        predictions = classes + ["neutral"]
        f1 = []
        for cls in classes:
            true_positive = counts[cls, cls]
            actual_count = sum(counts[cls, pred] for pred in predictions)
            guessed_count = sum(counts[gold, cls] for gold in classes)
            f1.append(ratio(2 * true_positive, actual_count + guessed_count))
        results[mode] = {"rows": len(samples), "accuracy": sum(counts[x, x] for x in classes) / len(samples),
                         "macro_f1": sum(f1) / 2, "neutral": sum(counts[x, "neutral"] for x in classes),
                         "matrix": {x: {y: counts[x, y] for y in predictions} for x in classes}}
    return results, failures


def rule_examples():
    examples = [
        ("좋다", "positive"), ("좋지 않다", "negative"), ("안 좋다", "negative"),
        ("좋지 않지 않다", "positive"), ("나쁘지 않다", "positive"),
        ("매우 좋다", "positive"), ("아주 나쁘다", "negative"),
        ("영화는 정말 재미있다", "positive"), ("조금 지루하다", "negative"),
        ("좋지는 않다", "negative"), ("훌륭하다. 안 친절하다", "neutral"),
        ("안 나쁘다", "positive"),
    ]
    return [{"text": text, "expected": expected, "lexicon_only": analyze(text, False)["score"],
             "with_rules": analyze(text)["score"], "label": analyze(text)["label"]}
            for text, expected in examples]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nsmc", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    extraction, extraction_failures = extraction_scores()
    sentiment, sentiment_failures = sentiment_scores(args.nsmc)
    report = {"lexicon_terms": len(LEXICON), "film_terms": len(set((FILM_POSITIVE + FILM_NEGATIVE).split())),
              "extraction": extraction, "extraction_failures": extraction_failures, "sentiment": sentiment,
              "rule_examples": rule_examples()}
    assert all(row["label"] == row["expected"] for row in report["rule_examples"])
    for name, payload in (("metrics", report), ("sentiment_errors", sentiment_failures)):
        (args.output / f"{name}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                                                  encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
