# Day 2 AM — 2026-12-09 — How an LLM picks the next word

**Status:** scheduled for 11:00 IST on Instagram, YouTube and LinkedIn (Buffer org "My organization"). Not yet published at the time of this report.

| Platform | Buffer ID | Status | File |
|---|---|---|---|
| Instagram Reel | 6b18d1fb9deff8d778e41db2 | scheduled 11:00 IST | media/day02/ig_9x16.mp4 (29.97 s, 1080×1920) |
| YouTube Short | 6b18d1f0ee4647a4ea552176 | scheduled 11:00 IST | media/day02/yt_9x16.mp4 (30.67 s, 1080×1920) |
| LinkedIn | 6b18d1fce1411cd087730376 | scheduled 11:00 IST | media/day02/li_1x1.mp4 (29.30 s, 1080×1080) |

## Analytics first (Day 1)
All six Day 1 posts are published (Buffer status sent, public URLs in `campaign/log.json`). Day 1 PM URLs: IG https://www.instagram.com/reel/DgsHXRVJyDK/ · YT https://www.youtube.com/shorts/bRwTxJGuvNE · LI https://www.linkedin.com/feed/update/urn:li:ugcPost:7536059646021644288
- Instagram (Supermetrics IGI): AM 20 views / 16 reach / skip rate 82.4% / avg watch 3 s; PM 16 views / 15 reach / skip 86.7% / 3 s. The frame-0 statement headline did not lower the skip rate.
- YouTube (Buffer; Supermetrics YT2 has no rows for Dec 8 yet): AM 21 views, 1 like; PM 17 views, 1 like.
- LinkedIn (Buffer + Supermetrics LIP): AM 6 impressions, 2 video views; PM 3 impressions, 1 view, ~8 s watched.
- Campaign totals: IG 36, YT 38, LI 3 video views. To reach 1M each, the remaining 57 slots need ~17.5k views per slot per platform. We are four orders of magnitude off; the hook (IG 3 s watch) is the first lever, distribution (LinkedIn page reach) the second.

## Experiment
- Variable: **hook style**. Variant: participation hook — "Guess the next word" with a blinking blank and probability bars already on screen at frame 0; ~30 s; the last line repeats the challenge so the loop restarts on the hook.
- Hypothesis: asking viewers to play along lowers IG skip rate below 82–87% and lifts avg watch above 3 s. Judge at the 48 h checkpoint (Day 3 PM / Day 4 AM run).

## Content
- Script: tokens → a probability for every token in the vocabulary → pick one, append, repeat → temperature reshapes the probabilities. Probabilities are labelled illustrative on screen and in captions; the temperature panel is computed from them (p^(1/T), renormalised: T=0.2 → 94/5/<1/<1 %, T=1.5 → 40/27/19/14 %).
- Look: new `next` and `temp` templates in `pipeline/engine.html`, second accent violet #8b7cf6 for non-winning bars; voice bf_emma (new). Different template set, palette accent and voice from both Day 1 videos.
- CTAs: IG "Send this to a friend and make them guess", YT "Subscribe for a new AI breakdown every day", LI "Comment the word you'd pick".
- LinkedIn copy claims Dynavids runs fact stages cooler than creative ones. Verified in `app-dynavids`: `services/stage_service.py` uses temperature 0.25 for research/evidence stages vs 0.45 otherwise; `source_extraction/common.py` 0.1; `story_studio/engine.py` 0.75.
- QA: contact sheets of both formats checked (nothing cut off, bottom 300 px and right 120 px clear), frame 0 shows the hook, no black frames, mean −18 dB / peak −1.5 dB, audio on all three.

## Research (repos)
- app-dynavids since Dec 6: stage-based visual engine with a measured quality loop, composition director + prompt-led Auto Mode, animated maths and 3D finance scenes, Opus styles, improved Hindi narration and stage continuity, motion models moved to Gemini 3.8 Flash.
- web-app-dynavids: visual style preview assets, content-first auto production, bulk resume for failed projects.
- dynavids (site): new spatial 3D website experience (CSS spatial walls).
- Candidates to jump the queue: "animated maths/3D finance scenes" and "prompt-led Auto Mode" (showcase slots).
- No web research was done this slot (time spent on the new template); topic follows `campaign/plan.md`.

## Problems
1. Buffer `upload_asset` refused for all three files: "This connector requires additional permissions. The user needs to reconnect it from connector settings." Worked around by attaching the public media URL directly in `create_post` (as on Day 1); Buffer accepted all three. Rahul reconnected the Buffer connector at ~09:40 IST; a test `upload_asset` then succeeded (status ready). Resolved.
2. Supermetrics YouTube (YT2) returned no per-video rows for Dec 8; Buffer numbers used instead.
3. `add_repo` tool not available in this session; all four repos were already attached and cloned (push access confirmed).

## Improvement for the next slot
Day 2 PM (Hinglish, AI tools for students): open on a visual reveal/question that moves in the first second rather than a static headline, use a Hindi voice and a template set not used yet (e.g. `flow` or `code`), and keep it ≤ 25 s.
