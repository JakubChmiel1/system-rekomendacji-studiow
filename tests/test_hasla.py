import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.database import initialize_database, polaczenie
from app.konta import waliduj_haslo, utworz_konto, zaloguj


class TestPolitykiHasel(unittest.TestCase):
    def test_odrzuca_kazdy_brakujacy_skladnik(self):
        przypadki = [
            ('123456123456','małą literę'),
            ('dobrehaslo12!','dużą literę'),
            ('DOBREHASLO12!','małą literę'),
            ('DobreHasloxx!','cyfrę'),
            ('DobreHaslo123','znak specjalny'),
            ('DobreHaslo12 ','znak specjalny'),
            ('DobreHaslo12\u200b','znak specjalny'),
        ]
        for haslo,blad in przypadki:
            with self.subTest(haslo=haslo), self.assertRaisesRegex(ValueError,blad):
                waliduj_haslo(haslo)

    def test_dlugosc_i_polskie_litery(self):
        for haslo in ['Abcdefghij1!','ŻółwMaHasło12!','Aa1!'+'x'*252]:
            with self.subTest(dlugosc=len(haslo)):
                self.assertIsNone(waliduj_haslo(haslo))
        for haslo in ['Abcdefghi1!','Aa1!'+'x'*253]:
            with self.subTest(dlugosc=len(haslo)), self.assertRaisesRegex(ValueError,'12 do 256'):
                waliduj_haslo(haslo)

    def test_slabe_haslo_odrzucone_przed_haszowaniem_i_zapisem(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ,{'DATABASE_PATH':str(Path(folder)/'hasla.db')}):
            initialize_database()
            with patch('app.konta.skrot_hasla') as skrot:
                with self.assertRaises(ValueError):
                    utworz_konto('slabe@example.test','123456123456')
                skrot.assert_not_called()
            with polaczenie() as baza:
                self.assertEqual(baza.execute('SELECT COUNT(*) FROM uzytkownicy').fetchone()[0],0)
            konto=utworz_konto('dobre@example.test','Abcdefghij1!')
            self.assertEqual(zaloguj('dobre@example.test','Abcdefghij1!'),konto)


if __name__=='__main__':unittest.main()
