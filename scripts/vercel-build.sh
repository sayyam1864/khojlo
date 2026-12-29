#!/usr/bin/env bash
# Builds the Flutter web app on Vercel, whose build image has no Flutter SDK.
# Set FLUTTER_VERSION in the Vercel project to build with another version.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FLUTTER_DIR="${FLUTTER_HOME:-$HOME/flutter}"
FLUTTER_REF="${FLUTTER_VERSION:-3.50.2}"

# Flutter needs unzip to unpack the Dart SDK.
if ! command -v unzip >/dev/null 2>&1; then
  (dnf install -y unzip || yum install -y unzip) >/dev/null
fi

if [ ! -x "$FLUTTER_DIR/bin/flutter" ]; then
  echo "Fetching Flutter ($FLUTTER_REF)..."
  git clone --depth 1 --branch "$FLUTTER_REF" https://github.com/flutter/flutter.git "$FLUTTER_DIR"
fi
export PATH="$FLUTTER_DIR/bin:$PATH"

flutter config --no-analytics >/dev/null
cd "$ROOT/frontend"
flutter pub get
# The API is on the same address, under /api. DEMO adds the one-tap demo accounts.
flutter build web --release --dart-define=KHOJLO_API=/api/v1 --dart-define=DEMO=true
# GitHub can't play a video from the repository, so the README links to this copy.
mkdir -p build/web/video
cp "$ROOT/docs/video/khojlo-intro.mp4" build/web/video/
