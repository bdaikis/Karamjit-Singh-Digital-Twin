# Script rewriter

Turns a draft script (written by Bhanu) into two talking-head cuts, a long one of 2 to 3 minutes and a short one of 60 to 90 seconds, in Karamjit Singh's voice, ready for Karamjit to review.

## How it works

1. `voice_profile.md` describes how Karamjit writes and argues, based on 1,233 of his own non-sponsored Digital News Asia articles, and how he talks on camera, based on scripts he revised himself.
   Each script he revises is saved as a pair (`draft_bhanu.txt`, `final_karamjit.txt`) in the private `approved/` folder; the three latest go into every prompt as examples, so the rewriter keeps learning from his edits.
2. `find_passages.py` finds the passages in his past articles most relevant to the draft (BM25, opinion pieces weighted up), plus four signature opinion pieces as style anchors.
3. `rewrite.py` builds the prompt (`prompt_template.md`) and sends it to Claude (`claude-opus-5-5`). The reply has the script, word count, a list of changes, and anything drawn from his past writing for him to confirm.

The rewriter never invents anecdotes or facts. Anything it borrows from his past articles is listed with the article title and date.

## Run it

```
pip install anthropic
ant auth login            # or set ANTHROPIC_API_KEY
export KARAMJIT_CORPUS=/path/to/corpus_clean.jsonl
python rewriter/rewrite.py my_script.txt --seconds 75
```

With no API access, `python rewriter/rewrite.py my_script.txt --prompt-only` prints the full prompt to paste into Claude.

The article corpus is not in this repository, because the repository is public. It is in the project's private files (`karamjit-articles/corpus_clean.jsonl`). `scripts/articles/` rebuilds it from digitalnewsasia.com.

See `examples/` for a sample draft and its rewrite.
