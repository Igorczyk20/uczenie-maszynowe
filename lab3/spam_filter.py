import csv
import hashlib
import io
import json
import re
from collections import Counter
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


def parse_messages(stream, name, *, labeled=True):
    required = {"message_id", "text"}
    if labeled:
        required.add("label")
    reader = csv.DictReader(stream, strict=True)
    fields = reader.fieldnames or ()
    if len(set(fields)) != len(fields):
        raise ValueError(f"{name}: powtórzone nagłówki CSV")
    if not required.issubset(fields):
        raise ValueError(f"{name}: wymagane kolumny {sorted(required)}")

    rows = list(reader)
    if not rows:
        raise ValueError(f"{name}: brak wiadomości")
    for row in rows:
        if None in row or None in row.values():
            raise ValueError(f"{name}: liczba wartości różni się od liczby kolumn")
        if any(not row[column].strip() for column in required):
            raise ValueError(f"{name}: pusta wartość wymaganego pola")
    if len({row["message_id"] for row in rows}) != len(rows):
        raise ValueError(f"{name}: powtórzone identyfikatory")
    if labeled and any(row["label"] not in {"spam", "ham"} for row in rows):
        raise ValueError(f"{name}: dopuszczalne etykiety to ham i spam")
    return rows


def read_messages(path, *, labeled=True):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return parse_messages(stream, path.name, labeled=labeled)


def read_course_messages(path):
    manifest = json.loads(path.with_name("manifest.json").read_text(encoding="utf-8"))
    expected = manifest["files"][path.name]
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != expected["sha256"]:
        raise ValueError(f"{path.name}: suma SHA-256 nie zgadza się z manifestem")

    with io.StringIO(data.decode("utf-8-sig"), newline="") as stream:
        rows = parse_messages(stream, path.name)
    counts = Counter(row["label"] for row in rows)
    if len(rows) != expected["rows"] or any(
        not 0 < counts[label] == expected[label] for label in ("ham", "spam")
    ):
        raise ValueError(f"{path.name}: liczebności klas nie odpowiadają manifestowi")
    return rows, digest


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
