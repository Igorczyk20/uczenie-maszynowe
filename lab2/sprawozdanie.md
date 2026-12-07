# Laboratorium 2 — Od problemu do planu rozwiązania

**Repozytorium** — [Igorczyk20/uczenie-maszynowe](https://github.com/Igorczyk20/uczenie-maszynowe)

**Aplikacja, model i poziom rozumowania** — Codex (aplikacja desktopowa) · `gpt-6.2-sol` · `xhigh`.

## 1. Cel i zakres

Prototyp ma lokalnie analizować temat i treść wiadomości. Zwróci etykietę `spam` lub `ham` (prawidłowa poczta) oraz wynik punktowy. Etykieta `spam` będzie sygnałem do przejrzenia wiadomości. Prototyp działa poza skrzynką pocztową. W tej sesji rozpakowano dane i sprawdzono ich strukturę, liczebności, braki oraz powtórzenia. Uczenie, dobór progu i ocena jakości są dalszymi krokami planu. [Polecenie Lab 2](https://agents-ml-course-2026.czuba-przemyslaw.chatgpt.site/lab-2)

## 2. Dane i proponowane podejście

| Plik | Wiadomości | `ham` | `spam` |
| --- | ---: | ---: | ---: |
| `train.csv` | 180 | 120 | 60 |
| `validation.csv` | 60 | 40 | 20 |

Sumy SHA-256, liczebności i podział identyfikatorów w obu CSV zgadzają się z manifestem. Wszystkie rekordy zawierają `message_id`, `text` i `label`. W obrębie plików i między nimi nie znaleziono powtórzonych identyfikatorów, identycznych tekstów ani powtórzeń po normalizacji Unicode, wielkości liter i odstępów. Sprawdzono także skróty treści z manifestu. `text` będzie wejściem klasyfikatora, `label` posłuży do nauki i oceny, a `message_id` pozwoli powiązać przewidywanie z wiadomością. Do odczytu wielowierszowych wiadomości użyto parsera CSV. [README paczki](https://agents-ml-course-2026.czuba-przemyslaw.chatgpt.site/lab-2-data)

**Reprezentacja.** Plan zakłada zapis małymi literami, usunięcie technicznego prefiksu `Subject:` i zastąpienie adresów URL wspólnym tokenem. W treningu marker odnośnika (`http://`, `https://` albo `www.`) pojawia się w 93 z 120 wiadomości `ham` i 50 z 60 wiadomości `spam`. W obu klasach jest częsty, więc jego obecność sama w sobie słabo rozróżnia klasy. TF-IDF dla pojedynczych słów pozwoli wykorzystać słownictwo tematu i treści oraz zmniejszyć wpływ słów pospolitych w całym treningu. Wektor opisze częstość słów z uwzględnieniem ich rzadkości i pominie kolejność oraz słowa spoza słownika. [Dokumentacja TF-IDF](https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting)

**Model.** Jako punkt wyjścia wybieram regresję logistyczną z regularyzacją L2. Uczy się, które słowa przesuwają wynik w stronę `spam`, a które w stronę `ham`. Przy 180 wiadomościach pojedyncze słowa mogą przypadkiem wyglądać na mocne sygnały, a regularyzacja ogranicza ich wpływ. Modelem porównawczym będzie wielomianowy naiwny Bayes. Może używać tych samych nieujemnych cech TF-IDF, a jego model traktuje je jako niezależne w obrębie klasy, choć słowa w wiadomości często występują razem. [Regresja logistyczna](https://scikit-learn.org/stable/modules/linear_model.html#logistic-regression) · [Wielomianowy naiwny Bayes](https://scikit-learn.org/stable/modules/naive_bayes.html#multinomial-naive-bayes)

## 3. Kroki i zależności

1. Przygotować tekst według wspólnych reguł i zachować oryginalne pliki oraz podział. Powstaną teksty do wektoryzacji oraz odrębne etykiety i identyfikatory.
2. Porównać oba modele na kilku tych samych wewnętrznych podziałach `train.csv`. W każdym podziale dopasować słownik, wagi TF-IDF i model na części uczącej, a na drugiej zastosować zapisany zestaw i policzyć błędy. Wyniki porównania wykorzystać do wyboru wariantu i progu według przyjętego kompromisu między błędami.
3. Dopasować wybrany wariant do całego `train.csv`. Zachować reguły przygotowania, słownik i wagi TF-IDF, model oraz próg. Przy klasyfikacji nowej wiadomości wystarczy tekst i zapisany zestaw.
4. Dla każdej wiadomości z `validation.csv` zapisać `message_id`, wynik punktowy i przewidywaną etykietę. Połączyć przewidywania z etykietami źródłowymi i zachować zestawienie błędów wraz z konfiguracją.

## 4. Planowana ocena

`validation.csv` posłuży do oceny ustalonego modelu i progu. Nawet przy pominięciu etykiet teksty walidacyjne wpłynęłyby na słownik i wagi TF-IDF. Dlatego do przekształcenia wiadomości walidacyjnych zostaną użyte słownik i wagi dopasowane na `train.csv`. Macierz pomyłek pokaże między innymi spam przepuszczony jako `ham` (FN) i prawidłową pocztę oznaczoną jako `spam` (FP). Czułość dla spamu pokaże, jaka część z 20 spamów została wykryta. Odsetek fałszywych alarmów pokaże, jaka część z 40 prawidłowych wiadomości została błędnie oznaczona. W zestawieniu będą zarówno liczby, jak i odsetki. Jedna wiadomość zmienia odpowiedni odsetek o 5 lub 2,5 punktu procentowego.

Wybierając próg dla prototypu, zaakceptuję pewien wzrost liczby fałszywych alarmów w zamian za mniej przeoczonego spamu. W przykładzie omawianym podczas mini-obrony wybrałem wariant z czterema przeoczeniami mniej kosztem trzech dodatkowych prawidłowych wiadomości do przejrzenia. Taki kompromis jest akceptowalny, bo prototyp tylko oznacza wiadomości. Liczby opisują przykład hipotetyczny.

## 5. Niewiadome i możliwe korekty

- **Podobne wiadomości.** Przed uczeniem porównać treści pod kątem bliskich kopii i wspólnych szablonów, a podejrzane pary sprawdzić ręcznie. Jeśli kilka wiadomości w treningu należy do tej samej grupy, trzymać je razem w wewnętrznych podziałach. Jeśli podobieństwo dotyczy obu oficjalnych zbiorów, zachować podział i uwzględnić ryzyko zawyżonego wyniku przy interpretacji.
- **Wybór modelu i progu.** Przejdę na naiwnego Bayesa, jeśli w kilku wewnętrznych podziałach treningu będzie konsekwentnie wykrywał podobną liczbę spamów i rzadziej oznaczał prawidłową pocztę. Próg ustalę według przyjętego kompromisu przed oceną na `validation.csv`.
- **Aktualność danych.** To historyczna poczta z `easy_ham` i `spam` w proporcji dydaktycznej. Zastosowanie do współczesnej poczty wymagałoby niezależnej oceny na aktualnym zbiorze. Jeśli przeważałyby na nim inne błędy, należałoby ponownie ocenić reprezentację lub uczenie. [Ograniczenia zbioru](https://agents-ml-course-2026.czuba-przemyslaw.chatgpt.site/lab-2-data)
