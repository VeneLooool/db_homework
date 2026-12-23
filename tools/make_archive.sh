#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${1:-$HOME/Downloads/db_homework.zip}"
git -C "$root" archive --format=zip --prefix=db_homework/ -o "$out" HEAD
echo "$out"
