#!/usr/bin/env bash
set -euo pipefail

ROOT="${1:-${ANDROID_BUILD_TOP:-}}"
if [[ -z "$ROOT" ]]; then
  echo "Usage: $0 <Android source-tree root>" >&2
  exit 2
fi

ROOT="$(realpath "$ROOT")"
DEST="$ROOT/sources/toolchains/rust-1.82.0"
ARCHIVE="rust-1.82.0-x86_64-unknown-linux-gnu.tar.xz"
EXPECTED_SHA256="8a6bf24ca1fee2bd861590431c7954674191a0c0dfa0af4169731bc1459cf58a"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

curl -fL "https://static.rust-lang.org/dist/$ARCHIVE" -o "$TMP/$ARCHIVE"
echo "$EXPECTED_SHA256  $TMP/$ARCHIVE" | sha256sum --check
tar -xf "$TMP/$ARCHIVE" -C "$TMP"
"$TMP/rust-1.82.0-x86_64-unknown-linux-gnu/install.sh" \
  --prefix="$DEST" --disable-ldconfig --without=rust-docs
