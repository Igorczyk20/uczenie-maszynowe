import csv
import hashlib
import json
import re
from functools import partial
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parent
TRAIN = ROOT / "data" / "train.csv"
RESULTS = ROOT / "results"
FALSE_NEGATIVE_COST = 2
FALSE_POSITIVE_COST = 1

MODELS = {
    "logistic_regression": partial(
        LogisticRegression, solver="lbfgs", C=1.0, l1_ratio=0.0, max_iter=1000
    ),
    "multinomial_nb": partial(MultinomialNB, alpha=1.0),
}
SUBJECT_PREFIX = re.compile(r"\A[ \t]*subject:[ \t]*")
URL = re.compile(r"""\b(?:https?://|www\.)[^\s<>"']+""")


def prepare_text(text):
    text = SUBJECT_PREFIX.sub("", text.lower())
    return URL.sub(" __url__ ", text)


def read_messages(path, *, labeled=True):
    required = {"message_id", "text"}
    if labeled:
        required.add("label")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not required.issubset(reader.fieldnames or ()):
            raise ValueError(f"{path.name}: wymagane kolumny {sorted(required)}")
        rows = list(reader)

    if not rows or any(not row["message_id"] or not row["text"] for row in rows):
        raise ValueError(f"{path.name}: brak wiadomości, identyfikatora lub tekstu")
    if len({row["message_id"] for row in rows}) != len(rows):
        raise ValueError(f"{path.name}: powtórzone identyfikatory")
    if labeled and any(row["label"] not in {"spam", "ham"} for row in rows):
        raise ValueError(f"{path.name}: dopuszczalne etykiety to ham i spam")
    return rows


def verify_course_file(path):
    manifest = json.loads(path.with_name("manifest.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != manifest["files"][path.name]["sha256"]:
        raise ValueError(f"{path.name}: suma SHA-256 nie zgadza się z manifestem")
    return digest


def build_pipeline(model):
    return make_pipeline(
        TfidfVectorizer(preprocessor=prepare_text, ngram_range=(1, 1)),
        MODELS[model](),
    )


def measure(spam, scores, threshold):
    tn, fp, fn, tp = (
        int(value)
        for value in confusion_matrix(spam, scores >= threshold, labels=[False, True]).ravel()
    )
    return {
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
        "cost": FALSE_NEGATIVE_COST * fn + FALSE_POSITIVE_COST * fp,
    }


def spam_labels(rows):
    return np.array([row["label"] == "spam" for row in rows])


def write_predictions(path, rows, scores, threshold):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["message_id", "spam_score", "predicted_label"])
        for row, score in zip(rows, scores, strict=True):
            label = "spam" if score >= threshold else "ham"
            writer.writerow([row["message_id"], float(score), label])
