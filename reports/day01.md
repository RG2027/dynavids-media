# Day 01 AM — 2026-12-08 — What happens inside an AI video generator
- Research: Dynavids website repo `src/content.js` (STEPS, FEATURES, FORMATS, Free Trial), showcase topic "How Google Maps finds your fastest route".
- Video: 45.8 s, 7 scenes, Kokoro af_heart, -14.2 LUFS; 1080×1920 and 1080×1080 rendered and checked frame by frame.
- Experiment: baseline (reference point for all later slots).
- Buffer: Instagram, YouTube, LinkedIn scheduled for 11:00 IST (status: scheduled — not yet confirmed published).
- Issues: repo had to be made public by hand; releases blocked, so media lives in `media/`.

## Scheduled run check — 09:25 IST
- Started 09:20 IST → Day 1, AM slot. The setup session had already scheduled this slot, so per RUNBOOK step 0 no new posts were made.
- Buffer (org "My organization"): all three posts `scheduled`, `dueAt` 2026-12-08 11:00 IST, `error: null`. Not published yet, so no public URLs.
  - Instagram `6b17054b9c330c6ae01b861a` · YouTube `6b17054c35962ff45d511644` · LinkedIn `6b17054d824c41499175bbf8`
- Media re-checked: `vertical_9x16.mp4` 1080×1920 and `square_1x1.mp4` 1080×1080, 45.8 s, audio on both; raw.githubusercontent URLs return HTTP 200.
- Frame check: frame 0 shows only the logo bar; the hook headline fades in and is fully readable by ~0.2 s (frame 6). This render predates the frame-0 hook engine change (be1c44b, 08:31 IST), so it isn't defective, but all later slots must render with `hook_frame0` on. The cover is at 3.3 s and is unaffected.
- Analytics: no campaign posts have gone live yet. The pre-campaign baseline (pulled 09:00 IST, in `campaign/scoreboard.md`) is the comparison point. First 24 h checkpoint on the Day 2 AM run.
- Access gaps this run: `RG2027/app-dynavids` and `RG2027/web-app-dynavids` are not enabled for this scheduled task (HTTP 403). Only `RG2027/dynavids` and `RG2027/dynavids-media` are reachable, so backend/frontend changes can't be researched until those repos are added to the task.

## Next
- Confirm all three went live after 11:00 IST and record the URLs.
- PM slot (19:00): give IG and YT their own files and spoken CTAs (Send/Save vs Subscribe); aim for 20–35 s, not 46 s.

## Publish check — 11:20 IST
- **YouTube: published** 11:00 IST — https://www.youtube.com/shorts/gtNI3ut4DTk (title as sent: "What Happens Inside an AI Video Generator? (4 Steps) #shorts")
- **LinkedIn: published** 11:00 IST — https://www.linkedin.com/feed/update/urn:li:ugcPost:7535938834073739264
- **Instagram: failed.** Buffer error: "It looks like Buffer has lost the authorization to post to Facebook." The Instagram channel (@dynavidsapp) shows `isDisconnected: true`. Rahul has to reconnect it in Buffer; afterwards the failed post can be re-sent with Share now. Until then every Instagram post will fail.

## Instagram re-post — 11:36 IST
- Rahul reconnected Instagram in Buffer. It came back as a **new channel** `6b179e195ead0a865d53d1f7` (the old ID no longer exists); RUNBOOK.md updated.
- **Instagram: published** 11:36 IST (36 min after the 11:00 slot) — https://www.instagram.com/reel/DgrUgfVgSA9/ · Buffer post `6b179e3deec48920d0ee0abb`, same video, caption and cover as planned.
- Day 1 AM is now live on all three platforms. Instagram's 24 h checkpoint is measured from 11:36 IST.
