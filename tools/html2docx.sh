#!/usr/bin/env bash
set -euo pipefail
dir="$(cd "$(dirname "$1")" && pwd)"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
rel="${dir#$root/}"
docker run --rm -v "$root":/w -w "/w/$rel" pandoc/core:3.5 \
  "$(basename "$1")" -f html -t docx --resource-path=. -o "$2"
echo "$2"
