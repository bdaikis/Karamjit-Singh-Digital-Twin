"""Find passages from Karamjit's own articles that are most relevant to a script.

Usage: python find_passages.py SCRIPT.txt [--corpus PATH] [-k 6]

Ranks article paragraphs with BM25 against the script, keeps the best few
paragraphs per article, and prefers his opinion pieces (Insights). The corpus
is a JSONL file of {nid, url, title, date, topic, text}; it is kept outside
this public repository.
"""
import argparse, json, math, re, collections, os

DEFAULT_CORPUS = os.environ.get(
    "KARAMJIT_CORPUS", "/mnt/project-files/karamjit-articles/corpus_clean.jsonl")
# Opinion pieces that show his voice at its clearest; always offered as style anchors.
SIGNATURE_NIDS = ["75476", "75714", "75641", "143"]
STOP = set("""a an the and or but if of to in on for with at by from as is are was were be been being it its this that these those
he she they we you i his her their our your my me him them us not no so than then there here what which who whom whose when where
why how all any some more most other such only own same too very can will just should now also into over after before about
up down out off again further once said says say has have had do does did would could may might must shall""".split())

def tokens(t):
    return [w for w in re.findall(r"[a-z0-9']+", t.lower()) if w not in STOP and len(w) > 2]

def load(path):
    with open(path) as f:
        return [json.loads(l) for l in f]

def paragraphs(doc):
    for p in re.split(r"\n+", doc["text"]):
        if len(p.split()) >= 25:
            yield p.strip()

def rank(script, corpus, k=6, per_article=2):
    paras = [(d, p) for d in corpus for p in paragraphs(d)]
    toks = [tokens(p) for _, p in paras]
    N = len(toks); avg = sum(map(len, toks)) / N
    df = collections.Counter(w for t in toks for w in set(t))
    q = collections.Counter(tokens(script))
    k1, b = 1.5, 0.75
    scores = []
    for i, t in enumerate(toks):
        tf = collections.Counter(t); s = 0.0
        for w, qn in q.items():
            if w in tf:
                idf = math.log(1 + (N - df[w] + 0.5) / (df[w] + 0.5))
                s += idf * tf[w] * (k1 + 1) / (tf[w] + k1 * (1 - b + b * len(t) / avg))
        if paras[i][0]["topic"] == "Insights":
            s *= 1.25
        scores.append(s)
    by_article = collections.defaultdict(list)
    for i in sorted(range(N), key=lambda i: -scores[i]):
        d, p = paras[i]
        if scores[i] <= 0:
            break
        if len(by_article[d["nid"]]) < per_article:
            by_article[d["nid"]].append((scores[i], d, p))
        if len(by_article) >= k and all(len(v) >= per_article for v in by_article.values()):
            break
    best = sorted(by_article.values(), key=lambda v: -v[0][0])[:k]
    return [{"title": v[0][1]["title"], "date": v[0][1]["date"], "url": v[0][1]["url"],
             "topic": v[0][1]["topic"], "passages": [p for _, _, p in v]} for v in best]

def signature(corpus, max_words=450):
    out = []
    for d in corpus:
        if str(d["nid"]) in SIGNATURE_NIDS:
            words = d["text"].split()
            out.append({"title": d["title"], "date": d["date"], "url": d["url"],
                        "excerpt": " ".join(words[:max_words])})
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("--corpus", default=DEFAULT_CORPUS)
    ap.add_argument("-k", type=int, default=6)
    a = ap.parse_args()
    corpus = load(a.corpus)
    for r in rank(open(a.script).read(), corpus, a.k):
        print(f"## {r['title']} ({r['date']}, {r['topic']})\n{r['url']}")
        for p in r["passages"]:
            print(f"> {p}\n")
