import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import numpy as np

import run_experiment
from spam_filter import measure, read_messages, write_predictions

HEADER = "message_id,text,label\n"


class ClassificationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "messages.csv"

    def test_equal_score_is_spam_in_predictions_and_metrics(self):
        threshold = run_experiment.THRESHOLD
        scores = np.array([threshold, np.nextafter(threshold, 0), 0.1, 0.9])
        rows = [{"message_id": str(index)} for index in range(len(scores))]
        write_predictions(self.path, rows, scores, threshold)
        with self.path.open(encoding="utf-8", newline="") as stream:
            labels = [row["predicted_label"] for row in csv.DictReader(stream)]
        self.assertEqual(labels, ["spam", "ham", "ham", "spam"])
        metrics = measure(np.array([True, True, False, False]), scores, threshold)
        self.assertEqual(metrics, {"tn": 1, "fp": 1, "fn": 1, "tp": 1, "cost": 3})

    def test_rejects_bad_headers(self):
        examples = [
            ("message_id,text,text,label\n1,ok,other,ham\n", "powtórzone nagłówki"),
            ("message_id,body,label\n1,ok,ham\n", "wymagane kolumny"),
        ]
        for data, error in examples:
            with self.subTest(data=data):
                self.path.write_text(data, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, error):
                    read_messages(self.path)

    def test_rejects_blank_required_values(self):
        for row in ("   ,ok,ham", "1,  \t ,ham", "1,ok,  ", "1,,ham"):
            with self.subTest(row=row):
                self.path.write_text(HEADER + row + "\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "pusta wartość"):
                    read_messages(self.path)

    def test_reads_multiline_unlabeled_csv(self):
        self.path.write_text(
            'message_id,text\n1,"Subject: Test\nTreść"\n', encoding="utf-8", newline="\n"
        )
        self.assertEqual(
            read_messages(self.path, labeled=False),
            [{"message_id": "1", "text": "Subject: Test\nTreść"}],
        )

    def test_verifier_exits_nonzero_for_different_files(self):
        other = self.path.with_name("other.csv")
        self.path.write_bytes(b"one\n")
        other.write_bytes(b"one\n")
        verifier = Path(__file__).resolve().parents[1] / "verify_predictions.py"
        command = [sys.executable, "-B", str(verifier), str(self.path), str(other)]
        self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
        other.write_bytes(b"two\n")
        self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)


class ResultPublicationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.train = self.root / "train.csv"
        self.validation = self.root / "validation.csv"
        self.results = self.root / "results"
        self.results.mkdir()
        self.prior = {
            "model.joblib": b"previous model",
            "predictions.csv": b"previous predictions",
            "evaluation.json": b"previous evaluation",
            "cv_predictions.csv": b"previous comparison",
        }
        for name, content in self.prior.items():
            (self.results / name).write_bytes(content)
        self.train.write_text(HEADER + "t1,prize discount,spam\nt2,team meeting,ham\n", encoding="utf-8")
        self.validation.write_text(HEADER + "v1,prize offer,spam\nv2,team news,ham\n", encoding="utf-8")
        self.manifest = {
            "files": {
                path.name: {
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "rows": 2, "ham": 1, "spam": 1,
                }
                for path in (self.train, self.validation)
            }
        }
        self.root.joinpath("manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")
        paths = patch.multiple(
            run_experiment, TRAIN=self.train, VALIDATION=self.validation, RESULTS=self.results
        )
        paths.start()
        self.addCleanup(paths.stop)

    def assert_previous_results(self):
        actual = {path.name: path.read_bytes() for path in self.results.iterdir()}
        self.assertEqual(actual, self.prior)
        self.assertFalse((self.root / ".results-update").exists())

    def test_invalid_validation_never_overwrites_previous_artifacts(self):
        with self.validation.open("ab") as stream:
            stream.write(b"\n")
        with patch.object(run_experiment.joblib, "dump", wraps=run_experiment.joblib.dump) as dump:
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                run_experiment.run()
        dump.assert_not_called()
        self.assert_previous_results()

    def test_missing_validation_rows_are_rejected_even_with_matching_hash(self):
        data = (HEADER + "v1,prize offer,spam\n").encode()
        self.validation.write_bytes(data)
        self.manifest["files"]["validation.csv"]["sha256"] = hashlib.sha256(data).hexdigest()
        self.root.joinpath("manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "liczebności"):
            run_experiment.run()
        self.assert_previous_results()

    def test_failure_after_writing_staged_model_preserves_previous_artifacts(self):
        def fail_after_partial_write(path, *_):
            self.assertTrue(path.with_name("model.joblib").is_file())
            path.write_bytes(b"partial output")
            raise OSError("zapis przerwany")

        with patch.object(run_experiment, "write_predictions", side_effect=fail_after_partial_write):
            with self.assertRaisesRegex(OSError, "zapis przerwany"):
                run_experiment.run()
        self.assert_previous_results()

    def test_failure_during_directory_promotion_restores_previous_artifacts(self):
        rename = Path.rename

        def reject_promotion(path, target):
            if path.name == "next":
                raise OSError("podmiana przerwana")
            return rename(path, target)

        with patch.object(Path, "rename", reject_promotion):
            with self.assertRaisesRegex(OSError, "podmiana przerwana"):
                run_experiment.run()
        self.assert_previous_results()

    def test_backup_survives_if_an_external_writer_blocks_rollback(self):
        rename = Path.rename

        def block_promotion_and_rollback(path, target):
            if path.name == "next":
                self.results.mkdir()
                (self.results / "foreign").write_bytes(b"external write")
            return rename(path, target)

        with patch.object(Path, "rename", block_promotion_and_rollback):
            with self.assertRaises(OSError):
                run_experiment.run()
        previous = self.root / ".results-update" / "previous"
        self.assertEqual({path.name: path.read_bytes() for path in previous.iterdir()}, self.prior)
        self.assertEqual((self.results / "foreign").read_bytes(), b"external write")

    def test_success_updates_report_and_preserves_comparison(self):
        with redirect_stdout(StringIO()):
            run_experiment.run()
        report = json.loads((self.results / "evaluation.json").read_bytes())
        for name in ("model.joblib", "predictions.csv"):
            actual = hashlib.sha256((self.results / name).read_bytes()).hexdigest()
            self.assertEqual(report[f"{Path(name).stem}_sha256"], actual)
        self.assertEqual((self.results / "cv_predictions.csv").read_bytes(), self.prior["cv_predictions.csv"])
        self.assertEqual(report["validation_rows"], 2)
        self.assertFalse((self.root / ".results-update").exists())
