import sys, json, numpy as np, soundfile as sf, os
from kokoro_onnx import Kokoro
VO = os.environ.get("VO_DIR", "vo"); os.makedirs(VO, exist_ok=True)
k = Kokoro(os.path.expanduser("~/models/kokoro-v1.0.onnx"), os.path.expanduser("~/models/voices-v1.0.bin"))
LINES = {
 'C': ["Making videos for more than one brand? Then the rules start getting mixed up.",
       "In Dynavids, give every brand its own Project. Its audience, script style, voice, visuals, and language, saved once.",
       "Need a new rule? Just ask the project chat. It writes the change, and one tap saves it, for every video that comes next.",
       "Got a new client? Duplicate a project. Same instructions, same references, same look, and a fresh start.",
       "Projects, in Dynavids. Start free, at app dot dynavids dot com."],
 'D': ["What if one sentence, could become a five minute video?",
       "Type your idea into Dynavids, pick five minutes, and press Automatic.",
       "It researches the topic, writes the story and the narration, plans every scene, and records the voice.",
       "Then it renders the full video, with music and sound design, ready to post.",
       "One sentence in, a full video out. Try it, at app dot dynavids dot com."]}
vid, voice, speed = sys.argv[1], sys.argv[2], float(sys.argv[3])
out = []
for i, l in enumerate(LINES[vid]):
    s, sr = k.create(l, voice=voice, speed=speed, lang="en-us")
    idx = np.where(np.abs(s) > 0.01)[0]; s = s[max(0, idx[0] - 240):idx[-1] + 1200]
    sf.write(f"{VO}/{vid}{i}.wav", s, sr); out.append(round(len(s) / sr, 2))
json.dump(out, open(f"{VO}/{vid}.json", "w")); print(vid, sr, out, round(sum(out), 2))
