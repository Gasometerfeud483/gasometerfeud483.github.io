import json, urllib.request, urllib.parse, re, datetime
UA={'User-Agent':'bvb-arabia-fan-site/1.0 (github pages, contact via repo issues)'}
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode({'action':'parse','page':'Borussia Dortmund','prop':'wikitext','format':'json','formatversion':'2'})
w=get(u)['parse']['wikitext']
i=w.find('{{Fs start}}'); j=w.find('{{Fs end}}',i)
block=w[i:j]
players=[]
for m in re.finditer(r'\{\{Fs player\|(.*?)\}\}', block, re.S):
    t=m.group(1)
    def fld(k):
        mm=re.search(r'(?:^|\|)'+k+r'=(\[\[[^\]]*\]\]|[^|]*)', t)
        return mm.group(1).strip() if mm else ''
    raw=fld('name')
    mm=re.match(r'\[\[([^\]|]*)(?:\|([^\]]*))?\]\]', raw)
    target=disp=''
    if mm:
        target=(mm.group(1) or '').strip(); disp=(mm.group(2) or mm.group(1)).strip()
    else:
        target=disp=raw
    other=fld('other').lower()
    players.append({'n':fld('no'),'pos':fld('pos'),'nat':fld('nat'),'name':disp,'t':target or disp,
                    'cap':('captain' in other and 'vice' not in other and 'third' not in other)})
# arabic labels via wikidata (batched by enwiki titles)
titles=[p['t'] for p in players if p['t']]
ar={}
for k in range(0,len(titles),50):
    batch=titles[k:k+50]
    u2='https://www.wikidata.org/w/api.php?'+urllib.parse.urlencode({'action':'wbgetentities','sites':'enwiki','titles':'|'.join(batch),'props':'labels|sitelinks','languages':'ar','format':'json','formatversion':'2'})
    d2=get(u2)
    ents=d2.get('entities',{})
    vals = ents.values() if isinstance(ents,dict) else ents
    for e in vals:
        if isinstance(e,dict) and 'labels' in e and 'ar' in e['labels']:
            sl=e.get('sitelinks',{}).get('enwiki',{})
            t2=sl.get('title') if isinstance(sl,dict) else None
            if t2: ar[t2]=e['labels']['ar']['value']
for p in players:
    p['ar']=ar.get(p['t'], p['name'])
    del p['t']
out={'updated':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'players':players}
json.dump(out, open('squad.json','w'), ensure_ascii=False, indent=1)
print('players:',len(players))
for p in players: print(p['n'],p['pos'],p['nat'],p['ar'])
