import sys, math, subprocess, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FMT=os.environ.get('FMT','v'); V=FMT=='v'; W,H=(1080,1920) if V else (1080,1080); FPS=30
BG = (6, 8, 10); INK = (243, 247, 245); SOFT = (157, 176, 170); LIME = (214, 255, 0); TEAL = (70, 233, 210)
CARD = (17, 24, 21); LINE = (43, 56, 51); SKEL = (40, 52, 48); ORANGE = (255, 122, 60); DARK = (6, 8, 10)
SHOW = os.environ.get('DYNAVIDS_SITE', os.path.expanduser('~/dynavids')) + '/public/media/showcase'
FD = '/usr/share/fonts/opentype/inter/'

# ---------- helpers ----------
_f = {}
def font(kind, size):
    k = (kind, int(size))
    if k not in _f:
        _f[k] = ImageFont.truetype(FD + {'d': 'InterDisplay-Bold.otf', 's': 'Inter-SemiBold.otf', 'm': 'Inter-Medium.otf'}[kind], int(size))
    return _f[k]
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def pr(t, a, b): return clamp((t - a) / (b - a))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eb(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def gradient(w, h, c1=LIME, c2=TEAL):
    xs = np.linspace(0, 1, max(w, 1))[None, :]; ys = np.linspace(0, 1, max(h, 1))[:, None]
    tt = np.clip(0.75 * xs + 0.25 * ys, 0, 1)
    arr = np.zeros((h, w, 4), np.uint8)
    for c in range(3): arr[..., c] = c1[c] * (1 - tt) + c2[c] * tt
    arr[..., 3] = 255
    return Image.fromarray(arr, 'RGBA')

_t = {}
def timg(txt, f, fill=INK, grad=False):
    k = (txt, id(f), fill, grad)
    if k in _t: return _t[k]
    asc, desc = f.getmetrics(); w = int(f.getlength(txt)) + 6; h = asc + desc
    if grad:
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).text((3, 0), txt, font=f, fill=255)
        im = gradient(w, h); im.putalpha(m)
    else:
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((3, 0), txt, font=f, fill=fill)
    _t[k] = im
    return im

def put(fr, im, x, y, a=1.0):
    if a <= 0.004: return
    x = int(round(x)); y = int(round(y))
    if a < 0.996:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    sx = max(0, -x); sy = max(0, -y); ex = min(im.width, W - x); ey = min(im.height, H - y)
    if ex <= sx or ey <= sy: return
    if (sx, sy, ex, ey) != (0, 0, im.width, im.height): im = im.crop((sx, sy, ex, ey))
    fr.alpha_composite(im, (x + sx, y + sy))

def putc(fr, im, cx, cy, a=1.0, s=1.0):
    if s != 1.0 and s > 0.01:
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
    put(fr, im, cx - im.width / 2, cy - im.height / 2, a)

_r = {}
def rrect(w, h, r, fill, outline=None, width=0, glow=None):
    w, h, r = int(w), int(h), int(r)
    k = (w, h, r, fill, outline, width, glow)
    if k in _r: return _r[k]
    pad = 44 if glow else 0
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    if glow:
        ImageDraw.Draw(im).rounded_rectangle((pad, pad, pad + w, pad + h), r, fill=glow + (120,))
        im = im.filter(ImageFilter.GaussianBlur(20))
    ImageDraw.Draw(im).rounded_rectangle((pad, pad, pad + w - 1, pad + h - 1), r, fill=fill, outline=outline, width=width)
    _r[k] = (im, pad)
    return im, pad

def card(fr, x, y, w, h, r, fill=CARD, outline=LINE, width=2, glow=None, a=1.0):
    im, pad = rrect(w, h, r, fill, outline, width, glow); put(fr, im, x - pad, y - pad, a)

_m = {}
def rmask(w, h, r):
    k = (w, h, r)
    if k not in _m:
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); _m[k] = m
    return _m[k]

def phone(frm):
    w, h = frm.size; b = max(6, int(w * 0.03)); r = int(w * 0.11)
    bez, _ = rrect(w + 2 * b, h + 2 * b, r + b, (12, 16, 14), LINE, 2)
    im = bez.copy(); tile = frm.convert('RGBA'); tile.putalpha(rmask(w, h, r)); im.alpha_composite(tile, (b, b))
    return im

def tile(frm, r):
    w, h = frm.size; im = frm.convert('RGBA'); im.putalpha(rmask(w, h, r))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, outline=LINE, width=2)
    return im

def check(d, x, y, s, color=LIME):
    d.line([(x, y + s * 0.52), (x + s * 0.38, y + s * 0.88), (x + s, y + s * 0.12)], fill=color, width=max(3, int(s * 0.17)), joint='curve')

def check_img(s, color=LIME):
    im = Image.new('RGBA', (int(s) + 8, int(s) + 8), (0, 0, 0, 0)); check(ImageDraw.Draw(im), 4, 4, s, color); return im

_c = {}
def clip(name, w, h, ss, n):
    k = (name, w, h, ss, n)
    if k not in _c:
        cmd = ['ffmpeg', '-v', 'error', '-stream_loop', '-1', '-ss', str(ss), '-i', f'{SHOW}/{name}.mp4', '-vf',
               f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        raw = subprocess.run(cmd, capture_output=True, check=True).stdout; fs = w * h * 3
        _c[k] = [Image.frombytes('RGB', (w, h), raw[i * fs:(i + 1) * fs]) for i in range(len(raw) // fs)]
    return _c[k]
def cf(frames, lt): return frames[min(len(frames) - 1, max(0, int(lt * FPS)))]

def layout(markup, f, maxw, lh):
    words = [(w.strip('*'), w.startswith('*')) for w in markup.split()]
    imgs = [timg(w, f, grad=g) for w, g in words]; sp = f.getlength(' ')
    lines = [[]]; cw = 0
    for im in imgs:
        ww = im.width - 6
        if lines[-1] and cw + sp + ww > maxw: lines.append([]); cw = 0
        cw += (sp if lines[-1] else 0) + ww; lines[-1].append(im)
    out = []
    for li, line in enumerate(lines):
        tw = sum(i.width - 6 for i in line) + sp * (len(line) - 1); x = (maxw - tw) / 2
        for im in line: out.append((im, x, li * lh)); x += im.width - 6 + sp
    return out, len(lines) * lh

def headline(fr, markup, size, box, lt, oa, t0=0.08, valign='c'):
    x0, y0, bw, bh = box; f = font('d', size)
    items, th = layout(markup, f, bw, size * 1.1)
    yb = y0 + ((bh - th) / 2 if valign == 'c' else 0)
    for k, (im, x, y) in enumerate(items):
        e = eo(pr(lt, t0 + k * 0.045, t0 + k * 0.045 + 0.42))
        put(fr, im, x0 + x, yb + y + (1 - e) * 42 - (1 - oa) * 24, e * oa)

def ctext(fr, txt, f, cx, y, fill=INK, a=1.0, grad=False):
    im = timg(txt, f, fill, grad); put(fr, im, cx - im.width / 2, y, a)

# ---------- static assets ----------
logo_src = Image.open(os.environ.get('DYNAVIDS_SITE', os.path.expanduser('~/dynavids')) + '/src/assets/brand/only-logo.png').convert('RGBA'); logo_src = logo_src.crop(logo_src.getbbox())
_lg = {}
def logo(s):
    s = int(s)
    if s not in _lg: _lg[s] = logo_src.resize((s, int(logo_src.height * s / logo_src.width)), Image.LANCZOS)
    return _lg[s]
def glow_disc(d, color, alpha):
    im = Image.new('RGBA', (d * 2, d * 2), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((d // 2, d // 2, d * 3 // 2, d * 3 // 2), fill=color + (alpha,))
    return im.filter(ImageFilter.GaussianBlur(d // 4))

bg = Image.new('RGBA', (W, H), BG + (255,)); dd = ImageDraw.Draw(bg)
for gx in range(27, W, 54):
    for gy in range(27, H, 54): dd.ellipse((gx - 1.5, gy - 1.5, gx + 1.5, gy + 1.5), fill=(255, 255, 255, 14))
blob1 = glow_disc(560, LIME, 34); blob2 = glow_disc(620, TEAL, 40)
logo_glow = glow_disc(300, LIME, 70)

def loop_icon(s):
    s = int(s); im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); m = Image.new('L', (s, s), 0); d = ImageDraw.Draw(m)
    wdt = max(6, int(s * 0.1)); pad = int(s * 0.14)
    d.arc((pad, pad, s - pad, s - pad), 20, 320, fill=255, width=wdt)
    cx = cy = s / 2; rr = s / 2 - pad - wdt / 2; ang = math.radians(320)
    ex, ey = cx + rr * math.cos(ang), cy + rr * math.sin(ang); tx, ty = -math.sin(ang), math.cos(ang)
    ah = s * 0.17
    d.polygon([(ex + tx * ah, ey + ty * ah), (ex - ty * ah * 0.9 - tx * ah * 0.2, ey + tx * ah * 0.9 - ty * ah * 0.2),
               (ex + ty * ah * 0.9 - tx * ah * 0.2, ey - tx * ah * 0.9 - ty * ah * 0.2)], fill=255)
    g = gradient(s, s); g.putalpha(m); return g
def glow_pill(w, h):
    if (w, h) not in _gp:
        im = Image.new('RGBA', (w + 120, h + 120), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((60, 60, 60 + w, 60 + h), h / 2, fill=LIME + (140,))
        _gp[(w, h)] = im.filter(ImageFilter.GaussianBlur(26))
    return _gp[(w, h)]

_gp = {}
