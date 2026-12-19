# Staly adres przez ngrok

ngrok dziala w Dockerze razem z aplikacja. Nie trzeba instalowac go w Windows
ani przekierowywac portow routera. Dziala rowniez przy NAT operatora.
Odwiedzajacy uzywaja przegladarki, a komputer z Dockerem musi pozostac wlaczony
i polaczony z internetem.

## Jednorazowe przygotowanie

1. Zaloz darmowe konto na [ngrok](https://dashboard.ngrok.com/signup).
2. Skopiuj sam token ze strony [Your Authtoken](https://dashboard.ngrok.com/get-started/your-authtoken).
3. W PowerShell, w folderze repozytorium, uruchom:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\ustaw-ngrok.ps1
```

Wklej token na pytanie skryptu. Wpis nie jest wyswietlany i nie trafia do historii
polecen PowerShell. Skrypt zapisuje konfiguracje w `.secrets/ngrok.yml`.
Nie wysylaj tego pliku ani tokenu do repozytorium i czatu. `.secrets/` jest
wykluczony z Gita oraz kontekstu budowania obrazu.

Na innym systemie utworz lokalnie plik `.secrets/ngrok.yml`:

```yaml
version: 3
agent:
  authtoken: "TU_WSTAW_SWOJ_TOKEN"
  web_addr: false
  inspect_db_size: -1
  update_check: false
  log: stdout
  log_format: json
```

Token jest przekazywany do kontenera jako sekret w pliku, a nie argument
polecenia czy zmienna srodowiskowa. Lokalny inspektor ruchu ngrok jest wylaczony.
ngrok nadal przekazuje ruch przez swoja infrastrukture.

## Uruchomienie

```powershell
docker compose -f compose.yaml -f compose.ngrok.yaml up --build -d --wait
```

Z NVIDIA:

```powershell
docker compose -f compose.yaml -f compose.gpu.yaml -f compose.ngrok.yaml up --build -d --wait
```

Adres jest przypisany do Twojego konta ngrok i nie zmienia sie po restarcie
kontenera. Darmowy plan przydziela nazwe automatycznie, np.
`https://przydzielona-nazwa.ngrok-free.dev`. Plik Compose wybiera adres konta
automatycznie przez `--url https://`, dlatego inni czlonkowie zespolu moga uzyc
wlasnego konta i tokenu. Adres konta widac w panelu ngrok w sekcji Domains.

Jesli potrzebujesz wskazac adres jawnie, ustaw przed uruchomieniem:

```powershell
$env:NGROK_URL='https://twoj-adres-z-panelu.ngrok-free.dev'
```

To musi byc adres nalezacy do Twojego konta. W darmowym planie nie wybierzesz
dowolnej nazwy ani wlasnej domeny.

Przed udostepnieniem kontener `hosting-przygotowanie` wylacza dawne logowanie
`admin/admin`, zachowujac jego dane. Rejestracja zwyklych kont dziala na stronie.
Baza SQLite i Ollama pozostaja w sieci Dockera; kontener tunelu jest tylko
w osobnej sieci z aplikacja i nie ma dostepu do jej wolumenu z baza.

## Pierwsze wejscie i limity

ngrok moze pokazac strone informacyjna przed pierwszym wejsciem. Kliknij
**Visit Site**, aby przejsc do aplikacji. Darmowy plan ma limity ruchu i liczby
zapytan; sprawdzaj zuzycie w panelu konta. To wariant do testow i prezentacji
projektu.

## Zatrzymanie publicznego dostepu

```powershell
docker compose -f compose.yaml -f compose.ngrok.yaml stop tunel
```

Aplikacja lokalna oraz zapisane dane pozostaja dostepne.
Samo uruchomienie podstawowego `docker compose up` nie zatrzymuje tunelu.
Nie dodawaj `-v` do `down`, jesli chcesz zachowac baze oraz model.

Uzywaj jednego wariantu tunelu naraz: `compose.ngrok.yaml`, `compose.public.yaml`
albo `compose.domain.yaml`. Przejscie miedzy nimi odtwarza te sama usluge `tunel`.
Kontener uruchomiony bez bledow nie gwarantuje jeszcze dostepu publicznego:
otworz adres z panelu i sprawdz strone. Przy bledzie autoryzacji sprawdz lokalny
token; nie publikuj surowych logow zawierajacych dane konta.

Oficjalny obraz ngrok jest przypiety przez digest, zweryfikowana wersja agenta
to 3.39.13. Aktualizacje wymagaja zmiany digestu i ponownego uruchomienia.

[Domeny ngrok](https://ngrok.com/docs/gateway/domains).
[ngrok w Dockerze](https://ngrok.com/docs/using-ngrok-with/docker).
[Limity darmowego planu](https://ngrok.com/docs/pricing-limits/free-plan-limits).
