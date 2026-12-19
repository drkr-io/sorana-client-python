#!/usr/bin/env bash
# Regenerates src/sorana_client/_gen from the sorana.v1 proto at the engine
# revision named in ENGINE_COMMIT. Needs Go (for buf) and uv.
#
#   scripts/generate.sh                 # engine clone at ../sorana
#   ENGINE_GIT=/path/to/sorana/.git scripts/generate.sh
#
# To move to a newer engine revision, write its full commit hash (or, once
# the engine is tagged, the tag's commit) to ENGINE_COMMIT and rerun. While
# ENGINE_COMMIT says "pending", the stubs come from the engine checkout's
# working tree (../sorana/proto, or $ENGINE_DIR/proto) for a proto change
# not yet committed; replace it with the commit once it lands.
set -euo pipefail

cd "$(dirname "$0")/.."
commit="$(tr -d '[:space:]' < ENGINE_COMMIT)"
out=src/sorana_client/_gen

if [[ "$commit" == pending ]]; then
  input="${ENGINE_DIR:-../sorana}/proto"
  echo "generate: ENGINE_COMMIT is pending; using the working tree at $input" >&2
else
  input="${ENGINE_GIT:-../sorana/.git}#ref=${commit},subdir=proto"
fi

rm -rf "$out"
go run github.com/bufbuild/buf/cmd/buf@v1.76.0 generate "$input"

# protoc emits absolute imports of the proto package (sorana.v1); make them
# relative so the stubs live inside sorana_client.
uv run --no-project --quiet python - "$out" <<'EOF'
import pathlib
import sys

out = pathlib.Path(sys.argv[1])
for path in sorted(out.rglob("*.py*")):
    text = path.read_text()
    fixed = text.replace("from sorana.v1 import ", "from . import ")
    if fixed != text:
        path.write_text(fixed)
for pkg in (out, out / "sorana", out / "sorana" / "v1"):
    (pkg / "__init__.py").write_text("")
EOF
