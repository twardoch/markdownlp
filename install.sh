#!/usr/bin/env bash
# install.sh: Install markdownlp in editable mode
# markdownlp: NLP tools for Markdown (md_auto_tags keyword extraction)

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Installing markdownlp (editable) ==="
uv pip install -e .
echo "=== Install complete ==="
