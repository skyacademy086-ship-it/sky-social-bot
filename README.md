# sky-social-bot
Every 10 minutes (GitHub Actions) checks the SKY Academy Telugu public YouTube RSS feed and posts each new public video
(thumbnail, title, link, "Watch now" button) to the SKY Academy Telugu Telegram channel via @skyadmin1_bot.
- Secret needed: `TELEGRAM_BOT_TOKEN` (repo Settings > Secrets > Actions). No YouTube key needed.
- State: `state/posted.json` (video ids already handled). Delete it to re-seed (first run posts nothing).
