import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
import os; VO = os.environ.get("VO_DIR", "vo"); os.makedirs(VO, exist_ok=True)
k = Kokoro(os.path.expanduser("~/models/kokoro-v1.0.onnx"), os.path.expanduser("~/models/voices-v1.0.bin"))
LINES = {
 'A': ["Still typing the same brand rules into every single video?",
       "With Projects in Dynavids, you save your instructions once. Your audience, script style, voice, visuals, and language.",
       "Every new video in that project follows them, automatically. Add links or PDFs, and it reads them during research.",
       "Then, chat with an AI that knows your whole project. Plan a series, and turn any idea into a video, in one tap.",
       "Projects, in Dynavids. Try it free, at app dot dynavids dot com."],
 'B': ["Ever made an AI video, where the captions keep going, but the voice just... stops?",
       "Dynavids now listens to every narration take. If it turns into music or noise, it gets recorded again, with another voice if needed.",
       "And your first video fits in your hundred and fifty free credits, with the HD look and premium styles kept.",
       "Better videos, from the very first try. Start free, at app dot dynavids dot com."]}
vid, voice, speed = sys.argv[1], sys.argv[2], float(sys.argv[3])
out = []
for i, l in enumerate(LINES[vid]):
    s, sr = k.create(l, voice=voice, speed=speed, lang="en-us")
    idx = np.where(np.abs(s) > 0.01)[0]; s = s[max(0, idx[0] - 240):idx[-1] + 1200]
    sf.write(f"{VO}/{vid}{i}.wav", s, sr); out.append(round(len(s) / sr, 2))
json.dump(out, open(f"{VO}/{vid}.json", "w")); print(vid, sr, out, round(sum(out), 2))
