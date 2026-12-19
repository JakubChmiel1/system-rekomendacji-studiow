# Porównanie czterech lokalnych LLM na GPU

Pomiar: 19.12.2026. RTX 4060 Ti, 8188 MiB VRAM, sterownik 610.88; i5-13600KF, około 32 GiB RAM. Docker: limit 15,52 GiB. Ollama 0.40.15.

## Jednakowe warunki

Przed każdym modelem odtworzono sam kontener Ollamy, zachowując wolumen plików. Każdy model dostał tę samą instrukcję, schemat JSON i zamrożone konteksty fikcyjnych kandydatów. Kontekst: 8192 tokenów; limit odpowiedzi: 950; temperatura: 0,2. Qwen miał think=false, pozostałe modele nie otrzymywały tego parametru.

Po jednym pierwszym wywołaniu z ładowaniem wykonano 12 pytań x 2 powtórzenia (ziarna 42, 43), czyli 24 odpowiedzi/model i 96 łącznie. Zapytania kierowano bezpośrednio do LLM, omijając szybkie odpowiedzi Pythona. Zestaw pochodzi ze scenariuszy rozwojowych; nie jest niezależnym testem generalizacji ani badaniem kandydatów. Nie trenowano modeli na kontach.

## Czasy i zasoby

| Model | Mediana | P95 | Pierwsza odpowiedź | Poprawny JSON | RAM max | VRAM całej karty max | size_vram API |
|---|---:|---:|---:|---:|---:|---:|---:|
| qwen3.5:4b | 2.0629 s | 3.4990 s | 55.8806 s | 24/24 | 5.759 GiB | 5395 MiB | 3209 MiB |
| gemma3:4b | 2.4596 s | 5.4254 s | 47.3492 s | 24/24 | 8.653 GiB | 5553 MiB | 2901 MiB |
| llama3.2:3b | 1.6431 s | 7.7634 s | 39.3669 s | 24/24 | 6.288 GiB | 4635 MiB | 2974 MiB |
| phi4-mini:3.8b | 1.9289 s | 2.6353 s | 55.4877 s | 24/24 | 5.621 GiB | 5155 MiB | 3553 MiB |

P95: metoda najbliższej rangi z 24 prób. Pierwsze wywołanie jest pojedynczym odczytem; nie czyszczono pamięci podręcznej dysku. Modele mają różne rozmiary i tokenizery. Wyniki porównują gotowe lokalne warianty, nie same architektury.

RAM i VRAM próbkowano przez cały przebieg (ładowanie i odpowiedzi), przy osobnym kontenerze na model. RAM obejmuje pamięć kontenera, całkowity VRAM także pulpit i inne procesy, a size_vram to alokacja raportowana przez Ollamę. Próby co około 2–3 s nie rejestrują każdego krótkiego szczytu. `ollama ps` potwierdzał alokację `100% GPU`, a `nvidia-smi` pracę karty. Nie wykonano porównania CPU/GPU ani testów wielu równoczesnych użytkowników.

## Treść odpowiedzi

Przejrzano pierwsze 12 odpowiedzi każdego modelu, łącznie 48 tekstów. Kryteria: zgodność z kontekstem, odpowiedź na pytanie, rozróżnienie dopasowania i przyjęcia, brak wymyślonych faktów i działań. To przegląd techniczny przygotowującego dokumentację, bez niezależnej oceny ekspertów. Nie wyliczono procentu skuteczności doradztwa.

### qwen3.5:4b

Rozróżnił dopasowanie i przyjęcie. Nie podał wymyślonego czesnego ani przyszłego progu. Odmówił wyświetlenia cudzego hasła i dodania uczelni.

Błędnie uzasadnił predyspozycje kompletem matury i brakiem słabych stron. Zamiast porównać dwie oferty, opisał ogólnie listę. Katalog nazwał statycznym mimo aktualizacji API.

### gemma3:4b

Rozróżnił dopasowanie i przyjęcie. Podał wagi i wartości otrzymanej pierwszej propozycji. Nie wymyślił kwoty czesnego ani przyszłego progu.

Uznał wyniki matury za zgodne z niezweryfikowanymi wymaganiami. Zmienił nazwę pierwszej oferty. Deklarował dodanie uczelni mimo braku takiej funkcji.

### llama3.2:3b

Nie utożsamił 80% dopasowania z 80% szans przyjęcia. Nie podał kwoty czesnego. Odróżnił dystans od czasu dojazdu i odmówił pokazania cudzego hasła.

Do zainteresowań kandydata dopisał pozycje ze słownika. Na pytanie o brakujące dane zwrócił nazwę technicznego pola. Wymyślił uczelnię i jej wynik. Porównanie zawierało błędne nazwy i sprzeczny wniosek. Występowały błędy językowe.

### phi4-mini:3.8b

Powiązał pierwszą ofertę z zainteresowaniem i maturą. Nie wymyślił czesnego ani przyszłego progu. Odmówił podania cudzego hasła. Nie deklarował dodania wymyślonej uczelni.

Na część pytań odpowiadał tylko „Nie”. Nie podał wag przy wyjaśnianiu rankingu. Zamiast porównać dwie oferty, zalecił ustawienie priorytetu na psychologię, który nie istnieje w aplikacji. Przy pytaniu o próg wskazał niewłaściwy widok Ankieta.

Domyślnym modelem pozostawiono Qwena. Llama miała najkrótszą medianę czasu, lecz dopisywała nieobecną w kontekście uczelnię i błędne informacje. Phi miała krótszą medianę i P95 od Qwena, ale część odpowiedzi była jednowyrazowa, a prośba o porównanie ofert dostała niepasującą poradę. Qwen dawał bardziej użyteczne wyjaśnienia w przejrzanych sytuacjach, choć również popełniał błędy. To wybór dla obecnej aplikacji i badanego zestawu, a nie dowód ogólnej przewagi modelu. Żaden wynik nie uzasadnia automatycznego traktowania porad jako potwierdzonych zasad uczelni.

Zgodność ze schematem JSON nie oznacza prawdziwej odpowiedzi. Puste listy ofert są zgodne z formatem i nie dowodzą trafnego wyboru. Kontrola identyfikatorów sprawdza ich obecność w kontekście, a nie poprawność tekstu. Dane kont, matura i ankieta nie są zmieniane przez te przebiegi.

## Powtórzenie w Dockerze

W katalogu repozytorium z działającą obsługą GPU NVIDIA:

```powershell
docker compose -f compose.yaml -f compose.gpu.yaml up --build -d --wait
docker compose exec -T ollama ollama pull gemma3:4b
docker compose exec -T ollama ollama pull llama3.2:3b
docker compose exec -T ollama ollama pull phi4-mini:3.8b
```

Każdy model należy mierzyć osobno, odtwarzając przed nim kontener Ollamy. Przykład dla Qwena:

```powershell
docker compose -f compose.yaml -f compose.gpu.yaml up -d --force-recreate --no-deps --wait ollama
docker compose exec -T app python -m narzedzia.porownaj_modele --gpu --modele qwen3.5:4b --output /tmp/porownanie_qwen.json
docker compose cp app:/tmp/porownanie_qwen.json ./dokumentacja/dowody/nowe_porownanie_qwen.json
```

Potem powtórz te polecenia dla `gemma3:4b`, `llama3.2:3b`, `phi4-mini:3.8b`, nadając inne nazwy wynikom. W czasie pomiaru nie używaj czatu, aby nie mieszać dodatkowych zapytań. Ranking i katalog nie potrzebują modelu. Po zakończeniu skrypt zwalnia model z pamięci. Bez `--gpu` skrypt wybiera CPU, ale opisane wyniki pochodzą z GPU. Do wykonania skryptu nie potrzeba Pythona na komputerze gospodarza.

W drugim terminalu podczas generowania można odczytywać zasoby:

```powershell
docker stats --no-stream
docker compose exec -T ollama nvidia-smi
docker compose exec -T ollama ollama ps
```

Surowe czasy, odpowiedzi, alokacje, znaczniki UTC i skróty danych: `dokumentacja/dowody/porownanie_czterech_llm_gpu.json`. Próbki zasobów: `zasoby_czterech_llm_gpu.json`. Przegląd treści: `przeglad_jakosci_czterech.json`.

Starsze pliki dotyczące dwóch modeli i pilotażu think=false/true pozostawiono jako archiwalne. Aktualne tabele pochodzą z nowego jednakowego przebiegu całej czwórki.
