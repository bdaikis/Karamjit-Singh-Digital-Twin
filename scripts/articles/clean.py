import json,re
src='/mnt/project-files/karamjit-articles/corpus_keep.jsonl'; out='/mnt/project-files/karamjit-articles/corpus_clean.jsonl'
cut=re.compile(r'\n(For more technology news|For the latest|Related Stories?:|Previous [Ii]nstalments|Editor.s [Pp]icks|Also read|Read also|Follow us on|Like us on)',re.S)
n=0
with open(out,'w') as f:
    for l in open(src):
        c=json.loads(l); t=c['text']
        m=cut.search(t)
        if m: t=t[:m.start()]
        t=re.sub(r'\n(?:Pic|Photo|Image)[^\n]{0,200}\n','\n',t)
        c['text']=t.strip(); c['words']=len(t.split()); f.write(json.dumps(c)+'\n'); n+=1
print(n)
