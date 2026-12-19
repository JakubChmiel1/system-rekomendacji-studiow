import os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from app import dane
from app.database import initialize_database
from app.konta import utworz_konto
from app.doradca import odpowiedz_doradcy, rozpoznaj_preferencje
from app.rekomendacje import policz_dopasowanie, pobierz_oferty


class TestKontroliDoradcy(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{'DATABASE_PATH':str(Path(self.tmp.name)/'test.db')});self.env.start()
        initialize_database()
        self.user=utworz_konto('ocena@example.test','Testowe-haslo-2026!')

    def tearDown(self):
        self.env.stop();self.tmp.cleanup()

    def test_pytanie_nie_zapisuje_samowolnych_zmian_modelu(self):
        model={'odpowiedz':'Zmieniłem profil','strona':'Ankieta','zmiany_rankingu':{'priorytet':'wyniki','preferowane_obszary':['prawo']},'kierunki':[]}
        with patch('app.doradca.zapytaj_model',return_value=model):
            wynik=odpowiedz_doradcy(self.user,'Czy 80% dopasowania to szansa przyjęcia?',[],[],'Przegląd')
        self.assertEqual(dane.pobierz_preferencje_czatu(self.user),{})
        self.assertIsNone(wynik['strona'])
        self.assertIn('Nie zapisałem',wynik['odpowiedz'])

    def test_jawny_priorytet_zmienia_wagi_i_zachowuje_obszary(self):
        dane.zapisz_preferencje_czatu(self.user,{'preferowane_obszary':['technologie'],'preferowany_jezyk':'polski'})
        with patch('app.doradca.zapytaj_model') as model:
            wynik=odpowiedz_doradcy(self.user,'Ustaw priorytet na wyniki matury. Pozostałe preferencje pozostaw bez zmian.',[],[],'Przegląd')
            model.assert_not_called()
        pref=dane.pobierz_preferencje_czatu(self.user)
        self.assertEqual(pref['preferowane_obszary'],['technologie'])
        self.assertEqual(pref['preferowany_jezyk'],'polski')
        self.assertEqual(wynik['zmiany_rankingu'],{'priorytet':'wyniki'})
        ocena=policz_dopasowanie(pobierz_oferty()[:1],{},[],{},[],pref)[0]
        self.assertEqual(ocena['wagi']['wyniki'],.5)

    def test_prosba_o_edycje_ocen_kieruje_do_formularza(self):
        with patch('app.doradca.zapytaj_model') as model:
            wynik=odpowiedz_doradcy(self.user,'Zmień mi wynik matury z matematyki na 100%.',[],[],'Przegląd')
            model.assert_not_called()
        self.assertEqual(wynik['strona'],'Mój profil')
        self.assertEqual(dane.pobierz_wyniki(self.user),[])
        self.assertEqual(dane.pobierz_preferencje_czatu(self.user),{})

    def test_konkretne_polecenia_nie_kopiuja_ankiety(self):
        self.assertEqual(rozpoznaj_preferencje('Chcę kierunków z obszaru technologii i programowania.'),{'preferowane_obszary':['technologie']})
        self.assertEqual(rozpoznaj_preferencje('Chcę studiować blisko domu, ustaw maksymalną odległość 100 km.'),{'maksymalny_dystans':100})
        self.assertEqual(rozpoznaj_preferencje('Preferuję prawo'),{'preferowane_obszary':['prawo']})
        self.assertEqual(rozpoznaj_preferencje('Nie zmieniaj preferencji, tylko wyjaśnij ranking.'),{})
        self.assertEqual(rozpoznaj_preferencje('Ustaw preferowany tryb studiów na stacjonarne. Pozostałe preferencje pozostaw bez zmian.'),{'preferowany_tryb':'stacjonarne'})


if __name__=='__main__':unittest.main()
