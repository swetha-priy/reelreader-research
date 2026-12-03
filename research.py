"""Train both models on identical records and compare held-out predictions."""
import argparse
import csv
import hashlib
import json
import re
import tarfile
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline

from dataset import split_reviews
from sentiment import MODEL, OUTPUT, URL, train

ROOT = Path(__file__).resolve().parent
NEGATION = re.compile(r"\b(?:no|never|not)\b|n['’]t\b", re.I)


def normalized(text):
    return " ".join(text.casefold().split())


def read_test(archive, development):
    seen = {normalized(text) for text, _ in development}
    reviews = []
    dropped = 0
    with tarfile.open(archive, "r|gz") as corpus:
        for item in corpus:
            match = re.fullmatch(r"aclImdb/test/(pos|neg)/\d+_\d+\.txt", item.name)
            if match and item.isfile():
                with corpus.extractfile(item) as stream:
                    text = stream.read().decode().replace("<br />", " ")
                key = normalized(text)
                if key in seen:
                    dropped += 1
                    continue
                seen.add(key)
                reviews.append((item.name, text, int(match[1] == "pos")))
    if not reviews:
        raise ValueError("No eligible labeled reviews in aclImdb/test.")
    return reviews, dropped


def baseline():
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2,
                                         max_features=50000, sublinear_tf=True),
                         LogisticRegression(max_iter=500, random_state=42))


def metrics(y, pred):
    return {"n": len(y), "accuracy": float(accuracy_score(y, pred)),
            "macro_f1": float(f1_score(y, pred, labels=[0, 1], average="macro", zero_division=0)),
            "confusion_true_rows_neg_pos": confusion_matrix(y, pred, labels=[0, 1]).tolist()}


def comparison(y, linear, recurrent):
    # The same review contributes to both systems in each resample.
    delta = (recurrent == y).astype(int) - (linear == y).astype(int)
    rng = np.random.default_rng(42)
    draws = [rng.choice(delta, size=len(y)).mean() for _ in range(2000)]
    return {"lstm_minus_baseline_accuracy": float(delta.mean()),
            "paired_bootstrap_95_interval": np.quantile(draws, [.025, .975]).tolist()}


def run(args):
    import tensorflow as tf
    args.archive = args.archive or tf.keras.utils.get_file("aclImdb_v1.tar.gz", origin=URL)
    train(args, tf)
    training, validation = split_reviews(args.archive)
    linear = baseline()
    texts, labels = zip(*training)
    linear.fit(list(texts), labels)
    model = tf.keras.models.load_model(MODEL, compile=False)

    def predict_lstm(texts):
        batches = tf.data.Dataset.from_tensor_slices(tf.constant(texts)).batch(64)
        return model.predict(batches, verbose=0).reshape(-1)

    reviews, dropped = read_test(args.archive, training + validation)
    ids, texts, labels = zip(*reviews)
    y = np.asarray(labels)
    ps = linear.predict_proba(list(texts))[:, 1]
    qs = predict_lstm(list(texts))
    masks = {"all": np.ones(len(y), dtype=bool),
             "contains_negation_marker": np.array([bool(NEGATION.search(t)) for t in texts]),
             "over_200_whitespace_words": np.array([len(t.split()) > 200 for t in texts])}
    report = {"seed": 42, "epochs_limit": args.epochs, "tensorflow": tf.__version__,
              "excluded_duplicate_test_records": dropped,
              "membership_sha256": hashlib.sha256("\n".join(ids).encode()).hexdigest(),
              "test": {}, "negation_pairs_correct_out_of_6": {}}
    for name, mask in masks.items():
        if mask.any():
            report["test"][name] = {"baseline": metrics(y[mask], ps[mask] >= .5),
                                    "lstm": metrics(y[mask], qs[mask] >= .5)}
    report.update(comparison(y, ps >= .5, qs >= .5))
    pairs = json.loads((ROOT / "probes.json").read_text(encoding="utf8"))["en"]
    probes = [text for pair in pairs for text in pair]
    for name, scores in [("baseline", linear.predict_proba(probes)[:, 1]),
                         ("lstm", predict_lstm(probes))]:
        report["negation_pairs_correct_out_of_6"][name] = int(
            np.sum((scores[::2] >= .5) & (scores[1::2] < .5)))
    with (OUTPUT / "test_predictions.csv").open("w", newline="", encoding="utf8") as file:
        writer = csv.writer(file)
        writer.writerow(["source_id", "label", "baseline_positive_score", "lstm_positive_score",
                         "negation_marker", "over_200_words"])
        writer.writerows(zip(ids, y, ps, qs, masks["contains_negation_marker"],
                             masks["over_200_whitespace_words"]))
    summary = json.dumps(report, indent=2)
    (OUTPUT / "research_results.json").write_text(summary, encoding="utf8")
    print(summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--epochs", default=6, type=int)
    args = parser.parse_args()
    if args.epochs < 1:
        parser.error("--epochs must be positive.")
    run(args)
