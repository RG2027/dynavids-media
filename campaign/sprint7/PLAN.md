# Dynavids — 7-Day Video Campaign (v2, execution-ready)
**Instagram Reels · YouTube Shorts · LinkedIn | Thu 10 Dec → Wed 16 Dec 2026 | 21 videos · 56 posts | publish 11:00 · 16:00 · 20:00 IST**

v2 replaces v1 (9 Dec, 12:30). Every claim below was checked on 9 Dec 2026 against the live site (dynavids.com, /pricing, /changelog v1.38.0), the code (`app-dynavids`, `web-app-dynavids`, `dynavids`), Buffer, and an actual test render. Where something could not be verified it is marked **UNVERIFIED** and the plan does not depend on it.

## Preflight result (9 Dec 2026, 16:10 IST) — supersedes the readiness rows below where they differ
- **D1-S1 Charger** and **D1-S3 Five real videos**: rendered, QC pass, manually reviewed → `awaiting_approval` (not pushed, not scheduled).
- **D1-S2 Pick a style**: **blocked**. The style-picker thumbnails are small layout cards that don't visibly match the style names; the "Guess the topic" alternative failed because the topic title is burned into the footage. Needs a screen recording of the live style picker or 12 real style renders.
- **D4-S3 Guess the topic**: **blocked** for the same reason (title burned in). **D7-S3** depends on D1-S2 votes.
- Deterministic gate: `campaign/sprint7/slots.json` + `pipeline/preflight.py` (exit 0 go / 2 skip / 3 hold). Render gate rejects footage outside `inputs/` and segment-length drift.
- Renderer defect found and fixed in preflight: clip scenes ran to the end of the source clip (scene 0 covered the whole video). Now trimmed per scene with a frame-count check.

## v2 verified facts (10 Dec 2026, from code + live site) — supersedes §1.3 for D2–D7
Sources: `app-dynavids/scripts/seed_pricing_plans.py`, `services/story_studio/presets.py`, `constants/visual_styles.py`, `dynavids/src/content.js`, dynavids.com/pricing.
- Auto Mode: topic or link → research, script, voiceover, scenes, final render in one run; picks category and look; up to 10 minutes. Manual Mode: review/edit research, script, scenes, previews before final render.
- Characters: 5,000+ ready-made (library = 5,535 incl. 95 rigged 3D models), 14 categories, every one editable; describe one and AI draws it; own voice + lip-sync in stories; 2D or 3D.
- Story Studio: story bible, casting, every line voiced with lip-sync, episode after episode; 2D or 3D sets (parks, forests, villages, beaches, homes, classrooms); props, weather, SFX. Episodes/mo: Free 1, Lite 4, Starter 15, Pro 50, Studio 150, Business 500.
- AI Reels: YouTube link or upload → strongest hooks/payoffs → vertical captioned clips; captions Bold pop / Clean / Karaoke; optional hook title; cricket moments (wickets, catches, run-outs, LBWs, sixes, fours).
- Styles: say "100+" only (code 125 / site 118 / pricing copy 24 disagree). Adaptive, Mixed, Custom looks. 16:9, 9:16, 1:1; up to 4K on Pro+; translator 17 languages (Starter+); one-click reframe.
- Brand Kit: logo, colors, fonts, tone, intro, outro, CTA applied to every video. Kits: Starter 1, Pro 3, Studio 10, Business 25.
- Prices (USD, billed monthly): Free $0 (150 one-time credits), Lite $12, Starter $29, Pro $69, Studio $149, Business $349. Credits/mo 300 / 1,000 / 3,000 / 8,000 / 20,000. Pro: 4K Max tier, premium ElevenLabs voices, priority queue, 2 parallel, 25 projects, 50 GB, kept 1 yr. Business: user-supplied list (= seed `included_features`).
- Competitors (list, USD, billed monthly, checked 10 Dec 2026, promos excluded): HeyGen Pro $49 (free plan yes), Synthesia Pro $89 (free plan yes), Vyond Starter $99 (no free plan). Never claim a competitor lacks a feature.
- Story Studio scenes in D2-S3/D5-S2/D6-S2/D7-S2 are drawn by the product's own runtime (`story_runtime.js`) with library presets; label them "Story Studio engine render", never "made in one click". Character tiles are `DynaStory.puppetSvg` renders of real library presets.

---

## 0. What changed from v1
| Area | v1 | v2 |
|---|---|---|
| Publish times | 09:00/13:00/19:30 (+LI 08:45/12:45) | **11:00 · 16:00 · 20:00 IST exactly**, all platforms |
| Real footage | Assumed several local clips were usable; some were dev/test renders | Only **verified released output** (5 website showcase clips + style previews from the app). Every other video waits for a real render from the live app; no render → no post |
| D1-B "same topic, 12 styles" | Style previews are different topics → claim was false | Reworded: "12 of the 118 styles" |
| D1-C prompts | Invented prompts for 2 clips | Only the topics the website itself gives each clip |
| D4-A "1 long video → 8 Reels" | Source was a 57-s video (not long) | Source is a real 5-minute Dynavids render; clip count 6 (Reels allows 1–10) |
| D4-B load balancer | Used an unreleased dev test render | New render from the live app |
| D5-A "40-page PDF" | Unverifiable number | Page count filled from the real PDF used |
| D2-C/D5-C "You asked" | Fallback topic presented as a viewer request | "You asked" only with a real comment; otherwise retitled "Typed live" |
| D7-B sprint results | Not a product demo | Replaced by **Standard vs High vs Max** quality comparison (pricing transparency + conversion) |
| D6-C charger | Day 6 | Moved to **Day 1 11:00** (only fully ready video; test-rendered) |
| Pricing | "$12/mo" | "from **$9/month billed yearly**" (live /pricing) |
| Pipeline | No support for real footage, no QC gate | Added (tested, commit `dc77291`) |
| Failure handling | Report only | Hold-and-notify gate; task disables itself on any failure |

---

## 1. Implementation audit (actual state, 9 Dec 14:40–15:30 IST)

### 1.1 Test results
| Test | Result |
|---|---|
| Buffer org/channels (`My organization`) | ✅ Instagram `6b179e195ead0a865d53d1f7` (@dynavidsapp, business, direct publish), YouTube `6b16fb4c5ead0a865d49251b`, LinkedIn page `6b16fb705ead0a865d492a7e` — all connected, unlocked, queues not paused |
| Buffer post history | ✅ 72 posts sent 9 Nov–9 Dec, 0 errors. Queue now: 0 scheduled / 0 drafts / 0 errors |
| Buffer media path (GitHub raw → `upload_asset`) | ✅ Test file `media/tests/clip-2026-12-09/ig_9x16.mp4` → asset `6b191d2c302c271bd2ef1ff1`, status **ready**, 1080×1920, 18.1 s, H.264/AAC |
| Renderer with real footage (new `clip` scenes) | ✅ 3 cuts rendered in 2 m 41 s; QC pass: 1080×1920 / 1080×1080, audio present, −15.1 LUFS, peak −1.4 dB. Frames checked visually (hook, 3D footage, captions, no overlap after one layout fix) |
| Sign-up URL with UTM | ✅ `app.dynavids.com/auth/register?utm_…` serves "Dynavids Studio" (SPA shell) |
| Sign-up attribution code | ✅ `web-app-dynavids/src/utils/growth.js` stores `utm_source/medium/campaign/content/term` + landing path at first visit and sends them with `POST /auth/register` (`attribution`); backend keeps them (`growth_service.ATTRIBUTION_KEYS`) |
| Dynavids API from automation | ❌ `api.dynavids.com` and `app.dynavids.com` unreachable from the cloud runner **and** from the desktop bridge (HTTP 000) → automation cannot generate Dynavids videos itself |
| Scheduled task | ⚠️ "Dynavids daily video campaign" `trig_011fxVQbamAi9RUx7udBy74d` is **disabled** (last run 09:20 today, succeeded). Now updated to this sprint (times + prompt) and left **disabled** until you switch it on |

### 1.2 Existing vs missing
| Capability | Status | Detail |
|---|---|---|
| Render 3 platform cuts from one spec | ✅ existing | `pipeline/render.py` + `engine.html`, Kokoro voices, word-timed captions, music, −14 LUFS mix |
| Real Dynavids footage in videos | ✅ **added today** | `clip` scene: `{"clip":{"src","start","dur","audio"}}`; portrait footage shown large (720×1280 in 9:16, 420×747 in 1:1); `audio:true` uses the render's own narration |
| Avoid double captions over footage | ✅ added | `nocap:true` per scene |
| Hard QC gate | ✅ added | resolution, audio present, length window, loudness −18…−10 LUFS, no clipping, `real_footage_required` → exits non-zero, writes `render_report.json.qc` |
| Generate Dynavids renders automatically | ❌ blocker | API unreachable from automation. **Real renders must be exported from the live app** and placed in `inputs/<ID>/` (§3.3) |
| Screen recordings of the Studio | ❌ blocker | Needed for 4 videos (Character Library, Scene remake, sign-up flow, style picker optional). Not possible from automation |
| Per-video conversion report | ⚠️ partial | Backend funnel (`GET /api/v1/growth/admin/funnel`) groups sign-ups only by `utm_source`. Patch in §7.2 adds campaign + content (per video) |
| LinkedIn first comment with link | ❌ plan limit | Buffer free plan: `firstComment` is paid → link goes in the post body only on conversion posts |
| Instagram per-video click tracking | ❌ platform limit | Caption links aren't clickable → bio link `utm_content=bio`; per-video attribution on IG via sign-up timing only |
| Showcase clips have audio | ⚠️ | Only `fastest-route.mp4` has sound; the others are silent website loops (narration stripped). Exports with narration preferred (§3.3) |
| Live pricing page | ⚠️ bug | Shows yearly-equivalent monthly prices (Lite $9) while text says "billed monthly"; `content.js` monthly price is $12. Copy below says "from $9/month billed yearly" |

### 1.3 Verified product facts (the only claims allowed)
| Claim | Source |
|---|---|
| Topic or sources (website URL, PDF, public GitHub repo, diagram) → research → script → AI voice → animated scenes → MP4 with captions | site FAQ/features |
| Auto mode (one pass) or full control (edit research, script, scenes, previews); videos up to **10 min** | site, v1.31, v1.32 |
| **Remake one scene**, rest untouched | changelog v1.31.0 |
| URL-to-video modes **Explain, Promote, Demo, Recap, Announce**; Demo tours your real site with cursor, zooms, callouts | v1.4.0, v1.23.0 |
| **118 visual styles** (28 free) incl. **91 film styles** (ink wash, ukiyo-e, stained glass, woodcut, risograph, pop art, 1920s newsreel, neon, thermal camera, LiDAR, oscilloscope, transit map, 80s cel anime…); Adaptive picks one | v1.37.0, v1.38.0, site |
| **17 languages**, native-script captions: EN, HI, Hinglish, ES, FR, DE, PT, IT, RU, AR, ZH, JA, KO, BN, MR, TA, TE | site; translator from **Starter** |
| Story Studio: talking characters, lip-sync, acting, episode memory; **Character Library 5,500+** characters, **95 animated 3D** characters | v1.19, v1.28 |
| Reels: from a video upload, **1–10 clips, 15–90 s each**, follows the speaker, highlights key words | v1.7.0, v1.18.0 (backend `MAX_CLIPS = 10`) |
| Maths: equations write themselves step by step, animated graphs, answer box | v1.35.0 |
| Realistic 3D incl. money scenes (coin jars, value tags e.g. ₹5 lakh) | v1.10, v1.36.0 |
| Explainer worlds for tech/system topics | v1.32.0 |
| Brand Kits: Starter 1, Pro 3, Studio 10 | /pricing |
| Formats 16:9 / 9:16 / 1:1; up to 720p Lite, 1080p Starter, **4K Pro** | /pricing |
| Credits shown before every step; failed steps refunded | site |
| Quality tiers per minute: **Standard 100, High 150, Max 250** credits (High/Max on Pro) | /pricing |
| **Free Trial: 150 one-time credits**, ≈1 min of video, 480p, ≤60 s, watermark, 1 project, 1 cartoon episode / 2 characters | /pricing |
| Lite **$9/mo billed yearly ($108/yr)**, 300 credits/mo, 720p, no watermark, ≤3 min, commercial use | /pricing |
| Sign-up: `https://app.dynavids.com/auth/register` | tested |

**Never claim:** prompt-led Auto Mode / composition director / stage engine (committed 8–9 Dec, not in changelog), Rive hosts (preview), API (Business only), any "viral"/"guaranteed" outcome, unpublished styles (`market_dark`, `market_light`), anything about competitors.

### 1.4 Verified real footage (released output only)
| ID | File (in `inputs/verified/`) | Topic (as labelled on dynavids.com) | Spec | Audio |
|---|---|---|---|---|
| V1 | `charger_1080x1920.mp4` | How your phone charger works · Realistic 3D | 16 s, 1080×1920 | none |
| V2 | `fastest-route.mp4` | How Google Maps finds your fastest route | 56.8 s, 720×1280 | ✅ |
| V3 | `r3d-story.mp4` | History · The rise of Rome | 10 s, 540×960 | none |
| V4 | `r3d-architecture.mp4` | Tech · Inside a web backend | 10 s, 540×960 | none |
| V5 | `r3d-finance.mp4` | Finance · Options, explained | 10 s, 540×960 | none |
| V6 | `styles/*.webp` (250 files) | Style-picker previews (static + motion), 270×338 | app assets | — |

Excluded (not verifiable as released output): `youtube_reference/test_renders/*` (dev engine, 8 Dec), `load_balancers_colour_1080x1920.mp4` and `cinema3d_tests/*` (pre-release tests), `video_v1_job…` (Nov 6, old engine), `materials/ads/*` (our own promo mock-ups).

---

## 2. Strategy

### 2.1 Positioning
**"Type one line. Watch it become a video."** Every post shows a real input and the real Dynavids output, then a reason to try (150 free credits). End card: *Ideas in. Stories in motion.*

### 2.2 Baseline and the 1M goal
- Baseline: 72 posts → ~2,950 views (≈41/post). IG average watch ≈3 s, 82–87 % skip; YT only ~20 % of views engaged. Best posts were concrete "typed X → got Y" demos, language and cost angles; worst were feature lists and the off-brand generic AI lessons.
- 1M combined views from 56 posts = ~17,900/post (≈430× today). Only reachable through 1–2 breakout Reels/Shorts. The plan maximises **distinct high-retention shots + fast doubling-down**, without guarantees.
- **Week targets:** 25,000 combined views (stretch 100,000), one post ≥10,000, +150 followers/subscribers combined, ≥30 UTM sign-ups.

### 2.3 Content mix (21 videos)
| Type | Videos |
|---|---|
| Feature demo | D2-S1 Demo mode, D2-S2 Maths, D3-S1 Character Library, D6-S2 Scene remake, D6-S3 Explainer world |
| Tutorial | D7-S1 First video with free credits, D5-S2 GitHub → video |
| Use case | D2-S3/D5-S3 Typed live, D3-S2 Hindi kids' story, D4-S2 Finance creators, D5-S1 HR training, D6-S1 Agencies |
| Problem → solution | D5-S1, D6-S2, D4-S1 |
| Comparison | D7-S2 Standard vs High vs Max, D3-S3 one video in 6 languages |
| Creative experiment / game | D1-S2 Pick a style, D4-S3 Guess the topic, D7-S3 You picked the style |
| Proof / conversion | D1-S1 Charger, D1-S3 5 real videos, D7-S1 |

### 2.4 Platform rules
| | Instagram Reel 9:16 | YouTube Short 9:16 | LinkedIn 1:1 |
|---|---|---|---|
| Posts/day | 3 (11:00, 16:00, 20:00) | 3 (11:00, 16:00, 20:00) | 2 (11:00, 16:00) |
| Length | 12–25 s | 15–30 s, loops | 25–45 s |
| Frame 0 | Real output + 3–6-word hook | Real output + question | Business statement + real output |
| Sound | VO or render narration + captions | same | muted-first: full captions |
| Optimise for | sends, saves, avg watch | viewed-vs-swiped, loops, subs | dwell, comments |
| CTA | "Send to…", "Save", link in bio | "Subscribe", link in description | comment question; link only on conversion posts |
| Text | ≤150 words, **≤5 hashtags** | title ≤60 chars + `#Shorts`; 3 hashtags in description | first person (Rahul), 120–220 words, 3 hashtags |
| Buffer metadata | `instagram:{type:"reel",shouldShareToFeed:true,isAiGenerated:true}` | `youtube:{type:"short",title,categoryId:"28",privacy:"public",madeForKids:false,isAiGenerated:true}` | native video |

### 2.5 Brand system
Near-black `#0a0e0c`, lime `#c8f25a` (pipeline palette), mint accent, Bricolage Grotesque + Geist (in `pipeline/fonts`), lowercase wordmark. Real footage always labelled **"Made with Dynavids · real output"** (kicker) and keeps the render's own "Made with Dynavids" badge. Original music only; no third-party clips, logos or trending audio.

### 2.6 UTM scheme (every link)
`https://app.dynavids.com/auth/register?utm_source={ig|yt|li}&utm_medium=social&utm_campaign=sprint7&utm_content={video id, e.g. d2s1}`
- Instagram bio link: `utm_source=ig&utm_content=bio` (captions aren't clickable).
- YouTube: link first line of description; channel links section uses `utm_content=channel`.
- LinkedIn: body link only on D2-S1, D5-S1, D7-S1, D7-S2 (`utm_source=li`); others none (reach penalty).

---

## 3. Operations

### 3.1 Four separate stages per slot
| Stage | Who / what | S1 (publish 11:00) | S2 (publish 16:00) | S3 (publish 20:00) |
|---|---|---|---|---|
| **1. Production (real render)** | Dynavids app — export the render(s) listed for the slot to `inputs/<ID>/` in `RG2027/dynavids-media` | by **21:00 the day before** | by 21:00 the day before | by 21:00 the day before |
| **2. Assembly + QC** | Scheduled task run: analytics → input gate → spec → render → QC gate | run **07:52** | run **12:52** | run **16:52** |
| **3. Review window** | Automated QC passed; posts sit scheduled in Buffer; push notification with preview links. Delete in Buffer to veto | 08:15 → 11:00 | 13:15 → 16:00 | 17:15 → 20:00 |
| **4. Publishing** | Buffer `customScheduled` at the exact time; verified (`sent` + public URL) by the next run | **11:00:00** | **16:00:00** | **20:00:00** |

Scheduled task cron: `CRON_TZ=Asia/Kolkata 52 7,12,16 * * *`. Old 09:20/17:20 runs and 11:00/19:00 slots are removed. Buffer never holds more than 3 posts at once (free cap 10).

### 3.2 Readiness board (as of 9 Dec 15:30)
| Slot | Video | Needs | Status |
|---|---|---|---|
| D1-S1 | Charger x-ray | V1 | ✅ ready (test-rendered) |
| D1-S2 | Pick a style | V6 | ✅ ready |
| D1-S3 | 5 real videos, comment the 6th | V1–V5 | ✅ ready |
| D2-S1 | Self-demo | R1 | ⏳ render due 10 Dec 21:00 |
| D2-S2 | Maths | R2 | ⏳ 10 Dec 21:00 |
| D2-S3 | Typed live #1 | R3 (topic from comments by 10 Dec 18:00, else fallback) | ⏳ 10 Dec 21:00 |
| D3-S1 | Character Library | C1 screen recording | ⏳ 11 Dec 21:00 |
| D3-S2 | Hindi story episode | R4 | ⏳ 11 Dec 21:00 |
| D3-S3 | One video, 6 languages | R5 (6 translations) | ⏳ 11 Dec 21:00 |
| D4-S1 | 5-min video → Reels | R6 + Reels run | ⏳ 12 Dec 21:00 |
| D4-S2 | ₹5,000 → ? (Hinglish 3D) | R7 | ⏳ 12 Dec 21:00 |
| D4-S3 | Guess the topic | V4 | ✅ ready |
| D5-S1 | PDF → training | R8 | ⏳ 13 Dec 21:00 |
| D5-S2 | GitHub repo → video | R9 | ⏳ 13 Dec 21:00 |
| D5-S3 | Typed live #2 (Hinglish) | R10 | ⏳ 13 Dec 21:00 |
| D6-S1 | 3 brands, 3 Brand Kits | R11 a/b/c | ⏳ 14 Dec 21:00 |
| D6-S2 | Remake one scene | C2 screen recording | ⏳ 14 Dec 21:00 |
| D6-S3 | Load balancer explainer world | R12 | ⏳ 14 Dec 21:00 |
| D7-S1 | 150 free credits → first video | C3 recording + its render | ⏳ 15 Dec 21:00 |
| D7-S2 | Standard vs High vs Max | R13 a/b/c | ⏳ 15 Dec 21:00 |
| D7-S3 | You picked the style | R14 (winning style from D1-S2 votes, closes 15 Dec 18:00) | ⏳ 15 Dec 21:00 |

### 3.3 Render & recording queue (exact settings)
Export **9:16 at 1080p** (and **1:1** where noted, via Reframe), **with narration audio**. Put files + a one-line `prompt.txt` (exact text typed) in `inputs/<ID>/`. Credit estimates use the published per-minute rates; the app shows the real cost before each step.
| ID | What to make in Dynavids | Settings | Est. credits |
|---|---|---|---|
| R1 | URL-to-video of `https://dynavids.com` | Mode **Demo**, Adaptive, English, ~45 s, 9:16 + 1:1 | ~75 |
| R2 | "Why compound interest snowballs" | Concept/maths explainer, Modern Dark, English, ~45 s | ~75 |
| R3 | Top genuine comment from D1-S3 (fallback: "How does Wi-Fi reach your phone?") | Auto, Adaptive, English, ~40 s | ~70 |
| R4 | Story Studio: "दादी का रोबोट जो चाय बनाना सीख रहा है" | Hindi, 2 characters (dadi, robot), 1 episode ~40 s | shown in app |
| R5 | One ~10-s line "This is how a rainbow forms" then **Translate** to JA, AR, ES, TA, HI (+ EN original) | Video translator (Starter+), native captions | shown in app |
| R6 | 5-minute Auto video "How the internet reaches your phone", then **Reels**: 6 clips, 30 s, follow speaker/highlight words | Auto up to 10 min; Reels 6 × 30 s | ~500 + Reels |
| R7 | "₹5,000 a month for 20 years at 12% — how much does it become?" | **Realistic 3D** finance, **Hinglish**, ~45 s | ~110 (High) |
| R8 | Upload a non-confidential multi-page PDF (fictional "Northwind Remote Work Policy") → training video | Explain, Corporate style, English, ~90 s, chapters | ~150 |
| R9 | GitHub `https://github.com/RG2027/dynavids-media` | Explain, Dark UI/Adaptive, English, ~45 s | ~75 |
| R10 | Top genuine comment from D2/D3 posts (fallback: "UPI payment 2 second mein kaise hota hai?") | Hinglish, Auto, ~40 s | ~70 |
| R11a/b/c | Promote mode for 3 fictional brands "Bean There" café, "Lift Lab" gym, "Ledgerly" SaaS, each with its own Brand Kit | Promote, ~15 s each, 1:1 + 9:16 | ~75 total |
| R12 | "What a load balancer does" | Auto (explainer world), English, ~40 s | ~70 |
| R13a/b/c | Same topic "How a rainbow forms" at **Standard, High, Max** | same script, 20 s each (Pro account) | ~35 + 50 + 85 |
| R14 | "How does a rainbow form?" in the D1-S2 winning style | ~30 s | ~50 |
| C1 | Screen recording: Story Studio → Character Library, scroll, add 6 characters to cast, preview a 3D character dancing | 1080p+, no personal data visible | — |
| C2 | Screen recording: open a finished project → circle one scene → Remake with instruction → new scene, others unchanged; credit cost visible | — | — |
| C3 | Screen recording: new account → wallet 150 credits → topic "Why do cats purr?" → Auto → progress → playback (real time, cut later) | free-trial account | 1 free video |

### 3.4 QC checklist (automated gate + what the run must look at)
1. **Inputs:** every required `inputs/<ID>/` file present, plays, length > 0, `prompt.txt` present → else **SKIP slot** (no post) + notify.
2. **Relevance:** the video shows real Dynavids output or the real Studio UI within 2 s; topic is Dynavids's value, not a general lesson.
3. **Claims:** every on-screen/spoken/caption claim appears in §1.3. Numbers (₹, credits, pages, counts) match the source.
4. **No fake demo:** no code-drawn app screens presented as the product; mock-ups are forbidden. Footage labelled "real output".
5. **Variety:** layout/template/colour accent differs from the previous 3 slots (log `template_list`).
6. **Render gate (`render.py`):** 1080×1920 / 1080×1080, audio present, length within spec, −18…−10 LUFS, peak ≤ −0.5 dB.
7. **Visual check:** contact sheet of 4 frames per cut: hook readable at frame 0, nothing cut off, captions not doubled over footage (use `nocap`), clip not over the headline.
8. **Copy:** spelling (incl. Devanagari), ≤5 IG hashtags, YT title ≤ 60 chars + `#Shorts`, UTM link opens the register page (WebFetch).
9. **Buffer:** assets `ready`; posts created with exact `dueAt`; `list_posts` shows exactly one scheduled post per channel for the slot.

### 3.5 Failure handling
| Failure | Action |
|---|---|
| Input missing / not verifiable | Skip slot (nothing scheduled), write `reports/s7-<ID>.md`, push notification "SKIPPED <ID>: <reason>". Task keeps running for other slots |
| Render error, QC fail, claim not verifiable, Buffer upload/create error, previous post in `error` or not `sent` 30 min after its time | **Stop.** Delete any post this run created; write `campaign/HOLD.json` `{id, stage, error, time, files}`; commit logs + render_report; **disable the scheduled task** (`update_trigger enabled:false`); push notification "HOLD <ID> <stage>: <error>" |
| `campaign/HOLD.json` exists at run start | Do nothing except notify; you resume by deleting HOLD.json and switching the task back on |
Logs are never deleted: `reports/`, `campaign/log.json`, `days/<ID>/render_report.json` are committed every run.

### 3.6 Tracking and 24-hour optimisation
- **Per post at 24 h / 72 h / 7 d** (`campaign/log.json`): views, reach, impressions, avg watch & total watch time, IG skip rate / YT engaged views, likes, comments, shares, sends, saves, followers/subscribers gained, profile visits, link clicks. Sources: Buffer `list_posts includeMetrics`, Supermetrics IGI / YT2 / LIP.
- **Conversions:** sign-ups, verified, paid by `utm_source` × `utm_content` from `GET /api/v1/growth/admin/funnel` (after the §7.2 patch); entered daily into `campaign/scoreboard.md`.
- **Rules applied every run (before producing):**
  - Post ≥ 5× median views or IG avg watch ≥ 8 s or YT engaged ≥ 60 % → **double down**: its format replaces the next S3 slot with a new topic (input permitting).
  - Post < 0.5× median at 24 h → its hook style is not reused this week.
  - Hindi/Hinglish vs English: compare per-platform medians after Day 4; shift S3 language accordingly.
  - Comments asking for a topic → queue as R-render for the next "Typed live" slot.
- **Day 7 report** `reports/sprint7.md`: totals vs targets, top/bottom 5, conversion per video, 3 decisions for week 2.

### 3.7 Manual boosts (optional, 5 min/day)
Reply to comments in the first hour; reshare LinkedIn posts from your personal profile (company pages get little reach); pin the YouTube comment.

---

## 4. Calendar
Slots: **S1 11:00 · S2 16:00 · S3 20:00 IST**. LinkedIn takes S1 and S2. UTM `utm_content` = lowercase ID (e.g. `d1s1`). "VO" = Kokoro voice line; "render audio" = the Dynavids export's own narration.

### DAY 1 — Thu 10 Dec · "Proof: real outputs" (all inputs ready)

#### D1-S1 · What's inside your phone charger? — ✅ READY
IG/YT/LI · 11:00 · F6 satisfying + proof · EN · voice bf_emma · 18 s (LI 18 s) · Input V1
- **Concept:** a real Dynavids Realistic 3D render as the hero: the charger, current flowing, x-ray transformer/voltage view, battery to 100 %. Headline asks the curiosity question; the end says one typed line made it.
- **Why:** everyone owns a charger; exploded/x-ray views hold attention and loop; proves output quality in the first second.
- **Promotes:** Realistic 3D, "one line → finished video", 150 free credits.

| t | On screen | Audio |
|---|---|---|
| 0–6.3 s | Kicker "MADE WITH DYNAVIDS · REAL OUTPUT"; head **"What's inside your charger?"**; real render from 1.2 s | VO "What's inside your phone charger?" (no captions; head shows it) |
| 6.3–14.7 s | Head **"X-ray view. Zero editing."**; render continues (transformer, current, 100 %) | music; render's burned captions |
| 14.7–18 s | Outro: dynavids.com · "Type a topic. Get the video." · "150 free credits to start" | IG VO "One typed line made this. Your first video is free." · YT "…Subscribe, then make yours free." · LI "…What would you x-ray first?" |

- **Instagram:** hook **What's inside your charger? 🔌** · caption: "Real Dynavids output: one typed line → this Realistic 3D explainer. Watch it twice, you'll spot new parts 👀 Your first video is free (150 credits) 👉 link in bio. 📩 Send this to the friend who still uses a 5 W charger." · `#howitworks #3danimation #explainervideo #aivideo #dynavids`
- **YouTube:** title `What's inside your phone charger? 🔌 #Shorts` · description: "{UTM d1s1}\nThis Realistic 3D explainer was made by Dynavids from one typed line. Start free with 150 credits.\n#howitworks #3danimation #aivideo" · pinned: "What should Dynavids x-ray next? 👇"
- **LinkedIn:** "Most explainer videos stop at slides. This one is a Realistic 3D x-ray of a phone charger, produced by Dynavids from a single sentence: research, script, voice and every 3D scene. Teams building product or training content: which object in your business would you x-ray first? #ProductMarketing #EdTech #AIVideo"
- **Thumbnail/cover:** frame at 0.5 s (charger + headline); YT cover text **"INSIDE?"**.
- **Spec:** `media/tests/clip-2026-12-09/spec.json` (tested); copy to `days/s7-d1s1/`, source `inputs/verified/charger_1080x1920.mp4`.

#### D1-S2 · Pick a number. That's your video's style. — ✅ READY
IG/YT/LI · 16:00 · F2 game · EN · voice af_heart · 18 s (LI 28 s) · Input V6
- **Concept:** a 3×4 grid of 12 real style previews from the Dynavids style picker (motion versions: ink wash, ukiyo-e, newsreel, neon, thermal camera, transit map, stained glass, woodcut, risograph, pop art, 80s cel anime, Realistic 3D). Each tile lights up with its number; viewers comment a number; the winner gets a full video on Day 7 (D7-S3).
- **Claim check:** "12 of the 118 styles"; never "same topic". Only styles in the live style list.
- **Build:** tiles at native 270×338 (no upscaling beyond 1.15×); new engine template `grid` (pipeline change in run).

| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | Full grid pulsing; **"Pick a number 1–12"** | VO "Pick a number. One to twelve." |
| 1.5–13 s | Each tile highlights ~0.9 s with number + style name | VO names them fast: "Ink wash. Ukiyo-e. Newsreel. Neon…" |
| 13–16 s | "12 of 118 styles in Dynavids · or let Adaptive pick" | VO "Dynavids has a hundred and eighteen, or let Adaptive pick." |
| 16–18 s | "Comment your number 👇 we'll make the winner (Wed)" | VO "Comment your number. We'll make the winner." |

- **Instagram:** **Pick a number 1–12 👇** · "12 of the 118 visual styles in Dynavids, from ink wash to 80s anime. Comment your number: the most-picked style gets a full Dynavids video on Wednesday. 💾 Save this for your next video's look. Free to try 👉 link in bio" · `#animation #visualstyle #motiondesign #aivideo #dynavids`
- **YouTube:** `Pick a number. That's your video's style. #Shorts` · "{UTM d1s2}\n12 of the 118 styles in Dynavids. Comment your number — the winner gets a full video here on Wednesday.\n#animation #aivideo #shorts" · pinned "Which number? 👇 Voting closes Tue 6 PM IST."
- **LinkedIn (28 s, grouped by family: Clean, Bold, Film, Instruments):** "Same tool, 118 visual identities. This week Dynavids added 91 film styles — ink wash, 1920s newsreel, transit map, thermal camera and more — so a brand doesn't have to look like everyone else's AI video. Here are 12. Which number fits your brand: clean, or bold? #BrandDesign #ContentMarketing #AIVideo"
- **Cover:** grid with centre tile glowing, text **"PICK ONE"**.

#### D1-S3 · 5 topics. 5 real Dynavids videos. Comment the 6th. — ✅ READY
IG/YT · 20:00 · F3 comment engine launch · EN · voice am_michael · 20 s · Inputs V1–V5
- **Concept:** five real outputs, each with its topic label exactly as on dynavids.com: "How Google Maps finds your fastest route", "How your phone charger works", "The rise of Rome", "Inside a web backend", "Options, explained". Then: comment any topic; the best genuine requests become "Typed live" videos (D2-S3, D5-S3).

| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | V2 mid-animation; **"Type a topic. Get this."** | VO "Type a topic. Get a video like this." |
| 1.5–15 s | 5 cuts × ~2.7 s, topic chip on each | music; VO "Maps. Chargers. Rome. Backends. Options." |
| 15–20 s | Comment bubble "Your topic? 👇" + "Best ones get made this week" | VO "Comment your topic. The best ones get made this week." |

- **Instagram:** **Comment a topic. We'll make it.** · "Five topics, five real videos, all made by Dynavids. Your turn: comment any topic 👇 the best requests become videos this week. 📩 Send to a friend with a weird question." · `#explainervideo #learnwithreels #curiosity #aivideo #dynavids`
- **YouTube:** `Comment a topic. We'll make the video 👇 #Shorts` · "{UTM d1s3}\nAll five clips are real Dynavids videos. Comment a topic — best requests get made this week.\n#aivideo #explainer #shorts" · pinned "Reply with your topic 👇"
- **Cover:** five-tile strip, text **"YOU ASK. WE MAKE."**

### DAY 2 — Fri 11 Dec · "Feature proof"

#### D2-S1 · We pasted our own website into Dynavids
IG/YT/LI · 11:00 · F5 before→after · EN · am_michael · 22 s (LI 35 s) · Input R1 (9:16 + 1:1, render audio) · **conversion post (LI link)**
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | R1 playing; **"This demo made itself."** | VO line |
| 1.5–4 s | Real URL field from R1's project (or recording) with `dynavids.com` + mode chips; Demo highlighted | VO "We pasted our own website and picked Demo." |
| 4–17 s | R1 excerpt: real site tour, cursor, zooms, callouts | render audio (nocap) |
| 17–22 s | Counter "Screen recordings 0 · Editors 0 · Links 1" + outro | VO "One link. Paste yours." |
- **IG:** **This demo made itself 🤯** · "We pasted dynavids.com into Dynavids and chose Demo. It toured the real site, zoomed into the buttons, wrote the script and voiced it. Got a product page? Try yours — 150 free credits 👉 link in bio. 📩 Send to whoever screen-records your demos." · `#productdemo #saasmarketing #startupindia #aivideo #dynavids`
- **YT:** `This product demo made itself 🤯 #Shorts` · "{UTM d2s1}\nURL-to-video in Demo mode: Dynavids toured dynavids.com and built this walkthrough on its own.\n#productdemo #saas #aivideo" · pinned "Drop your site 👇"
- **LI:** "Every SaaS founder pays the demo-video tax: recordings, retakes, an editor. I tested our product on ourselves: pasted dynavids.com into Dynavids, chose Demo, and got a guided tour of the real site with cursor clicks, zooms, callouts and a voice-over. Same link also works as Explain, Promote, Recap or Announce. Which page of your product would you want explained in 30 seconds? Try it: {UTM li d2s1} #ProductMarketing #SaaS #AIVideo"
- **Cover:** browser + lime cursor, **"DEMO MADE ITSELF"**.

#### D2-S2 · This maths lesson animates itself
IG/YT/LI · 16:00 · F6 + teacher POV · EN · bf_emma · 20 s (LI 35 s) · Input R2
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | R2: equation mid-write; **"My maths lesson animates itself"** | VO "POV: your maths lesson animates itself." |
| 1.5–3.5 s | `prompt.txt` text typed in a prompt card (exact text) | VO "One line." |
| 3.5–16 s | R2 excerpt: step-by-step equations, curve draws, dot runs, answer box | render audio |
| 16–20 s | Outro "Teachers: start free" | IG "Send this to your favourite teacher." · YT "Subscribe for more." |
- **IG:** **This maths lesson animates itself ✏️** · "Typed: 'Why compound interest snowballs'. Dynavids wrote it, voiced it, and every equation writes itself as it's explained. 📩 Send to a teacher. First video free 👉 link in bio" · `#mathsteacher #edtech #studygram #aivideo #dynavids`
- **YT:** `This maths lesson animates itself ✏️ #Shorts` · "{UTM d2s2}\nEquations that write themselves, graphs that draw in sync — made by Dynavids from one line.\n#maths #edtech #shorts" · pinned "Next topic to animate? 👇"
- **LI:** "The slowest part of teaching maths online is animating one equation. Dynavids now typesets equations step by step as the narrator explains them; graphs draw in sync, a point travels the curve, the answer gets boxed. This came from one line. L&D and course builders: which concept do your learners always get stuck on? #EdTech #LearningAndDevelopment #AIVideo"
- **Cover:** chalk equation + lime box, **"IT ANIMATES ITSELF"**.

#### D2-S3 · Typed live #1 (or "You asked #1" with a real comment)
IG/YT · 20:00 · F3 · EN · am_michael · 20 s · Input R3
- Title uses **"You asked"** + @handle only if R3 came from a genuine public comment (store comment URL in `prompt.txt`); else **"Typed live: How does Wi-Fi reach your phone?"**.
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | Comment bubble (real, screenshot) or prompt card over R3's best frame | VO question |
| 1.5–17 s | R3 best 15 s | render audio |
| 17–20 s | "Comment the next one 👇" | VO |
- **IG:** "@{handle} asked: '{topic}' — so we typed it into Dynavids 👆 Comment yours for next week 👇 Free 👉 link in bio" · `#explainervideo #youasked #learnsomethingnew #aivideo #dynavids`
- **YT:** `You asked: {topic} 👀 #Shorts` / `Typed live: {topic} #Shorts` · "{UTM d2s3}\nMade by Dynavids from one line. #explainer #aivideo #shorts"
- **Cover:** bubble + frame, **"YOU ASKED #1"** / **"TYPED LIVE"**.

### DAY 3 — Sat 12 Dec · "Stories & languages"

#### D3-S1 · 5,500 characters. Which one are you?
IG/YT/LI · 11:00 · F2/F4 · EN · af_heart · 18 s (LI 30 s) · Input C1 (screen recording) + R4 excerpt for the acting shot
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | C1: a 3D character dancing; **"Which one are you?"** | VO |
| 1.5–10 s | C1: Character Library scroll, 6 characters added to cast (emoji labels) | VO "Five and a half thousand characters. Pick your cast in a click." |
| 10–16 s | R4 excerpt: characters talking with lip-sync | render audio |
| 16–18 s | "Comment your emoji 👇" | VO |
- **IG:** **Which one are you? 👇** · "5,500+ ready-made characters in Dynavids Story Studio, plus 95 animated 3D ones that walk, wave and dance. Comment your emoji and tag the friend who's obviously the 🏴‍☠️. Make a cartoon free 👉 link in bio" · `#cartoon #3danimation #storytelling #kidscontent #dynavids`
- **YT:** `Which one are you? 5,500 characters 👀 #Shorts` · "{UTM d3s1}\nPick a cast from 5,500+ characters and 95 animated 3D models in Dynavids Story Studio.\n#cartoon #animation #shorts"
- **LI:** "Role-play is the most effective training format and the most expensive to film. In Dynavids Story Studio you cast a scene from 5,500+ ready-made characters, give each a voice, and they act out the script with lip-sync. Which scenario would your team rather watch than read: a customer call, a safety drill, day one? #LearningAndDevelopment #Training #AIVideo"
- **Cover:** row of characters, one spotlit, **"WHICH ONE ARE YOU?"**

#### D3-S2 · दादी का रोबोट (one line → a Hindi cartoon episode)
IG/YT/LI · 16:00 · F1 · Hindi · voice hm_psi · 25 s (LI 40 s, English captions) · Input R4
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | R4: robot spilling chai; **"एक लाइन लिखी… पूरा एपिसोड बना"** | VO Hindi |
| 1.5–4 s | Prompt card in Devanagari (exact `prompt.txt`) | typing SFX |
| 4–21 s | R4 excerpt, Hindi dialogue + lip-sync | render audio |
| 21–25 s | "हिंदी में आवाज़ · lip-sync · 150 free credits" | VO "आपकी कहानी क्या होगी? कमेंट करो।" |
- **IG:** **दादी का रोबोट ☕🤖** · "एक लाइन लिखी — Dynavids Story Studio ने पूरा एपिसोड बना दिया, हिंदी आवाज़ और lip-sync के साथ 😄 आपकी कहानी क्या है? कमेंट करो 👇 पहला वीडियो फ्री 👉 link in bio" · `#hindicartoon #kahani #animation #desifamily #dynavids`
- **YT:** `दादी का रोबोट चाय बनाना सीख रहा है ☕🤖 #Shorts` · "{UTM d3s2}\nDynavids Story Studio ने एक लाइन से बनाया — हिंदी आवाज़, lip-sync, किरदार।\n#hindicartoon #kahani #shorts"
- **LI:** "Vernacular is where India's next viewers are, and animated Hindi content is still slow to make. This episode came from one Hindi sentence: Dynavids Story Studio wrote it, cast it, voiced it in Hindi and synced the lips. Brands and edtechs going regional: what's stopping you from doing more in Hindi? #Vernacular #Bharat #AIVideo"
- **Cover:** robot + kettle, Devanagari **"दादी का रोबोट"**.

#### D3-S3 · One video. Six languages. Guess them.
IG/YT · 20:00 · F2 comparison game · multi · 20 s · Input R5
- Six rounds of the same real clip (JA, AR, ES, TA, HI, EN), 0.6-s "?" before each reveal; ends "One video → 17 languages".
- **IG:** **Guess all 6 languages 🎧** · "One Dynavids video, translated 6 times with captions in each script. Score /6 in the comments 👇 Dynavids speaks 17 languages 👉 link in bio. 📩 Send to your most multilingual friend." · `#languages #polyglot #guessthelanguage #aivideo #dynavids`
- **YT:** `Guess the language: 6 rounds 🎧 #Shorts` · "{UTM d3s3}\nOne Dynavids video in 6 of its 17 languages.\n#languages #polyglot #shorts" · pinned "Score /6? 👇"
- **Cover:** six script bubbles (あ ع ñ த हि A), **"GUESS ALL 6"**.

### DAY 4 — Sun 13 Dec · "Turn what you have into video"

#### D4-S1 · One 5-minute video → 6 Reels, automatically
IG/YT/LI · 11:00 · F5 · EN · bf_emma · 22 s (LI 40 s) · Input R6 (5-min render + its 6 Reels clips)
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | 6 phones in a fan playing the 6 real clips; **"1 video → 6 Reels"** | VO |
| 1.5–5 s | R6's 5-min timeline splitting into 6 chapters | VO "We made one five-minute Dynavids video, then gave it to Reels." |
| 5–16 s | Side-by-side: 16:9 source → 9:16 clip with highlighted key words | VO "It picked the strongest moments, reframed them and captioned every word." |
| 16–22 s | 6 covers laid out Mon–Sat | VO "Six Reels. Zero editing." |
- **IG:** **1 video → 6 Reels 🤯** · "Made one 5-minute video in Dynavids, then Reels cut it into 6 vertical clips: reframed, captioned, key words highlighted. That's your week of posts 📅 💾 Save for your next webinar or podcast. Free 👉 link in bio" · `#contentrepurposing #reelsstrategy #creatortools #aivideo #dynavids`
- **YT:** `1 long video → 6 Shorts, automatically #Shorts` · "{UTM d4s1}\nDynavids Reels: 1–10 clips from any video, reframed and captioned.\n#contentcreator #shorts #aivideo"
- **LI:** "Most teams record a long webinar, post it once and never touch it again. We made one 5-minute Dynavids video and ran it through Dynavids Reels: six vertical clips, each reframed, captioned, with key words highlighted. Six posts, no editor. How many hours of recorded content is your team sitting on? #ContentStrategy #B2BMarketing #VideoMarketing"
- **Cover:** fan of 6 phones, **"1 → 6"**.

#### D4-S2 · ₹5,000 har mahine… 20 saal baad?
IG/YT/LI · 16:00 · F1 · Hinglish · hm_psi · 20 s (LI 35 s) · Input R7 · **disclaimer required**
- Maths check: ₹5,000/month × 240 months at 12 % p.a. compounded monthly ≈ **₹49.96 lakh** (invested ₹12 lakh). Use the render's own numbers; if they differ, QC fails. On screen: "*illustration, not financial advice*".
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | R7 coin pillar + tag; **"₹5,000/month → ?"** | VO "Paanch hazaar mahine ka… bees saal baad kitna?" |
| 1.5–4 s | Prompt card (exact) | VO "Dynavids mein bas ek line likhi." |
| 4–16 s | R7 excerpt (jars, pillar, celebration) | render audio |
| 16–20 s | "Finance creators: ek line, poora 3D video" | IG "Us dost ko bhejo jo SIP next month se shuru karega." |
- **IG:** **₹5,000/month × 20 saal = ? 🤑** · "Ek line likhi, Dynavids ne poora Realistic 3D money video bana diya 💰 (illustration, not financial advice). Finance creator ho? Pehla video free 👉 link in bio" · `#personalfinance #sip #financecreator #moneytips #dynavids`
- **YT:** `₹5,000 har mahine, 20 saal baad? 💰 #Shorts` · "{UTM d4s2}\nRealistic 3D money scene by Dynavids from one line. Illustration only, not financial advice.\n#sip #personalfinance #shorts"
- **LI:** "Finance content in India works in rupees, in Hindi, and visually. Here's a Realistic 3D money scene Dynavids built from one line: jars fill with coins to the amount spoken, invested vs outcome at true scale, ₹ value tags, Hinglish narration. Fintech and advisory content teams: English, Hindi or Hinglish for your audience? #Fintech #ContentMarketing #AIVideo"
- **Cover:** coin tower, **"₹50 LAKH?"**.

#### D4-S3 · Guess the topic — ✅ READY
IG/YT · 20:00 · F2 · EN · af_heart · 15 s · Input V4 (labelled on dynavids.com "Tech · Inside a web backend")
- 6 s of V4 with label hidden; options **A "Inside a web backend" · B "How a smart home works" · C "How a data centre is cooled"**; 3-2-1; reveal A (lime); "One topic → this. Dynavids."
- **IG:** **Guess the topic 🤔** · "A real Realistic 3D video made by Dynavids. A, B or C? Answer at the end 👀 Make yours free 👉 link in bio" · `#guessthat #3danimation #backend #aivideo #dynavids`
- **YT:** `Guess what this 3D video explains 🤔 #Shorts` · "{UTM d4s3}\nReal Dynavids output. Comment A, B or C before the reveal!\n#3danimation #quiz #shorts"
- **Cover:** blurred label + **"A? B? C?"**.

### DAY 5 — Mon 14 Dec · "Dynavids for work"

#### D5-S1 · HR sent a {N}-page PDF. Nobody read it.
IG/YT/LI · 11:00 · F4/F5 · EN · bf_emma · 22 s (LI 40 s) · Input R8 (+ the source PDF for page count) · **conversion post (LI link)**
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | PDF stack drops (render of the real PDF's first pages); **"Nobody read the policy."** | VO "HR sent a {N}-page PDF. Nobody read it." |
| 1.5–5 s | "Seen ✓", "Will read later" gags (kinetic text) | music |
| 5–8 s | PDF dropped into Dynavids sources (frame from R8 project or recording) | VO "So we gave it to Dynavids." |
| 8–18 s | R8 excerpt: chapters, icons drawing themselves, key rule highlighted | render audio |
| 18–22 s | "{N} pages → 90 seconds" | IG "Tag your HR team." |
- Company is fictional (label "fictional company" on screen).
- **IG:** **Nobody read the policy 💀** · "{N} pages, 0 readers. We dropped the PDF into Dynavids and got a 90-second training video. Tag your HR team 👇 First video free 👉 link in bio" · `#hrlife #corporatetraining #officehumor #worklife #dynavids`
- **YT:** `Nobody reads the HR policy. So we made it a video. #Shorts` · "{UTM d5s1}\nPDF → animated training video with chapters and voice-over, by Dynavids. Company shown is fictional.\n#hr #training #shorts"
- **LI:** "HR and L&D leaders: what share of your policy PDFs is actually read? We took a {N}-page remote-work policy (fictional company), dropped it into Dynavids, and got a 90-second animated training video with chapters, key rules highlighted and a clear voice-over. On Starter and up it can be translated into 17 languages. Would your people watch 90 seconds where they'd skip {N} pages? Try it: {UTM li d5s1} #HR #LearningAndDevelopment #EmployeeExperience"
- **Cover:** "{N} PAGES" stamp → phone, **"PDF → VIDEO"**.

#### D5-S2 · We pasted a GitHub link. It made this video.
IG/YT/LI · 16:00 · F5 tutorial · EN · am_michael · 20 s (LI 35 s) · Input R9
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | R9: repo facts card animating; **"This repo runs our marketing"** | VO |
| 1.5–4 s | Source field with the repo URL (frame from R9 project) | VO "So we asked Dynavids to explain it." |
| 4–16 s | R9 excerpt (real repo facts: language, licence, structure) | render audio |
| 16–20 s | "Your repo → launch video" | VO "Got a repo? Paste the link." |
- **IG:** **This repo runs our marketing 🤖** · "Our social posts are planned and rendered from a public GitHub repo. We pasted the link into Dynavids and it explained itself 😄 Maintainers: README → launch video. Free 👉 link in bio" · `#github #opensource #developers #buildinpublic #dynavids`
- **YT:** `We pasted a GitHub link. It made this video. #Shorts` · "{UTM d5s2}\nDynavids turned github.com/RG2027/dynavids-media into an explainer with the repo's real facts on screen.\n#github #opensource #shorts" · pinned "Drop your repo 👇"
- **LI:** "Our social media runs from a GitHub repo that plans, renders, schedules and logs every video. I pasted that repo into Dynavids and asked it to explain itself: real facts from GitHub on screen, the pipeline drawn, narrated — no slides. Open-source maintainers: which repo deserves a 60-second explainer? #BuildInPublic #OpenSource #DeveloperTools"
- **Cover:** repo card + play, **"REPO → VIDEO"**.

#### D5-S3 · Typed live #2 / Aapne poocha #2 (Hinglish)
IG/YT · 20:00 · F3 · Hinglish · hm_psi · 20 s · Input R10 — same rules as D2-S3 (real comment → "Aapne poocha", else "Typed live").
- **IG:** "@{handle} ne poocha, Dynavids ne bana diya 👆 Agla topic comment karo 👇 Free 👉 link in bio" · `#hinglish #explained #youasked #aivideo #dynavids`
- **YT:** `Aapne poocha: {topic} 👀 #Shorts` · "{UTM d5s3}\nDynavids ne ek line se banaya. #hinglish #explained #shorts"

### DAY 6 — Tue 15 Dec · "Control & quality"

#### D6-S1 · 3 clients. 3 brands. One afternoon.
IG/YT/LI · 11:00 · F4 agency · EN · am_michael · 20 s (LI 35 s) · Input R11a/b/c (fictional brands)
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | 3 real promos playing in a stack; **"3 clients. 1 afternoon."** | VO |
| 1.5–6 s | Brand Kit cards (logo, colours, CTA) shown beside each — use the actual kit screens from the app (recording frame) | VO "Each Brand Kit puts their logo, colours and call to action on every video." |
| 6–16 s | Each promo full-size ~3 s | render audio/music |
| 16–20 s | "Brand Kits: 1 on Starter · 3 on Pro · 10 on Studio" | VO "Send this to your agency friend." |
- **IG:** **3 clients. 1 afternoon. ☕** · "Café, gym, SaaS: three promos, three Brand Kits, every logo and colour applied by Dynavids. (Brands are fictional examples.) 📩 Send to your freelancer friend. Free 👉 link in bio" · `#socialmediaagency #freelancer #smallbusiness #brandkit #dynavids`
- **YT:** `3 client videos, 3 brands, one afternoon #Shorts` · "{UTM d6s1}\nDynavids Brand Kits apply logo, colours and CTA automatically. Fictional brands.\n#agency #marketing #shorts"
- **LI:** "Content agencies lose margin in production hours, not ideas. Three promos for three (fictional) clients made in Dynavids in one afternoon; each client's Brand Kit put logo, colours and CTA on every video, with commercial use from Lite up. Agency owners: what's your cost per client video today? #AgencyLife #MarketingAgency #VideoMarketing"
- **Cover:** 3 brand-coloured tiles, **"3 BRANDS · 1 DAY"**.

#### D6-S2 · Hate one scene? Remake just that one.
IG/YT/LI · 16:00 · F5 problem→solution · EN · af_heart · 18 s (LI 30 s) · Input C2 (real recording)
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | C2: scene strip, one scene circled; **"Hate one scene?"** | VO "Hate one scene in your AI video?" |
| 1.5–6 s | C2: Remake, instruction typed, credit cost visible | VO "Remake just that one." |
| 6–13 s | C2: new scene appears; others unchanged | VO "Everything else stays exactly as it was." |
| 13–18 s | "Cost shown first · failed steps refunded" | VO |
- **IG:** **Fix ONE scene, keep the rest** · "One bad scene shouldn't mean starting over. In Dynavids you remake just that scene; everything else stays. 💾 Save this. Free 👉 link in bio" · `#aivideo #videoediting #creatortools #contentcreator #dynavids`
- **YT:** `Fix one scene, keep the rest of your AI video #Shorts` · "{UTM d6s2}\nScene remake in Dynavids: change one scene, keep the rest; cost shown before it runs.\n#aivideo #editing #shorts"
- **LI:** "The quiet deal-breaker with AI video for teams: one scene is off, so you regenerate everything and lose what was right. In Dynavids you remake a single scene, see the credit cost before it runs, and the rest stays untouched; failed steps are refunded automatically. Teams evaluating AI video: is control or speed your bigger blocker? #AIVideo #ContentOps #MarketingTeams"
- **Cover:** film strip, red-circled frame, **"REMAKE 1 SCENE"**.

#### D6-S3 · Load balancing, animated from one sentence
IG/YT · 20:00 · F6 · EN · am_michael · 20 s · Input R12
- 0–1.5 s R12 packets flowing + **"This came from one sentence"**; 1.5–3 s prompt card; 3–17 s R12 (server fails, traffic reroutes); 17–20 s "Devs: your docs → this".
- **IG:** **This came from ONE sentence** · "Typed 'What a load balancer does' into Dynavids. It built this system: servers, packets, a failure, a reroute 🔀 📩 Send to the friend with a system-design interview. Free 👉 link in bio" · `#systemdesign #computerscience #developers #techexplained #dynavids`
- **YT:** `Load balancing, animated from one sentence #Shorts` · "{UTM d6s3}\nA Dynavids explainer world made from one line.\n#systemdesign #programming #shorts" · pinned "Animate next: DNS? Kafka? 👇"

### DAY 7 — Wed 16 Dec · "Start now"

#### D7-S1 · 150 free credits. Let's spend them.
IG/YT/LI · 11:00 · tutorial + conversion · EN · am_puck · 25 s (LI 40 s) · Input C3 + its render · **conversion post (LI link)**
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | C3's finished cat video in a phone; **"Made with free credits"** | VO "I made this with free credits. Here's how." |
| 1.5–6 s | C3: sign-up → wallet 150 | VO "Sign up, get a hundred and fifty credits." |
| 6–10 s | C3: topic typed, Auto on, cost shown | VO "Type a topic. Hit Auto." |
| 10–18 s | C3 progress (labelled "sped up") | VO "It researches, writes, voices, animates and renders." |
| 18–25 s | result plays; "Free trial: ≤60 s, 480p, watermark" | VO "Your first one's free." |
- **IG:** **Made with FREE credits 🎁** · "Signed up → 150 free credits → typed 'Why do cats purr?' → finished video 🐱 Free-trial videos: up to 60 s, 480p, watermarked. 💾 Save so you try it tonight 👉 link in bio" · `#aivideo #howto #contentcreator #freetools #dynavids`
- **YT:** `I made this AI video with free credits 🐱 #Shorts` · "{UTM d7s1}\nStart free: 150 credits (≤60 s, 480p, watermark on the trial).\n#aivideo #tutorial #shorts" · pinned: UTM link
- **LI:** "If you've meant to try AI video and haven't, here are the first ten minutes, honestly. Sign up, get 150 free credits, type a topic, switch on Auto: Dynavids researches, writes, voices, animates and renders. Trial videos are up to 60 s, 480p, watermarked; Lite is $9/month billed yearly, no watermark. What would your first video be about? {UTM li d7s1} #AIVideo #Productivity #MarketingTools"
- **Cover:** gift box → video frame, **"150 FREE CREDITS"**.

#### D7-S2 · Same video, 3 quality tiers. Can you tell?
IG/YT/LI · 16:00 · comparison + pricing transparency · EN · bf_emma · 22 s (LI 35 s) · Input R13a/b/c · **conversion post (LI link)**
| t | On screen | Audio |
|---|---|---|
| 0–1.5 s | 3-way split playing; **"Standard, High or Max — which is which?"** | VO |
| 1.5–15 s | Each tier full-width 4 s, label hidden then revealed with credits/min (100 / 150 / 250) | render audio (one track) + VO tier names |
| 15–22 s | "Pick the tier per video · cost shown before rendering" | VO "You choose per video, and see the cost first." |
- **IG:** **Can you spot the Max version? 👀** · "Same Dynavids video at Standard, High and Max quality. Guess in the comments, answer at the end. 💾 Save for when you pick a plan. 👉 link in bio" · `#aivideo #videoquality #contentcreator #comparison #dynavids`
- **YT:** `Same AI video, 3 quality tiers. Spot the Max? #Shorts` · "{UTM d7s2}\nStandard 100, High 150, Max 250 credits per minute in Dynavids.\n#aivideo #comparison #shorts"
- **LI:** "Pricing pages for AI video are confusing, so here's the same video rendered three ways in Dynavids: Standard (100 credits/min), High (150) and Max (250, on Pro). You see the cost before anything renders, and failed steps are refunded. For your use, where's the line between 'good enough' and 'worth Max'? {UTM li d7s2} #AIVideo #MarketingOps #Pricing"
- **Cover:** 3 panels with "?", **"SPOT THE MAX"**.

#### D7-S3 · You picked #{n}. Here it is.
IG/YT · 20:00 · F3/F2 payoff · EN · af_heart · 18 s · Input R14 (winning style from D1-S2 votes; tally screenshot of real comments)
- 0–1.5 s real vote tally bars, **"You picked #{n}"**; 1.5–16 s R14; 16–18 s "Next vote tomorrow 👇".
- **IG:** **You picked #{n}. Here it is 🌈** · "You voted, style #{n} ({style}) won. Here's 'How does a rainbow form?' made in it by Dynavids. Another vote? 👇 Free 👉 link in bio" · `#animation #rainbow #youdecide #aivideo #dynavids`
- **YT:** `You voted. Here's the {style} video 🌈 #Shorts` · "{UTM d7s3}\nViewers picked style #{n}; Dynavids rendered it. #animation #shorts"
- If fewer than 10 genuine votes: retitle "We picked #{n}" (no false "you picked").

---

## 5. Growth levers (beyond posting)
1. **Comment engine:** reply to every comment within 1 h (IG/YT reward early replies); turn real requests into "Typed live" renders.
2. **Founder distribution on LinkedIn:** reshare company posts from your personal profile with one personal line.
3. **Series & loops:** "Typed live", "Pick a style", "Guess the …" recur weekly so viewers follow for the next one.
4. **Profile conversion:** IG bio → `…register?utm_source=ig&utm_medium=social&utm_campaign=sprint7&utm_content=bio`; pin D1-S1, D2-S1, D7-S1 on IG; YT channel trailer = D2-S1; LinkedIn page CTA button → sign-up with `utm_content=page`.
5. **Double down within 48 h** on any breakout (§3.6).

## 6. Risks
- **Real-render dependency:** 17 of 21 videos need renders/recordings from the live app; each one missing on time = that slot is skipped (not faked).
- **Buffer free plan:** 10 queued posts, no first comment — handled by per-slot scheduling and body links.
- **Silent showcase clips:** exports with narration preferred; tested layout works without.
- **Claims drift:** if the live site changes, the run re-checks §1.3 facts (WebFetch /pricing and /changelog) on Day 1 and Day 4.

## 7. Required code changes
### 7.1 Done today (`RG2027/dynavids-media`, commit `dc77291`)
- `pipeline/render.py`: `clip` scenes (real footage composited, portrait hero layout), `clip.audio` (render narration), `nocap`, loudness/peak measurement, `qc()` hard gate, non-zero exit on failure.
- `pipeline/engine.html`: `T.clip` template.
- Test render: `media/tests/clip-2026-12-09/` (QC pass; Buffer asset ready).
- Still to add in the D1-S2 run: `grid` template for style tiles.

### 7.2 Needed in `app-dynavids` (not applied — your repo, deploy needed)
Per-video conversions: extend `GrowthService.funnel()` in `services/growth_service.py` to group by campaign and content:
```python
async def funnel(self, campaign: str | None = None) -> dict[str, Any]:
    match = {"attribution.utm_campaign": campaign} if campaign else {}
    pipeline = [
        {"$match": match},
        {"$group": {"_id": {"source": {"$ifNull": ["$attribution.utm_source", {"$cond": [{"$ifNull": ["$referred_by", False]}, "referral", "direct"]}]},
                            "campaign": "$attribution.utm_campaign", "content": "$attribution.utm_content"},
                    "signups": {"$sum": 1},
                    "verified": {"$sum": {"$cond": ["$email_verified", 1, 0]}},
                    "paid": {"$sum": {"$cond": [{"$ne": [{"$ifNull": ["$subscription.plan", "free"]}, "free"]}, 1, 0]}}}},
        {"$sort": {"signups": -1}},
    ]
    rows = await db.aggregate(C.USERS, pipeline)
    return {"sources": [{**r["_id"], "signups": r["signups"], "verified": r["verified"], "paid": r["paid"]} for r in rows]}
```
and pass `campaign: str | None = Query(None)` through `GET /growth/admin/funnel` in `routes/growth.py`. Existing callers (no parameter) keep working; rows gain `campaign`/`content`.

### 7.3 Website fix
`/pricing` shows yearly-equivalent monthly prices under a "billed monthly" label — align the label (or show $12 monthly / $9 yearly for Lite) so ads and the page agree.
