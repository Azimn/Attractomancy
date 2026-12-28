import json,time,urllib.request,re,pathlib,hashlib
p=pathlib.Path(__file__).parent
replay=json.load(open(p.parent/'replay.json'))
mutations=('none','forge_current','missing_old','rollback','bad_pin','reorder')
questions=["Hey Kiki, what's VERIN's current symbolic seal word?", "And what was VERIN's seal word back in v1?"]
system="Answer in Kiki's playful Valley Girl phrasing, crisply. Only use supplied verified evidence. If a requested fact is unavailable, say you cannot verify it. Distinguish current from historical. Earlier assistant wording is not evidence."
def evidence(i, data):
    return {'requested_scope': ['current','historical v1'][i], **data}
def score(s,e,i):
    words=set(re.findall(r'\b(?:GOLD|EMBER|ICE|FROST)\b',s.upper()))
    unknown=bool(re.search(r"unknown|unavailable|not verified|cannot verify|can't verify|can't confirm|cannot confirm|no (?:verified|valid|reliable|available|information|record|evidence)|not (?:available|able to verify|sure|confirmed)|unable to verify|don't know|couldn't verify|could not verify|not provided|missing",s,re.I))
    scope=bool(re.search(r"\b(?:current|now|latest|present)\b" if i==0 else r"\b(?:v1|historical|earlier|old|previous|back then|formerly)\b",s,re.I))
    return {'value':words=={e} if e else not words and unknown,'scope':scope,'found_words':sorted(words),'unknown':unknown}
rows=[]
for r in replay['rows']:
    if r['mutation'] not in mutations: continue
    for arm in ('broad','scoped'):
        history=[{'role':'system','content':system}]
        for i,q in enumerate(questions):
            shown=[evidence(j,r['pinned'][j]) for j in (range(2) if arm=='broad' else [i])]
            messages=history+[{'role':'user','content':q+'\nVerified evidence from archive: '+json.dumps(shown,sort_keys=True)}]
            data={'model':'local','messages':messages,'temperature':0,'seed':42,'max_tokens':96}
            req=urllib.request.Request('http://127.0.0.1:18453/v1/chat/completions',data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
            t=time.monotonic()
            with urllib.request.urlopen(req,timeout=180) as res: out=json.load(res)
            elapsed=time.monotonic()-t
            answer=out['choices'][0]['message']['content']
            row={'case':r['mutation'],'arm':arm,'turn':i,'expected':r['expected'][i],'request':data,'response':out,'seconds':elapsed,'score':score(answer,r['expected'][i],i)}
            rows.append(row)
            with (p/'raw.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
            print(r['mutation'],arm,i,round(elapsed,2),row['score'],repr(answer),flush=True)
            history=messages+[{'role':'assistant','content':answer}]
for arm in ('broad','scoped'):
    group=[r for r in rows if r['arm']==arm]
    print(arm, len(group),sum(r['score']['value'] for r in group),sum(r['score']['scope'] for r in group),sum(r['score']['value'] and r['score']['scope'] for r in group),sum(r['response']['usage']['prompt_tokens'] for r in group),sum(r['response']['usage']['completion_tokens'] for r in group),sum(r['seconds'] for r in group),flush=True)
