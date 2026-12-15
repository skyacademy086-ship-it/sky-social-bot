#!/usr/bin/env bash
# Poll every 10 min for ~5h20m, then re-dispatch this workflow so the chain never stops.
HB="${HB:-}"
LOOPS="${LOOPS:-32}"; SLEEP="${SLEEP:-600}"
for i in $(seq 1 "$LOOPS"); do
  git pull -q --rebase || true
  if python3 post_new_videos.py; then ok=1; else ok=0; fi
  # SKY Academy Telangana YT -> SKY TGPSC Telegram (t.me/skytgpsc)
  CHANNEL_ID=UCNU-vKvz1fN9pcnlGs1Fg-w TELEGRAM_CHAT_ID=-1006050990509 CROSS_CHAT=-1002492710276 STATE=state/posted_tg.json ATT=attachments_tg.json SENT=state/sent_docs_tg.json python3 post_new_videos.py || true
  python3 post_reels.py || true
  python3 post_ca.py || true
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
  [ "$i" -lt "$LOOPS" ] && sleep "$SLEEP"
done
gh workflow run post.yml --ref main
