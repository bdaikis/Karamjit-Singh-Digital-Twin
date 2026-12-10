# Karamjit Singh article collection

Collects Karamjit Singh's own articles from digitalnewsasia.com for the script rewriter.

1. `crawl_archive.py <year>`: walks the site's monthly archive API (`/api/archive_articles/<y>/<m>/`) and saves every article's metadata. The author API (`/api/term_articles/70/`) only returns the latest ~27, so the archive is the complete source.
2. `fetch_articles.py`: downloads each solo-bylined article (author pages `karamjit-singh`, `-0`, `-1`) and its sponsor flag (`/api/article_sponsor/<nid>`).
3. `classify.py`: sorts articles into keep / review / exclude:
   - exclude: the site marks the article sponsored ("Powered by ...", "Brought to you by ..."), or the byline is shared with another writer
   - keep (noted): the text mentions a sponsor (event sponsors, sponsored series such as Digerati50) but the article itself is not marked sponsored
   - keep: everything else with a solo Karamjit Singh byline

Article text is not stored in this repository, because the repository is public. The collected corpus is kept in the project's private files.
4. `clean.py`: strips footers ("For more technology news...", related stories) and writes `corpus_clean.jsonl`, which the rewriter uses.
