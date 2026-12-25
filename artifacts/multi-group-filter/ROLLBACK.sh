#!/bin/sh
set -eu
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
TARGET=${1:?usage: ROLLBACK.sh <copy-to-restore>}
cp "$SCRIPT_DIR/ORIGINAL_FILE" "$TARGET"
printf 'restored=%s\n' "$TARGET"
