# Dec 20 post: "How does Shazam know a song in seconds?"  usage: python3 render.py W H out.mp4 (run in folder with s0..s4.wav)
import sys, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
FPS = 30; FD = '/usr/share/fonts/opentype/inter/'
def F(n, s): return ImageFont.truetype(FD + n, int(s * W / 1080))
BG = (8, 14, 28); AMB = (245, 180, 60); WH = (245, 247, 250); SOFT = (170, 185, 200); TEAL = (60, 210, 200)
sc = W / 1080; tall = H > W

# ---- timeline from narration ----
GAP = 0.3; t = 0.1; segs = []; aud = [np.zeros(int(0.1 * 24000))]
lines = ["How does Shazam know a song in seconds?", "It turns the sound into a map of frequencies over time.",
         "Then it keeps only the loudest peaks, like stars.", "Pairs of peaks become a fingerprint, matched against millions of songs.",
         "Dynavids turns a topic like this into an explainer video."]
for i in range(5):
    a, sr = sf.read(f's{i}.wav'); d = len(a) / sr
    segs.append((t, t + d)); aud += [a, np.zeros(int(GAP * sr))]; t += d + GAP
TOT = t + 0.4; aud.append(np.zeros(int(0.4 * 24000)))
sf.write('narr.wav', np.concatenate(aud), 24000)
starts = [s for s, _ in segs]
def scene(tt):
    k = 0
    for i, s in enumerate(starts):
        if tt >= s - (0.1 if i else 9): k = i
    return k

# ---- synthetic song -> spectrogram -> peaks ----
rng = np.random.default_rng(7); sr = 8000; dur = 6.0; n = int(sr * dur); x = np.zeros(n); tt_ = np.arange(n) / sr
notes = [220, 262, 330, 294, 392, 349, 440, 330, 262, 294, 247, 330]
for j, f0 in enumerate(notes):
    a, b = int(j * n / len(notes)), int((j + 1) * n / len(notes)); env = np.exp(-np.linspace(0, 4, b - a))
    for h, amp in [(1, 1), (2, .5), (3, .3), (5, .15)]: x[a:b] += amp * env * np.sin(2 * np.pi * f0 * h * tt_[a:b])
for j in range(24): p = int(j * n / 24); x[p:p + 400] += rng.normal(0, .6, min(400, n - p)) * np.exp(-np.linspace(0, 6, min(400, n - p)))
NF, HOP = 512, 128; frames = [x[i:i + NF] * np.hanning(NF) for i in range(0, n - NF, HOP)]
S = np.log1p(np.abs(np.fft.rfft(np.array(frames), axis=1))[:, :200].T * 4)  # freq x time
S = (S - S.min()) / (S.max() - S.min()); S = S[::-1]
FH, FT = S.shape
pk = []
R = 6
for f in range(R, FH - R):
    for c in range(R, FT - R):
        v = S[f, c]
        if v > 0.55 and v == S[f - R:f + R + 1, c - R:c + R + 1].max(): pk.append((f, c, v))
pk.sort(key=lambda p: -p[2]); pk = sorted(pk[:46], key=lambda p: p[1])

def cmap(v):
    v = np.clip(v, 0, 1)[..., None]
    lo, mid, hi = np.array([10, 18, 40]), np.array([30, 90, 160]), np.array([120, 230, 220])
    return np.where(v < .5, lo + (mid - lo) * v * 2, mid + (hi - mid) * (v - .5) * 2).astype(np.uint8)
PW, PH = int(940 * sc), int((900 if tall else 560) * sc); PX = (W - PW) // 2; PY = int((560 if tall else 250) * sc)
SPEC = Image.fromarray(cmap(S)).resize((PW, PH), Image.BILINEAR)
def pxy(f, c): return PX + c / FT * PW, PY + f / FH * PH

def cline(d, parts, y, f):
    w = sum(d.textlength(t, font=f) for t, _ in parts); x = (W - w) / 2
    for t, c in parts: d.text((x, y), t, font=f, fill=c); x += d.textlength(t, font=f)
def wrap(d, text, f, maxw):
    out, cur = [], ''
    for wd in text.split():
        nx = (cur + ' ' + wd).strip()
        if d.textlength(nx, font=f) > maxw and cur: out.append(cur); cur = wd
        else: cur = nx
    return out + [cur]
def ease(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3

CAPF = F('Inter-SemiBold.otf', 50 if tall else 44); TITF = F('InterDisplay-Bold.otf', 76 if tall else 60)
def frame(T):
    k = scene(T); im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    u = T - starts[k] + 0.1
    if k == 0:
        f = F('InterDisplay-Bold.otf', 118 if tall else 96); y0 = (620 if tall else 270) * sc; lh = (140 if tall else 112) * sc
        cline(d, [('How does', WH)], y0, f); cline(d, [('Shazam', AMB), (' know', WH)], y0 + lh, f)
        cline(d, [('a song in', WH)], y0 + 2 * lh, f); cline(d, [('seconds?', AMB)], y0 + 3 * lh, f)
        nb = 28; bw = 940 * sc / nb; by = y0 + 4 * lh + 70 * sc
        for i in range(nb):
            h = (30 + 90 * abs(np.sin(T * 7 + i * .55)) * abs(np.sin(i * .3 + T * 2))) * sc
            x0 = (W - 940 * sc) / 2 + i * bw; d.rounded_rectangle((x0 + 4, by + 70 * sc - h / 2, x0 + bw - 4, by + 70 * sc + h / 2), 6, fill=TEAL)
    elif k in (1, 2, 3):
        title = {1: 'Sound → frequency map', 2: 'Keep the loudest peaks', 3: 'Peak pairs = fingerprint'}[k]
        cline(d, [(title, AMB if k == 3 else WH)], PY - 150 * sc, TITF)
        reveal = ease(u / 2.2) if k == 1 else 1
        sp = SPEC.copy()
        if k >= 2: sp = Image.blend(sp, Image.new('RGB', sp.size, BG), min(.75, .75 * ease(u / .8)))
        cw = int(PW * reveal); im.paste(sp.crop((0, 0, cw, PH)), (PX, PY))
        if k == 1 and cw < PW: d.line((PX + cw, PY, PX + cw, PY + PH), fill=AMB, width=int(5 * sc))
        d.rectangle((PX, PY, PX + PW, PY + PH), outline=(60, 75, 100), width=2)
        sf_ = F('Inter-Medium.otf', 34); d.text((PX, PY + PH + 14 * sc), 'time →', font=sf_, fill=SOFT)
        lbl = Image.new('RGBA', (int(300 * sc), int(50 * sc))); ImageDraw.Draw(lbl).text((0, 0), 'frequency →', font=sf_, fill=SOFT)
        lbl = lbl.rotate(90, expand=True); im.paste(lbl, (int(PX - 55 * sc), int(PY + PH - lbl.size[1])), lbl)
        if k >= 2:
            nshow = len(pk) if k == 3 else int(len(pk) * ease(u / 1.6))
            if k == 3:
                np_ = int(ease(u / 1.8) * (len(pk) - 3))
                for i in range(np_):
                    a = pk[i]
                    for b in pk[i + 1:i + 4]:
                        d.line((*pxy(a[0], a[1]), *pxy(b[0], b[1])), fill=AMB, width=int(3 * sc))
            r = 9 * sc
            for f_, c_, v in pk[:nshow]:
                x0, y0 = pxy(f_, c_); d.ellipse((x0 - r - 5, y0 - r - 5, x0 + r + 5, y0 + r + 5), fill=(60, 120, 130)); d.ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=WH)
            if k == 3 and u > 1.9:
                al = ease((u - 1.9) / .5); bf = F('InterDisplay-Bold.otf', 58 if tall else 48)
                txt = '✓  Match found'; tw = d.textlength(txt, font=bf); bw_, bh = tw + 100 * sc, 110 * sc
                bx, byy = (W - bw_) / 2, PY + PH / 2 - bh / 2
                col = tuple(int(BG[i] + (TEAL[i] - BG[i]) * al) for i in range(3))
                d.rounded_rectangle((bx, byy, bx + bw_, byy + bh), bh / 2, fill=col)
                d.text((bx + 50 * sc, byy + 22 * sc), txt, font=bf, fill=tuple(int(BG[i] + (10 - BG[i]) * al) for i in range(3)) if al > .5 else col)
    else:
        bg = SPEC.resize((W, H)).filter(ImageFilter.GaussianBlur(30)); im = Image.blend(bg, Image.new('RGB', (W, H), BG), .6); d = ImageDraw.Draw(im)
        y = (600 if tall else 230) * sc
        cline(d, [('Explain anything', WH)], y, F('InterDisplay-Bold.otf', 96 if tall else 80))
        cline(d, [('with ', WH), ('Dynavids', AMB)], y + (120 if tall else 100) * sc, F('InterDisplay-Bold.otf', 96 if tall else 80))
        cline(d, [('One typed topic. Script, voice and visuals.', SOFT)], y + (270 if tall else 220) * sc, F('Inter-Medium.otf', 44 if tall else 38))
        f = F('InterDisplay-Bold.otf', 64); tx = 'app.dynavids.com'; tw = d.textlength(tx, font=f); pw, ph = tw + 120 * sc, 130 * sc
        x0 = (W - pw) / 2; y0 = y + (420 if tall else 330) * sc
        d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), ph / 2, fill=AMB); d.text((x0 + 60 * sc, y0 + 28 * sc), tx, font=f, fill=(10, 14, 20))
        cline(d, [('Your first video is free', SOFT)], y0 + ph + 50 * sc, F('Inter-Medium.otf', 48 if tall else 42))
    # caption for the current spoken line
    if 0 < k < 4:
        for i, (s, e) in enumerate(segs):
            if s <= T <= e + GAP and i == k:
                ls = wrap(d, lines[i], CAPF, 900 * sc); cy = H - (360 if tall else 170) * sc
                for j, l in enumerate(ls):
                    tw = d.textlength(l, font=CAPF); lx = (W - tw) / 2; ly = cy + j * 66 * sc
                    d.rounded_rectangle((lx - 18, ly - 8, lx + tw + 18, ly + 62 * sc), 12, fill=(0, 0, 0))
                    d.text((lx, ly), l, font=CAPF, fill=WH)
    return im

p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', 'narr.wav', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000',
                      '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(int(TOT * FPS)): p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait(); print(OUT, round(TOT, 2), 's, peaks', len(pk))
