#!/usr/bin/env python3
"""Deterministic gate for one Sprint 7 slot. Exit 0 = may produce/schedule; 2 = SKIP; 3 = HOLD.
usage: python3 pipeline/preflight.py d2s1"""
import glob, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sid = sys.argv[1]
if (ROOT / "campaign/HOLD.json").exists(): print("HOLD: campaign/HOLD.json exists"); sys.exit(3)
slots = json.loads((ROOT / "campaign/sprint7/slots.json").read_text())
s = slots.get(sid)
if not s: print(f"SKIP: unknown slot {sid}"); sys.exit(2)
st = s["status"]
if st == "scheduled": print(f"SKIP: {sid} already scheduled in Buffer {s.get('buffer')} — verify status only"); sys.exit(2)
if st in ("blocked", "awaiting_approval", "rejected"): print(f"SKIP: {sid} status={st} {s.get('reason','')}"); sys.exit(2)
if st == "approved":
    d = ROOT / s["prerendered"]
    need = ["ig_9x16.mp4", "yt_9x16.mp4"] + (["li_1x1.mp4"] if "linkedin" in s["channels"] else [])
    miss = [n for n in need if not (d / n).exists()]
    if miss: print(f"HOLD: approved but media missing {miss}"); sys.exit(3)
    print("OK approved prerendered"); sys.exit(0)
bad = []
for pat in s["inputs"]:
    files = glob.glob(str(ROOT / pat.split(" ")[0]))
    if not files: bad.append(f"missing {pat}"); continue
    for f in files:
        if f.endswith(".mp4"):
            try: d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
            except Exception: d = 0
            if d < 3: bad.append(f"unplayable or too short {f}")
        elif Path(f).stat().st_size == 0: bad.append(f"empty {f}")
if bad: print("SKIP: " + "; ".join(bad)); sys.exit(2)
print("OK inputs present"); sys.exit(0)
