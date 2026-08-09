#!/usr/bin/env bash
# Phase 0 smoke: create a demo workspace under ./ws via Novelist harness.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILL_DIR="$ROOT/engine/skills/create-novel-project"
DEST="$ROOT/ws/demo"

mkdir -p "$ROOT/ws"
rm -rf "$DEST"

uv run --project "$ROOT/backend" python \
  "$SKILL_DIR/scripts/create_novel_project.py" \
  --project-root "$DEST" \
  --title "Demo Novel" \
  --language ko

test -f "$DEST/project.md"
test -f "$DEST/AGENTS.md"
test -d "$DEST/chapters"
test -d "$DEST/characters"

echo "smoke ok: $DEST"
