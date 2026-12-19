import unittest

from app.podpowiedzi import przygotuj_podpowiedz, zglos_zdarzenie
from app.doradca import rozpoznaj_priorytet


class TestPodpowiedzi(unittest.TestCase):
    def test_pierwsze_wejscie_i_brak_spamu_po_rerun(self):
        stan = {}
        self.assertIn("profil", przygotuj_podpowiedz(stan, 1, "Mój profil", 0))
        self.assertIsNone(przygotuj_podpowiedz(stan, 1, "Mój profil", 20))
        self.assertIn("profil", przygotuj_podpowiedz(stan, 2, "Mój profil", 21))

    def test_edycja_kolejka_odstep_i_zapis(self):
        stan = {}
        przygotuj_podpowiedz(stan, 1, "Mój profil", 0)
        zglos_zdarzenie(stan, "edycja_matury")
        self.assertIn("uzupełniasz", przygotuj_podpowiedz(stan, 1, "Mój profil", 3))
        self.assertIsNone(przygotuj_podpowiedz(stan, 1, "Mój profil", 16))
        zglos_zdarzenie(stan, "edycja_matury")
        self.assertIsNone(przygotuj_podpowiedz(stan, 1, "Mój profil", 40))
        zglos_zdarzenie(stan, "zapis_profilu")
        self.assertIn("zapisany", przygotuj_podpowiedz(stan, 1, "Mój profil", 41))

    def test_wylaczenie_usuwanie_kolejki(self):
        stan = {"aktywne_podpowiedzi": False, "zdarzenie_doradcy":"edycja_matury"}
        self.assertIsNone(przygotuj_podpowiedz(stan, 1, "Mój profil", 0))
        self.assertNotIn("zdarzenie_doradcy", stan)
        zglos_zdarzenie(stan, "edycja_matury")
        self.assertNotIn("zdarzenie_doradcy", stan)
        stan["aktywne_podpowiedzi"] = True
        self.assertIsNone(przygotuj_podpowiedz(stan, 1, "Mój profil", 20))

    def test_priorytet_tylko_jednoznaczne_polecenia(self):
        for tekst, wynik in [
            ("Ustaw priorytet na wyniki matury. Pozostałe preferencje pozostaw bez zmian.","wyniki"),
            ("Ustaw priorytet rankingu: Odległość","odleglosc"),
            ("Zmień priorytet na zainteresowania","zainteresowania"),
            ("Ustaw priorytet rankingu: Zrównoważony","zrownowazony"),
            ("Nie ustawiaj priorytetu na wyniki",None),
            ("Czy zmienisz priorytet na wyniki?",None),
            ("Ustaw priorytet na wyniki i język na angielski",None),
            ("Ustaw priorytet na wyniki. Ustaw też język angielski.",None),
        ]:
            with self.subTest(tekst=tekst):
                self.assertEqual(rozpoznaj_priorytet(tekst),wynik)


if __name__ == "__main__":
    unittest.main()
