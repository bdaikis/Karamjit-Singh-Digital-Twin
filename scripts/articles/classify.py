import json,os,re,csv,collections
R=[json.load(open('/tmp/dna/raw/'+f)) for f in os.listdir('/tmp/dna/raw')]
A=[json.loads(l) for l in open('/tmp/dna/all.jsonl')]
solo={'/author/karamjit-singh','/author/karamjit-singh-0','/author/karamjit-singh-1'}
co=[a for a in A if 'karamjit' in (a['author'] or '').lower() and re.search(r'href="([^"]+)"',a['author']).group(1) not in solo]
series=re.compile(r'proudly sponsored by|thanks to the sponsorship|is (?:the |our )?(?:main |presenting |supporting |diamond |venue )?sponsor|as (?:its |the |our )?(?:\w+ )?sponsors?\b|joins .* as sponsor|sponsors? for',re.I)
rows=[]
for r in R:
    sp=(r['sponsor'].get('sponsor_prefix') or '').strip()
    if sp or r['sponsor'].get('sponsor_logo'):
        st,why='exclude',f'Site marks it sponsored ("{sp or "sponsor logo"}")'
    elif re.search(r'sponsor',r['title'],re.I) or series.search(r['text']):
        m=series.search(r['text']) or re.search('sponsor',r['title'],re.I)
        src=r['text'] if series.search(r['text']) else r['title']
        st,why='keep','Mentions a sponsor but is not itself sponsored (kept per Bhanu, 2026-12-10): "'+src[max(0,m.start()-60):m.end()+40].replace('\n',' ').strip()+'"'
    elif len(r['text'])<400:
        st,why='review','Very short text, may be a notice rather than an article'
    else:
        st,why='keep','Solo Karamjit Singh byline, no sponsor flag'
    rows.append(dict(status=st,reason=why,date=r['date'],title=r['title'],topic=r['topic'],words=len(r['text'].split()),url=r['url'],nid=r['nid']))
for a in co:
    rows.append(dict(status='exclude',reason='Shared byline: '+re.sub('<[^>]+>','',a['author']).strip(),date=a['date'],title=a['title_plain'],topic=a['topic'],words='',url='https://www.digitalnewsasia.com'+(a.get('url') or re.search(r'href="([^"]+)"',a['title']).group(1)),nid=a['nid']))
import datetime
def d(x):
    try: return datetime.datetime.strptime(x,'%b %d, %Y')
    except: return datetime.datetime(1900,1,1)
order={'review':0,'keep':1,'exclude':2}
rows.sort(key=lambda r:(order[r['status']],-d(r['date']).timestamp()))
os.makedirs('/mnt/project-files/karamjit-articles/',exist_ok=True)
with open('/mnt/project-files/karamjit-articles/article_index.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
keep={r['nid'] for r in rows if r['status']=='keep'}
with open('/mnt/project-files/karamjit-articles/corpus_keep.jsonl','w') as f:
    for r in R:
        if r['nid'] in keep: f.write(json.dumps({k:r[k] for k in ('nid','url','title','date','topic','text')})+'\n')
with open('/mnt/project-files/karamjit-articles/corpus_review.jsonl','w') as f:
    rv={x['nid'] for x in rows if x['status']=='review'}
    for r in R:
        if r['nid'] in rv: f.write(json.dumps({k:r[k] for k in ('nid','url','title','date','topic','text')})+'\n')
c=collections.Counter(r['status'] for r in rows); print(c)
k=[r for r in rows if r['status']=='keep']; print('keep words',sum(r['words'] for r in k))
print(collections.Counter(r['topic'] for r in k).most_common(8))
print(collections.Counter(d(r['date']).year for r in k))
