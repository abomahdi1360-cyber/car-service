#!/bin/sh
# Build the Android APK.
# Needs a Salam release (or source) folder in SALAM_MOBILE_ROOT (default /opt/salam).
set -e
cd "$(dirname "$0")/.."
: "${SALAM_MOBILE_ROOT:=/opt/salam}"
export SALAM_MOBILE_ROOT
salam build --platform=android main.salam -o dist -- --release \
  --id=ir.salamlang.carservice \
  --name="یادآور سرویس خودرو" \
  --icon=icon.png \
  --abi=arm64-v8a,armeabi-v7a
