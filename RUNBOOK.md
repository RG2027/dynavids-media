> **10–16 Dec 2026: follow `RUNBOOK-SPRINT7.md`.** The 11:00/19:00 slots and 09:20/17:20 runs below no longer apply.

# Daily runbook — Dynavids 30-day campaign

Source of truth for every scheduled run. The campaign brief is `CAMPAIGN.md`, the content strategy `STRATEGY.md` (both Rahul's own words) and the growth playbook `GROWTH.md`; this file is how they are carried out. When GROWTH.md and this file disagree on content, GROWTH.md wins.

## Fixed facts
- Campaign: Day 1 = 2026-12-08, Day 30 = 2027-01-06. Day N date = 2026-12-07 + N days. Two unique posts a day: **AM slot 11:00 IST** and **PM slot 19:00 IST** (`+05:30`) — 60 posts over 30 days. Each slot = one video published to all three platforms.
- Scheduled runs start ~09:20 IST (AM slot) and ~17:20 IST (PM slot), because rendering takes minutes. A run started before 14:00 IST handles the AM slot, otherwise the PM slot. Posts are created in Buffer with `mode: customScheduled`, `dueAt: <date>T11:00:00+05:30` (AM) or `<date>T19:00:00+05:30` (PM). A post whose slot time has already passed is **not** published late without saying so in the report.
- Folders: AM = `dayNN`, PM = `dayNN-pm` (in `days/`, `media/` and `reports/`). The two slots of a day must have different topics, pillars and looks; never repeat a topic from any earlier slot.
- Buffer org `6b16fac6baa41fcf238db3f3` ("My organization", free plan: max 10 scheduled posts, 3 channels).
  - Instagram `6b179e195ead0a865d53d1f7` (@dynavidsapp, business; reconnected 2026-12-08, old ID 6b16fb235ead0a865d491f77 is gone) — `metadata.instagram = {type: "reel", shouldShareToFeed: true, isAiGenerated: true}`
  - YouTube `6b16fb4c5ead0a865d49251b` (@Dynavids-App) — `metadata.youtube = {type: "short", title, categoryId: "28", privacy: "public", madeForKids: false, isAiGenerated: true}`
  - LinkedIn `6b16fb705ead0a865d492a7e` (Dynavids page) — square video
  - Always `schedulingType: "automatic"`; video asset `thumbnailOffset` = cover time in ms.
- Media host: files committed to `media/dayNN/` on `main` of `RG2027/dynavids-media` (public repo; releases API is blocked for sessions). Asset URL: `https://raw.githubusercontent.com/RG2027/dynavids-media/main/media/dayNN/<file>`. Push before creating Buffer posts.
- Product facts come **only** from `RG2027/dynavids` `src/content.js` (and the app repos for new shipped features). Never claim a feature that is not there. Free Trial = 150 one-time credits, 480p, up to 60 s, watermark.
- Brand: dark `#0a0e0c`, lime `#c8f25a`, Bricolage Grotesque + Geist (already in `pipeline/`).

## Each run
0. **Already done?** If `campaign/log.json` already has today's day **and this run's slot** with posts scheduled or sent in Buffer, do not make new ones: only verify status, collect analytics and update the log/report.
1. **Setup**: attach `RG2027/dynavids-media` (push) and `RG2027/dynavids`, `RG2027/app-dynavids`, `RG2027/web-app-dynavids` (read) with add_repo; shallow-clone. `pip install --break-system-packages kokoro-onnx soundfile`; download Kokoro to `~/models`:
   `https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx` and `.../voices-v1.0.bin`.
2. **Analytics first** (see GROWTH.md → Measurement): `mcp__Buffer__list_posts` (status sent/error, includeMetrics true) for the previous days; record status, public URLs and metrics in `campaign/log.json`. A post is "published" only if Buffer reports it sent **and** it has a public URL. Errors go in the report.
3. **Learn**: update `campaign/scoreboard.md`; decide this slot's experiment from what is winning or untested (GROWTH.md → Experiment loop). Every 7th day (Days 7, 14, 21, 28) write `reports/week-K.md` and adjust `campaign/plan.md`.
4. **Research** (web + repos): `git log` and diffs since the last run in all three repos (`app-dynavids` backend, `web-app-dynavids` frontend, `dynavids` website): new features, fixes, what Video Animation Studio, Reels Studio, Story Studio and automation can do now; current AI news and trending GitHub repos; what hooks/formats work in AI/tech Shorts. Cite sources in the daily report. Pick today's topic from `campaign/plan.md`, swapping it if research gives a better, non-repeated one (a newly shipped feature jumps the queue).
5. **Write** `days/dayNN/spec.json` (see day01 for the shape). Follow GROWTH.md: default 20–35 s, hook on frame 0, loopable ending, one `experiment`, and `platforms` overrides for ig / yt / li (at least different CTAs), one idea per scene, every claim checkable. Use `say` for captions and `speak` for TTS spelling (write Dynavids as "Dinah vids" in `speak`). Templates in `pipeline/engine.html`: prompt, steps, research, script, voice, formats, kinetic, code, flow, bars, outro. Make each day look different (new template, layout, motion or palette accent) while keeping the brand; never stock footage or copied material. Real Dynavids output (e.g. `RG2027/dynavids` `public/media/showcase/*.mp4`) can be shown inside a framed device: extract its frames with ffmpeg and draw them per frame, or overlay with ffmpeg.
   **Language**: set `lang` + `voice` in the spec. English `en-us`/`af_heart`; Hindi and Hinglish `lang: "hi"`, voices `hf_alpha`, `hf_beta`, `hm_omega`, `hm_psi`. For Hinglish put Devanagari in `speak` (English words transliterated) and Roman Hinglish in `say` for captions; for Hindi use Devanagari for both. Other Kokoro languages: es, fr-fr, pt-br, it, ja, cmn. Titles, captions, descriptions and hashtags follow the video's language and audience (Hindi/Hinglish: add Indian-audience hashtags; English: global).
6. **Render**: `python3 pipeline/render.py days/dayNN --preview`, look at the contact sheet of both formats (nothing cut off, overlapping or unreadable; 9:16 content clear of the bottom 300 px and right 120 px), fix, then full render. Check `render_report.json`: `ig_9x16.mp4` and `yt_9x16.mp4` 1080×1920, `li_1x1.mp4` 1080×1080, audio present, lengths as expected.
7. **Upload**: copy `ig_9x16.mp4`, `yt_9x16.mp4`, `li_1x1.mp4` and the `cover_*.jpg` files to `media/<slot folder>/`; commit them with the spec, timeline and any pipeline changes; push to `main` (`git -c push.negotiate=true push`).
8. **Schedule** in Buffer for the slot time (11:00 or 19:00 IST): Instagram (`ig_9x16.mp4`), YouTube (`yt_9x16.mp4`), LinkedIn (`li_1x1.mp4`), each with its own caption/title written to GROWTH.md → Platform cuts (Instagram max 5 hashtags; LinkedIn no external link; no `firstComment`, it needs a paid Buffer plan). Check `list_posts` first so nothing is doubled. If Buffer rejects the asset, fix and retry once; otherwise report the failure.
9. **Report**: `reports/dayNN.md` + `campaign/log.json` entry (fields below). Commit and push. Final message: day, slot, topic, scheduled/published status per platform, problems, one improvement for tomorrow.
10. **Never**: buy or fake engagement, publish a defective video, report scheduled as published, reuse a past topic unchanged, make misleading titles or thumbnails.

## Day 31 run (2027-01-07)
Collect final analytics for all 180 posts (60 videos × 3 platforms), write `reports/final.md` (totals per platform vs the 1M-view goal, best/worst videos, lessons), then disable this scheduled task (`update_trigger enabled:false`); if that tool is missing, say the task must be turned off by hand. Do not post anything.

## log.json entry
`{day, slot: "am"|"pm", date, experiment, topic, pillar, duration_s, hook, voice, template_list, release, posts:{instagram|youtube|linkedin:{buffer_id, status, url, metrics:{"24h"|"48h"|"7d": {views, reach, likes, comments, shares, saves, followers_gained, ...}}}}, errors:[], lessons:[], next:[]}`
