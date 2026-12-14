# markdownlp: NLP-powered auto-tagging for Markdown

`markdownlp` extracts keywords from Markdown (or HTML) documents using NLP and writes them as tags into YAML front matter. Point it at a file or folder; it does the rest.

Designed as a companion for the [MkDocs Material `tags` plugin](https://squidfunk.github.io/mkdocs-material/setup/setting-up-tags/), but useful anywhere you keep a Markdown knowledge base.

## Why it exists

Manual tagging of large Markdown collections is slow and inconsistent. `md_auto_tags` runs four keyword-extraction algorithms over each document, scores their candidates, and writes the top N tags — scaled to document length — back into your front matter.

## Installation

```bash
pip install markdownlp
```

From GitHub:

```bash
pip install git+https://github.com/twardoch/markdownlp
```

Requires spaCy and NLTK models; the first run downloads them automatically.

## Quick start

```bash
# Tag every .md file in a folder
md_auto_tags docs/

# Tag a single file, using pre-built HTML for better accuracy
md_auto_tags page.md --html_path=site/page/index.html

# Re-extract even if already tagged
md_auto_tags docs/ --retag

# MkDocs site: restrict extraction to article content, slug the tags
md_auto_tags docs/ --html_path=site/ --selector=article --slug
```

## How it works

1. **HTML source** — reads the supplied HTML, or renders Markdown to HTML on the fly using a rich set of extensions (admonitions, tables, YAML metadata, PyMdown).
1. **Text extraction** — strips HTML to plain text via `html22text`, optionally limited to a CSS selector (e.g. `"article"` to exclude navigation).
1. **Keyword extraction** — runs four `pke` models over the text:
   - **TfIdf** — statistical frequency baseline
   - **TopicalPageRank** — graph-based topic coherence (high weight)
   - **Kea** — supervised candidate selection (highest weight)
   - **KPMiner** — frequency + position heuristics
1. **Heading boost** — with `--boost_headings`, h1 text scores 64× higher, h2/h3 16×, h4–h6 4×.
1. **Scoring** — scores from all models are aggregated; shorter phrases score higher per word.
1. **Normalisation** — for English, plural nouns are singularised using WordNet. Optionally slugified and prefixed.
1. **Writing** — top N tags (where N grows logarithmically with document length) are written into the `tags:` field in YAML front matter. Sets `tags-done: true` to skip unchanged files on the next run.

### Front matter keys recognised

| Key               | Purpose                                                      |
| ----------------- | ------------------------------------------------------------ |
| `tags:`           | Output: generated tags are written here                      |
| `tags-yes:`       | Tags always included (pre-seeded at maximum score)           |
| `tags-no:`        | Tags to exclude (per-file; combined with `--tags_global_no`) |
| `tags-done: true` | Skip this file unless `--retag` is set                       |
| `tags-auto: true` | Required when `--auto_only` is set                           |
| `tags-none: true` | Never generate tags for this file                            |

## CLI reference

```
md_auto_tags MD_PATH [OPTIONS]
```

| Option             | Default | Description                                                  |
| ------------------ | ------- | ------------------------------------------------------------ |
| `--html_path`      | \`\`    | Corresponding HTML file or folder                            |
| `--selector`       | `html`  | CSS selector for text extraction (`article` for MkDocs)      |
| `--boost_headings` | False   | Weight h1–h6 text more heavily                               |
| `--lang`           | `en`    | Language code (install matching spaCy model for non-English) |
| `--slug`           | False   | Convert tags to `lowercase-with-hyphens`                     |
| `--prefix`         | \`\`    | Prepend string to each tag (e.g. `#`)                        |
| `--auto_only`      | False   | Only process files with `tags-auto: true`                    |
| `--retag`          | False   | Re-process files that already have `tags-done: true`         |
| `--tags_global_no` | \`\`    | Space-separated global tag exclusions                        |
| `--stop_words`     | \`\`    | Additional NLP stop words                                    |
| `--verbose`        | False   | Debug logging                                                |

## Python API

```python
from markdownlp.md_auto_tags import TagDoc, TagExtractor

doc = TagDoc(md_path="page.md", html_path="site/page/index.html", selector="article")
extractor = TagExtractor(lang="en", slug=True, prefix="#", boost_headings=True)
extractor.load(doc)
extractor.extract()
extractor.store()
doc.save()
print(doc.tags)
```

## Non-English support

```bash
python -m spacy download de_core_news_sm
md_auto_tags docs/de/ --lang de
```

## License

MIT. See `LICENSE`.
