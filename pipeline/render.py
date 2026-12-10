#!/usr/bin/env python3
"""Render one slot: days/<slot>/spec.json -> ig_9x16.mp4, yt_9x16.mp4, li_1x1.mp4 (+ cover_ig/yt/li.jpg).
Per-platform cuts come from spec["platforms"] = {"ig"|"yt"|"li": {top-level overrides, "scenes": {index: {...}}}}.

usage: python3 pipeline/render.py days/day01 [--models DIR] [--preview]
Narration: Kokoro (offline). Visuals: pipeline/engine.html rendered frame by frame in Chromium.
"""
import json, math, os, re, subprocess, sys, wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
SR = 24000
FPS = 30
FORMATS = {"v": (1080, 1920), "s": (1080, 1080)}
STAGE = {"v": (60, 550, 960, 853), "s": (236, 286, 608, 540)}  # must match L.stage in engine.html


def clip_path(sc, day: Path):
    p = Path(sc["clip"]["src"])
    return p if p.is_absolute() else (day / p).resolve()


HERO = {"v": (180, 520, 720, 1280), "s": (330, 240, 420, 747)}  # portrait footage shown large; its own burned captions stay readable


def clip_rect(sc, fmt, day: Path = None):
    """Pixel box for real footage: spec clip.rect.{v|s} = [x, y, w, h]; default HERO for portrait clips, else the stage."""
    if fmt in sc["clip"].get("rect", {}): return tuple(sc["clip"]["rect"][fmt])
    w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                             "-of", "csv=p=0", str(clip_path(sc, day))]).decode().strip().split(","))
    return HERO[fmt] if h > w * 1.2 else STAGE[fmt]


def clip_audio(sc, day: Path):
    c = sc["clip"]
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", str(c.get("start", 0)), "-t", str(c["dur"]), "-i", str(clip_path(sc, day)),
                                   "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).copy()


def tts(spec, out: Path, models: Path, day: Path = None):
    from kokoro_onnx import Kokoro
    k = Kokoro(str(models / "kokoro-v1.0.onnx"), str(models / "voices-v1.0.bin"))
    voice, speed = spec.get("voice", "af_heart"), spec.get("speed", 1.0)
    lead, pad = 0.35, spec.get("pad", 0.45)
    t, chunks, caps = 0.0, [], []
    for i, sc in enumerate(spec["scenes"]):
        say = sc.get("say", "").strip()
        spoken = sc.get("speak", say)  # phonetic override for TTS only
        if sc.get("clip") and sc["clip"].get("audio") and not spoken:
            a = clip_audio(sc, day)  # the render's own narration plays instead of TTS
        elif spoken:
            a, sr = k.create(spoken, voice=voice, speed=speed, lang=spec.get("lang", "en-us"))
            a = trim(np.asarray(a, dtype=np.float32), sr)
        else:
            a = np.zeros(int(SR * 1.0), np.float32)
        start = t + (lead if i == 0 else 0.1)
        dur = max(sc.get("min", 0), (start - t) + len(a) / SR + pad, sc["clip"]["dur"] if sc.get("clip") else 0)
        sc["t0"], sc["t1"] = round(t, 3), round(t + dur, 3)
        chunks.append((start, a))
        if say and not sc.get("nocap"):  # nocap: the headline already shows the line, or real footage carries its own captions
            caps += captions(say, start, len(a) / SR)
        t += dur
    spec["duration"] = round(t, 3)
    spec["captions"] = caps
    buf = np.zeros(int(SR * (t + 0.5)), np.float32)
    for st, a in chunks:
        i = int(st * SR)
        buf[i:i + len(a)] += a
    write_wav(out, buf[: int(SR * t)])
    return spec


def trim(a, sr, th=0.01):
    idx = np.where(np.abs(a) > th)[0]
    return a[max(0, idx[0] - int(.03 * sr)): idx[-1] + int(.08 * sr)] if len(idx) else a


def captions(text, t0, dur, max_chars=22):
    """Phrase chunks; word timings proportional to letters plus pauses at punctuation."""
    words = text.split()
    wt = [len(re.sub(r"[^\w]", "", w)) + 2 + (4 if re.search(r"[.,:;!?]$", w) else 0) for w in words]
    scale = dur / sum(wt)
    out, cur, c, t = [], [], 0, t0
    for w, x in zip(words, wt):
        d = x * scale
        if cur and (c + len(w) > max_chars or re.search(r"[.!?:]$", cur[-1]["w"])):
            out.append(cur); cur, c = [], 0
        cur.append({"w": w, "t0": round(t, 3), "t1": round(t + d, 3)})
        c += len(w) + 1; t += d
    if cur: out.append(cur)
    return [{"t0": ch[0]["t0"], "t1": ch[-1]["t1"] + 0.05, "words": ch} for ch in out]


def write_wav(p, a, sr=SR):
    a = np.clip(a, -1, 1)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1 if a.ndim == 1 else 2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((a * 32767).astype(np.int16).tobytes())


def music(spec, out: Path, sr=44100):
    """Soft original bed: Am-F-C-G pad + plucked arpeggio + whooshes at scene cuts."""
    T = spec["duration"]; n = int(sr * T); t = np.arange(n) / sr
    bpm = 96; beat = 60 / bpm
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    pad = np.zeros(n); arp = np.zeros(n)
    bar = beat * 4
    for bi in range(int(T / bar) + 1):
        ch = prog[bi % 4]; s0 = int(bi * bar * sr); s1 = min(n, int((bi + 1) * bar * sr))
        if s0 >= n: break
        tt = t[s0:s1] - bi * bar
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (bar - tt) / 0.4 + .2)
        for m in ch:
            pad[s0:s1] += env * (np.sin(2 * np.pi * f(m) * tt) + .3 * np.sin(2 * np.pi * f(m) * 2.003 * tt)) / 3
        for k in range(8):  # eighth-note arpeggio
            a0 = s0 + int(k * beat / 2 * sr)
            if a0 >= n: break
            m = ch[[0, 1, 2, 1][k % 4]] + 12
            L = min(n - a0, int(.5 * sr)); u = np.arange(L) / sr
            arp[a0:a0 + L] += np.sin(2 * np.pi * f(m) * u) * np.exp(-u * 7) * .35
    bed = .55 * lowpass(pad, sr, 900) + .45 * lowpass(arp, sr, 2500)
    rng = np.random.default_rng(7)
    for sc in spec["scenes"][1:]:
        a0 = int(max(0, sc["t0"] - .25) * sr); L = min(n - a0, int(.55 * sr))
        u = np.arange(L) / L
        w = rng.standard_normal(L) * np.sin(np.pi * u) ** 2
        bed[a0:a0 + L] += .6 * lowpass(w, sr, 600 + 4000 * u.mean()) * .5
    fade = np.minimum(1, t / 1.0) * np.minimum(1, (T - t) / 1.5)
    bed *= fade
    bed /= np.max(np.abs(bed)) + 1e-9
    write_wav(out, bed * .5, sr)


def lowpass(x, sr, fc):
    a = math.exp(-2 * math.pi * fc / sr); y = np.zeros_like(x); p = 0.0
    # vectorised one-pole via lfilter-like loop on chunks
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)


def mix(voice: Path, bed: Path, out: Path):
    # music ducks under the narration; final loudness for social (-14 LUFS)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice), "-i", str(bed), "-filter_complex",
         "[0:a]aresample=44100,aformat=channel_layouts=stereo,asplit=2[v][sc];"
         "[1:a]aformat=channel_layouts=stereo,volume=0.32[m];"
         "[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
         "[v][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
         "-map", "[a]", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", str(out)])


def frames(spec, day: Path, fmt: str, tag: str, preview=False):
    """Render one platform cut. Scenes identical to an already-rendered cut are reused from day/_cache."""
    import hashlib
    from playwright.sync_api import sync_playwright
    w, h = FORMATS[fmt]; cache = day / "_cache"; cache.mkdir(exist_ok=True)
    parts = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto((ROOT / "engine.html").as_uri()); pg.wait_for_timeout(300)
        pg.evaluate("([s,f])=>{setup(s,f)}", [spec, fmt])
        pg.evaluate("document.fonts.ready")
        for sc in spec["scenes"]:
            if sc.get("tiles"):  # decode images once before capturing frames
                pg.evaluate(f"seek({sc['t0'] + 0.05})"); pg.wait_for_timeout(400)
        if preview:
            for i, sc in enumerate(spec["scenes"]):
                pg.evaluate(f"seek({sc['t0'] + (sc['t1'] - sc['t0']) * .8})")
                pg.screenshot(path=str(day / f"preview_{tag}_{i:02d}.jpg"), type="jpeg", quality=80)
            b.close(); return []
        for i, sc in enumerate(spec["scenes"]):
            caps = [c for c in spec["captions"] if c["t1"] > sc["t0"] and c["t0"] < sc["t1"]]
            key = hashlib.sha1(json.dumps([fmt, sc, caps, spec["duration"], spec.get("series")], sort_keys=True).encode()).hexdigest()[:16]
            fin = cache / f"{key}.mp4"
            if not fin.exists():
                f0, f1 = round(sc["t0"] * FPS), round(sc["t1"] * FPS)
                tmp = cache / f"{key}.part.mp4"
                ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                                       "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                                       "-pix_fmt", "yuv420p", "-r", str(FPS), "-f", "mp4", str(tmp)], stdin=subprocess.PIPE)
                for fr in range(f0, f1):
                    pg.evaluate(f"seek({fr / FPS})")
                    ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
                ff.stdin.close()
                if ff.wait() != 0: sys.exit(f"segment {tag}{i} failed")
                if sc.get("clip"):
                    src = clip_path(sc, day)
                    if not src.exists(): sys.exit(f"QC FAIL: real footage missing: {src}")
                    x, y, bw, bh = clip_rect(sc, fmt, day); c = sc["clip"]
                    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-ss", str(c.get("start", 0)), "-t", str(sc["t1"] - sc["t0"]), "-i", str(src),
                         "-filter_complex", f"[1:v]fps={FPS},scale={bw - 8}:{bh - 8}:force_original_aspect_ratio=decrease,setsar=1[c];"
                         f"[0:v][c]overlay=x={x}+({bw}-overlay_w)/2:y={y}+({bh}-overlay_h)/2:eof_action=repeat:shortest=0[o]",
                         "-map", "[o]", "-an", "-frames:v", str(f1 - f0), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(fin)])
                    tmp.unlink()
                else:
                    tmp.rename(fin)
            got = probe_frames(fin); want = round(sc["t1"] * FPS) - round(sc["t0"] * FPS)
            if abs(got - want) > 1: sys.exit(f"QC FAIL: segment {tag}{i} has {got} frames, expected {want}")
            parts.append(fin)
        pg.evaluate(f"seek({spec.get('cover', 2.6)})")
        pg.screenshot(path=str(day / f"cover_{tag}.jpg"), type="jpeg", quality=92)
        b.close()
    return parts


def merged(base, ov):
    """Platform cut = base spec + overrides. ov may hold top-level fields and scenes: {index: {field: value}}."""
    import copy
    sp = copy.deepcopy(base); ov = copy.deepcopy(ov or {})
    for k, v in ov.pop("scenes", {}).items():
        sp["scenes"][int(k)].update(v)
    sp.update(ov); sp.pop("platforms", None)
    return sp


def run(cmd):
    r = subprocess.run(cmd)
    if r.returncode: sys.exit(f"failed: {' '.join(cmd[:6])}")


def loudness(p):
    """Integrated loudness (LUFS) and max volume (dB) of the final file."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "ebur128,volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", err); mx = re.findall(r"max_volume: (-?[\d.]+) dB", err)
    return float(lufs[-1]) if lufs else None, float(mx[-1]) if mx else None


INPUTS = ROOT.parent / "inputs"


def qc(spec, report, day: Path = None):
    """Hard gate: any failure means the slot is NOT published (see RUNBOOK 'Failure handling')."""
    errs = []
    want = {"ig_9x16.mp4": (1080, 1920), "yt_9x16.mp4": (1080, 1920), "li_1x1.mp4": (1080, 1080)}
    lo, hi = spec.get("qc", {}).get("length", [8, 60])
    for name, r in report.items():
        if (r["w"], r["h"]) != want[name]: errs.append(f"{name}: {r['w']}x{r['h']}")
        if not r["audio"]: errs.append(f"{name}: no audio")
        if not lo <= r["dur"] <= hi: errs.append(f"{name}: {r['dur']:.1f}s outside {lo}-{hi}s")
        if r.get("lufs") is None or not -18 <= r["lufs"] <= -10: errs.append(f"{name}: loudness {r.get('lufs')} LUFS")
        if r.get("max_db") is not None and r["max_db"] > -0.5: errs.append(f"{name}: clipping {r['max_db']} dB")
    for sc in spec["scenes"]:
        srcs = ([clip_path(sc, day)] if sc.get("clip") else []) + [Path(t["path"]) for t in sc.get("tiles", [])]
        for p in srcs:
            if INPUTS.resolve() not in p.resolve().parents: errs.append(f"footage outside inputs/: {p}")
    if spec.get("real_footage_required") and not any(sc.get("clip") or sc.get("tiles") for sc in spec["scenes"]):
        errs.append("spec requires real Dynavids footage but has no clip scene")
    return errs


def probe_frames(p):
    return int(subprocess.check_output(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(p)]).decode().strip())


def probe(p):
    j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", str(p)]))
    v = [s for s in j["streams"] if s["codec_type"] == "video"][0]
    return {"w": v["width"], "h": v["height"], "dur": float(j["format"]["duration"]), "audio": any(s["codec_type"] == "audio" for s in j["streams"])}


CUTS = {"ig": ("v", "ig_9x16.mp4"), "yt": ("v", "yt_9x16.mp4"), "li": ("s", "li_1x1.mp4")}


def main():
    day = Path(sys.argv[1]).resolve()
    models = Path(sys.argv[sys.argv.index("--models") + 1]) if "--models" in sys.argv else Path.home() / "models"
    preview = "--preview" in sys.argv
    base = json.loads((day / "spec.json").read_text())
    import base64
    for sc in base["scenes"]:
        for t in sc.get("tiles", []):
            p = (day / t["src"]).resolve()
            if not p.exists(): sys.exit(f"QC FAIL: tile missing: {p}")
            t["path"] = str(p); t["src"] = "data:image/" + {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg"}.get(p.suffix.lower(), "webp") + ";base64," + base64.b64encode(p.read_bytes()).decode()
    report, timelines = {}, {}
    for tag, (fmt, name) in CUTS.items():
        sp = merged(base, base.get("platforms", {}).get(tag))
        sp = tts(sp, day / f"_voice_{tag}.wav", models, day)
        timelines[tag] = sp
        if preview:
            frames(sp, day, fmt, tag, preview=True); continue
        music(sp, day / f"_music_{tag}.wav")
        mix(day / f"_voice_{tag}.wav", day / f"_music_{tag}.wav", day / f"_audio_{tag}.m4a")
        segs = frames(sp, day, fmt, tag)
        lst = day / f"_concat_{tag}.txt"
        lst.write_text("".join(f"file '{s.resolve()}'\n" for s in segs))
        silent = day / f"_silent_{tag}.mp4"
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(silent)])
        out = day / name
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(day / f"_audio_{tag}.m4a"), "-map", "0:v", "-map", "1:a",
             "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(out)])
        report[name] = probe(out)
        report[name]["lufs"], report[name]["max_db"] = loudness(out)
    (day / "timeline.json").write_text(json.dumps(timelines, indent=1))
    import shutil
    for f in day.glob("_*"):
        shutil.rmtree(f) if f.is_dir() else f.unlink()
    if preview:
        print("previews written", {k: v["duration"] for k, v in timelines.items()}); return
    errs = qc(base, report, day)
    report["qc"] = {"pass": not errs, "errors": errs}
    (day / "render_report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report))
    if errs:
        sys.exit("QC FAIL: " + "; ".join(errs))


if __name__ == "__main__":
    main()
