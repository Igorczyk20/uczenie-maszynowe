# Laboratorium 1 — Podstawy pracy z agentem AI

**Repozytorium GitHub** — [Igorczyk20/uczenie-maszynowe](https://github.com/Igorczyk20/uczenie-maszynowe)

**Aplikacja, model i poziom rozumowania** — Codex (aplikacja desktopowa). W pierwotnej sesji użyto `gpt-6.1-sol` na poziomie `xhigh`, a w sesji poprawkowej `gpt-6.2-sol` na poziomie `xhigh`. Identyfikatory ustawień pochodzą z metadanych sesji.

[Polecenie użytkownika](prompt.md) · [Decyzje agenta i ich weryfikacja](uzasadnienie-decyzji.md) · [Zapis rozmowy i narzędzi](sesje/sesja-1.jsonl) · [Zapis sesji poprawkowej](sesje/sesja-2.jsonl)

Z powodu awarii komputera pełny eksport pierwotnej sesji jest niedostępny. Zachowany plik `sesja-1.jsonl` dokumentuje część praktyczną laboratorium. [Rekonstrukcja przebiegu](rekonstrukcja-sesji.md) porządkuje dostępne dowody i nie zastępuje oryginalnego eksportu.

## 1. Zlecenie, granice i odbiór

Zlecono wygenerowanie `project/results/exercise-summary.json` na podstawie `project/data/exercise.csv`. Pierwsze wykonanie i test miały odbyć się bez edycji kodu, danych ani testów. W drugiej części dopuszczono zmianę jednej etykiety `ham` na `spam` i ponowne wygenerowanie raportu po zapisaniu przewidywań. Do odbioru wymagano wskazania danych i ścieżki zapisu, pokazania rzeczywistego polecenia, wyniku procesu, pełnego JSON i wyniku gotowego testu. [Treść zadania](https://agents-ml-course-2026.czuba-przemyslaw.chatgpt.site/lab-1)

## 2. Powstanie raportu

Model wybrał polecenie, Codex przekazał je narzędziu terminalowemu `exec_command`, a lokalny proces Pythona zapisał JSON. Wyjście procesu i kod zakończenia wróciły do sesji. Polecenie wykonano w PowerShellu na komputerze z Windows, z katalogu `project/`. Ponieważ polecenia `py -3` i `python` nie działały w tym środowisku, użyto Pythona 3.12.14 dołączonego do Codexa.

```powershell
$labPython = 'C:/Users/igork/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
& $labPython describe_data.py --data data/exercise.csv --out results/exercise-summary.json
```

Oba uruchomienia zakończyły się kodem `0`. Plik początkowy powstał 4 listopada 2026 r. o 08:45:08 CET. Raport końcowy pochodzi z ponownego uruchomienia rozpoczętego tego dnia o 08:51:29 CET. Niezależny odczyt zmienionego CSV w PowerShellu potwierdził cztery rekordy z etykietą `ham` i cztery z `spam`. Łączna liczba wiadomości to osiem. Porównano również bezwzględną ścieżkę wejścia i jego SHA-256. [Końcowy raport JSON](exercise-summary.json)

## 3. Wyjaśniony fragment i sprawdzenie przewidywania

Omówiono `project/describe_data.py`, linię 15 oraz linie 21–29. `csv.DictReader` odczytuje rekordy CSV, po czym skrypt zwiększa licznik odpowiadający etykiecie każdego rekordu. W rozmowie wyjaśniłem, że cudzysłów wyznacza początek i koniec pola tekstowego, więc zawartość pomiędzy cudzysłowami może zajmować kilka linii i wciąż stanowi jedno pole.

W zmienionym przykładzie linia `b,Oferta,spam` znalazła się wewnątrz cytowanego pola `text` wiadomości `a`. Przewidziałem dwie wiadomości `ham` i zero `spam`, czyli dwie wiadomości ogółem. Próba z funkcją `describe()` na syntetycznym CSV przekazanym w pamięci zwróciła dokładnie te liczby i zakończyła się kodem `0`. Linia przypominająca rekord została odczytana jako część treści wiadomości `a`.

## 4. Gotowy test

**Pierwotne wykonanie.** W katalogu `project/` uruchomiłem `& $labPython -B -m unittest discover -s tests -v`. Test `test_cli_writes_expected_counts` zakończył się wynikiem `Ran 1 test in 0.126s`, `OK` i kodem `0`. Na próbce `tests/fixtures/messages.csv` sprawdził kod zakończenia skryptu, zapis i odczyt tymczasowego `summary.json`, ścieżkę wejścia i liczebności: 3 wiadomości ogółem, 2 `ham` i 1 `spam`. Wynik `OK` potwierdził spełnienie tych warunków na próbce testowej. Raport ćwiczeniowy `project/results/exercise-summary.json` sprawdzono osobno na jego danych wejściowych. [Zapis pierwotnego uruchomienia](https://github.com/Igorczyk20/uczenie-maszynowe/blob/c78f30093cb6f349c35923d6d4aab55d8dc84c1f/lab1/sesje/sesja-1.jsonl#L48-L49)

**Próba podczas poprawy.** Przewidziałem, że po zmianie etykiety rekordu `test-002` z `spam` na `ham` raport testowy będzie zawierał 3 wiadomości ogółem, 3 `ham` i 0 `spam`, a test zakończy się niepowodzeniem. Po mojej zgodzie Codex zmienił etykietę w kopii projektu i uruchomił gotowy test z dotychczasowymi oczekiwaniami. Zgodnie z przewidywaniem raport testowy zawierał 3 `ham` i 0 `spam`. Asercja oczekiwała 2 `ham` i 1 `spam`, więc `unittest` zgłosił `FAILED (failures=1)` i zakończył się kodem `1`. Próba pokazała, że test wykrył rozbieżność liczebności.

## 5. Zmiana etykiety i porównanie raportów

W `data/exercise.csv` zmieniono etykietę rekordu `exercise-001` z `ham` na `spam`. Porównanie potwierdziło zachowanie ośmiu rekordów, ich kolejności i wszystkich pozostałych pól. Przewidziałem, że raport sprzed edycji będzie nieaktualny, liczba `ham` spadnie o jeden, liczba `spam` wzrośnie o jeden, a łączna liczba wiadomości pozostanie bez zmian.

Wybrałem ponowne uruchomienie skryptu na zapisanym CSV i nadpisanie raportu pod tą samą ścieżką. Sprawdzenie wyniku procesu potwierdziło zakończenie nowego uruchomienia. Porównanie z CSV i przewidywaniem potwierdziło liczebności.

| Parametr | Przed zmianą | Po zmianie | Różnica |
| --- | ---: | ---: | ---: |
| `ham` | 5 | 4 | −1 |
| `spam` | 3 | 4 | +1 |
| `total_messages` | 8 | 8 | 0 |

SHA-256 wejścia zmienił się z `95e9049fe9f1283ba65514c7060499d175deaa88cd8c582097ced4cceed6ed07` na `7dc8080df480e67e5361218ae0e75f26c963ede9d72788985b25cedb818b8152`. Różnica sum potwierdziła zmianę bajtów wejścia, a zgodność końcowej sumy z sumą obliczoną bezpośrednio z CSV powiązała raport z jego aktualną wersją. Ustalenie, które pole zmieniono, wymagało porównania rekordów. Ocena poprawności przypisanej etykiety pozostaje poza zakresem sumy kontrolnej.
