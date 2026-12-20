# Dec 20 post: Story Studio episode 2 (real Story Studio engine render). usage: python3 render.py W H out.mp4
# needs in cwd: n0.wav n1.wav n2.wav, ep.wav (24k mono of episode2.mp4), episode2.mp4, cast.png
import sys, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
FPS = 30; FD = '/usr/share/fonts/opentype/inter/'; sc = W / 1080; tall = H > W
def F(n, s): return ImageFont.truetype(FD + n, int(s * sc))
BG = (8, 13, 12); LIME = (200, 243, 85); WH = (238, 242, 240); SOFT = (150, 165, 160)
SR = 24000
def rd(p): a, _ = sf.read(p); return a if a.ndim == 1 else a.mean(1)
n0, n1, n2, ep = rd('n0.wav'), rd('n1.wav'), rd('n2.wav'), rd('ep.wav')
z = lambda s: np.zeros(int(s * SR))
parts = [z(.1), n0, z(.2)]; tA = 0; tB = (.1 + len(n0) / SR + .2)
parts += [ep * 1.0, z(.2)]; tC = tB + len(ep) / SR + .2
parts += [n1, z(.3)]; tD = tC + len(n1) / SR + .3
parts += [n2, z(.6)]; TOT = tD + len(n2) / SR + .6
mix = np.concatenate(parts); mix = mix / max(1e-6, np.abs(mix).max()) * .9; sf.write('mix.wav', mix, SR)

# episode frames
ew = 1000 if tall else 600
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'episode2.mp4', '-vf', f'fps={FPS},scale={int(ew*sc)}:{int(ew*sc)}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
ES = int(ew * sc); EF = np.frombuffer(raw, np.uint8).reshape(-1, ES, ES, 3)
first = Image.fromarray(EF[int(1.2 * FPS)]); last = Image.fromarray(EF[-1])
CAST = Image.open('cast.png').convert('RGB'); cw = int((900 if tall else 620) * sc); CAST = CAST.resize((cw, int(CAST.height * cw / CAST.width)))

def cline(d, parts, y, f, x0=None):
    w = sum(d.textlength(t, font=f) for t, _ in parts); x = (W - w) / 2 if x0 is None else x0
    for t, c in parts: d.text((x, y), t, font=f, fill=c); x += d.textlength(t, font=f)
def ease(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def chrome(d):
    m = F('Inter-Medium.otf', 30); d.text((60 * sc, 60 * sc), 'Dynavids · Story Studio', font=m, fill=SOFT)
    r = 11 * sc; d.ellipse((W - 70 * sc - r, 75 * sc - r, W - 70 * sc + r, 75 * sc + r), fill=LIME)
    d.text((60 * sc, H - 90 * sc), 'dynavids.com', font=m, fill=SOFT)
def card(im, img, y):
    x = (W - img.width) // 2; d = ImageDraw.Draw(im)
    d.rounded_rectangle((x - 6, y - 6, x + img.width + 6, y + img.height + 6), 24 * sc, fill=(40, 52, 48)); im.paste(img, (x, y))

HF = F('InterDisplay-Bold.otf', 92 if tall else 70); KF = F('Inter-SemiBold.otf', 34 if tall else 30)
cardY = int((640 if tall else 360) * sc)
def frame(T):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im); chrome(d)
    y0 = (230 if tall else 160) * sc; lh = (110 if tall else 82) * sc
    if T < tB:
        d.text((60 * sc, y0 - 60 * sc), 'STORY STUDIO · NEW EPISODE', font=KF, fill=LIME)
        d.text((60 * sc, y0), 'Remember Sofia', font=HF, fill=WH); cline(d, [('& Pixel? ', WH), ('Ep. 2', LIME)], y0 + lh, HF, 60 * sc)
        card(im, first, cardY)
        u = T * 2.2
        if u < 1: pass
    elif T < tC:
        d.text((60 * sc, y0 - 60 * sc), 'REAL STORY STUDIO RENDER', font=KF, fill=LIME)
        d.text((60 * sc, y0), 'Episode 2:', font=HF, fill=WH); d.text((60 * sc, y0 + lh), 'The Treasure Map', font=HF, fill=LIME)
        i = min(len(EF) - 1, int((T - tB) * FPS)); card(im, Image.fromarray(EF[i]), cardY)
    elif T < tD:
        u = T - tC
        d.text((60 * sc, y0 - 60 * sc), 'HOW IT WORKS', font=KF, fill=LIME)
        d.text((60 * sc, y0), 'A real series,', font=HF, fill=WH); d.text((60 * sc, y0 + lh), 'not one-off clips', font=HF, fill=LIME)
        items = ['Remembers every past episode', 'Same cast, every episode', 'Lip-sync from the real voice']
        bf = F('Inter-SemiBold.otf', 46 if tall else 36); by = y0 + lh * 2 + (70 if tall else 40) * sc
        for j, t in enumerate(items):
            if u < .3 + j * 1.3: break
            yy = by + j * (78 if tall else 56) * sc; r = 18 * sc; cx = 60 * sc + r
            d.ellipse((cx - r, yy + 10 * sc, cx + r, yy + 10 * sc + 2 * r), fill=LIME)
            d.line((cx - 8 * sc, yy + 10 * sc + r, cx - 2 * sc, yy + 10 * sc + r + 7 * sc, cx + 9 * sc, yy + 10 * sc + r - 8 * sc), fill=BG, width=int(5 * sc))
            d.text((60 * sc + 2 * r + 24 * sc, yy), t, font=bf, fill=WH)
        if tall:
            cy = int(by + 3 * 78 * sc + 60 * sc); a = ease(u / .6)
            ci = Image.blend(Image.new('RGB', CAST.size, BG), CAST, a); im.paste(ci, ((W - CAST.width) // 2, cy))
        else:
            ci = CAST.resize((int(520 * sc), int(CAST.height * 520 * sc / CAST.width))); im.paste(Image.blend(Image.new('RGB', ci.size, BG), ci, ease(u / .6)), ((W - ci.width) // 2, int(by + 3 * 56 * sc + 20 * sc)))
    else:
        bg = last.resize((W, H)).filter(ImageFilter.GaussianBlur(30)); im = Image.blend(bg, Image.new('RGB', (W, H), BG), .72); d = ImageDraw.Draw(im); chrome(d)
        y = (560 if tall else 210) * sc; f = F('InterDisplay-Bold.otf', 100 if tall else 80)
        cline(d, [('What happens', WH)], y, f); cline(d, [('in ', WH), ('Episode 3?', LIME)], y + (125 if tall else 98) * sc, f)
        cline(d, [('Tell us in the comments', SOFT)], y + (280 if tall else 220) * sc, F('Inter-Medium.otf', 48 if tall else 40))
        pf = F('InterDisplay-Bold.otf', 60); tx = 'app.dynavids.com'; tw = d.textlength(tx, font=pf); pw, ph = tw + 120 * sc, 124 * sc
        x0 = (W - pw) / 2; yy = y + (420 if tall else 330) * sc
        d.rounded_rectangle((x0, yy, x0 + pw, yy + ph), ph / 2, fill=LIME); d.text((x0 + 60 * sc, yy + 26 * sc), tx, font=pf, fill=(10, 14, 12))
        cline(d, [('Make your own cartoon series', WH)], yy + ph + 50 * sc, F('Inter-SemiBold.otf', 46 if tall else 38))
    return im

p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', 'mix.wav', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000',
                      '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(int(TOT * FPS)): p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait(); print(OUT, round(TOT, 2), 's; B', round(tB, 2), 'C', round(tC, 2), 'D', round(tD, 2))
