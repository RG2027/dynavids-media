# Growth playbook — Instagram, YouTube, LinkedIn

Goal: 1M+ genuine views on each platform, and the most Instagram followers, YouTube subscribers and LinkedIn followers we can earn. Every slot is an experiment; every run reads the data first. Research basis (Dec 2026): Instagram ranks Reels on watch time/completion, then sends per reach, then likes per reach, and caps hashtags at 5; YouTube Shorts distribution follows viewed-vs-swiped-away and retention, and since Aug 24 2026 public views count from the first frame (engaged views are tracked separately); LinkedIn ranks on dwell time and comment depth, penalises external links, and company pages get far less feed share than personal profiles. Re-check these each week (step "Research") and update this file when something changes.

## Rules for every video
- **Frame 0 is the hook.** The first frame already shows the headline (engine does this by default: `hook_frame0`). No logo intro, no fade from black. Say the payoff or the question in the first 1.5 s.
- **Shortest length that lands the idea.** Default 20–35 s; 40–55 s only for a deep explainer that earns it. Cut any scene that repeats.
- **Built to loop.** The last line leads back into the first (e.g. ends on the question the hook asks). Outro ≤ 2.5 s; the CTA is spoken inside the last idea, not after it.
- **Pattern change every 2–3 s** (new element, zoom, colour hit) and big on-screen text; captions always on (most watch muted).
- **Originality:** our own visuals, voice and music only; no reposted or watermarked material.
- **One clear promise per video**, delivered. Titles and covers never promise more than the video shows.

## Platform cuts (spec `platforms`: ig / yt / li)
The renderer makes three different files from one spec; at minimum the CTA line differs, and test different hooks/covers when the experiment says so.
- **Instagram Reel (`ig`)** — optimise for sends and saves. Spoken/visual CTA: "Send this to …" or "Save this for …". Caption: keyword-rich first line (Instagram search), 3–6 short lines of value, one question, CTA, **max 5 hashtags** (1 broad, 2–3 niche, #dynavids). Cover readable when cropped to the centre 3:4.
- **YouTube Short (`yt`)** — optimise for viewed-vs-swiped and subscribes. CTA: "Subscribe for part 2 / tomorrow's breakdown". Title ≤ 60 chars, search keyword first, matching the video's language; description: 2 keyword-rich lines, then context, link, 3–5 hashtags. Use series names ("AI, decoded #N") and two-part stories (AM part 1 → PM part 2) to give a reason to subscribe.
- **LinkedIn (`li`)** — optimise for dwell time and comments. Square video with large text. Caption 150–300 words: insight first line, the technical "why", what we learned building Dynavids, one specific question. **No external link in the post** ("link on our page" instead), 3 hashtags. CTA: "Comment your take / follow the page for the series".
- Language: Hindi/Hinglish cuts use Hindi/Hinglish titles, captions and India-focused hashtags; English cuts stay global.

## Measurement (every run)
- Pull metrics from **Supermetrics** first (native platform data): Instagram Insights `IGI` (account `17841475693360567`, dynavidsapp), YouTube `YT2` (channel `UCVkQjQVjMICaDJQ6znEXkdQ`), LinkedIn Pages `LIP` (page `145443902`) — `data_source_discovery(ds_id)` → `accounts_discovery` → `field_discovery` → `data_query` → `get_async_query_results`, per-post/video rows for the campaign dates (watch time, avg view duration/percentage, reach, shares, saves, follows, subscribers gained, impressions, clicks — whatever fields exist). Supermetrics is a 14-day trial (ends ~2026-12-22; no paid plan). If a source is not authenticated or the trial/licence has ended, note it once in the report (don't treat it as a failure) and fall back to Buffer, which on the free plan returns impressions, reach, video views, watch time, unique viewers, reactions, comments, shares and engagement rate per post. Keep the 24h/48h/7d checkpoints the same so the data stays comparable. Fall back to Buffer `list_posts` (includeMetrics) / `get_aggregated_post_metrics`. Buffer refreshes metrics about daily, so judge a post at **24 h, 48 h and 7 d**; record each checkpoint in `campaign/log.json`.
- Track per platform: views/impressions, reach, likes, comments, shares/sends, saves, engagement rate, follower/subscriber change, plus watch time, retention, swipe-away and profile visits whenever available. Buffer does not expose YouTube swipe-away/retention or Instagram watch time (Supermetrics may); if Rahul adds Studio/Insights exports or screenshots to `analytics/manual/`, read them and use them.
- Keep `campaign/scoreboard.md`: totals per platform vs 1M, views still needed and the daily rate required, follower growth, top 5 / bottom 5 posts, and the status of every tactic (testing / scale / drop).

## Experiment loop
- Every slot names **one** experiment in its spec (`experiment: {variable, variant, hypothesis}`): hook style (question, bold claim, number, visual reveal), length, language, CTA type, cover style, topic pillar, visual template, caption style.
- Compare like with like (same platform, 48 h checkpoint, views per post and engagement per view; followers gained per 1k views).
- **Scale:** a tactic in the top quarter twice → use it in at least half of next week's slots. **Drop:** bottom quarter twice → stop it. Keep about 20% of slots for new ideas so we keep finding winners.
- A topic that wins gets a follow-up (part 2, deeper angle, other language) — never the same video again.
- Weekly (Days 7, 14, 21, 28): `reports/week-K.md` with what worked, what failed, and the changes made to `plan.md`, this playbook and the templates.

## Limits we work within (don't fake around them)
- Buffer free plan: no first comment, 10 scheduled posts max, 3 channels. Never buy views, followers or engagement; no engagement pods, bots or misleading titles.
- Things only Rahul can do (worth suggesting in reports when data supports it): Instagram Trial Reels and collabs, replying to comments in the first hour, resharing LinkedIn posts from his personal profile with his own commentary, pinning comments.
