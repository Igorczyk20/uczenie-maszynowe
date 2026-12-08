import hashlib
import shutil
from contextlib import contextmanager


def file_sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


@contextmanager
def update_results(results):
    """Przygotuj kompletną kopię wyników, a po sukcesie podmień katalog."""
    transaction = results.with_name(f".{results.name}-update")
    try:
        transaction.mkdir()
    except FileExistsError as error:
        raise RuntimeError(f"Inny zapis lub przerwana podmiana wyników: {transaction}") from error

    staged = transaction / "next"
    previous = transaction / "previous"
    published = False
    try:
        if results.exists():
            shutil.copytree(results, staged)
        else:
            staged.mkdir()
        yield staged

        try:
            if results.exists():
                results.rename(previous)
            staged.rename(results)
            published = True
        except BaseException:
            if previous.exists():
                previous.rename(results)
            raise
    finally:
        # Gdy system odmówi przywrócenia katalogu, zachowaj kopię do odzyskania.
        if published or not previous.exists():
            shutil.rmtree(transaction, ignore_errors=True)
