# Dec 20 post: "Change the whole video" (app-dynavids 6cffbc7 + web-app-dynavids 1ca75a8). usage: python3 render.py W H out.mp4
import sys, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
W, H, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
FPS = 30; FD = '/usr/share/fonts/opentype/inter/'; sc = W / 1080; tall = H > W
def F(n, s): return ImageFont.truetype(FD + n, int(s * sc))
BG = (8, 13, 12); LIME = (200, 243, 85); WH = (238, 242, 240); SOFT = (150, 165, 160); PANEL = (18, 26, 24); LINE = (45, 58, 54)
SR = 24000
def rd(p): a, _ = sf.read(p); return a
ns = [rd(f'n{i}.wav') for i in range(4)]; gaps = [.25, .25, .3, 1.5]
z = lambda s: np.zeros(int(s * SR)); parts = [z(.1)]; t = .1; st = []
for a, g in zip(ns, gaps): st.append(t); parts += [a, z(g)]; t += len(a) / SR + g
TOT = t; sf.write('mix.wav', np.concatenate(parts) * .95, SR)
t1, t2, t3 = st[1] - .1, st[2] - .1, st[3] - .1

def ease(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def cline(d, parts, y, f, x0=None):
    w = sum(d.textlength(t, font=f) for t, _ in parts); x = (W - w) / 2 if x0 is None else x0
    for t, c in parts: d.text((x, y), t, font=f, fill=c); x += d.textlength(t, font=f)
def chrome(d):
    m = F('Inter-Medium.otf', 30); d.text((60 * sc, 60 * sc), 'Dynavids · Auto Mode', font=m, fill=SOFT)
    r = 11 * sc; d.ellipse((W - 70 * sc - r, 75 * sc - r, W - 70 * sc + r, 75 * sc + r), fill=LIME)
    d.text((60 * sc, H - 90 * sc), 'dynavids.com', font=m, fill=SOFT)

SCENES = ['Best street food in Delhi', 'How metro lines work', 'Delhi monsoon tips', 'Budget in rupees', 'Weekend plan for Delhi', 'Quick recap']
HAS = [('Delhi' in s) for s in SCENES]
def scenes_grid(d, y, swapped, u, small=False):
    cols = 3 if tall else 3; gw = (300 if tall else 300) * sc; gh = (170 if tall else 120) * sc; gx = (W - cols * gw - (cols - 1) * 24 * sc) / 2
    tf = F('Inter-SemiBold.otf', 28 if tall else 24); bf = F('Inter-SemiBold.otf', 22 if tall else 19)
    for i, s in enumerate(SCENES):
        r, c = divmod(i, cols); x = gx + c * (gw + 24 * sc); yy = y + r * (gh + 24 * sc)
        hit = HAS[i]; on = swapped and hit
        d.rounded_rectangle((x, yy, x + gw, yy + gh), 16 * sc, fill=PANEL, outline=LIME if on else LINE, width=int(3 * sc) if on else 2)
        d.text((x + 16 * sc, yy + 12 * sc), f'Scene {i + 1}', font=bf, fill=SOFT)
        txt = s.replace('Delhi', 'Mumbai') if on else s; ty = yy + 48 * sc
        words = txt.split(); line = ''; ly = ty
        for w_ in words:
            nx = (line + ' ' + w_).strip()
            if d.textlength(nx, font=tf) > gw - 32 * sc: d.text((x + 16 * sc, ly), line, font=tf, fill=WH); ly += 34 * sc; line = w_
            else: line = nx
        # draw last line, highlight swapped word
        xx = x + 16 * sc
        for w_ in line.split():
            col = LIME if (on and w_.startswith('Mumbai')) else (WH if not (hit and not swapped and w_.startswith('Delhi')) else (255, 140, 120))
            d.text((xx, ly), w_, font=tf, fill=col); xx += d.textlength(w_ + ' ', font=tf)
        if swapped:
            lab = 'Re-voiced' if on else 'Untouched'
            lw = d.textlength(lab, font=bf) + 24 * sc; bx = x + gw - lw - 12 * sc; by = yy + 10 * sc
            d.rounded_rectangle((bx, by, bx + lw, by + 32 * sc), 16 * sc, fill=(LIME if on else (40, 50, 47)))
            d.text((bx + 12 * sc, by + 3 * sc), lab, font=bf, fill=(BG if on else SOFT))
    return y + 2 * (gh + 24 * sc)

def form(d, y, T):
    fx0, fx1 = 60 * sc, W - 60 * sc; fh = (470 if tall else 440) * sc
    d.rounded_rectangle((fx0, y, fx1, y + fh), 22 * sc, fill=(14, 22, 16), outline=(70, 95, 40), width=2)
    d.text((fx0 + 30 * sc, y + 26 * sc), 'Change the whole video', font=F('Inter-SemiBold.otf', 40 if tall else 34), fill=WH)
    d.text((fx0 + 30 * sc, y + 80 * sc), 'One change, applied in every scene at once.', font=F('Inter-Medium.otf', 28 if tall else 24), fill=SOFT)
    tf = F('Inter-SemiBold.otf', 26 if tall else 22); tx = fx0 + 30 * sc; ty = y + 130 * sc
    for j, lab in enumerate(['Replace a word', 'Describe a change']):
        w_ = d.textlength(lab, font=tf) + 40 * sc
        d.rounded_rectangle((tx, ty, tx + w_, ty + 50 * sc), 12 * sc, fill=((40, 55, 25) if j == 0 else PANEL)); d.text((tx + 20 * sc, ty + 11 * sc), lab, font=tf, fill=LIME if j == 0 else SOFT); tx += w_ + 12 * sc
    u = T - t1; find = 'Delhi'[:int(max(0, u - .6) * 8)]; rep = 'Mumbai'[:int(max(0, u - 1.6) * 8)]
    lf = F('Inter-Medium.otf', 26 if tall else 22); vf = F('Inter-SemiBold.otf', 34 if tall else 28); iw = (fx1 - fx0 - 90 * sc) / 2
    for j, (lab, val) in enumerate([('Find', find), ('Replace with', rep)]):
        ix = fx0 + 30 * sc + j * (iw + 30 * sc); iy = y + 210 * sc
        d.text((ix, iy), lab, font=lf, fill=SOFT); d.rounded_rectangle((ix, iy + 38 * sc, ix + iw, iy + 108 * sc), 12 * sc, fill=PANEL, outline=LINE, width=2)
        d.text((ix + 18 * sc, iy + 54 * sc), val, font=vf, fill=WH)
    by = y + fh - 100 * sc; pressed = u > 3.4; bt = 'Apply to whole video'
    bw = d.textlength(bt, font=vf) + 60 * sc
    d.rounded_rectangle((fx0 + 30 * sc, by, fx0 + 30 * sc + bw, by + 72 * sc), 16 * sc, fill=((160, 200, 60) if pressed else LIME))
    d.text((fx0 + 60 * sc, by + 17 * sc), bt, font=vf, fill=BG)
    return y + fh

HF = F('InterDisplay-Bold.otf', 92 if tall else 70); KF = F('Inter-SemiBold.otf', 34 if tall else 28)
def frame(T):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im); chrome(d)
    y0 = (420 if tall else 190) * sc; lh = (110 if tall else 82) * sc
    if T < t1:
        d.text((60 * sc, y0 - 60 * sc), 'NEW IN DYNAVIDS TODAY', font=KF, fill=LIME)
        d.text((60 * sc, y0), 'One wrong word', font=HF, fill=WH); cline(d, [('in ', WH), ('every scene?', LIME)], y0 + lh, HF, 60 * sc)
        scenes_grid(d, y0 + 2 * lh + (90 if tall else 40) * sc, False, 0)
    elif T < t2:
        d.text((60 * sc, y0 - 60 * sc), 'NEW IN DYNAVIDS TODAY', font=KF, fill=LIME)
        d.text((60 * sc, y0), 'Change the', font=HF, fill=WH); cline(d, [('whole video', LIME), (' at once', WH)], y0 + lh, HF, 60 * sc)
        form(d, y0 + 2 * lh + (70 if tall else 30) * sc, T)
    elif T < t3:
        u = T - t2
        d.text((60 * sc, y0 - 60 * sc), 'ONLY WHAT CHANGED', font=KF, fill=LIME)
        d.text((60 * sc, y0), 'Re-voiced and', font=HF, fill=WH); d.text((60 * sc, y0 + lh), 're-animated', font=HF, fill=LIME)
        yb = scenes_grid(d, y0 + 2 * lh + (90 if tall else 30) * sc, u > .5, u)
        steps = ['Changing every scene', 'Re-animating and rendering the video', 'Updated']
        k = 0 if u < 1.6 else (1 if u < 3.4 else 2)
        sf_ = F('Inter-SemiBold.otf', 32 if tall else 26); s = steps[k]; sw = d.textlength(s, font=sf_) + 70 * sc
        sx = (W - sw) / 2; sy = yb + (30 if tall else 0) * sc
        d.rounded_rectangle((sx, sy, sx + sw, sy + 62 * sc), 31 * sc, fill=(LIME if k == 2 else PANEL), outline=LIME, width=2)
        r = 9 * sc; d.ellipse((sx + 24 * sc, sy + 31 * sc - r, sx + 24 * sc + 2 * r, sy + 31 * sc + r), fill=(BG if k == 2 else LIME))
        d.text((sx + 50 * sc, sy + 13 * sc), s, font=sf_, fill=(BG if k == 2 else WH))
    else:
        y = (620 if tall else 250) * sc; f = F('InterDisplay-Bold.otf', 110 if tall else 88)
        cline(d, [('Fix it once.', WH)], y, f); cline(d, [('Everywhere.', LIME)], y + (135 if tall else 105) * sc, f)
        pf = F('InterDisplay-Bold.otf', 60); tx = 'app.dynavids.com'; tw = d.textlength(tx, font=pf); pw, ph = tw + 120 * sc, 124 * sc
        x0 = (W - pw) / 2; yy = y + (340 if tall else 270) * sc
        d.rounded_rectangle((x0, yy, x0 + pw, yy + ph), ph / 2, fill=LIME); d.text((x0 + 60 * sc, yy + 26 * sc), tx, font=pf, fill=(10, 14, 12))
        cline(d, [('Credits shown before you apply', SOFT)], yy + ph + 50 * sc, F('Inter-Medium.otf', 44 if tall else 36))
    return im

p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', 'mix.wav', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000',
                      '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(int(TOT * FPS)): p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait(); print(OUT, round(TOT, 2), 's', [round(x, 2) for x in st])
