#!/usr/bin/env bash
set -euo pipefail
# Reuse explicitly installed pinned Knolo tools; this script performs no publication.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN="${1:-$ROOT/node_modules/.bin}"
BIN="$(cd "$BIN" && pwd)"
work="$(mktemp -d "${TMPDIR:-/tmp}/cidr-pack.XXXXXX")"
echo "Fresh isolated demo: $work"
mkdir -p "$work/publisher/managed-skills" "$work/receiver/audit" "$work/export"
pub() { env -i PATH="$PATH" HOME="$work/publisher" "$@"; }
recv() { env -i PATH="$PATH" HOME="$work/receiver" "$@"; }
export PYTHONDONTWRITEBYTECODE=1
cd "$ROOT"
python3 -m unittest -v
# Verify the bundled image and portable receipt before making a fresh query.
recv "$BIN/knolo" receipt verify "$ROOT/image/receipt.json" --pack "$ROOT/image/skills.v5"
recv "$BIN/knolo" receipt cite "$ROOT/image/receipt.json" --pack "$ROOT/image/skills.v5"
pub "$BIN/knolo-box" init --config "$work/publisher/box.config.json" --root "$work/publisher" --skills "$ROOT/skills" --managed-skills "$work/publisher/managed-skills" --agent publisher
pub "$BIN/knolo-box" build --config "$work/publisher/box.config.json"
pub "$BIN/knolo-box" export --config "$work/publisher/box.config.json" --out "$work/export" --license Apache-2.0
cp "$work/publisher/.knolo/box/policy.json" "$work/export/"
pin="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["scopes"]["skills"]["sha256"])' "$work/publisher/.knolo/box/pins.json")"
recv "$BIN/knolo" mount add "sha256:$pin" --path "$work/export/skills.v5" --policy "$work/export/policy.json" --config "$work/receiver/knolo-mcp.json" --id skills --agent receiver --audit-dir "$work/receiver/audit"
python3 query_demo.py "$BIN/knolo-mcp" "$work/receiver/knolo-mcp.json" "$work/receiver" > "$work/query-demo.json"
receipt="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["receiptId"])' "$work/query-demo.json")"
recv "$BIN/knolo" receipt export "$receipt" --config "$work/receiver/knolo-mcp.json" --out "$work/receipt.json" --redact
recv "$BIN/knolo" receipt verify "$work/receipt.json" --pack "$work/export/skills.v5" > "$work/verify.json"
recv "$BIN/knolo" receipt cite "$work/receipt.json" --pack "$work/export/skills.v5" > "$work/cite.json"
cat "$work/verify.json" "$work/cite.json"
# Mutate a COPY of the image; verifier must refuse the original receipt against it.
python3 - "$work/export/skills.v5" "$work/tampered.v5" <<'PY'
from pathlib import Path
import sys
source=bytearray(Path(sys.argv[1]).read_bytes())
source[-1]^=1
Path(sys.argv[2]).write_bytes(source)
PY
if recv "$BIN/knolo" receipt verify "$work/receipt.json" --pack "$work/tampered.v5" > "$work/tamper-verify.log" 2>&1; then
  echo "ERROR: altered image was accepted"; exit 1
fi
echo "PASS: altered image rejected by receipt verifier"
echo "Proof results retained at: $work"
