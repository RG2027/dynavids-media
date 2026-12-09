# Inputs — real Dynavids output only

- `verified/` — released output already public on dynavids.com (V1–V5) and the app's style-picker previews (V6, filtered to `styles/LIVE_STYLES.txt`). Safe to use as-is.
- `<ID>/` (e.g. `d2s1/`) — exports from the live Dynavids app for that slot, due **21:00 IST the day before** (see `campaign/sprint7/PLAN.md` §3.3):
  - `*.mp4` — 1080p export(s) **with narration**, 9:16 (+ `_1x1.mp4` where the plan says so)
  - `prompt.txt` — exact text typed (or the comment URL for "You asked" slots)
  - recordings (C1–C3): `screen.mp4`, no personal data visible
- No file → the slot is skipped, never faked.
