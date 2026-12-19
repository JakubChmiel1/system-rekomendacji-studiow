# Publiczny dostęp do aplikacji

Podstawowy wariant ze stałym adresem opisuje [instrukcja ngrok](NGROK.md).
Poniżej pozostają alternatywne warianty Cloudflare. Używaj jednego wariantu
tunelu naraz; wszystkie mają tę samą nazwę usługi `tunel`.

Strona nadal działa na Twoim komputerze. Kontener Cloudflare Tunnel przekazuje
publiczny ruch HTTPS do `http://app:8501` w sieci Dockera. Odwiedzający korzystają
z przeglądarki; Python, SQLite i Ollama działają na serwerze.

Zwykłe `docker compose up --build -d --wait` uruchamia lokalny wariant projektu.
Publiczny dostęp włącza się osobnym plikiem Compose. SQLite i Ollama nie są
udostępniane jako osobne publiczne usługi. Tunel nie ma wolumenu z bazą i jest
w osobnej sieci z aplikacją; nie należy do sieci Ollamy.

## Tymczasowy adres do testów

W folderze repozytorium:

```powershell
docker compose -f compose.yaml -f compose.public.yaml up --build -d --wait
```

Wariant z NVIDIA:

```powershell
docker compose -f compose.yaml -f compose.gpu.yaml -f compose.public.yaml up --build -d --wait
```

Odczytaj adres:

```powershell
docker compose -f compose.yaml -f compose.public.yaml logs --tail 100 tunel
```

W logach znajdziesz `https://<losowa-nazwa>.trycloudflare.com`. Ten link można
przekazać zespołowi lub promotorowi. Osoba odwiedzająca zakłada konto na stronie.
Adres zmienia się po utworzeniu nowego tunelu, np. po restarcie procesu kontenera.
Nie wymaga domeny ani konta Cloudflare i służy do testów; nie ma gwarancji dostępności.

Komputer, internet, Docker i kontener tunelu muszą działać. Uśpienie komputera
przerywa dostęp. Po wznowieniu sprawdź logi, ponieważ adres mógł się zmienić.

[Dokumentacja Quick Tunnels](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/).

## Stały adres we własnej domenie

Ten wariant wymaga własnej domeny podłączonej do Cloudflare i konta Cloudflare.

1. Utwórz Cloudflare Tunnel w panelu Cloudflare: **Networking → Tunnels**.
2. Dodaj publiczną trasę dla wybranego adresu, np. `studia.twojadomena.pl`.
3. Jako adres usługi ustaw **`http://app:8501`**. To adres aplikacji widziany
   przez kontener tunelu; `localhost` w tym kontenerze nie wskazuje na aplikację.
4. Z polecenia instalacyjnego Cloudflare skopiuj sam token tunelu.
5. Zapisz token lokalnie w pliku `.secrets/cloudflare-token.txt`, jako jedną linię
   tekstu UTF-8, bez cudzysłowów. Nie wklejaj go do kodu, commita ani czatu.

Folder można utworzyć poleceniem:

```powershell
New-Item -ItemType Directory -Path .secrets -Force
```

Uruchom przygotowany wariant:

```powershell
docker compose -f compose.yaml -f compose.domain.yaml up --build -d --wait
```

Wariant z NVIDIA:

```powershell
docker compose -f compose.yaml -f compose.gpu.yaml -f compose.domain.yaml up --build -d --wait
```

Token trafia do kontenera jako sekret w pliku. Folder `.secrets/` jest wykluczony
z Gita i kontekstu budowania obrazu. Własna domena jest konfigurowana w Cloudflare;
sam plik Compose nie rejestruje domeny ani nie tworzy konta Cloudflare.

Używaj jednego wariantu tunelu naraz: `compose.public.yaml` albo `compose.domain.yaml`.
Przejście na stały wariant odtworzy usługę `tunel` z nową konfiguracją.

[Konfiguracja Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/get-started/).
[Przekazywanie tokenu w pliku](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/run-parameters/).

## Dawne konto testowe

Przed uruchomieniem publicznego tunelu kontener `hosting-przygotowanie` sprawdza
wyłącznie dawne logowanie **admin / admin**. Jeśli nadal działa, wyłącza to konto,
zachowując jego profil, wyniki, ankiety, ulubione i rozmowy. Konta bez tego znanego
hasła pozostają aktywne. Nowych kont administratora nie tworzymy.

Załóż własne konto przez rejestrację. Jeżeli potrzebujesz danych ze starego konta,
w lokalnym terminalu komputera z Dockerem możesz nadać mu nowe hasło:

```powershell
docker compose exec app python -m app.hosting --zmien-haslo-demo
```

Terminal poprosi o hasło (12–256 znaków) i powtórzenie. Hasło nie jest wyświetlane.
Po zmianie konto odzyska dostęp do swoich dotychczasowych danych. Panel administratora
pozostaje usunięty.

## Zatrzymanie dostępu publicznego

Dla wariantu testowego:

```powershell
docker compose -f compose.yaml -f compose.public.yaml stop tunel
```

Dla własnej domeny użyj analogicznie `compose.domain.yaml`. Samo uruchomienie
podstawowego `docker compose up` nie zatrzymuje wcześniej włączonego tunelu.
Polecenie `stop tunel` wyłącza publiczny dostęp i pozostawia aplikację lokalną
oraz zapisane dane. `docker compose down` z odpowiednimi plikami zatrzyma cały
projekt. Nie dodawaj `-v`, jeżeli chcesz zachować bazę i model.

## Diagnostyka

Lokalna aplikacja: [localhost:8501](http://localhost:8501).
Logi tunelu: `docker compose -f compose.yaml -f compose.public.yaml logs --tail 50 tunel`.
Kontener tunelu używa oficjalnego obrazu Cloudflare przypiętego przez digest
(zweryfikowana wersja 2026.10.7), a połączenie wychodzące korzysta z HTTP/2.
Sieć musi pozwalać na wychodzący TCP 7844. Przekierowanie portów na routerze
ani publiczny adres IP komputera nie są wymagane.

Streamlit korzysta z WebSocketów. Po konfiguracji własnej domeny sprawdź logowanie,
formularze, mapę i czat przez docelowy adres. Tunel przekazuje HTTPS do lokalnego
HTTP; aplikacja nie wymaga własnego certyfikatu TLS w kontenerze.

[Rozwiązywanie problemów z połączeniem tunelu](https://developers.cloudflare.com/tunnel/troubleshooting/).
