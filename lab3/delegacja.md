# Delegacja Lab 3

Zlecenie zaproponowane w sesji i przyjęte przez studenta przed implementacją:

> Zbuduj w `lab3/` lokalny prototyp oznaczający wiadomości jako `spam` lub `ham`. Oprzyj się na planie z Lab 2 i zachowaj oryginalne pliki oraz podział danych.
>
> **Najpierw wybierz model i próg.** Sprawdź podobieństwo wiadomości i porównaj regresję logistyczną z naiwnym Bayesem na tych samych wewnętrznych podziałach `train.csv`. W każdym podziale dopasuj TF‑IDF wyłącznie na części uczącej. Pokaż liczbę przeoczonych spamów i fałszywych alarmów oraz wyjaśnij wybór według uzgodnionej reguły.
>
> **Potem uruchom cały prototyp.** Wytrenuj wybrany model na całym `train.csv`, zapisz go razem z TF‑IDF i progiem, a na `validation.csv` wygeneruj przewidywania i policz miary. W osobnym uruchomieniu, z dostępem tylko do zapisanych artefaktów i danych do oceny, odtwórz przewidywania. Dla każdej z 60 wiadomości identyfikator, etykieta i wynik punktowy mają się zgadzać z pierwszym przebiegiem. Opisz uruchomienie w `README.md`, a moment wykorzystania wyniku sprawdzenia w `sprawozdanie.md`. Błędy techniczne poprawiaj samodzielnie. Zmiany w planie lub kryterium wyboru uzgodnij ze mną przed dalszą pracą.

Student doprecyzował w sesji kryterium i punkt odbioru:

> Model i próg wybierzmy na podstawie minimalizacji kosztu `2 × FN + FP`, wykorzystując wyłącznie wewnętrzne podziały `train.csv`. Zbiór `validation.csv` pozostawmy do końcowej oceny. Przed przejściem do niej przedstaw mi wyniki porównania modeli i proponowany próg do zatwierdzenia.

Student zaakceptował koszt 2:1, ponieważ prototyp tylko oznacza wiadomości. Woli przejrzeć kilka dodatkowych wiadomości, niż przeoczyć potencjalnie szkodliwy spam.

Po porównaniu na podziałach `train.csv` student zatwierdził wielomianowego naiwnego Bayesa i próg `0.2510825494666398`. Wskazał koszt 3 wobec 12 dla regresji logistycznej oraz wykrycie wszystkich 60 spamów przy trzech fałszywych alarmach. Zlecił trening na całym `train.csv` i ocenę na `validation.csv` ze stałym modelem i progiem.
