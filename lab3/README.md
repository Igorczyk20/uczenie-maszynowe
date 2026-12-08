# Lab 3 — Lokalny klasyfikator spamu

[Polecenie Lab 3](https://agents-ml-course-2026.czuba-przemyslaw.chatgpt.site/lab-3) · [Plan z Lab 2](../lab2/sprawozdanie.md) · [Uzgodniona delegacja](delegacja.md)

## Przygotowanie i uruchomienie

W katalogu `lab3/` uruchom poniższe polecenia w PowerShellu. Przebieg sprawdzono na Windowsie z Pythonem 3.15.2. Wersje pakietów podaje [requirements.txt](requirements.txt).

```powershell
New-Item -ItemType Directory -Force data | Out-Null
curl.exe -fsSL "https://agents-ml-course-2026.czuba-przemyslaw.chatgpt.site/downloads/lab-2-project.zip" -o data/lab-2-project.zip
tar -xf data/lab-2-project.zip --strip-components 1 project/data/train.csv project/data/validation.csv project/data/manifest.json project/data/README.md
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B -W error compare_models.py
```

## Porównanie modeli na danych uczących

Skrypt sprawdza sumę SHA-256 `train.csv` z manifestem. Szuka podobnych wiadomości na podstawie współczynnika Jaccarda dla grup trzech kolejnych słów po normalizacji. Pary z wynikiem co najmniej 0,30 łączy w grupy, także pośrednio przez wspólne wiadomości. W danych kursowych sprawdzono 15 takich par. Należały do wspólnych szablonów spamu lub jednego wątku prawidłowej poczty.

Pięć wewnętrznych podziałów (`StratifiedGroupKFold`, ziarno 2026) zawiera po 24 wiadomości `ham` i 12 wiadomości `spam` po stronie oceny. Oba modele korzystają z tych samych podziałów. W każdej części treningowej dopasowuje się osobno słownik, IDF i model. Wektoryzacja wykorzystuje pojedyncze słowa. Regresja logistyczna ma regularyzację L2 i `C=1`, a wielomianowy naiwny Bayes używa `alpha=1`. [Dokumentacja podziałów grupowych](https://scikit-learn.org/1.9/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html)

Każda z 180 wiadomości otrzymuje wynik od modelu uczonego na pozostałych częściach. Próg oznacza `spam` przy wyniku równym progowi lub wyższym. Dla każdego modelu sprawdzamy wszystkie rozróżnialne klasyfikacje tych wyników, minimalizując `2 × FN + FP`. Przy remisie wybieramy mniej przeoczonego spamu. Dalszy remis między progami rozstrzygamy odległością od 0,5, a między modelami pierwszeństwem regresji logistycznej jako wariantu bazowego.

- [selection.json](results/selection.json) obejmuje porównanie progów, wyniki na poszczególnych częściach i propozycję modelu.
- [cv_predictions.csv](results/cv_predictions.csv) zawiera identyfikatory, numery części, etykiety i wyniki punktowe obu modeli.

## Końcowy trening i ocena

Zatwierdzony wariant to wielomianowy naiwny Bayes i próg `0.2510825494666398`. Skrypt sprawdza sumy SHA-256, kolumny, liczebności klas i rozłączność identyfikatorów. TF-IDF i model są dopasowywane tylko na pełnym `train.csv`. `validation.csv` służy do obliczenia przewidywań i miar. Podczas zapisu skrypt przygotowuje pełny zestaw w katalogu tymczasowym i podmienia `results/` dopiero wtedy, gdy wszystkie pliki są gotowe. Błąd podczas przygotowania zachowuje wcześniejszy zestaw. Gdy nie powiedzie się podmiana, skrypt próbuje przywrócić wcześniejszy katalog i zachowuje kopię, jeśli system zablokuje przywrócenie.

```powershell
.\.venv\Scripts\python.exe -B -W error run_experiment.py
```

- [model.joblib](results/model.joblib) zawiera klasyfikator, dopasowany TF-IDF i próg. Funkcję normalizacji tekstu zawiera [spam_filter.py](spam_filter.py).
- [predictions.csv](results/predictions.csv) zawiera wynik dla każdego identyfikatora oraz przewidywaną etykietę.
- [evaluation.json](results/evaluation.json) zawiera macierz pomyłek (TN, FP, FN, TP), koszt, czułość dla spamu, odsetek fałszywych alarmów i sumy kontrolne.

## Użycie zapisanego modelu

`predict.py` przyjmuje zaufany plik modelu i plik CSV z kolumnami `message_id` oraz `text`. Do samego przewidywania wystarczą zapisany model, skrypty `predict.py` i `spam_filter.py`, środowisko Pythona i plik wejściowy. Przykład odtwarza przewidywania na oficjalnych danych do oceny.

```powershell
.\.venv\Scripts\python.exe -B -W error predict.py results/model.joblib data/validation.csv .venv/predictions-reloaded.csv
.\.venv\Scripts\python.exe -B -W error verify_predictions.py results/predictions.csv .venv/predictions-reloaded.csv
```

Weryfikator wyświetla wspólną sumę SHA-256 i zwraca kod 0 dla zgodnych plików. Różne sumy powodują kod 1. Przy przewidywaniu dla nowej wiadomości `message_id` jest identyfikatorem wyniku. Model korzysta z kolumny `text`. Czytnik odrzuca zduplikowane nagłówki i puste wartości wymaganych pól, także złożone z samych białych znaków.

Po ponownym treningu porównuj przewidywania, miary i dopasowane parametry. Plik `model.joblib` może mieć inną sumę SHA-256, gdy zmieni się wewnętrzny identyfikator zapisywany przez scikit-learn. `evaluation.json` zawiera skrót modelu z danego przebiegu.

Jeśli proces zostanie przerwany między zmianami nazw katalogów lub przywrócenie zostanie zablokowane, poprzedni zestaw pozostaje w `.results-update/previous/`. Po upewnieniu się, że żaden zapis już nie działa, można przywrócić tę kopię do `results/`. Jeśli `results/` już istnieje, najpierw sprawdź jego zawartość i zachowaj oba katalogi do czasu rozstrzygnięcia. Usuń pozostałości `.results-update/` dopiero po odzyskaniu wyników.

## Testy deweloperskie

Testy korzystają z małych lokalnych plików CSV i katalogów tymczasowych. Sprawdzają granicę progu, błędne nagłówki i wartości, kod zakończenia weryfikatora oraz zachowanie wcześniejszych wyników po błędnych danych, przerwanym zapisie i nieudanej podmianie.

```powershell
.\.venv\Scripts\python.exe -B -W error -m unittest discover -s tests -v
```
