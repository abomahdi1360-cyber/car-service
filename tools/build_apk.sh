#!/bin/sh
# Build the Android APK.
# Needs a Salam release (or source) folder in SALAM_MOBILE_ROOT (default /opt/salam).
# fonts/ holds the bundled icon font (Font Awesome 6 Free Solid, SIL OFL 1.1) so
# service icons render on the phone (system emoji fonts cannot be drawn by the
# native text engine).
#
# The app-tool.sh entry is the same one "salam build --platform=android" runs,
# called directly: the outer compiler keeps its whole frontend alive while the
# tool compiles each ABI, which reaches this sandbox's 1 GiB memory cap. The
# tool spawns one fresh compiler per ABI instead, and every child starts clean.
# The compiler is the release folder's own (its std is on disk, not in the
# workspace tmpfs), and SALAM_STD must not point at another version's std.
set -e
cd "$(dirname "$0")/.."
# The sandbox build runs a patched copy of the tool under /work/mroot: it frees
# each ABI's work folder before the next ABI starts, because the 1 GiB memory
# cap cannot hold two ABIs' C sources plus a compiler child. Falls back to the
# release folder's own tool when the patched tree is absent.
if [ -d /work/mroot/mobile/tool ]; then
  SALAM_MOBILE_ROOT=/work/mroot
else
  : "${SALAM_MOBILE_ROOT:=/opt/salam}"
fi
export SALAM_MOBILE_ROOT
: "${SALAM:=$(command -v salam)}"
export SALAM
# The sandbox exports SALAM_STD pointing at the release's own std (0.7.7, no js
# package and an E059 in archive/rar_file); when the patched merge exists, use it.
if [ -d /work/std ]; then SALAM_STD=/work/std; fi
export SALAM_STD
# Leftover work folders sit in tmpfs as unevictable shmem; clearing them first
# keeps the compiler children under the cap. The compiled tool is kept: its
# cache key hashes the compiler version and the tool sources, so a changed
# source recompiles it by itself.
rm -rf dist
sh "$SALAM_MOBILE_ROOT/tools/bash/app-tool.sh" android main.salam --out dist --release \
  --id=ir.salamlang.carservice \
  --name="یادآور سرویس خودرو" \
  --version 1.6.0 --build 6 \
  --icon=icon.png \
  --fonts fonts \
  --abi=arm64-v8a,armeabi-v7a
