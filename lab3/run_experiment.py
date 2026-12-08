import json

import joblib

from result_files import file_sha256, update_results
from spam_filter import (
    RESULTS,
    TRAIN,
    build_pipeline,
    measure,
    read_course_messages,
    spam_labels,
    write_predictions,
)

# Wariant zatwierdzony na podstawie podziałów train.csv przed końcową oceną.
MODEL = "multinomial_nb"
THRESHOLD = 0.2510825494666398
VALIDATION = TRAIN.with_name("validation.csv")


def run():
    learning, train_sha256 = read_course_messages(TRAIN)
    evaluation, validation_sha256 = read_course_messages(VALIDATION)
    if {row["message_id"] for row in learning}.intersection(row["message_id"] for row in evaluation):
        raise ValueError("Zbiory treningu i oceny zawierają wspólne identyfikatory.")

    pipeline = build_pipeline(MODEL)
    pipeline.fit([row["text"] for row in learning], spam_labels(learning))
    scores = pipeline.predict_proba([row["text"] for row in evaluation])[:, 1]
    metrics = measure(spam_labels(evaluation), scores, THRESHOLD)

    with update_results(RESULTS) as staged:
        artifact = staged / "model.joblib"
        joblib.dump({"model": MODEL, "threshold": THRESHOLD, "pipeline": pipeline}, artifact, compress=3)
        predictions = staged / "predictions.csv"
        write_predictions(predictions, evaluation, scores, THRESHOLD)
        report = {
            "model": MODEL,
            "threshold": THRESHOLD,
            "train_rows": len(learning),
            "validation_rows": len(evaluation),
            "train_sha256": train_sha256,
            "validation_sha256": validation_sha256,
            "model_sha256": file_sha256(artifact),
            "predictions_sha256": file_sha256(predictions),
            "metrics": {
                **metrics,
                "spam_recall": metrics["tp"] / (metrics["tp"] + metrics["fn"]),
                "false_positive_rate": metrics["fp"] / (metrics["tn"] + metrics["fp"]),
            },
        }
        (staged / "evaluation.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
