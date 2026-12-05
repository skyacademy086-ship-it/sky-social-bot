#!/usr/bin/env bash
# Poll every 10 min for ~5h20m, then re-dispatch this workflow so the chain never stops.
HB="${HB:-}"
for i in $(seq 1 32); do
  if python3 post_new_videos.py; then ok=1; else ok=0; fi
  git config user.name sky-bot; git config user.email bot@users.noreply.github.com
  git add state
  if ! git diff --cached --quiet; then
    git commit -qm "state"
    git pull -q --rebase || true
    git push -q || (sleep 5; git pull -q --rebase; git push -q) || true
  fi
  if [ -n "$HB" ]; then
    if [ "$ok" = 1 ]; then curl -fsS -m 10 --retry 3 "$HB" >/dev/null || true; else curl -fsS -m 10 --retry 3 "$HB/fail" >/dev/null || true; fi
  fi
  [ "$i" -lt 32 ] && sleep 600
done
gh workflow run post.yml --ref main
