# Decyzje agenta i ich weryfikacja

Ten zapis zbiera decyzje podjęte podczas laboratorium, ich podstawy oraz wyniki sprawdzeń. Odpowiedzi i przewidywania uczestnika pochodzą z rozmowy. [Polecenie użytkownika](prompt.md), [historia rozmowy i narzędzi](sesje/sesja-1.jsonl)

| Decyzja | Uzasadnienie i sprawdzenie |
| --- | --- |
| Rozpakowanie archiwum do `project/` | Instrukcja i komendy używają ścieżek względnych do tego katalogu. Przed wykonaniem porównałem sumy SHA-256 wszystkich 20 plików z zawartością archiwum. |
| Użycie Pythona dołączonego do Codexa | Polecenia `py -3` i `python` nie uruchomiły interpretera. Bundlowany Python zwrócił wersję 3.12.14, co spełnia minimum 3.10. Kod używa biblioteki standardowej. |
| Próba z polem wielowierszowym w pamięci | Pytanie dotyczyło granic rekordu CSV. Syntetyczny przykład pozwolił wywołać tę samą funkcję `describe()` na linii wyglądającej jak osobny rekord, bez edycji projektu. Wynik potwierdził przewidywane 2 `ham` i 0 `spam`. |
| Osobna kontrola raportu i gotowego testu | Sprawdziłem wynik procesu, ścieżkę wejścia, liczebności i sumę CSV. Test miał osobne wejście i raport tymczasowy, więc jego wynik dotyczył danych testowych. Pierwszy raport został odczytany w całości przed edycją. |
| Zmiana dokładnie jednej etykiety | Wybrałem wcześniej obejrzany rekord `exercise-001`. Parser CSV wskazał fizyczną linię kończącą rekord. Podmiana samej etykiety zachowała wielowierszową treść oraz format pliku. Porównanie z archiwum potwierdziło, że poza tą etykietą dane z paczki się zgadzają. |
| Rozdzielenie edycji i odświeżenia raportu | Po edycji zaczekałem na przewidywanie uczestnika. Na jego polecenie ponowiłem uruchomienie na zapisanym CSV. Kod `0`, czas zapisu, niezależny odczyt danych i zgodna suma kontrolna powiązały wynik 4 `ham` i 4 `spam` z nowym uruchomieniem. |

Do repozytorium dołączono dane potrzebne do przejrzenia wyników w `lab1/`. Zapis sesji w formacie JSONL zawiera wypowiedzi uczestnika i agenta, polecenia oraz wyniki narzędzi, w tym nieudane próby. Pominięto wpisy techniczne aplikacji dotyczące ukrytego rozumowania i instrukcji wewnętrznych. Zapis obejmuje etap przygotowania materiałów do commita. [Sprawozdanie](sprawozdanie.md), [końcowy JSON](exercise-summary.json)
