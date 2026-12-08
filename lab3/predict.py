import argparse
from pathlib import Path

import joblib

from spam_filter import read_messages, write_predictions


def main():
    parser = argparse.ArgumentParser(description="Użyj wcześniej zapisanego klasyfikatora spamu.")
    parser.add_argument("model", type=Path, help="Zaufany plik model.joblib")
    parser.add_argument("input", type=Path, help="CSV z kolumnami message_id i text")
    parser.add_argument("output", type=Path, help="Plik CSV na przewidywania")
    args = parser.parse_args()
    if args.output.resolve() in {args.input.resolve(), args.model.resolve()}:
        parser.error("Wybierz osobny plik wyjściowy.")

    artifact = joblib.load(args.model)
    messages = read_messages(args.input, labeled=False)
    scores = artifact["pipeline"].predict_proba([row["text"] for row in messages])[:, 1]
    write_predictions(args.output, messages, scores, artifact["threshold"])
    print(f"Zapisano przewidywania dla {len(messages)} wiadomości: {args.output}")


if __name__ == "__main__":
    main()
