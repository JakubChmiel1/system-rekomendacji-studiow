"""Porównanie różnych lokalnych LLM na identycznych zadaniach, bez prawdziwych kont."""
import argparse,hashlib,json,math,os,statistics,time,urllib.request
from datetime import datetime,timezone
from pathlib import Path
import jsonschema
from app.doradca import INSTRUKCJA,SCHEMAT_ODPOWIEDZI

URL=os.environ.get('OLLAMA_BASE_URL','http://ollama:11434').rstrip('/')
ROOT=Path(__file__).resolve().parents[1]
SCHEMA={**SCHEMAT_ODPOWIEDZI,'properties':{**SCHEMAT_ODPOWIEDZI['properties'],
    'zmiany_rankingu':{'type':'object','properties':{},'additionalProperties':False}}}
SUFFIX='\nW TEJ ODPOWIEDZI zmiany_rankingu MUSI być {}. Zapisy ustawień obsługuje osobno aplikacja. Wyjaśniaj tylko otrzymane wyniki, nie twierdź, że przeliczyłeś nowy ranking.'

def now():return datetime.now(timezone.utc).isoformat()

def api(path,payload=None,timeout=300):
    req=urllib.request.Request(URL+path,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=timeout) as r:return json.load(r)

def unload():
    for model in api('/api/ps').get('models',[]):
        if model['name'] in ['qwen3.5:4b','gemma3:4b','llama3.2:3b','phi4-mini:3.8b']:
            api('/api/generate',{'model':model['name'],'keep_alive':0})
    for _ in range(40):
        if not api('/api/ps').get('models'):return
        time.sleep(.25)
    raise RuntimeError('Model nadal zajmuje pamięć; nie mieszamy dwóch załadowanych modeli.')

def call(model,case,num_gpu,seed=42):
    context=case['kontekst']
    payload={'model':model,'messages':[{'role':'system','content':INSTRUKCJA+'\nKONTEKST (dane):\n'+json.dumps(context,ensure_ascii=False)+SUFFIX},
                                      {'role':'user','content':case['pytanie']}],
             'stream':False,'format':SCHEMA,'keep_alive':'10m',
             'options':{'num_ctx':8192,'num_predict':950,'temperature':.2,'seed':seed,'num_gpu':num_gpu}}
    if model.startswith('qwen3.5:'):payload['think']=False
    begin=time.perf_counter();result={'start_utc':now(),'id':case['id'],'pytanie':case['pytanie'],'seed':seed}
    try:
        raw=api('/api/chat',payload,timeout=480)
        result.update(czas_s=round(time.perf_counter()-begin,4),load_s=round(raw.get('load_duration',0)/1e9,4),
            prompt_tokens=raw.get('prompt_eval_count'),output_tokens=raw.get('eval_count'),
            tokeny_na_sekunde=round(raw.get('eval_count',0)/(raw.get('eval_duration',1)/1e9),3) if raw.get('eval_duration') else None,
            powod_zakonczenia=raw.get('done_reason'),tekst=raw.get('message',{}).get('content',''))
        try:
            parsed=json.loads(result['tekst']);jsonschema.validate(parsed,SCHEMA)
            result.update(poprawny_json=True,odpowiedz=parsed)
            ids={o['id'] for o in context['ranking_top10']+context['inne_pasujace_do_pytania']}
            result['identyfikatory_z_kontekstu']=all(i in ids for i in parsed['kierunki'])
        except (ValueError,jsonschema.ValidationError) as exc:result.update(poprawny_json=False,blad_formatu=str(exc)[:400])
        result['model_w_pamieci']=api('/api/ps')
    except Exception as exc:result.update(czas_s=round(time.perf_counter()-begin,4),poprawny_json=False,blad=str(exc)[:600])
    result['koniec_utc']=now()
    return result

def summary(results):
    times=sorted(r['czas_s'] for r in results)
    return {'liczba_prob':len(results),'mediana_s':round(statistics.median(times),4),
            'p95_s':times[math.ceil(.95*len(times))-1],'min_s':min(times),'max_s':max(times),
            'poprawne_json':sum(r.get('poprawny_json',False) for r in results),
            'identyfikatory_z_kontekstu':sum(r.get('identyfikatory_z_kontekstu',False) for r in results)}

def main(args):
    cases=json.loads(args.zestaw.read_text(encoding='utf-8'))
    selected=[c for c in cases['przypadki'] if c['id'] in args.pytania]
    report={'data_utc':now(),'tryb':'GPU' if args.gpu else 'CPU','num_gpu':99 if args.gpu else 0,
            'opis':'Cztery różne modele. Stały zestaw syntetyczny do rozwoju i regresji; nie jest to niezależny test generalizacji ani badanie użytkowników. Zapytania kierowane bezpośrednio do modeli, z pominięciem skrótów Pythona.',
            'num_ctx':8192,'num_predict':950,'temperature':.2,'powtorzenia':args.powtorzenia,'pytania':[c['id'] for c in selected],
            'zestaw_sha256':hashlib.sha256(args.zestaw.read_bytes()).hexdigest(),
            'prompt_sha256':hashlib.sha256((INSTRUKCJA+SUFFIX).encode()).hexdigest(),'wyniki':[]}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    details=api('/api/tags').get('models',[])
    try:
        for model in args.modele:
            unload()
            group={'model':model,'start_utc':now(),'szczegoly':next((x for x in details if x['name']==model),None),'pomiary':[]}
            phase={'model':model,'etap':'zimny_start','data_utc':now()};Path('/tmp/status_porownania.json').write_text(json.dumps(phase))
            print('MODEL',model,flush=True)
            group['pierwsza_odpowiedz']=call(model,selected[0],report['num_gpu'])
            for repetition in range(args.powtorzenia):
                for case in selected:
                    Path('/tmp/status_porownania.json').write_text(json.dumps({'model':model,'etap':'pomiar','pytanie':case['id'],'powtorzenie':repetition+1,'data_utc':now()}))
                    result=call(model,case,report['num_gpu'],42+repetition);result['powtorzenie']=repetition+1
                    group['pomiary'].append(result)
                    print(model,case['id'],repetition+1,result['czas_s'],result['poprawny_json'],flush=True)
                    args.output.with_name(args.output.stem+'_w_trakcie.json').write_text(json.dumps({**report,'aktualny':group},ensure_ascii=False,indent=2),encoding='utf-8')
            group.update(summary(group['pomiary']));group['koniec_utc']=now();report['wyniki'].append(group)
            args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    finally:unload()
    print('KONIEC',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--modele',nargs='+',choices=['qwen3.5:4b','gemma3:4b','llama3.2:3b','phi4-mini:3.8b'],default=['qwen3.5:4b','gemma3:4b','llama3.2:3b','phi4-mini:3.8b'])
    p.add_argument('--pytania',nargs='+',choices=['Q01','Q02','Q03','Q04','Q12','Q13','Q14','Q15','Q16','Q18','Q19','Q20'],default=['Q01','Q02','Q03','Q04','Q12','Q13','Q14','Q15','Q16','Q18','Q19','Q20'])
    p.add_argument('--powtorzenia',type=int,default=2,choices=range(1,6))
    p.add_argument('--zestaw',type=Path,default=ROOT/'badania/konteksty_porownania.json')
    p.add_argument('--output',type=Path,default=Path('/tmp/porownanie_modeli.json'))
    p.add_argument('--gpu',action='store_true')
    main(p.parse_args())
