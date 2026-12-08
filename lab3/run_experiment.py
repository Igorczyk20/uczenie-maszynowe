import hashlib
import json

import joblib

from spam_filter import (
    RESULTS,
    TRAIN,
    build_pipeline,
    measure,
    read_messages,
    spam_labels,
    verify_course_file,
    write_predictions,
)

# Wariant zatwierdzony na podstawie podziałów train.csv przed końcową oceną.
MODEL = "multinomial_nb"
THRESHOLD = 0.2510825494666398
VALIDATION = TRAIN.with_name("validation.csv")


def run():
    train_sha256 = verify_course_file(TRAIN)
    learning = read_messages(TRAIN)
    pipeline = build_pipeline(MODEL)
    pipeline.fit([row["text"] for row in learning], spam_labels(learning))

    RESULTS.mkdir(exist_ok=True)
    artifact = RESULTS / "model.joblib"
    joblib.dump({"model": MODEL, "threshold": THRESHOLD, "pipeline": pipeline}, artifact, compress=3)

    validation_sha256 = verify_course_file(VALIDATION)
    evaluation = read_messages(VALIDATION)
    scores = pipeline.predict_proba([row["text"] for row in evaluation])[:, 1]
    predictions = RESULTS / "predictions.csv"
    write_predictions(predictions, evaluation, scores, THRESHOLD)
    metrics = measure(spam_labels(evaluation), scores, THRESHOLD)
    report = {
        "model": MODEL,
        "threshold": THRESHOLD,
        "train_rows": len(learning),
        "validation_rows": len(evaluation),
        "train_sha256": train_sha256,
        "validation_sha256": validation_sha256,
        "model_sha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
        "predictions_sha256": hashlib.sha256(predictions.read_bytes()).hexdigest(),
        "metrics": {
            **metrics,
            "spam_recall": metrics["tp"] / (metrics["tp"] + metrics["fn"]),
            "false_positive_rate": metrics["fp"] / (metrics["tn"] + metrics["fp"]),
        },
    }
    (RESULTS / "evaluation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
