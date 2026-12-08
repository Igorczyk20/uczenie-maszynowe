import csv
import json
import re
from itertools import combinations

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict

from result_files import update_results
from spam_filter import (
    FALSE_NEGATIVE_COST,
    FALSE_POSITIVE_COST,
    MODELS,
    RESULTS,
    TRAIN,
    build_pipeline,
    measure,
    prepare_text,
    read_course_messages,
    spam_labels,
)

SEED = 2026
FOLDS = 5
SIMILARITY_THRESHOLD = 0.30
WORD = re.compile(r"\b\w+\b")


def word_trigrams(text):
    words = WORD.findall(prepare_text(text))
    return set(zip(words, words[1:], words[2:]))


def find_groups(texts):
    signatures = [word_trigrams(text) for text in texts]
    groups = list(range(len(texts)))
    pairs = []
    for left, right in combinations(range(len(texts)), 2):
        a, b = signatures[left], signatures[right]
        if not a and not b:
            continue
        similarity = len(a & b) / len(a | b)
        if similarity >= SIMILARITY_THRESHOLD:
            left_group, right_group = groups[left], groups[right]
            groups = [left_group if group == right_group else group for group in groups]
            pairs.append((left, right, similarity))
    return np.array(groups), pairs


def best_cutoff(spam, scores):
    observed = np.unique(scores)
    # Jeden punkt pomiędzy kolejnymi wynikami wystarcza do sprawdzenia tej samej decyzji.
    midpoints = observed[:-1] + (observed[1:] - observed[:-1]) / 2
    midpoints = np.where(midpoints > observed[:-1], midpoints, observed[1:])
    candidates = [0.0, *midpoints.tolist(), float(np.nextafter(observed[-1], np.inf))]
    cutoffs = [
        {"threshold": threshold, **measure(spam, scores, threshold)}
        for threshold in candidates
    ]
    return min(
        cutoffs,
        key=lambda cutoff: (cutoff["cost"], cutoff["fn"], abs(cutoff["threshold"] - 0.5)),
    )


def compare():
    rows, digest = read_course_messages(TRAIN)
    texts = [row["text"] for row in rows]
    spam = spam_labels(rows)
    groups, related_pairs = find_groups(texts)
    splitter = StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=SEED)
    splits = list(splitter.split(texts, spam, groups=groups))

    fold_by_row = np.zeros(len(rows), dtype=int)
    fold_counts = []
    for fold, (learning, held_out) in enumerate(splits, start=1):
        if set(groups[learning]) & set(groups[held_out]):
            raise RuntimeError(f"Grupa trafiła na obie strony części {fold}.")
        if not 0 < np.count_nonzero(spam[held_out]) < len(held_out):
            raise RuntimeError(f"W części {fold} brakuje jednej z klas.")
        if np.any(fold_by_row[held_out]):
            raise RuntimeError("Wiadomość została oceniona w więcej niż jednej części.")
        fold_by_row[held_out] = fold
        fold_counts.append({
            "fold": fold,
            "ham": int(np.count_nonzero(~spam[held_out])),
            "spam": int(np.count_nonzero(spam[held_out])),
        })
    if not np.all(fold_by_row):
        raise RuntimeError("Nie wszystkie wiadomości otrzymały przewidywanie.")

    models = {}
    scores_by_model = {}
    for model in MODELS:
        # Pipeline dopasowuje słownik i IDF oddzielnie w każdej części uczącej.
        scores = cross_val_predict(
            build_pipeline(model), texts, spam, cv=splits, method="predict_proba"
        )[:, 1]
        scores_by_model[model] = scores
        best = best_cutoff(spam, scores)
        models[model] = {
            "best": best,
            "at_half": measure(spam, scores, 0.5),
            "by_fold": [
                {"fold": fold, **measure(spam[held_out], scores[held_out], best["threshold"])}
                for fold, (_, held_out) in enumerate(splits, start=1)
            ],
        }

    # Przy remisie kosztu i FN pierwszeństwo ma model bazowy z Lab 2.
    recommended = min(
        models, key=lambda model: (models[model]["best"]["cost"], models[model]["best"]["fn"])
    )
    summary = {
        "input_sha256": digest,
        "seed": SEED,
        "error_weights": {"fn": FALSE_NEGATIVE_COST, "fp": FALSE_POSITIVE_COST},
        "group_similarity_threshold": SIMILARITY_THRESHOLD,
        "folds": fold_counts,
        "related_pairs": [
            {
                "message_ids": [rows[left]["message_id"], rows[right]["message_id"]],
                "jaccard": similarity,
            }
            for left, right, similarity in related_pairs
        ],
        "models": models,
        "recommendation": {"model": recommended, "threshold": models[recommended]["best"]["threshold"]},
    }

    with update_results(RESULTS) as staged:
        (staged / "selection.json").write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
        with (staged / "cv_predictions.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["message_id", "fold", "label", *MODELS])
            for i, row in enumerate(rows):
                writer.writerow([
                    row["message_id"], fold_by_row[i], row["label"],
                    *(float(scores_by_model[model][i]) for model in MODELS),
                ])
    print(f"Zapisano przewidywania dla {len(rows)} wiadomości i porównanie w {RESULTS.name}/.")
    for model, result in models.items():
        print(model, result["best"])


if __name__ == "__main__":
    compare()
