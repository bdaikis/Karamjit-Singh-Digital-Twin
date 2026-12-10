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
# Pairs of Bhanu's draft and Karamjit's own revision, one folder per script
# (draft_bhanu.txt, final_karamjit.txt). Kept private, outside this repo.
APPROVED_DIR = os.environ.get("KARAMJIT_APPROVED", "/mnt/project-files/karamjit-articles/approved")

def approved_examples(limit=3):
    if not os.path.isdir(APPROVED_DIR):
        return "None yet."
    out = []
    for name in sorted(os.listdir(APPROVED_DIR), reverse=True)[:limit]:
        d = os.path.join(APPROVED_DIR, name)
        try:
            draft = open(os.path.join(d, "draft_bhanu.txt")).read().strip()
            final = open(os.path.join(d, "final_karamjit.txt")).read().strip()
        except OSError:
            continue
        fb_path = os.path.join(d, "karamjit_feedback_on_claude_v1.txt")
        fb = open(fb_path).read().strip() if os.path.exists(fb_path) else ""
        out.append(f'<example name="{name}">\n<bhanu_draft>\n{draft}\n</bhanu_draft>\n'
                   f'<karamjit_version>\n{final}\n</karamjit_version>\n'
                   + (f'<karamjit_feedback_on_an_earlier_rewrite>\n{fb}\n</karamjit_feedback_on_an_earlier_rewrite>\n' if fb else '')
                   + '</example>')
    return "\n\n".join(out) or "None yet."
MODEL = "claude-opus-5-5"

def build_prompt(script, corpus, seconds=75, k=6):
    vp = open(os.path.join(HERE, "voice_profile.md")).read()
    tpl = open(os.path.join(HERE, "prompt_template.md")).read()
    sig = "\n\n".join(f'<excerpt title="{s["title"]}" date="{s["date"]}">\n{s["excerpt"]}\n</excerpt>'
                      for s in signature(corpus))
    pas = "\n\n".join(f'<article title="{r["title"]}" date="{r["date"]}" url="{r["url"]}">\n' +
                      "\n\n".join(r["passages"]) + "\n</article>" for r in rank(script, corpus, k))
    words = round(seconds * 150 / 60)
    return tpl.format(voice_profile=vp, signature=sig, passages=pas, approved=approved_examples(),
                      script=script.strip(),
                      seconds=seconds, min_words=words - 25, max_words=words + 25,
                      long_min=300, long_max=450)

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
    ap.add_argument("--seconds", type=int, default=75, help="short cut length, 60 to 90 (a 2 to 3 minute long cut is always written too)")
    ap.add_argument("--prompt-only", action="store_true")
    a = ap.parse_args()
    prompt = build_prompt(open(a.script).read(), load(a.corpus), a.seconds)
    print(prompt if a.prompt_only else rewrite(prompt))
