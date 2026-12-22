# Rekomendacje studiów

Aplikacja pomaga wybrać kierunek studiów na podstawie matury, kwalifikacji
i ankiety. Zawiera ranking kierunków, mapę uczelni i czat z AI.

## Jak uruchomić

1. Zainstaluj i włącz **Docker Desktop**.
2. Na tej stronie kliknij **Code → Download ZIP** i rozpakuj pobrany plik.
3. Otwórz terminal w rozpakowanym folderze, w którym jest plik `compose.yaml`.
4. Wpisz:

   ```bash
   docker compose up --build -d
   ```

5. Gdy aplikacja się uruchomi, wejdź na **[localhost:8501](http://localhost:8501)** i załóż konto.

Pierwsze uruchomienie wymaga internetu i może potrwać kilka minut.

Aby wyłączyć aplikację, wpisz w tym samym folderze:

```bash
docker compose down
```

## Materiały

- [Dokumentacja Word](dokumentacja/Dokumentacja_projektu.docx)
- [Dokumentacja PDF](dokumentacja/Dokumentacja_projektu.pdf)
- [Filmy](dokumentacja/nagrania)
- Pierwszy diagram Gantta: [PDF](dokumentacja/harmonogram/Harmonogram_pierwszy.pdf), [GanttProject](dokumentacja/harmonogram/Harmonogram_pierwszy.gan)
- Ostatni diagram Gantta: [PDF](dokumentacja/harmonogram/Harmonogram_do_20_12_2026.pdf), [GanttProject](dokumentacja/harmonogram/Harmonogram_do_20_12_2026.gan)

Dane: RAD-on i [GeoNames](https://www.geonames.org/) (CC BY 4.0).
