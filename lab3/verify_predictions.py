import argparse
from pathlib import Path

from result_files import file_sha256


def main():
    parser = argparse.ArgumentParser(description="Porównaj sumy SHA-256 dwóch plików przewidywań.")
    parser.add_argument("expected", type=Path)
    parser.add_argument("actual", type=Path)
    args = parser.parse_args()
    expected = file_sha256(args.expected)
    actual = file_sha256(args.actual)
    if expected != actual:
        parser.exit(1, f"Różne sumy SHA-256: {expected} i {actual}\n")
    print(f"Identyczne pliki przewidywań. SHA-256: {expected}")


if __name__ == "__main__":
    main()
