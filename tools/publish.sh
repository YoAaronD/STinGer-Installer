#!/usr/bin/env bash
# Publish a fresh build (run by the nightly workflow after tools/build.sh):
#   - main: data/picks.csv, docs/ and flavors/ as rebuilt
#   - db branch: db.json.zip and full.json.zip
#   - YoAaronD/STinGer-ROMs: db.json.zip, when the ROM list itself changed
# Needs git push rights on this repo, and STINGER_ROMS_TOKEN (contents: write on STinGer-ROMs).
set -euo pipefail
cd "$(dirname "$0")/.."
msg="Nightly rebuild $(date -u +%Y-%m-%d)"

git add data/picks.csv docs flavors
git diff --cached --quiet || { git commit -q -m "$msg"; git push -q origin HEAD:main; }

rm -rf /tmp/stinger-db
git fetch -q --depth 1 origin db
git worktree add -q /tmp/stinger-db FETCH_HEAD
cp build/db/db.json.zip build/db/full.json.zip /tmp/stinger-db/
git -C /tmp/stinger-db add -A
git -C /tmp/stinger-db commit -q -m "$msg" && git -C /tmp/stinger-db push -q origin HEAD:db
git worktree remove --force /tmp/stinger-db

rm -rf /tmp/stinger-roms
git clone -q --depth 1 "https://x-access-token:${STINGER_ROMS_TOKEN}@github.com/YoAaronD/STinGer-ROMs" /tmp/stinger-roms
if python3 -I - /tmp/stinger-roms/db.json.zip build/db/roms.json.zip <<'PY'
import json, sys, zipfile
def files(p):
    z = zipfile.ZipFile(p); return json.loads(z.read(z.namelist()[0]))["files"]
sys.exit(0 if files(sys.argv[1]) != files(sys.argv[2]) else 1)
PY
then
  cp build/db/roms.json.zip /tmp/stinger-roms/db.json.zip
  git -C /tmp/stinger-roms add db.json.zip
  git -C /tmp/stinger-roms commit -q -m "$msg"
  git -C /tmp/stinger-roms push -q origin HEAD:main
  echo "ROM list published"
else
  echo "ROM list unchanged"
fi
