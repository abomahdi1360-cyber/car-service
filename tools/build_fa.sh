#!/bin/sh
# main.en.salam (English keywords) -> main.salam (Persian keywords) -> web build
set -e
cd "$(dirname "$0")/.."
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
cp main.en.salam "$TMP/en.salam"
( cd "$TMP" && salam translate fa en.salam >/dev/null 2>&1 || true )
salam check "$TMP/en.fa.salam" --fix >/dev/null 2>&1 || true
python3 tools/postfix.py "$TMP/en.fa.salam" main.salam
salam check main.salam
salam build main.salam --platform=web
