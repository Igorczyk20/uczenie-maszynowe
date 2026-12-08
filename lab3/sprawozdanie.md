# Laboratorium 3 — Od planu do działającej implementacji

**Repozytorium** — [Igorczyk20/uczenie-maszynowe](https://github.com/Igorczyk20/uczenie-maszynowe)

**Aplikacja, model i poziom rozumowania** — Codex Desktop · `gpt-6.2-sol` · `xhigh`.

## Delegacja i organizacja pracy

[Główne zlecenie i decyzje studenta](delegacja.md) zapisano przed implementacją i uzupełniono o zatwierdzenie modelu przed końcową oceną. Pierwszy etap obejmował porównanie na wewnętrznych podziałach `train.csv`. Drugi obejmował końcowy trening, ocenę i ponowne użycie modelu. Punkt odbioru między etapami pozwolił wybrać model i próg, zanim ujawniono wynik na `validation.csv`. Pięć wspólnych podziałów i niezależne przeliczenie kosztu z przewidywań pozwoliły porównać modele w tych samych warunkach. Próba ponownego wczytania sprawdziła działanie prototypu w typowym użyciu.

W Lab 2 plan zakładał przejście na Bayesa, jeśli przy podobnej wykrywalności oznaczałby mniej prawidłowych wiadomości w kilku podziałach. W Lab 3 przed porównaniem modeli przyjąłem jedno kryterium wyboru, minimalizację łącznego kosztu `2 × FN + FP` na wewnętrznych podziałach treningu. Prototyp tylko oznacza wiadomości, więc akceptuję dodatkowe wiadomości do przejrzenia w zamian za mniejszą liczbę przeoczonych spamów.

## Wykorzystanie feedbacku

Kontrola podobieństwa w `train.csv` wykazała 15 par powiązanych treści. Po ich sprawdzeniu zastosowano podziały grupowe. Sprawdzenie zapisanych przewidywań potwierdziło, że wszystkie te pary znalazły się razem. W [porównaniu modeli](results/selection.json) wielomianowy naiwny Bayes uzyskał koszt 3 (0 FN, 3 FP), a regresja logistyczna koszt 12 (4 FN, 4 FP). Zatwierdziłem Bayesa z progiem `0.2510825494666398`. Wykrył wszystkie 60 spamów w podziałach treningu kosztem trzech dodatkowych wiadomości do przejrzenia.

## Wynik i ograniczenia

Model dopasowano do całego `train.csv`. Na `validation.csv` wykrył 20 z 20 spamów i prawidłowo oznaczył 40 z 40 wiadomości `ham`. Koszt wyniósł 0, czułość dla spamu 100%, a odsetek fałszywych alarmów 0%. Powtórne przewidywanie w osobnym procesie, w katalogu zawierającym dwa skrypty, model i tylko `validation.csv` jako plik z danymi, dało plik o identycznej sumie SHA-256. Oba źródłowe CSV zachowały sumy zgodne z manifestem, a model i próg pozostały zgodne z decyzją sprzed oceny.

W ocenie podobieństwa po pomiarze siedem wiadomości walidacyjnych miało odpowiednik w treningu z podobieństwem Jaccarda co najmniej 0,30 dla grup trzech słów. Cztery pary przekroczyły 0,88. Podział kursowy pozostał bez zmian. Powtarzające się wzorce i mały historyczny zbiór ograniczają wniosek o skuteczności na nowej, współczesnej poczcie. Na takiej poczcie prototypu jeszcze nie sprawdzono.

Ponowny trening odtworzył przewidywania i miary. Weryfikacja funkcjonalna porównuje dopasowane parametry i wyniki dla tych samych wiadomości. W oddzielnych procesach zapisy `model.joblib` miały różne sumy SHA-256 z powodu wewnętrznego identyfikatora obiektu scikit-learn. Słownik, IDF i parametry klasyfikatora były identyczne. Interfejs CSV wymaga `message_id` do powiązania przewidywania z wiadomością. Do modelu trafia tylko `text`.

Po audycie zmieniono kolejność walidacji danych i zapisu. Sprawdzenie obu plików oraz obliczenie przewidywań i miar poprzedzają zapis kompletu wyników. Testy deweloperskie potwierdzają zachowanie poprzednich plików po awarii zapisu lub podmiany, obsługę punktacji równej progowi i odrzucanie niepoprawnego CSV. Skrypt weryfikacji zwraca niezerowy kod przy różnych sumach SHA-256.

[Projekt i uruchomienie](README.md) · [Zapisany model z TF-IDF](results/model.joblib) · [Przewidywania z oceny](results/predictions.csv) · [Miary i sumy kontrolne](results/evaluation.json)
