# System rekomendacji kierunków studiów

Aplikacja pomaga kandydatowi wybrać studia na podstawie wyników matury,
kwalifikacji zawodowych i ankiety. Zawiera ranking TOP 10, katalog kierunków,
mapę uczelni, ulubione i czat z lokalnym modelem Qwen.
Całość działa w Dockerze: Python, Streamlit, SQLite i Ollama.

## Pobranie i uruchomienie

Zainstaluj i włącz Docker Desktop z obsługą kontenerów Linux.
Pobierz projekt przy użyciu Gita:

```bash
git clone https://github.com/JakubChmiel1/system-rekomendacji-studiow.git
cd system-rekomendacji-studiow
docker compose up --build -d --wait
```

Możesz też wybrać na GitHubie **Code → Download ZIP**, rozpakować pliki,
otworzyć terminal w folderze z `compose.yaml` i wykonać ostatnie polecenie.

Otwórz **[http://localhost:8501](http://localhost:8501)**, utwórz konto,
uzupełnij profil i ankietę.

Pierwsze uruchomienie wymaga internetu i pobrania kilku GB danych, więc może
potrwać. Python i Ollama instalują się w kontenerach. Kontener `model-init`
kończy pracę z kodem 0 po przygotowaniu modelu — to prawidłowe zachowanie.
Konta, baza i model pozostają w wolumenach Dockera po zatrzymaniu projektu.

Na komputerze z kartą NVIDIA i skonfigurowaną obsługą GPU w Dockerze użyj:

```bash
docker compose -f compose.yaml -f compose.gpu.yaml up --build -d --wait
```

Zatrzymanie lokalnego projektu:

```bash
docker compose down
```

## Dokumentacja i nagrania

- [Dokumentacja Word](dokumentacja/Dokumentacja_projektu.docx)
- [Dokumentacja PDF](dokumentacja/Dokumentacja_projektu.pdf)
- [7 filmów prezentujących funkcje aplikacji](dokumentacja/nagrania)
- Pierwszy diagram Gantta: [PDF](dokumentacja/harmonogram/Harmonogram_pierwszy.pdf), [plik GanttProject](dokumentacja/harmonogram/Harmonogram_pierwszy.gan)
- Ostatni diagram Gantta: [PDF](dokumentacja/harmonogram/Harmonogram_do_20_12_2026.pdf), [plik GanttProject](dokumentacja/harmonogram/Harmonogram_do_20_12_2026.gan)

Linki do filmów w Wordzie prowadzą na GitHuba i wymagają internetu.
Filmy pobrane razem z projektem można też otworzyć bezpośrednio z folderu
`dokumentacja/nagrania`.

## Dane

Oferty studiów pochodzą z API RAD-on i aktualizują się automatycznie po upływie
24 godzin od ostatniego pełnego importu. Współrzędne miejscowości pochodzą
z [GeoNames](https://www.geonames.org/) na licencji CC BY 4.0.
Procent w rankingu oznacza dopasowanie do profilu, a nie szansę przyjęcia.
