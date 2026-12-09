import json, urllib.request, sys, time
y=int(sys.argv[1]); out=f'/tmp/dna/arch_{y}.jsonl'
f=open(out,'w')
for m in range(1,13):
    items=[]; p=0
    while True:
        url=f"https://www.digitalnewsasia.com/api/archive_articles/{y}/{m}/?page={p}&items_per_page=15"
        d=None
        for t in range(4):
            try: d=json.load(urllib.request.urlopen(url,timeout=60)); break
            except Exception as e: time.sleep(3*(t+1))
        if d is None: print('FAIL',y,m,p,flush=True); break
        if not d: break
        items+=d; p+=1; time.sleep(0.3)
    for x in items:
        x['_ym']=[y,m]; f.write(json.dumps(x)+'\n')
    f.flush(); print(y,m,len(items),flush=True)
print('DONE',y,flush=True)
