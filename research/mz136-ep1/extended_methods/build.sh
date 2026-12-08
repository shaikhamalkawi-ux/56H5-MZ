#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export SOURCE_DATE_EPOCH=1796083200 FORCE_SOURCE_DATE=1
if command -v tectonic >/dev/null 2>&1; then
  tectonic --keep-logs --keep-intermediates extended_methods.tex
else
  for pass in 1 2 3; do
    pdflatex -interaction=nonstopmode -halt-on-error extended_methods.tex
  done
fi
