# Feature videos (Pillow + ffmpeg, no browser needed)

Used for the 16 Dec 2026 feature posts (`media/2026-12-16-*`).

1. `bash scripts/setup_voice.sh` (Kokoro voice, once per workspace). Clone `RG2027/dynavids` (showcase clips + logo) and set `DYNAVIDS_SITE` to it (default `~/dynavids`).
2. Narration: `VO_DIR=vo python3 pipeline/pillow/vo.py A af_heart 1.05` (script lines are in `vo.py`).
3. Video: `VO_DIR=vo FMT=v python3 pipeline/pillow/vid.py A out_9x16.mp4`, and `FMT=s` for the 1:1 cut.

Voice: `af_heart` (most natural Kokoro voice), `en-us`, speed 1.05, commas in the script for natural pauses.
Each scene lasts its narration + 0.35 s lead + 0.4 s tail; the music bed is ducked under the voice; loudness normalised toward -14 LUFS.
Ad structure: the viewer's problem first, then the Dynavids feature as the fix, then app.dynavids.com.

18 Dec 2026 posts (`media/2026-12-18-*`): `vo2.py` / `vid2.py` with `C` (Projects, one per brand) and `D` (one sentence to a 5-minute video).
