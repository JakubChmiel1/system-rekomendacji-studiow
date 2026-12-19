import unittest
from app.podpowiedzi import brakujace_dane, przyjmij_bezczynnosc, przygotuj_podpowiedz


class TestBrakowIBezczynnosci(unittest.TestCase):
    def test_braki_zapisanych_danych_i_opcjonalne_kwalifikacje(self):
        self.assertEqual(len(brakujace_dane({},[],{})),3)
        profil={'matura_uzupelniona':True,'szerokosc':0,'dlugosc':0}
        self.assertEqual(brakujace_dane(profil,[{'wynik_procentowy':0}],{'zainteresowania':['prawo']}),[])
        profil['matura_uzupelniona']=False
        self.assertIn('potwierdzenia',brakujace_dane(profil,[{'wynik_procentowy':0}],{'x':1})[0])

    def test_braki_pokazane_raz_na_ten_sam_zestaw(self):
        stan={}
        tekst=przygotuj_podpowiedz(stan,1,'Przegląd',teraz=0,braki=['wyników matury','ankiety'])
        self.assertIn('W zapisanych danych',tekst)
        self.assertIsNone(przygotuj_podpowiedz(stan,1,'Przegląd',teraz=40,braki=['wyników matury','ankiety']))
        self.assertIn('wyników matury',przygotuj_podpowiedz(stan,1,'Przegląd',teraz=60,braki=['wyników matury']))
        self.assertIsNone(przygotuj_podpowiedz(stan,1,'Przegląd',teraz=80,braki=[]))

    def test_bezczynnosc_raz_na_konto_i_sesje(self):
        stan={}
        self.assertFalse(przyjmij_bezczynnosc(stan,1,{'sekundy':299}))
        self.assertTrue(przyjmij_bezczynnosc(stan,1,{'sekundy':300}))
        self.assertIn('Jesteś jeszcze tutaj',przygotuj_podpowiedz(stan,1,'Mój profil',teraz=300))
        self.assertFalse(przyjmij_bezczynnosc(stan,1,{'sekundy':600}))
        self.assertTrue(przyjmij_bezczynnosc(stan,2,{'sekundy':300}))

    def test_wylaczenie_i_nieprawidlowe_sygnaly_nie_wysylaja(self):
        for zdarzenie in [None,{}, {'sekundy':True},{'sekundy':'300'},{'sekundy':float('inf')},{'sekundy':float('nan')}]:
            self.assertFalse(przyjmij_bezczynnosc({},1,zdarzenie))
        for opcje in [{'aktywne_podpowiedzi':False},{'przypominaj_o_bezczynnosci':False}]:
            self.assertFalse(przyjmij_bezczynnosc(opcje,1,{'sekundy':300}))
            self.assertNotIn('zdarzenie_doradcy',opcje)


if __name__=='__main__':unittest.main()
