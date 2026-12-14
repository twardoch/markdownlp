# Changelog

## [Unreleased]

### Added

- `pyproject.toml` with hatchling + hatch-vcs build backend (replaces bare `setup.py`); version driven by git tags via `hatch-vcs`
- `tests/conftest.py` — mock layer for heavy NLP deps (spacy, pke, pattern, html22text, yaplon) so tests run without model downloads
- `tests/test_basic.py` — 12 pytest tests covering front-matter parsing, tag init, front-matter round-trip, `TagExtractor.load()` flag logic, and `get_paths()` directory traversal
- `[tool.ruff]` and `[tool.pytest.ini_options]` sections in `pyproject.toml`

### Fixed

- `TagDoc.__init__`: `html_path.is_file()` was called on the raw string parameter instead of `self.html_path` (a `Path`); fixed to `self.html_path.is_file()`
- `TagDoc.__init__`: empty `html_path=""` now correctly stays as `self.md_path` instead of resolving to the current working directory
- `md_auto_tags()`: `Path(html_path).resolve()` was called unconditionally even when `html_path=""`, yielding the cwd; fixed with a conditional
- `get_paths()` warning log: invalid escape sequence `\#` corrected to `#`

### Changed

- Added `-> None` / `-> str` return-type annotations to all `TagDoc` and `TagExtractor` methods
- `TagDoc.__init__` parameter annotations: `md_path: Path | str`, `html_path: Path | str`, `tags_global_no: list[str] | None`

## [2.7.5] — 2025-07-28

- Initial public release with `md_auto_tags` CLI and `TagDoc`/`TagExtractor` Python API
