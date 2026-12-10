"""Rewrite a draft video script in Karamjit Singh's voice.

Usage:
  python rewrite.py SCRIPT.txt                 # calls Claude, prints the rewrite
  python rewrite.py SCRIPT.txt --prompt-only   # prints the full prompt to paste into Claude

Credentials: `ant auth login` (or set ANTHROPIC_API_KEY). Needs `pip install anthropic`.
The article corpus lives outside this public repo; point KARAMJIT_CORPUS (or --corpus) at it.
"""
import argparse, os, sys
from find_passages import load, rank, signature, DEFAULT_CORPUS

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = "claude-opus-5-5"

def build_prompt(script, corpus, seconds=75, k=6):
    vp = open(os.path.join(HERE, "voice_profile.md")).read()
    tpl = open(os.path.join(HERE, "prompt_template.md")).read()
    sig = "\n\n".join(f'<excerpt title="{s["title"]}" date="{s["date"]}">\n{s["excerpt"]}\n</excerpt>'
                      for s in signature(corpus))
    pas = "\n\n".join(f'<article title="{r["title"]}" date="{r["date"]}" url="{r["url"]}">\n' +
                      "\n\n".join(r["passages"]) + "\n</article>" for r in rank(script, corpus, k))
    words = round(seconds * 150 / 60)
    return tpl.format(voice_profile=vp, signature=sig, passages=pas, script=script.strip(),
                      seconds=seconds, min_words=words - 25, max_words=words + 25)

def rewrite(prompt):
    import anthropic
    client = anthropic.Anthropic()
    resp = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": prompt}],
    )
    if resp.stop_reason == "refusal":
        sys.exit("Claude declined this script. Check the draft and try again.")
    return "".join(b.text for b in resp.content if b.type == "text")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--corpus", default=DEFAULT_CORPUS)
    ap.add_argument("--seconds", type=int, default=75, help="target length, 60 to 90")
    ap.add_argument("--prompt-only", action="store_true")
    a = ap.parse_args()
    prompt = build_prompt(open(a.script).read(), load(a.corpus), a.seconds)
    print(prompt if a.prompt_only else rewrite(prompt))
