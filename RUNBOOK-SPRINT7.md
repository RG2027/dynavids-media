# Runbook — Sprint 7 (Thu 10 → Wed 16 Dec 2026). Overrides RUNBOOK.md and campaign/plan.md for these dates.

Plan: `campaign/sprint7/PLAN.md` (content, copy, QC, failure rules). Everything there is binding.

## Slot for this run (Asia/Kolkata)
- Run 07:52 → **S1**, publish **11:00:00+05:30** (IG, YT, LI)
- Run 12:52 → **S2**, publish **16:00:00+05:30** (IG, YT, LI)
- Run 16:52 → **S3**, publish **20:00:00+05:30** (IG, YT only)
- Day: 10 Dec = D1 … 16 Dec = D7. Slot ID = `d<day>s<slot>` (e.g. d2s1). Folder `days/s7-<ID>/`, inputs `inputs/<ID>/` (or `inputs/verified/`).
- Before 10 Dec: do nothing and say so.
- On 17 Dec the 07:52 run writes `reports/sprint7.md`, then disables this task. Any later run: disable only.

## Steps
0. **HOLD check:** if `campaign/HOLD.json` exists → notify "Campaign on hold: <reason>" and stop.
1. **Setup:** add_repo RG2027/dynavids-media (push) + RG2027/dynavids, app-dynavids, web-app-dynavids (read); shallow clone; `pip install --break-system-packages kokoro-onnx soundfile playwright scipy && python3 -m playwright install chromium`; Kokoro models to `~/models` (RUNBOOK.md step 1 URLs).
2. **Verify last slot:** every post of the previous slot must be `sent` with a public URL in Buffer (org `6b16fac6baa41fcf238db3f3`). `error`, or not sent ≥30 min after its time → FAILURE (step 9).
3. **Analytics:** 24 h / 72 h / 7 d checkpoints for all sprint posts (Buffer includeMetrics; Supermetrics IGI/YT2/LIP), sign-ups by UTM if available → `campaign/log.json`, `campaign/scoreboard.md`. Apply PLAN §3.6 rules; record the decision.
4. **Facts check** (D1 S1 and D4 S1 runs): WebFetch dynavids.com/pricing and /changelog; any fact in PLAN §1.3 that changed → do not use it; note in report.
5. **Input gate (deterministic):** run `python3 pipeline/preflight.py <ID>`. Exit 2 → SKIP (step 10), exit 3 → FAILURE (step 9), exit 0 → continue. Status `approved` with prerendered media → skip step 6, go to step 7 with those files and `campaign/sprint7/copy/<day>.json` text. Only Rahul changes a slot to `approved` or edits `slots.json`.
   Old wording: required inputs for this slot (PLAN §3.2/3.3) present and playable (ffprobe), `prompt.txt` present. Missing → SKIP (step 10). For "You asked"/"You picked" slots, the claim needs a real comment/vote count; otherwise use the fallback title from the plan.
6. **Produce:** write `days/s7-<ID>/spec.json` from the plan entry (scenes, `clip` scenes for real footage with `nocap` where the footage has captions, `audio:true` when the export has narration, `real_footage_required:true`, `qc.length`, platform overrides for ig/yt/li CTAs). Then `python3 pipeline/render.py days/s7-<ID> --preview`, inspect the preview frames (Read the images), fix, full render. Non-zero exit = FAILURE.
7. **Review gate:** build a 4-frame contact sheet per cut and Read it; check PLAN §3.4 items 2–5 and 7–8 (relevance, claims, no fake demo, variety, layout, copy, UTM link loads via WebFetch). Any doubt = FAILURE. Never publish questionable content.
8. **Schedule:** copy cuts + covers to `media/s7-<ID>/`, commit, push. `upload_asset` each from raw.githubusercontent.com, wait `ready`; `create_post` per channel, `mode: customScheduled`, `dueAt` exactly the slot time, `schedulingType: automatic`, metadata per PLAN §2.4, caption/title/description from the plan with the UTM link. Then `list_posts` (scheduled): exactly one post per channel for this slot. Any error → delete what this run created → FAILURE.
9. **FAILURE:** write `campaign/HOLD.json` `{id, stage, error, time, files}`; commit spec, render_report, logs, report; push; `update_trigger enabled:false` on this task; final message starts with "HOLD <ID> <stage>:" (push notification).
10. **SKIP:** nothing scheduled; `reports/s7-<ID>.md` with the reason; final message starts with "SKIPPED <ID>:".
11. **Report:** `reports/s7-<ID>.md` + log entry; commit + push; final message: slot, topic, per-platform status (scheduled time / published URL / failed), checkpoint metrics, sign-ups by UTM, next-slot adjustment.

Never: publish a mock-up as product, invent prompts/comments/votes/numbers, claim anything outside PLAN §1.3, report "scheduled" as "published", buy engagement.

## v2 (10 Dec 22:00 IST) — feature campaign, D2–D7
- Every D2–D7 slot is prerendered in `media/s7-<ID>/` with copy in `campaign/sprint7/copy/day<N>.json`. Only slots Rahul marked `approved` in `slots.json` are scheduled; others SKIP.
- **Price gate (every slot whose `facts_check` lists pages):** before scheduling, WebFetch each listed page. If any price, credit or limit shown in that slot's spec or copy differs from the live page → SKIP with the difference in the report (do not edit and publish).
- Claims allowed in v2: `campaign/sprint7/PLAN.md` § "v2 verified facts". Nothing else.
