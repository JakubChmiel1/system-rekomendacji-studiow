import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.database import initialize_database,polaczenie
from app.hosting import ustaw_haslo_demo,wylacz_slabe_konto_demo
from app.konta import pobierz_konto,skrot_hasla,zaloguj,zapewnij_konto_admina


class TestHostingu(unittest.TestCase):
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{"DATABASE_PATH":str(Path(self.folder.name)/"hosting.db")})
        self.env.start()
        initialize_database()

    def tearDown(self):
        self.env.stop(); self.folder.cleanup()

    def test_bez_konta_demo_nic_nie_zmieniamy(self):
        self.assertFalse(wylacz_slabe_konto_demo())
        with polaczenie() as baza:
            self.assertEqual(baza.execute("SELECT COUNT(*) FROM uzytkownicy").fetchone()[0],0)

    def test_wylaczamy_tylko_slabe_logowanie_i_zachowujemy_dane(self):
        zapewnij_konto_admina()
        identyfikator=zaloguj("admin","admin")
        with polaczenie() as baza:
            baza.execute("INSERT INTO wiadomosci_czatu (id_uzytkownika,rola,tresc) VALUES (?,'uzytkownik','Moja rozmowa')",(identyfikator,))
        self.assertTrue(wylacz_slabe_konto_demo())
        self.assertFalse(wylacz_slabe_konto_demo())
        self.assertIsNone(zaloguj("admin","admin"))
        self.assertIsNone(pobierz_konto(identyfikator))
        with polaczenie() as baza:
            self.assertEqual(baza.execute("SELECT COUNT(*) FROM uzytkownicy WHERE id=?",(identyfikator,)).fetchone()[0],1)
            self.assertEqual(baza.execute("SELECT tresc FROM wiadomosci_czatu WHERE id_uzytkownika=?",(identyfikator,)).fetchone()[0],"Moja rozmowa")

    def test_nie_wylaczamy_konta_z_wlasnym_haslem(self):
        zapewnij_konto_admina()
        ustaw_haslo_demo("Moje-nowe-haslo-123!","Moje-nowe-haslo-123!")
        self.assertFalse(wylacz_slabe_konto_demo())
        self.assertIsNotNone(zaloguj("admin","Moje-nowe-haslo-123!"))

    def test_lokalne_odzyskanie_dostepu_wymaga_mocnego_hasla(self):
        zapewnij_konto_admina()
        identyfikator=zaloguj("admin","admin")
        wylacz_slabe_konto_demo()
        for haslo,powtorzenie in [("admin","admin"),("Moje-nowe-haslo-123!","inne")]:
            with self.assertRaises(ValueError): ustaw_haslo_demo(haslo,powtorzenie)
        self.assertIsNone(pobierz_konto(identyfikator))
        ustaw_haslo_demo("Moje-nowe-haslo-123!","Moje-nowe-haslo-123!")
        self.assertEqual(zaloguj("admin","Moje-nowe-haslo-123!"),identyfikator)
