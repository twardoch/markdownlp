#!/usr/bin/env bash
# build.sh: Lint, test, and build markdownlp
# markdownlp: NLP tools for Markdown (md_auto_tags keyword extraction)
# Legacy package using setup.py

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Linting ==="
uvx ruff check --fix --unsafe-fixes . || true
uvx ruff format . || true

echo "=== Tests ==="
if [ -d "tests" ] || find . -name "test_*.py" -not -path "./.git/*" | grep -q .; then
    python -m pytest -x || true
else
    echo "No tests found, skipping."
fi

echo "=== Build ==="
if uvx hatch build 2>/dev/null; then
    echo "Built with hatch."
elif uv build 2>/dev/null; then
    echo "Built with uv build."
elif python -m build 2>/dev/null; then
    echo "Built with python -m build."
else
    python setup.py sdist bdist_wheel
    echo "Built with setup.py."
fi

echo "=== Build complete ==="
