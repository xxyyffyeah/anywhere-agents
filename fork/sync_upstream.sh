#!/usr/bin/env bash
# Merge upstream/main into this fork, reapply the overlay, and push.
# Any failure leaves main exactly as it was and pushes nothing.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
[ "$(git branch --show-current)" = main ] || { echo "sync: not on main" >&2; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "sync: working tree is not clean" >&2; exit 1; }
git fetch -q upstream main
git fetch -q origin main
git merge -q --ff-only origin/main
if git merge-base --is-ancestor upstream/main HEAD; then
  git push -q origin main
  echo "sync: already current with upstream $(git rev-parse --short upstream/main)"
  exit 0
fi
before=$(git rev-parse HEAD)
trap 'echo "sync: failed; restored $before, nothing pushed" >&2; git reset -q --hard "$before"' ERR
git merge -q --no-commit --no-ff -X theirs upstream/main
python3 fork/apply_overlay.py --files | xargs git checkout -q upstream/main --
python3 fork/apply_overlay.py
bash -n bootstrap/bootstrap.sh
git add -u
git commit -q -m "Merge upstream $(git rev-parse --short upstream/main) and reapply fork defaults"
trap - ERR
git push -q origin main
echo "sync: merged upstream $(git rev-parse --short upstream/main) and pushed"
