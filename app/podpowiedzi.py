"""Podpowiedzi zdarzeniowe: bez wywołań LLM i bez odczytu roboczych ocen."""

from time import monotonic
import math

CZAS_BEZCZYNNOSCI = 300

TEKSTY = {
    "bezczynnosc": "Jesteś jeszcze tutaj? Jeśli chcesz, pomogę Ci uzupełnić profil albo porównać kierunki. Możesz też wrócić później — zapisane dane pozostają na koncie.",
    "Mój profil": "Widzę, że otwierasz swój profil. Wpisz maturę osobno dla każdego przedmiotu i poziomu. Wyniki zapiszesz przyciskiem pod tabelą. Chcesz, żebym wyjaśnił, jak je wpisać?",
    "Ankieta": "Tutaj opowiesz o zainteresowaniach i planach. Możesz później wypełnić ankietę ponownie; do rankingu trafi najnowsza zapisana wersja.",
    "Mapa uczelni": "Na mapie możesz wskazać miejsce zamieszkania. Po zapisaniu lokalizacji porównasz odległości do uczelni. To odległość w linii prostej, a nie czas dojazdu.",
    "edycja_matury": "Widzę, że uzupełniasz wyniki matury. Podstawę i rozszerzenie wpisz w osobnych wierszach. Zaznacz komplet dopiero po dodaniu wszystkich przedmiotów. Czy pomóc Ci z wypełnieniem? Zmiany trafią do rankingu po zapisaniu profilu.",
    "edycja_kwalifikacji": "Przy kwalifikacji wpisz jej kod, np. INF.04, i nazwę. Algorytm rozpoznaje grupy kodów; zgodna grupa może podnieść składnik wyników o 8 punktów. Nie zastępuje wymagań rekrutacyjnych uczelni.",
    "zapis_profilu": "Profil jest zapisany, a ranking przeliczony. Rozwiń „Dlaczego ten kierunek?”, aby zobaczyć składniki wyniku. Chcesz, żebym pomógł porównać propozycje?",
}


def zglos_zdarzenie(stan, zdarzenie):
    if stan.get("aktywne_podpowiedzi", True):
        stan["zdarzenie_doradcy"] = zdarzenie


def brakujace_dane(profil, wyniki, ankieta):
    """Kwalifikacje i imię są opcjonalne. Zera nie uznajemy za brak wyniku."""
    braki = []
    if not wyniki:
        braki.append("wyników matury")
    elif not profil.get("matura_uzupelniona"):
        braki.append("potwierdzenia, że podano wszystkie wyniki matury")
    if not ankieta:
        braki.append("ankiety zainteresowań")
    if any(profil.get(k) is None for k in ["szerokosc", "dlugosc"]):
        braki.append("lokalizacji do obliczania odległości")
    return braki


def przyjmij_bezczynnosc(stan, identyfikator, zdarzenie):
    """Przyjmujemy tylko czas z własnej sesji; nigdy tekst pól formularzy."""
    if not stan.get("aktywne_podpowiedzi", True) or not stan.get("przypominaj_o_bezczynnosci", True):
        return False
    sekundy = zdarzenie.get("sekundy") if isinstance(zdarzenie, dict) else None
    if isinstance(sekundy, bool) or not isinstance(sekundy, (int, float)) or not math.isfinite(sekundy) or sekundy < CZAS_BEZCZYNNOSCI:
        return False
    wyslane = stan.setdefault("przypomnienia_bezczynnosci", [])
    if identyfikator in wyslane:
        return False
    wyslane.append(identyfikator)
    stan["zdarzenie_doradcy"] = "bezczynnosc"
    return True


def przygotuj_podpowiedz(stan, identyfikator, strona, teraz=None, braki=None):
    """Jedna wskazówka na rodzaj zdarzenia w sesji; odstęp min. 15 s.

    Wskazówka o zapisie ma pierwszeństwo i może pojawić się od razu. Wyłączenie
    usuwa kolejkę; ponowne włączenie nie odtwarza starych zdarzeń.
    """
    czas = monotonic() if teraz is None else teraz
    pamiec = stan.setdefault("pamiec_podpowiedzi", {})
    klucz = str(identyfikator)
    uzytkownik = pamiec.setdefault(klucz, {"odwiedzone": [], "wyslane": [], "ostatnia": None})
    wejscie = strona not in uzytkownik["odwiedzone"]
    if wejscie:
        uzytkownik["odwiedzone"].append(strona)
    zdarzenie = stan.pop("zdarzenie_doradcy", None)
    if not stan.get("aktywne_podpowiedzi", True):
        return None
    klucz_zdarzenia = zdarzenie or (strona if wejscie else None)
    tresc = TEKSTY.get(klucz_zdarzenia)
    if klucz_zdarzenia in uzytkownik["wyslane"] or not tresc:
        if braki and strona == "Przegląd":
            klucz_zdarzenia = "braki:" + ";".join(braki)
            if klucz_zdarzenia in uzytkownik["wyslane"]:
                return None
            tresc = "Mogę pomóc Ci uzupełnić dane. Ranking jest na razie wstępny."
        else:
            return None
    ostatnia = uzytkownik["ostatnia"]
    if ostatnia is not None and czas-ostatnia < 15 and klucz_zdarzenia not in {"zapis_profilu", "edycja_matury", "edycja_kwalifikacji", "bezczynnosc"}:
        # Edycja ma wyższy priorytet niż ogólna porada o zakładce.
        if zdarzenie:
            stan["zdarzenie_doradcy"] = zdarzenie
        return None
    uzytkownik["wyslane"].append(klucz_zdarzenia)
    uzytkownik["ostatnia"] = czas
    if braki and (klucz_zdarzenia.startswith("braki:") or klucz_zdarzenia in {"Mój profil", "zapis_profilu"}):
        tresc += "\n\nW zapisanych danych brakuje jeszcze: " + ", ".join(braki) + ". Możesz je uzupełnić w profilu, ankiecie lub na mapie. Nie musisz robić tego od razu."
        podpis = "braki:" + ";".join(braki)
        if podpis not in uzytkownik["wyslane"]:
            uzytkownik["wyslane"].append(podpis)
    return "_Podpowiedź aplikacji_\n\n" + tresc
