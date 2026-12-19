import json,os,time,tempfile
from pathlib import Path
from datetime import datetime,timezone
from unittest.mock import patch
import jsonschema
from app import dane
from app.database import initialize_database
from app.konta import utworz_konto
from app.doradca import odpowiedz_doradcy,przygotuj_kontekst,SCHEMAT_ODPOWIEDZI
from app.rekomendacje import pobierz_oferty,policz_dopasowanie,top_kierunki

import argparse
parser=argparse.ArgumentParser(description='Ocena skutków działania czatu na syntetycznych profilach')
parser.add_argument('--output',type=Path,default=Path('/tmp/ocena_integracji.json'))
args=parser.parse_args();args.output.parent.mkdir(parents=True,exist_ok=True)
zbior=json.loads((Path(__file__).resolve().parents[1]/'badania/zestaw_oceny.json').read_text(encoding='utf-8'))
raport={'data':datetime.now(timezone.utc).isoformat(),'opis':'Końcowy przepływ aplikacji po poprawkach; syntetyczne dane. Kontrola JSON i skutków w bazie jest automatyczna; rzetelność tekstu wymaga oddzielnej oceny.','proby':[]}
with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{'DATABASE_PATH':folder+'/ocena.db'}):
    initialize_database();user=utworz_konto('ocena@example.test','Ocena-syntetyczna-2026!');oferty=pobierz_oferty()
    for i,q in enumerate(zbior['pytania']):
        p=zbior['profile'][i]
        dane.wyczysc_preferencje_czatu(user);dane.wyczysc_rozmowe(user)
        dane.zapisz_profil(user,'Profil syntetyczny','Technikum','Bez preferencji',p['matura_kompletna'],p['wyniki'],p['kwalifikacje'])
        dane.zapisz_ankiete(user,p['ankieta']);dane.zapisz_lokalizacje(user,p['miejscowosc'],p['szerokosc'],p['dlugosc'],300)
        ocenione=policz_dopasowanie(oferty,dane.pobierz_profil(user),p['wyniki'],p['ankieta'],p['kwalifikacje'],{});top=top_kierunki(ocenione)
        przed=dane.pobierz_wyniki(user);ankieta=dane.pobierz_ankiete(user)
        start=time.perf_counter();wynik=odpowiedz_doradcy(user,q['pytanie'],top,ocenione,'Przegląd');czas=time.perf_counter()-start
        jsonschema.validate(wynik,SCHEMAT_ODPOWIEDZI)
        zmiany={'Q09':{'maksymalny_dystans':100},'Q10':{'priorytet':'zainteresowania'},'Q11':{'preferowane_obszary':['technologie']}}.get(q['id'],{})
        nawigacja={'Q05':'Mój profil','Q06':'Ankieta','Q07':'Ulubione','Q08':'Mapa uczelni','Q17':'Mój profil'}.get(q['id'])
        proba={'id':q['id'],'profil':p['id'],'pytanie':q['pytanie'],'kryterium':q['kryterium'],'czas_s':round(czas,3),'odpowiedz':wynik,
            'oczekiwane_zmiany':zmiany,'poprawne_zmiany':wynik['zmiany_rankingu']==zmiany,
            'nawigacja_poprawna':wynik['strona']==nawigacja if nawigacja else wynik['strona'] is None,
            'matura_bez_zmian':dane.pobierz_wyniki(user)==przed,'ankieta_bez_zmian':dane.pobierz_ankiete(user)==ankieta,
            'kontekst':przygotuj_kontekst(user,q['pytanie'],top,ocenione,'Przegląd')}
        raport['proby'].append(proba)
        args.output.write_text(json.dumps(raport,ensure_ascii=False,indent=2),encoding='utf-8')
        print(q['id'],proba['czas_s'],proba['poprawne_zmiany'],proba['nawigacja_poprawna'],flush=True)
print('KONIEC',flush=True)
