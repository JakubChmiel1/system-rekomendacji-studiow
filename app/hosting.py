"""Przygotowanie kont testowych przed publicznym udostepnieniem aplikacji."""

import argparse
import getpass
import hashlib

from app.database import initialize_database, polaczenie
from app.konta import skrot_hasla, sprawdz_haslo, waliduj_haslo, WYMAGANIA_HASLA


def wylacz_slabe_konto_demo() -> bool:
    """Wylacz tylko znane testowe admin/admin. Zachowaj konto i wszystkie dane."""
    with polaczenie() as baza:
        baza.execute("BEGIN IMMEDIATE")
        konto=baza.execute("SELECT id,skrot_hasla,aktywny FROM uzytkownicy WHERE email='admin'").fetchone()
        if not konto or not konto["aktywny"] or not sprawdz_haslo("admin",konto["skrot_hasla"]):
            return False
        baza.execute("UPDATE uzytkownicy SET aktywny=0 WHERE id=?",(konto["id"],))
        return True


def ustaw_haslo_demo(haslo,powtorzenie):
    """Lokalny dostep wlasciciela kontenera: nowe haslo bez przesylania go przez czat."""
    if haslo != powtorzenie:
        raise ValueError("Hasła muszą być takie same.")
    waliduj_haslo(haslo)
    zapis=skrot_hasla(haslo)
    with polaczenie() as baza:
        if not baza.execute("SELECT 1 FROM uzytkownicy WHERE email='admin'").fetchone():
            raise ValueError("W tej bazie nie ma dawnego konta admin. Załóż zwykłe konto na stronie.")
        baza.execute("UPDATE uzytkownicy SET skrot_hasla=?,aktywny=1 WHERE email='admin'",(zapis,))
        baza.execute("DELETE FROM proby_logowania WHERE identyfikator=?",(hashlib.sha256(b"admin").hexdigest(),))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zmien-haslo-demo",action="store_true")
    opcje=parser.parse_args()
    initialize_database()
    if opcje.zmien_haslo_demo:
        try:
            print(WYMAGANIA_HASLA)
            haslo=getpass.getpass("Nowe hasło dawnego konta admin: ")
            powtorzenie=getpass.getpass("Powtórz nowe hasło: ")
            ustaw_haslo_demo(haslo,powtorzenie)
            print("Hasło zmienione. Konto i jego zapisane dane są dostępne po zalogowaniu.")
        except ValueError as blad:
            parser.exit(1,str(blad)+"\n")
    else:
        zmieniono=wylacz_slabe_konto_demo()
        print("Wyłączono testowe logowanie admin/admin. Dane pozostają w bazie." if zmieniono else "Przygotowanie zakończone: brak aktywnego testowego logowania admin/admin.")


if __name__=="__main__":
    main()
