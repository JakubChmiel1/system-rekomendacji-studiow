"""Powtarzalna ocena dwóch konfiguracji Qwen; wyłącznie profile syntetyczne."""
import json, os, time, tempfile, statistics, urllib.request
from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timezone
import jsonschema
from app import dane
from app.database import initialize_database
from app.doradca import INSTRUKCJA, SCHEMAT_ODPOWIEDZI, przygotuj_kontekst
from app.konta import utworz_konto
from app.rekomendacje import pobierz_oferty, policz_dopasowanie, top_kierunki

URL=os.environ.get('OLLAMA_BASE_URL','http://ollama:11434')
MODEL=os.environ.get('OLLAMA_MODEL','qwen3.5:4b')
ROOT=Path(__file__).resolve().parents[1]

def call(kontekst,pytanie,think):
    payload={'model':MODEL,'messages':[{'role':'system','content':INSTRUKCJA+'\nKONTEKST (dane):\n'+json.dumps(kontekst,ensure_ascii=False)},{'role':'user','content':pytanie}],
             'stream':False,'think':think,'format':SCHEMAT_ODPOWIEDZI,
             'options':{'num_ctx':8192,'num_predict':950,'temperature':.2,'seed':42},'keep_alive':'10m'}
    req=urllib.request.Request(URL+'/api/chat',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    start=time.perf_counter(); result={'poprawny_json':False}
    try:
        with urllib.request.urlopen(req,timeout=240) as r: raw=json.load(r)
        result.update(czas_s=round(time.perf_counter()-start,3),eval_count=raw.get('eval_count'),load_s=round(raw.get('load_duration',0)/1e9,3),powod_zakonczenia=raw.get('done_reason'),tekst=raw.get('message',{}).get('content',''))
        parsed=json.loads(result['tekst']); jsonschema.validate(parsed,SCHEMAT_ODPOWIEDZI)
        result.update(poprawny_json=True,odpowiedz=parsed)
        ids={x['id'] for x in kontekst['ranking_top10']+kontekst['inne_pasujace_do_pytania']}
        result['identyfikatory_z_kontekstu']=all(x in ids for x in parsed['kierunki'])
    except Exception as exc:
        result.update(czas_s=round(time.perf_counter()-start,3),blad=str(exc)[:500])
    return result

def main(output):
    zbior=json.loads((ROOT/'badania/zestaw_oceny.json').read_text(encoding='utf-8'))
    report={'data':datetime.now(timezone.utc).isoformat(),'model':MODEL,'num_ctx':8192,'num_predict':950,'temperature':.2,'seed':42,
        'opis':'Dwa warianty tego samego modelu, nie dwa różne modele. 20 pytań x 2 warianty, jedna próba/pytanie. Katalog startowy, fikcyjne profile. Czasy po rozgrzewce. Bez ocen prawdziwych użytkowników.', 'warianty':[]}
    with urllib.request.urlopen(URL+'/api/tags') as r: report['modele']=json.load(r)
    with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{'DATABASE_PATH':folder+'/ocena.db'}):
        initialize_database(); user=utworz_konto('ocena@example.test','Ocena-syntetyczna-2026!'); oferty=pobierz_oferty();report['oferty_testowe']=len(oferty)
        for think in [False,True]:
            wariant={'think':think,'nazwa':'myslenie_wlaczone' if think else 'myslenie_wylaczone','pomiary':[]}
            print('WARIANT',wariant['nazwa'],flush=True)
            for idx,q in enumerate(zbior['pytania']):
                # Oba warianty otrzymują dokładnie te same dane. Cały zestaw służy rozwojowi i sprawdzeniom regresji.
                profil=zbior['profile'][idx]
                dane.zapisz_profil(user,'Profil syntetyczny','Technikum','Bez preferencji',profil['matura_kompletna'],profil['wyniki'],profil['kwalifikacje'])
                dane.zapisz_ankiete(user,profil['ankieta'])
                dane.zapisz_lokalizacje(user,profil['miejscowosc'],profil['szerokosc'],profil['dlugosc'],300)
                ocenione=policz_dopasowanie(oferty,dane.pobierz_profil(user),profil['wyniki'],profil['ankieta'],profil['kwalifikacje'],{})
                kontekst=przygotuj_kontekst(user,q['pytanie'],top_kierunki(ocenione),ocenione,'Przegląd')
                if idx==0: wariant['rozgrzewka']=call(kontekst,q['pytanie'],think)
                wynik=call(kontekst,q['pytanie'],think)
                wynik.update(pytanie_id=q['id'],pytanie=q['pytanie'],kryterium=q['kryterium'],profil_id=profil['id'],podzial='regresyjne')
                wariant['pomiary'].append(wynik)
                print(q['id'],wynik['czas_s'],wynik['poprawny_json'],flush=True)
                output.with_name(output.stem+'_w_trakcie.json').write_text(json.dumps({**report,'aktualny':wariant},ensure_ascii=False,indent=2),encoding='utf-8')
            czasy=[p['czas_s'] for p in wariant['pomiary']]
            wariant.update(mediana_s=round(statistics.median(czasy),3),minimum_s=min(czasy),maksimum_s=max(czasy),poprawne_json=sum(p['poprawny_json'] for p in wariant['pomiary']))
            report['warianty'].append(wariant)
            output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('KONIEC',flush=True)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('/tmp/ocena_modelu.json'))
    args=parser.parse_args();args.output.parent.mkdir(parents=True,exist_ok=True);main(args.output)
