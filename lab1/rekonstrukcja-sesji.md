# Rekonstrukcja przebiegu Laboratorium 1

Pełny eksport pierwotnej sesji jest niedostępny po zgłoszonej przez autora awarii komputera. Dokument przedstawia chronologię potwierdzoną przez zachowany zapis, pliki repozytorium i sesję poprawkową. Stanowi dokumentację pomocniczą i nie zastępuje oryginalnego eksportu. [Zachowany zapis pierwotnej sesji](sesje/sesja-1.jsonl)

## Pierwotna sesja z 4 listopada 2026 r.

| Etap | Zachowany dowód |
| --- | --- |
| Przygotowanie | Agent odczytał README, kod i przykładową wiadomość. Ustalono wejście `project/data/exercise.csv`, wyjście `project/results/exercise-summary.json` i granice zmian. Po nieudanych próbach uruchomienia `py -3` i `python` użyto Pythona 3.12.14 dołączonego do Codexa. [Przygotowanie projektu](https://github.com/Igorczyk20/uczenie-maszynowe/blob/c78f30093cb6f349c35923d6d4aab55d8dc84c1f/lab1/sesje/sesja-1.jsonl#L25-L37) |
| Ćwiczenie z CSV | Autor wyjaśnił cytowane pole wielowierszowe i przewidział 2 wiadomości `ham` oraz 0 `spam`. Próba na syntetycznej próbce w pamięci potwierdziła jego przewidywanie. [Wyjaśnienie i próba](https://github.com/Igorczyk20/uczenie-maszynowe/blob/c78f30093cb6f349c35923d6d4aab55d8dc84c1f/lab1/sesje/sesja-1.jsonl#L37-L43) |
| Pierwszy raport i test | Skrypt zakończył się kodem `0` i zapisał 8 wiadomości, w tym 5 `ham` i 3 `spam`. Gotowy test na osobnej, niezmienionej próbce zwrócił `Ran 1 test in 0.126s`, `OK` i kod `0`. [Uruchomienia i wyniki](https://github.com/Igorczyk20/uczenie-maszynowe/blob/c78f30093cb6f349c35923d6d4aab55d8dc84c1f/lab1/sesje/sesja-1.jsonl#L46-L49) |
| Zmiana etykiety i przewidywanie | Agent zmienił etykietę `exercise-001` z `ham` na `spam`, zweryfikował zakres edycji i zatrzymał się. Autor przewidział spadek liczby `ham` o 1, wzrost `spam` o 1 i brak zmiany sumy. [Edycja i odpowiedź autora](https://github.com/Igorczyk20/uczenie-maszynowe/blob/c78f30093cb6f349c35923d6d4aab55d8dc84c1f/lab1/sesje/sesja-1.jsonl#L51-L55) |
| Odświeżenie raportu | Po zapisaniu przewidywania skrypt uruchomiono ponownie. Zwrócił kod `0` i zapisał 8 wiadomości, po 4 `ham` i `spam`. [Drugie uruchomienie](https://github.com/Igorczyk20/uczenie-maszynowe/blob/c78f30093cb6f349c35923d6d4aab55d8dc84c1f/lab1/sesje/sesja-1.jsonl#L59-L60) · [Końcowy JSON](exercise-summary.json) |

Zachowana kopia rozmowy kończy się po dodaniu linku do repozytorium w sprawozdaniu. Historię późniejszej zmiany sekcji 4 potwierdza commit na GitHubie. Treść dalszej rozmowy pozostaje nieudokumentowana w dostępnym eksporcie. [Koniec zachowanego zapisu](https://github.com/Igorczyk20/uczenie-maszynowe/blob/c78f30093cb6f349c35923d6d4aab55d8dc84c1f/lab1/sesje/sesja-1.jsonl#L114-L118) · [Commit uzupełniający sekcję 4](https://github.com/Igorczyk20/uczenie-maszynowe/commit/f1f044871b170b297f30e31386fbef5e17d8d0e6)

## Sesja poprawkowa

Po zgodzie autora w osobnej kopii projektu zmieniono etykietę `test-002` z `spam` na `ham`. Autor przewidział 3 wiadomości ogółem, 3 `ham` i 0 `spam` oraz niepowodzenie testu. Raport testowy zawierał 3 `ham` i 0 `spam`, a asercja oczekiwała 2 `ham` i 1 `spam`. `unittest` zgłosił `FAILED (failures=1)` i zakończył się kodem `1`.

Autor wyjaśnił, że gotowy test odczytuje `summary.json` z katalogu tymczasowego. Wynik `OK` dotyczy ścieżki wejściowej i liczebności w próbce testowej. Raport `project/results/exercise-summary.json` podlega osobnemu sprawdzeniu. [Sprawozdanie, sekcja 4](sprawozdanie.md#4-gotowy-test)
