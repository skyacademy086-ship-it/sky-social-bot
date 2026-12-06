# Daily current affairs (6 AM IST)
1. Research the previous day's news -> `data/<date>.json` (India 2-3 items, AP 1-3, TG 1-3; Tinglish bullets, gk, ex).
2. `python3 render.py data/<date>.json` -> out/<date>/1_india.jpg, 2_ap.jpg, 3_tg.jpg + short.mp4 (check for OVERFLOW lines).
3. `python3 yt_upload.py <date>` -> YouTube Short scheduled next day 00:30Z, writes manifest.json.
4. Commit data/ + out/<date>/*.jpg + manifest.json + state/posted.json and push. The poll loop's post_ca.py posts the Telegram album + Instagram carousel once post_at passes.
