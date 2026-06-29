"""Basic tests for markdownlp.md_auto_tags.

Heavy NLP dependencies (spacy, pke, pattern, html22text, yaplon) are mocked
in conftest.py before this module is imported, so tests run without requiring
NLP model downloads.
"""

import textwrap
from pathlib import Path

# conftest.py has already installed sys.modules mocks — safe to import now.
from markdownlp.md_auto_tags import TagDoc, TagExtractor, get_paths

# ── TagDoc: front matter parsing ───────────────────────────────────────────


def test_tagdoc_init_md_meta_doc_with_front_matter():
    """init_md_meta_doc correctly splits YAML front matter from body."""
    doc = TagDoc.__new__(TagDoc)  # skip __init__ to avoid file I/O
    doc.md = textwrap.dedent("""\
        ---
        title: Hello World
        tags:
          - python
          - nlp
        tags-done: true
        ---
        # Hello World

        Some body content here.
    """)
    doc.init_md_meta_doc()

    assert doc.md_meta.get("title") == "Hello World"
    assert doc.md_meta.get("tags") == ["python", "nlp"]
    assert doc.md_meta.get("tags-done") is True
    assert "# Hello World" in doc.md_body
    assert "---" not in doc.md_body


def test_tagdoc_init_md_meta_doc_no_front_matter():
    """init_md_meta_doc handles Markdown with no YAML front matter."""
    doc = TagDoc.__new__(TagDoc)
    doc.md = "# Just a heading\n\nNo front matter."
    doc.init_md_meta_doc()

    assert doc.md_meta == {}
    assert "# Just a heading" in doc.md_body


def test_tagdoc_init_tags_from_md():
    """init_tags_from_md populates tags, tags_no, and tags_yes from md_meta."""
    doc = TagDoc.__new__(TagDoc)
    doc.md_meta = {
        "tags": ["a", "b"],
        "tags-yes": ["always"],
        "tags-no": ["never"],
    }
    doc.tags_global_no = ["global-exclude"]
    doc.init_tags_from_md()

    assert doc.tags == ["a", "b"]
    assert doc.tags_yes == ["always"]
    assert "never" in doc.tags_no
    assert "global-exclude" in doc.tags_no


def test_tagdoc_build_md_roundtrip():
    """build_md re-serialises front matter so the document can be saved."""
    doc = TagDoc.__new__(TagDoc)
    doc.md_meta = {"tags": ["foo", "bar"], "tags-done": True}
    doc.md_body = "# Body\n\nContent.\n"
    doc.build_md()

    # The rebuilt Markdown must start with --- and contain the body
    assert doc.md.startswith("---\n")
    assert "# Body" in doc.md
    assert "tags-done" in doc.md


# ── TagExtractor: load() logic ─────────────────────────────────────────────


def _make_doc(meta: dict, text: str = "word " * 20) -> TagDoc:
    """Return a minimal TagDoc stub suitable for TagExtractor.load()."""
    doc = TagDoc.__new__(TagDoc)
    doc.md_meta = meta
    doc.tags_yes = meta.get("tags-yes", [])
    doc.tags_no = meta.get("tags-no", [])
    doc.text = text
    return doc


def test_tagextractor_load_skips_done_file():
    """load() sets do=False when tags-done:true and retag=False."""
    extractor = TagExtractor(lang="en", retag=False)
    doc = _make_doc({"tags-done": True})
    extractor.load(doc)
    assert extractor.do is False


def test_tagextractor_load_retag_overrides_done():
    """load() sets do=True when retag=True even if tags-done:true."""
    extractor = TagExtractor(lang="en", retag=True)
    doc = _make_doc({"tags-done": True})
    extractor.load(doc)
    assert extractor.do is True


def test_tagextractor_load_skips_auto_only_without_flag():
    """load() sets do=False when auto_only=True and tags-auto is absent."""
    extractor = TagExtractor(lang="en", auto_only=True)
    doc = _make_doc({})
    extractor.load(doc)
    assert extractor.do is False


def test_tagextractor_load_processes_auto_only_with_flag():
    """load() sets do=True when auto_only=True and tags-auto:true."""
    extractor = TagExtractor(lang="en", auto_only=True)
    doc = _make_doc({"tags-auto": True})
    extractor.load(doc)
    assert extractor.do is True


def test_tagextractor_load_skips_empty_document():
    """load() sets do=False when the document has no extractable text."""
    extractor = TagExtractor(lang="en")
    doc = _make_doc({}, text="")
    extractor.load(doc)
    assert extractor.do is False


def test_tagextractor_load_skips_tags_none():
    """load() sets do=False when tags-none:true is set in front matter."""
    extractor = TagExtractor(lang="en")
    doc = _make_doc({"tags-none": True})
    extractor.load(doc)
    assert extractor.do is False


# ── get_paths: path resolution ─────────────────────────────────────────────


def test_get_paths_single_file(tmp_path: Path):
    """get_paths returns {md_path: html_path} for a single file."""
    md_file = tmp_path / "page.md"
    md_file.write_text("# Hello")
    html_file = tmp_path / "page.html"
    html_file.write_text("<h1>Hello</h1>")

    result = get_paths(md_file, html_file)

    assert md_file.resolve() in result
    assert result[md_file.resolve()] == html_file.resolve()


def test_get_paths_directory_finds_md_files(tmp_path: Path):
    """get_paths recursively discovers .md files under a folder."""
    (tmp_path / "a.md").write_text("# A")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.md").write_text("# B")

    result = get_paths(tmp_path, tmp_path)

    md_paths = {str(p) for p in result}
    assert any("a.md" in p for p in md_paths)
    assert any("b.md" in p for p in md_paths)
