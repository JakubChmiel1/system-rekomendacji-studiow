# System rekomendacji kierunków studiów

Kierunek. — osobisty wybór studiów. Python, Streamlit, SQLite i lokalny model
Qwen działają wspólnie w Docker Compose.

## Uruchomienie

Zainstaluj Docker Desktop i uruchom go. Na Windows użyj WSL 2 i kontenerów Linux.
Na Linux można użyć Docker Engine z wtyczką Compose. Komputer musi mieć pamięć
wystarczającą dla modelu; domyślna wersja korzysta z CPU.

Pobierz repozytorium:

```powershell
git clone https://github.com/JakubChmiel1/system-rekomendacji-studiow.git projekt
cd projekt
```

W folderze projektu wykonaj jedno polecenie:

```powershell
docker compose up --build -d --wait
```

Otwórz [localhost:8501](http://localhost:8501).

Załóż konto w zakładce **Utwórz konto**. Rejestracja wymaga poprawnego e-maila
i hasła o długości 12–256 znaków, zawierającego małą i dużą literę, cyfrę
(0–9) oraz znak specjalny, np. `!`, `@` lub `#`. Spacja nie zastępuje znaku
specjalnego. Panel administratora został usunięty;
istniejące konta zachowują swoje dane i mogą nadal się logować.

Po zalogowaniu:

1. W **Mój profil** dodaj wyniki matury, poziomy przedmiotów i kwalifikacje.
2. Wypełnij **Ankietę**. Możesz później zmienić odpowiedzi i zapisać kolejną wersję.
3. Na **Mapie uczelni** wybierz miejscowość lub kliknij punkt zamieszkania i zapisz go.
4. Odkryj **top 10** oraz **Katalog kierunków**. Filtruj nazwę, województwo, uczelnię,
   miasto, obszar, tryb, język, poziom, rodzaj uczelni i dystans.
5. Zapisuj ulubione i rozmawiaj z doradcą w prawym panelu. Preferencje z rozmowy
   zmieniają punktację rankingu; można je cofnąć.

Procent to **dopasowanie do profilu**, a nie szansa przyjęcia. Algorytm działa
niezależnie od czatu. Przy niepełnym profilu pokazuje wstępne propozycje.


Compose uruchamia Ollamę, przygotowuje model `qwen3.5:4b`, a następnie uruchamia
aplikację. Zakończenie kontenera `model-init` z kodem 0 jest prawidłowe:
przygotował model i zakończył zadanie. Pierwsze uruchomienie wymaga internetu
i pobrania kilku GB danych.
Później zapisany model jest używany ponownie. Bez internetu można uruchomić
wcześniej przygotowany projekt, jeśli obrazy i wolumeny pozostają na komputerze:

```powershell
docker compose up -d --wait --pull never --no-build
```

Na nowym komputerze pierwsze uruchomienie wymaga internetu albo wcześniejszego
przeniesienia gotowych obrazów i danych modelu.

Nie trzeba instalować osobno Pythona ani Ollamy. SQLite działa wewnątrz aplikacji.
Modele i dane są przechowywane w wolumenach Dockera, poza repozytorium Git.
Adres Ollamy dla kodu Pythona jest dostępny w zmiennej `OLLAMA_BASE_URL`, a nazwa
modelu w `OLLAMA_MODEL`. Ollama jest dostępna tylko wewnątrz sieci kontenerów.
Rozmowę z modelem w kontenerze można przetestować poleceniem:

```powershell
docker compose exec ollama ollama run qwen3.5:4b
```

## Opcjonalnie: dostęp przez internet

Stały, darmowy adres zapewnia ngrok. Załóż konto ngrok i zapisz token lokalnie:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\ustaw-ngrok.ps1
```

Ustaw adres przypisany do swojego konta ngrok (Domains), a następnie uruchom aplikację z tunelem:

```powershell
$env:NGROK_URL = "https://twoj-adres.ngrok-free.dev"
docker compose -f compose.yaml -f compose.ngrok.yaml up --build -d --wait
```

Wariant z NVIDIA:

```powershell
docker compose -f compose.yaml -f compose.gpu.yaml -f compose.ngrok.yaml up --build -d --wait
```

Adres konta, widoczny w panelu ngrok w sekcji Domains, nie zmienia się po restarcie.
Każda osoba uruchamiająca własny serwer używa swojego tokenu i adresu ngrok.
Osoby odwiedzające gotową stronę korzystają tylko z przeglądarki.
Komputer z Dockerem musi pozostawać włączony i mieć internet.
Przy pierwszym wejściu ngrok może pokazać przycisk **Visit Site**.

Token zapisany w `.secrets/ngrok.yml` jest wykluczony z Gita i obrazu Dockera.
Tunel nie ma dostępu do wolumenu SQLite ani sieci Ollamy. Zwykłe uruchomienie
projektu pozostaje lokalne; publiczny dostęp włącza osobny plik Compose.
Przed publikacją wyłączane jest dawne testowe logowanie `admin/admin`,
z zachowaniem danych. Własne konto załóż przez rejestrację.

[Pełna instrukcja ngrok i zatrzymywanie tunelu](NGROK.md).
[Alternatywne warianty Cloudflare](HOSTING.md).

## Przyspieszenie NVIDIA

Na komputerze z obsługiwaną kartą NVIDIA można uruchomić całość jednym poleceniem:

```powershell
docker compose -f compose.yaml -f compose.gpu.yaml up --build -d --wait
```

Wymaga to obsługi GPU przez Docker i zgodnych sterowników. Na Windows używaj
Docker Desktop z WSL 2; na Linux potrzebny jest NVIDIA Container Toolkit.
Wersja CPU działa bez dostępu do GPU, ale odpowiedzi mogą być wolniejsze.

## Praca zespołu

Wszyscy pracujemy bezpośrednio na gałęzi `main`. Uzgadniamy podział zadań,
żeby nie zmieniać jednocześnie tych samych fragmentów kodu.

Przed rozpoczęciem zadania, po wysłaniu wcześniejszych zmian, pobierz aktualny kod:

```powershell
git switch main
git pull --ff-only
docker compose up --build -d --wait
```

Kod znajduje się w `app/`. Po jego zmianie przebuduj aplikację poleceniem
`docker compose up --build -d --wait`, a następnie odśwież stronę.
Po wykonaniu zadania zapisz zmiany i pobierz ewentualne aktualizacje od pozostałych:

```powershell
git add .
git commit -m "Opis wykonanych zmian"
git pull --rebase
```

Jeśli pojawią się konflikty, rozwiąż je, dodaj poprawione pliki przez `git add`
i dokończ operację poleceniem `git rebase --continue`.

Uruchom aplikację i sprawdź działanie połączonych zmian:

```powershell
docker compose up --build -d --wait
```

Następnie wyślij zmiany do wspólnego repozytorium:

```powershell
git push
```

Wysyłamy małe, działające zmiany. Wersje bibliotek są zapisane w `requirements.txt`,
a obraz Pythona jest przypięty w `Dockerfile`.

## Baza i zatrzymanie

Wolumen `sqlite_data` przechowuje bazę SQLite, a `ollama_data` model językowy.
Każdy komputer ma własne dane. Pozostają one po zatrzymaniu i odtworzeniu kontenerów.

```powershell
docker compose down
```

Polecenie zatrzymuje wszystkie elementy projektu i zachowuje dane. Dodanie `-v`
usuwa również lokalną bazę i pobrany model. Kolejne uruchomienie wymaga wtedy
ponownego pobrania modelu.

Docker przechowuje obrazy i wolumeny w swoim katalogu danych. Jeśli chcesz używać
dysku D, ustaw lokalizację danych w Docker Desktop; projekt nie narzuca litery dysku.


## Dane, ranking i doradca

SQLite `rekomendacje_studiow.db` przechowuje oddzielne profile, ankiety, oceny,
ulubione, wiadomości i preferencje każdego konta. Baza jest zapisana w wolumenie
Dockera. Migracje schematu wykonują się automatycznie, bez kasowania danych.

Startowy katalog zawiera 140 prawdziwych kierunków. Osobna usługa Dockera
`aktualizacja-danych` sprawdza co minutę datę ostatniego udanego pełnego importu.
Jeśli import jest starszy niż 24 godziny albo jeszcze go nie było, pobiera
wszystkie strony katalogów instytucji i kierunków RAD-on w tle.

Gdy zapisane dane są świeże, uruchomienie lub odświeżenie aplikacji nie powoduje
ponownego pobierania. W razie awarii API pozostaje poprzedni katalog, a próba
jest ponawiana po 15 minutach. Jednocześnie może działać tylko jeden importer.
Pełne rekordy API są zachowane w SQLite; import aktualizuje wpisy bez duplikatów
oraz nie zmienia kont, ankiet, ocen, wiadomości ani ulubionych.

W menu bocznym widać datę ostatniego pełnego importu i informację o pobieraniu.
Nowy katalog pojawia się przy kolejnej interakcji ze stroną. Synchronizacja działa,
gdy usługi Dockera są uruchomione, także bez otwartej strony i zalogowanego konta.
Po przerwie kontrola daty następuje przy starcie usługi.

Logi aktualizacji:

```powershell
docker compose logs --tail 30 aktualizacja-danych
```

Ranking łączy zainteresowania, przygotowanie przedmiotowe, mocne strony oraz
preferencje. Nie zgaduje progów ani kosztów studiów. Brak biologii nie oznacza
z automatu braku możliwości przyjęcia na medycynę. Twarde wykluczenie dotyczy
wyłącznie niespełnionych, zweryfikowanych wymagań: gdy znane są wyniki wszystkich
alternatyw danej grupy albo kandydat oznaczył maturę jako kompletną.
Opis algorytmu i ograniczeń: [BAZA_DANYCH.md](BAZA_DANYCH.md).

Model otrzymuje aktualny kontekst z bazy: dane zalogowanego kandydata, ranking
i wybrane pasujące oferty. Nie jest osobno trenowany na kontach. Nie dostaje haseł,
innych kont ani dokładnych współrzędnych domu. Nie wykonuje SQL i nie zmienia ocen
ani ankiety; może zapisać wyłącznie kontrolowane preferencje rankingu oraz wskazać
widok aplikacji. Proste skróty nawigacyjne działają natychmiast bez wywołania LLM.
Pierwsza odpowiedź po załadowaniu modelu może trwać dłużej; kolejne korzystają
z modelu pozostającego w pamięci.

Współrzędne miejscowości są dołączone lokalnie z [GeoNames](https://www.geonames.org/)
([źródło](https://download.geonames.org/export/dump/), CC BY 4.0). Znaczniki pokazują
miejscowości uczelni, nie budynki kampusów. Dystans jest przybliżony, w linii prostej.
Podkład OpenStreetMap i biblioteki mapy pobierane przez przeglądarkę wymagają internetu.
Bez niego nadal można wybrać miejscowość z lokalnej listy i korzystać z odległości,
profilu, rankingu oraz wcześniej przygotowanego lokalnego modelu.

## Sprawdzenie działania

```powershell
docker compose exec -T app python -m unittest discover -s tests -v
```

Testy korzystają z tymczasowych baz: obejmują konta, walidację, izolację danych,
ponowne wypełnianie ankiety, ranking, wymagania, odległości, import i formularze.
Nie zmieniają danych użytkowników. Testowanie samego modelu wymaga działającej Ollamy.

## Dokumentacja

- [Ollama w Dockerze](https://docs.ollama.com/docker)
- [Kolejność uruchamiania usług](https://docs.docker.com/compose/how-tos/startup-order/)
- [Obsługa GPU](https://docs.docker.com/compose/how-tos/gpu-support/)


## Doradca reagujący na pracę

Przy wejściu do profilu oraz po zmianie komórki matury czat może sam pokazać
krótką poradę. Tekst oznaczony „Podpowiedź aplikacji” pochodzi z Pythona i nie
wymaga zapytania do LLM. Pierwsza zmiana komórki wywołuje jedną wskazówkę na
sesję. Przełącznik nad rozmową wyłącza podpowiedzi.

Zmiany w profilu pozostają robocze do naciśnięcia przycisku zapisu. Czat nie
zapisuje ocen. Przyciski pomocy, porównanie dwóch propozycji i wybór priorytetu
działają także przy niedostępnym modelu. Jawne polecenia preferencji sprawdza
Python; zwykłe pytanie nie zmienia ustawień. Nietypowa, niejednoznaczna prośba
może wymagać doprecyzowania.

## Dokumentacja końcowa i ocena

Dokumentacja i harmonogram z terminem 20.12.2026 znajdują się w `dokumentacja/`.
Zawierają pełny ERD, opis algorytmu, ograniczenia i wyniki sprawdzeń.
19.12.2026 przeszły 64 testy aplikacji. Porównano cztery różne lokalne modele na RTX 4060 Ti:
Qwen3.5:4b, Gemma3:4b, Llama3.2:3b i Phi-4 Mini:3.8b. Każdy dostał te same 12 pytań
w dwóch seriach, czyli po 24 mierzone odpowiedzi. Przed każdym odtworzono kontener Ollamy.
Mierzono czas, RAM, VRAM, wykorzystanie GPU i format odpowiedzi; przejrzano również ich treść.
Mediany czasu: qwen3.5:4b 2.06 s, gemma3:4b 2.46 s, llama3.2:3b 1.64 s, phi4-mini:3.8b 1.93 s.
Wyniki jednego komputera nie gwarantują takiej samej szybkości ani poprawności każdej porady.
Szczegóły: [porównanie modeli](badania/POROWNANIE_LLM.md) i rozdział 6.5 dokumentacji.
Nagrania opisano w rozdziale 6.8. Siedem filmów znajduje się w
[dokumentacja/nagrania](dokumentacja/nagrania); są pobierane razem z repozytorium.
Przygotowano lżejsze kopie z zachowaną rozdzielczością i dźwiękiem. W pierwszym
filmie zasłonięto obszary pól hasła. Dokumentacja i filmy nie wchodzą do obrazu Docker.
Osobny PDF w dokumentacja/ opisuje dzisiejsze prace prostym językiem do prezentacji.
Pliki w `dokumentacja/dowody/` zawierają dane syntetyczne i rzeczywiste wyniki.

Powtórzenie oceny nie zmienia prawdziwych kont, bo używa baz tymczasowych:

```powershell
docker compose exec -T app python -m unittest discover -s tests -v
docker compose exec -T app python -m narzedzia.ocena_modelu --output /tmp/ocena_modelu.json
docker compose exec -T app python -m narzedzia.ocena_integracji --output /tmp/ocena_integracji.json
```

Po pomiarze pliki JSON można skopiować z kontenera komendą `docker cp`.
Przykładowy odczyt pamięci: `docker stats --no-stream`. Przy wariancie NVIDIA
wykorzystano też `docker compose exec ollama nvidia-smi`. Odczyt VRAM dotyczy
całej karty, a największa próbka nie jest dokładnym chwilowym maksimum.
Ocena techniczna nie zastępuje badania trafności rekomendacji z kandydatami.


### Brakujące dane i bezczynność

Doradca wskazuje, czego brakuje w zapisanym profilu: wyników matury,
potwierdzenia ich kompletu, ankiety lub lokalizacji. Imię i kwalifikacje
zawodowe są opcjonalne. Ten sam zestaw braków nie wywołuje kolejnych wiadomości
przy każdym odświeżeniu widoku.

Po 5 minutach bezczynności w widocznej karcie może pojawić się jedno pytanie:
„Jesteś jeszcze tutaj?”. Pisanie, ruch myszy, kliknięcia i przewijanie resetują
zegar. Po powrocie z ukrytej karty czas jest liczony od nowa. Przypomnienie
można wyłączyć w „Ustawieniach podpowiedzi”. Nie jest to automatyczne wylogowanie.

Te komunikaty nie wywołują LLM. Komponent zegara obserwuje wyłącznie zdarzenia
aktywności; nie odczytuje ani nie wysyła treści roboczych formularzy. Do Pythona
przekazuje tylko liczbę sekund przy pojedynczym zdarzeniu bezczynności.
Zegar działa w otwartej aplikacji, bez dodatkowego serwera lub instalacji Node.
Test JavaScript można opcjonalnie wykonać lokalnie: `node tests/test_aktywnosc.mjs`.

### Pliki do przeczytania i prezentacji

- [Dokumentacja Word](dokumentacja/Dokumentacja_projektu.docx)
- [Dokumentacja PDF](dokumentacja/Dokumentacja_projektu.pdf)
- [Co zrobiliśmy dzisiaj — prosty opis do prezentacji](dokumentacja/Co_zrobilismy_dzisiaj_19_12_2026.pdf)
- [Harmonogram Gantta](dokumentacja/harmonogram/Harmonogram_do_20_12_2026.pdf)
- [Pełny ERD](dokumentacja/ERD_pelny.pdf)
- [Porównanie czterech LLM i instrukcja powtórzenia](badania/POROWNANIE_LLM.md)

Do uruchomienia projektu wystarczy podstawowe polecenie Compose z początku
instrukcji. Dodatkowe modele służą porównaniu i nie są pobierane przy zwykłym
uruchomieniu aplikacji. Pliki modeli i prywatne konta pozostają w wolumenach.
