#!/usr/bin/env bash
#
# Reproduce the vendored dependencies and package the add-on.
#
#   ./build.sh           vendor deps into vendor/ AND build dist/*.ankiaddon
#   ./build.sh vendor    only populate vendor/
#   ./build.sh package   only build the .ankiaddon (vendor/ must already exist)
#
# Dependencies are NOT committed to git; they are reproduced here from
# requirements.txt. A compatible Python (3.9+) with pip, or `uv`, is required.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENDOR="$ROOT/vendor"
DIST="$ROOT/dist"
PACKAGE="jyutping_generator"

# Files (besides vendor/) that ship inside the add-on.
ADDON_FILES=(__init__.py jyutping.py dialog.py config.json config.md manifest.json)

vendor() {
  echo ">> Vendoring dependencies into vendor/"
  rm -rf "$VENDOR"
  mkdir -p "$VENDOR"

  if command -v uv >/dev/null 2>&1; then
    uv pip install --target "$VENDOR" --no-compile -r "$ROOT/requirements.txt"
  else
    "${PYTHON:-python3}" -m pip install \
      --target "$VENDOR" --no-compile -r "$ROOT/requirements.txt"
  fi

  patch_wordseg
  # Drop bytecode caches. Keep *.dist-info: some deps (e.g. pylangacq) read
  # their version via importlib.metadata at import time and fail without it.
  find "$VENDOR" -type d -name "__pycache__" -prune -exec rm -rf {} +
  echo ">> vendor/ ready"
}

# wordseg 0.0.2 reads its version via pkg_resources, which was removed from the
# Python 3.12+ stdlib path Anki ships. Replace that with a static version.
patch_wordseg() {
  local f="$VENDOR/wordseg/__init__.py"
  [ -f "$f" ] || return 0
  echo ">> Patching wordseg to drop the pkg_resources dependency"
  cat > "$f" <<'PYEOF'
from wordseg.longest_string_matching import LongestStringMatching
from wordseg.random_segmenter import RandomSegmenter


__version__ = "0.0.2"

__all__ = ["__version__", "RandomSegmenter", "LongestStringMatching"]
PYEOF
}

package() {
  if [ ! -d "$VENDOR" ]; then
    echo "!! vendor/ is missing; run './build.sh vendor' first." >&2
    exit 1
  fi
  echo ">> Building $DIST/$PACKAGE.ankiaddon"
  rm -rf "$DIST"
  mkdir -p "$DIST"
  ( cd "$ROOT" && zip -r -q "$DIST/$PACKAGE.ankiaddon" \
      "${ADDON_FILES[@]}" vendor \
      -x "*/__pycache__/*" -x "*.pyc" )
  echo ">> Done: $DIST/$PACKAGE.ankiaddon"
}

case "${1:-all}" in
  vendor)  vendor ;;
  package) package ;;
  all)     vendor; package ;;
  *) echo "usage: ./build.sh [vendor|package|all]" >&2; exit 2 ;;
esac
