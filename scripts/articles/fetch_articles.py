import json, urllib.request, time, re, os, sys
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
K=json.load(open('/tmp/dna/karamjit_list.json'))
os.makedirs('/tmp/dna/raw',exist_ok=True)
BASE='https://www.digitalnewsasia.com'
def get(u):
    for t in range(4):
        try: return urllib.request.urlopen(u,timeout=60).read().decode('utf-8','replace')
        except Exception as e: err=e; time.sleep(2*(t+1))
    raise err
def work(a):
    nid=a['nid']; p=f'/tmp/dna/raw/{nid}.json'
    if os.path.exists(p): return
    try:
        url=a.get('url') or re.search(r'href="([^"]+)"',a['title']).group(1)
        h=get(BASE+url)
        sp=json.loads(get(f'{BASE}/api/article_sponsor/{nid}'))
        soup=BeautifulSoup(h,'html.parser')
        b=soup.select_one('.body-content')
        text=b.get_text('\n',strip=True) if b else ''
        byline=soup.select_one('.article-author')
        json.dump({'nid':nid,'url':BASE+url,'title':a['title_plain'],'date':a['date'],'topic':a['topic'],
                   'author_link':re.search(r'href="([^"]+)"',a['author']).group(1),
                   'page_byline':byline.get_text(strip=True) if byline else '',
                   'sponsor':sp,'text':text,'body_html':str(b) if b else ''},open(p,'w'))
    except Exception as e:
        print('ERR',nid,e,flush=True)
with ThreadPoolExecutor(8) as ex: list(ex.map(work,K))
print('done',len(os.listdir('/tmp/dna/raw')))
