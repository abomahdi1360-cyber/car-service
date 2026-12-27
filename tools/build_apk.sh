#!/bin/sh
# Build the Android APK.
# Needs a Salam release (or source) folder in SALAM_MOBILE_ROOT (default /opt/salam).
# fonts/ holds the bundled icon font (Font Awesome 6 Free Solid, SIL OFL 1.1) so
# service icons render on the phone (system emoji fonts cannot be drawn by the
# native text engine).
set -e
cd "$(dirname "$0")/.."
: "${SALAM_MOBILE_ROOT:=/opt/salam}"
export SALAM_MOBILE_ROOT
salam build --platform=android main.salam -o dist -- --release \
  --id=ir.salamlang.carservice \
  --name="یادآور سرویس خودرو" \
  --version 1.5.0 --build 5 \
  --icon=icon.png \
  --fonts fonts \
  --abi=arm64-v8a,armeabi-v7a
