# Dynavids Holiday Sale promo (Dec 22 2026). usage: python3 render.py v|s out.mp4   or   python3 render.py v|s still t1 t2 ...
import sys, math, random, subprocess, functools
import skia, numpy as np
from multiprocessing import Pool
V = sys.argv[1] == 'v'; W, H = 1080, (1920 if V else 1080); FPS = 30; TOT = 33.0
D = '/home/user/holiday/'; FD = '/usr/share/fonts/opentype/inter/InterDisplay-'
# scene start, narration start (shared with mix.py)
SC = [0, 3.7, 6.0, 11.6, 15.35, 19.35, 23.15, 25.75, TOT]
VO = dict(s1=.12, s2=3.85, s3a=6.2, s3b=9.5, s4=11.8, s5=15.5, s6=19.5, s7=23.3, s8a=25.95, s8b=28.1)
LIME, TEAL, GOLD, RED, GREEN, WHITE = 0xFFD6FF00, 0xFF46E9D2, 0xFFFFC857, 0xFFE8384F, 0xFF1FA96B, 0xFFFFFFFF
TF = {}
def font(size, w='ExtraBold'):
    if w not in TF: TF[w] = skia.Typeface.MakeFromFile(FD + w + '.otf')
    f = skia.Font(TF[w], size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def out(x): return 1 - (1 - cl(x)) ** 3
def back(x, k=1.9): x = cl(x); return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2
def lerp(a, b, u): return a + (b - a) * u
def rgb(c): return ((c >> 16) & 255, (c >> 8) & 255, c & 255)
def col(c, a=1.): r, g, b = rgb(c); return skia.Color(r, g, b, int(255 * cl(a)))
def mix(c, d, u): return 0xFF000000 | sum(int(lerp(x, y, cl(u))) << s for x, y, s in zip(rgb(c), rgb(d), (16, 8, 0)))
def P(c=WHITE, a=1., **k): return skia.Paint(Color=col(c, a), AntiAlias=True, **k)
def lin(x0, y0, x1, y1, cs, ps=None): return skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [col(c) for c in cs], ps)
def goldsh(y0, y1): return lin(0, y0, 0, y1, [0xFFFFF3C4, 0xFFFFCB55, 0xFFE09A25], [0, .55, 1])
def brand(x0, x1): return lin(x0, 0, x1, 0, [LIME, TEAL])
@functools.lru_cache(None)
def glow(c, core=.0):
    s = skia.Surface(128, 128); r, g, b = rgb(c)
    sh = skia.GradientShader.MakeRadial((64, 64), 64, [skia.Color(min(255, r + 90), min(255, g + 90), min(255, b + 90), 255), skia.Color(r, g, b, 150), skia.Color(r, g, b, 38), skia.Color(r, g, b, 0)], [0, .13, .42, 1])
    s.getCanvas().drawPaint(skia.Paint(Shader=sh)); return s.makeImageSnapshot()
@functools.lru_cache(None)
def disc(c, soft):
    s = skia.Surface(160, 160); s.getCanvas().drawCircle(80, 80, 52, skia.Paint(Color=col(c), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, soft))); return s.makeImageSnapshot()
def spr(c, im, x, y, r, a=1., add=True):
    p = skia.Paint(Alphaf=cl(a), AntiAlias=True)
    if add: p.setBlendMode(skia.BlendMode.kPlus)
    c.drawImageRect(im, skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), skia.SamplingOptions(skia.FilterMode.kLinear), p)
def fit(txt, w, w_='ExtraBold', mx=999): f = font(100, w_); return min(mx, 100 * w / f.measureText(txt))
def text(c, txt, x, y, size, w='ExtraBold', color=WHITE, a=1., sh=None, sc=1., gl=0, align=.5, glc=None):
    """y = visual middle of capitals"""
    if a <= 0 or sc <= 0: return
    f = font(size, w); tw = f.measureText(txt); by = size * .364
    c.save(); c.translate(x, y); c.scale(sc, sc)
    x0 = -tw * align
    if gl: c.drawString(txt, x0, by, f, skia.Paint(Color=col(glc or color, .55 * a), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, gl)))
    c.drawString(txt, x0, by + size * .03, f, skia.Paint(Color=col(0xFF000000, .35 * a), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(2, size * .05))))
    p = P(color, a)
    if sh == 'gold': p.setShader(goldsh(-by, by)); p.setAlphaf(a)
    if sh == 'brand': p.setShader(brand(x0, x0 + tw)); p.setAlphaf(a)
    c.drawString(txt, x0, by, f, p); c.restore(); return tw
def poly(pts):
    p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close(); return p
def rr(c, x, y, w, h, r, p): c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, p)

# ---------- backdrop ----------
def ground_y(x, k=0): return H - (250 if V else 120) + (26 * math.sin(x / 210 + k) + 14 * math.sin(x / 97 + 2 * k)) * (1 if V else .7) + k * 46
def make_bg(ny):
    s = skia.Surface(W, H); c = s.getCanvas()
    base = [0xFF050A14, 0xFF0A1636, 0xFF10204E] if ny else [0xFF06080A, 0xFF08211A, 0xFF1A0E12]
    c.drawPaint(skia.Paint(Shader=lin(0, 0, 0, H, base), Dither=True))
    def rad(x, y, r, col_, a): c.drawPaint(skia.Paint(Dither=True, BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial((x, y), r, [col(col_, a), col(col_, a * .35), col(col_, 0)], [0, .5, 1])))
    if ny: rad(W * .5, H * .42, H * .5, 0xFF2A49B8, .55); rad(W * .1, H * .9, W * .8, 0xFF5B2A9A, .35); rad(W * .9, H * .95, W * .7, 0xFFB57A1E, .28)
    else: rad(W * .12, H * .22, W * .95, 0xFF117A4E, .55); rad(W * .95, H * .72, W * .95, 0xFFA01B30, .55); rad(W * .5, H * .62, W * .6, 0xFFB57A1E, .26)
    g = s.makeImageSnapshot(); return g
def make_ground(ny):
    s = skia.Surface(W, H); c = s.getCanvas()
    for k, cs in ((0, (0xFF9DB6D6, 0xFF3C527C)), (1, (0xFFF4F8FF, 0xFF8FA6CF))):
        if ny: cs = tuple(mix(x, 0xFF2B4590, .5) for x in cs)
        else: cs = tuple(mix(x, 0xFF4A5B70, .18) for x in cs)
        p = skia.Path(); p.moveTo(0, H); [p.lineTo(x, ground_y(x, k)) for x in range(0, W + 9, 8)]; p.lineTo(W, H); p.close()
        c.drawPath(p, skia.Paint(AntiAlias=True, Dither=True, Shader=lin(0, H - (290 if V else 150), 0, H, cs)))
    return s.makeImageSnapshot()
BG = [make_bg(0), make_bg(1)]; GR = [make_ground(0), make_ground(1)]
R = random.Random(5)
BOK = [(R.random() * W, R.random() * H * .86, R.uniform(26, 84), R.random() * 7, R.randrange(4), R.uniform(.05, .17)) for _ in range(24)]
SNOW = [(R.random(), R.random(), z, R.random() * 7) for z in [1] * 70 + [2] * 42 + [3] * 16 for _ in [0]]
BC = [[GOLD, RED, GREEN, 0xFFFFE9B0], [GOLD, 0xFF5B8CFF, 0xFFFFE9B0, 0xFF9A7BFF]]
def two(c, ims, n):
    c.drawImage(ims[0], 0, 0)
    if n > 0: c.drawImage(ims[1], 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=n))
def backdrop(c, t, n):
    two(c, BG, n)
    for x, y, r, ph, k, a in BOK:
        aa = a * (.7 + .3 * math.sin(t * 1.3 + ph)); xx, yy = x + 18 * math.sin(t * .35 + ph), y + 14 * math.cos(t * .3 + ph)
        if n < 1: spr(c, disc(BC[0][k], 5), xx, yy, r * 1.5, aa * (1 - n))
        if n > 0: spr(c, disc(BC[1][k], 5), xx, yy, r * 1.5, aa * n)
def snowfall(c, t, n, front):
    for u, v, z, ph in SNOW:
        if (z == 3) != front: continue
        sp = (0, 95, 150, 260)[z] * (1 - .55 * n); y = (v * (H + 80) + t * sp) % (H + 80) - 40; x = (u * W + 26 * z * math.sin(t * .8 + ph) + 8 * t) % W
        r = (0, 2.6, 4.4, 11)[z]; a = (0, .5, .8, .30)[z]
        if z == 3: spr(c, disc(WHITE, 14), x, y, r * 1.6, a, False)
        else:
            if n < 1: c.drawCircle(x, y, r, P(WHITE, a * (1 - n)))
            if n > 0: spr(c, glow(GOLD), x, y, r * 4.5, a * n * (.4 + .6 * abs(math.sin(t * 3 + ph))))
def lights(c, t, n):
    cs = [RED, GOLD, GREEN, LIME]
    for row, (y0, sag, N) in enumerate(((34, 74, 9), (6, 120, 7)) if V else ((10, 46, 11),)):
        spans = 2 if row == 0 else 1; off = -40
        path = skia.Path(); pts = []; L = W + 80
        for i in range(161):
            u = i / 160; s = (u * spans) % 1 if u < 1 else 1; x = off + u * L; y = y0 + (60 if V else 8) + sag * 4 * s * (1 - s) + 3 * math.sin(t * 1.1 + u * 9)
            (path.moveTo if i == 0 else path.lineTo)(x, y); pts.append((x, y))
        c.drawPath(path, P(0xFF1C2B27, .95, Style=skia.Paint.kStroke_Style, StrokeWidth=4))
        M = N * 2 - 1
        for i in range(M):
            x, y = pts[int((i + .5) / M * 160)]; k = mix(cs[(i + row) % 4], GOLD, n); b = .55 + .45 * math.sin(t * 3.2 + i * 1.9 + row)
            c.drawRect(skia.Rect.MakeXYWH(x - 5, y - 2, 10, 11), P(0xFF33423C)); c.drawOval(skia.Rect.MakeXYWH(x - 9, y + 7, 18, 27), P(mix(k, WHITE, .25 + .35 * b)))
            spr(c, glow(k), x, y + 20, 62, .35 + .5 * b)

# ---------- objects ----------
def token(c, x, y, r, spin=0., a=1., rot=0.):
    sx = math.cos(spin); sx = math.copysign(max(abs(sx), .08), sx)
    c.save(); c.translate(x, y); c.rotate(rot); c.save(); c.translate(r * .10 * math.copysign(1, sx) * (1 - abs(sx)), r * .07); c.scale(abs(sx), 1); c.drawCircle(0, 0, r, P(0xFF2C8F6E, a)); c.restore()
    c.scale(abs(sx), 1); p = P(a=a); p.setShader(lin(-r, -r, r, r, [LIME, TEAL])); p.setAlphaf(a); c.drawCircle(0, 0, r, p)
    c.drawCircle(0, 0, r * .80, P(WHITE, .45 * a, Style=skia.Paint.kStroke_Style, StrokeWidth=max(1.5, r * .06)))
    q = poly([(-r * .24, -r * .40), (r * .46, 0), (-r * .24, r * .40)]); c.drawPath(q, P(0xFF06201A, a)); c.drawPath(q, P(0xFF06201A, a, Style=skia.Paint.kStroke_Style, StrokeWidth=r * .16, StrokeJoin=skia.Paint.kRound_Join)); c.restore()
PAL = dict(red=(0xFFF04A5C, 0xFF8E1226, GOLD), green=(0xFF25B777, 0xFF0A5236, GOLD), navy=(0xFF3F66E0, 0xFF152A70, GOLD))
def gift(c, x, y, s, yaw=.6, pal='red', op=0., lid=(0, 0, 0), light=0., inside=None, sq=1.):
    """centre-bottom at (x,y); s = half width in px. op>0 → lid removed, moved by lid=(dx,dy,deg)"""
    hi, lo, rib = PAL[pal]; pit = .36; hh = 1.45; dist = 7.
    def pr(X, Y, Z):
        X, Z = X * math.cos(yaw) - Z * math.sin(yaw), X * math.sin(yaw) + Z * math.cos(yaw)
        Y2 = Y * math.cos(pit) + Z * math.sin(pit); Z2 = -Y * math.sin(pit) + Z * math.cos(pit); k = dist / (dist + Z2)
        return (x + X * k * s, y - Y2 * k * s * sq)
    def box(a, y0, y1, ribw, top):
        faces = []
        for i in range(4):
            th = i * math.pi / 2; nx, nz = math.sin(th), -math.cos(th)
            nzr = nx * math.sin(yaw) + nz * math.cos(yaw); nxr = nx * math.cos(yaw) - nz * math.sin(yaw)
            tx, tz = math.cos(th), math.sin(th)
            q = lambda u, Y, nx=nx, nz=nz, tx=tx, tz=tz: pr(nx * a + tx * u * a, Y, nz * a + tz * u * a)
            faces.append((nzr, nxr, q))
        return faces
    def face(q, y0, y1, nzr, nxr, inner=False):
        b = cl(.55 + .35 * -nxr + .25 * -nzr, .25, 1.05) if not inner else .22
        A, B = q(0, y1), q(0, y0); f = mix(0xFF000000, hi, b); g = mix(0xFF000000, lo, b)
        pts = [q(-1, y0), q(1, y0), q(1, y1), q(-1, y1)]; p = P(); p.setShader(lin(A[0], A[1], B[0], B[1], [f, g])); c.drawPath(poly(pts), p)
        if inner: return
        rg = P(); rg.setShader(lin(A[0], A[1], B[0], B[1], [mix(0xFF000000, 0xFFFFE08A, b), mix(0xFF000000, 0xFFD18A1C, b)])); c.drawPath(poly([q(-.17, y0), q(.17, y0), q(.17, y1), q(-.17, y1)]), rg)
    sh = P(0xFF000000, .38, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s * .16)); c.drawOval(skia.Rect.MakeXYWH(x - s * 1.6, y - s * .12, s * 3.2, s * .75), sh)
    body = box(1, 0, hh, .17, False)
    if op > 0:
        for nzr, nxr, q in body:
            if nzr > 0: face(q, 0, hh, nzr, nxr, True)
        if light > 0: spr(c, glow(0xFFFFD98A), *pr(0, hh * .7, 0), s * 2.0, light); spr(c, glow(LIME), *pr(0, hh * .8, 0), s * 1.4, light * .6)
        if inside: inside()
    for nzr, nxr, q in body:
        if nzr < 0: face(q, 0, hh, nzr, nxr)
    # lid
    lx, ly = pr(0, hh + .1, 0); c.save(); c.translate(lx + lid[0], ly + lid[1]); c.rotate(lid[2]); c.translate(-lx, -ly)
    lb = box(1.09, 0, 0, 0, True); y0, y1 = hh - .12, hh + .24
    for nzr, nxr, q in lb:
        if nzr < 0:
            b = [q(-1, y0), q(1, y0), q(1, y0 - .10), q(-1, y0 - .10)]
            if op <= 0: c.drawPath(poly(b), P(0xFF000000, .28))
            face(q, y0, y1, nzr, nxr)
    k = 1.09; T = [pr(-k, y1, -k), pr(k, y1, -k), pr(k, y1, k), pr(-k, y1, k)]; p = P(); p.setShader(lin(*T[0], *T[2], [mix(hi, WHITE, .20), hi])); c.drawPath(poly(T), p)
    for a, b in (((-.18, -k), (.18, k)), ((-k, -.18), (k, .18))):
        q = [pr(a[0], y1, a[1]), pr(b[0], y1, a[1]), pr(b[0], y1, b[1]), pr(a[0], y1, b[1])]; p = P(); p.setShader(lin(*q[0], *q[2], [0xFFFFE9A6, 0xFFF0B43C])); c.drawPath(poly(q), p)
    bx, by = pr(0, y1, 0)
    for sgn in (-1, 1):
        L = skia.Path(); L.moveTo(bx, by); L.cubicTo(bx + sgn * s * .25, by - s * .75, bx + sgn * s * 1.0, by - s * .72, bx + sgn * s * .82, by - s * .20); L.cubicTo(bx + sgn * s * .72, by + s * .06, bx + sgn * s * .3, by + s * .05, bx, by); L.close()
        p = P(); p.setShader(lin(bx, by - s * .6, bx + sgn * s * .5, by + s * .1, [0xFFFFF0B8, 0xFFF3B53A, 0xFFB87414])); c.drawPath(L, p)
        I = skia.Path(); I.moveTo(bx + sgn * s * .14, by - s * .08); I.cubicTo(bx + sgn * s * .32, by - s * .48, bx + sgn * s * .74, by - s * .50, bx + sgn * s * .66, by - s * .20); I.cubicTo(bx + sgn * s * .58, by - s * .04, bx + sgn * s * .3, by - s * .02, bx + sgn * s * .14, by - s * .08); I.close(); c.drawPath(I, P(0xFF8A5209, .75))
    p = P(); p.setShader(lin(bx, by - s * .2, bx, by + s * .12, [0xFFFFF0B8, 0xFFD9952A])); rr(c, bx - s * .15, by - s * .20, s * .30, s * .28, s * .10, p); c.restore()
    return pr(0, hh, 0)
def star(c, x, y, r, rot=0., a=1.):
    pts = [(x + (r if i % 2 == 0 else r * .45) * math.sin(rot + i * math.pi / 5), y - (r if i % 2 == 0 else r * .45) * math.cos(rot + i * math.pi / 5)) for i in range(10)]
    spr(c, glow(GOLD), x, y, r * 4, .8 * a); p = P(); p.setShader(lin(x, y - r, x, y + r, [0xFFFFF6D0, 0xFFFFC23E])); p.setAlphaf(a); c.drawPath(poly(pts), p)
def tree(c, x, y, h, t, grow=1., gold=False, N=430):
    """light tree, base centre (x,y)"""
    it = []; spr(c, glow(GOLD if gold else GREEN), x, y - h * .36 * grow, h * .62, .30 * grow)
    for i in range(N):
        u = i / N
        if u > grow: break
        r = (1 - u) ** .92 * h * .36 + 4; th = u * 9.5 * 2 * math.pi + t * 1.1; z = math.sin(th); it.append((z, x + r * math.cos(th), y - u * h * .94 + r * .20 * z, i))
    it.sort()
    for z, X, Y, i in it:
        k = GOLD if gold or i % 4 in (0, 2) else (RED if i % 8 == 1 else (LIME if i % 8 == 5 else 0xFF37D48C)); d = .5 + .5 * z
        spr(c, glow(k), X, Y, lerp(13, 30, d) * h / 700, lerp(.35, 1., d) * (.75 + .25 * math.sin(t * 5 + i * 2.1)))
    if grow >= 1: star(c, x, y - h * .985, h * .055, .12 * math.sin(t * 2))
MARK = []
def load_mark():
    for d in ("M16 42.5C16 38.9101 19.9101 36.6801 23.0068 38.5209L41.0068 49.2209C43.9072 50.9456 45.6921 54.0738 45.6921 57.4624V70.5376C45.6921 73.9262 43.9072 77.0544 41.0068 78.7791L23.0068 89.4791C19.9101 91.3199 16 89.0899 16 85.5V42.5Z",
              "M39 30.5C39 26.9101 42.9101 24.6801 46.0068 26.5209L68.0068 39.6209C70.9072 41.3456 72.6921 44.4738 72.6921 47.8624V80.1376C72.6921 83.5262 70.9072 86.6544 68.0068 88.3791L46.0068 101.479C42.9101 103.32 39 101.09 39 97.5V30.5Z",
              "M64 19.5C64 15.9101 67.9101 13.6801 71.0068 15.5209L94.0068 29.2209C96.9072 30.9456 98.6921 34.0738 98.6921 37.4624V90.5376C98.6921 93.9262 96.9072 97.0544 94.0068 98.7791L71.0068 112.479C67.9101 114.32 64 112.09 64 108.5V19.5Z"):
        MARK.append(svgpath(d))
def svgpath(d):
    import re
    p = skia.Path()
    x = y = 0
    for cmd, arg in re.findall(r'([MLCVHZ])([^MLCVHZ]*)', d):
        n = [float(v) for v in re.findall(r'-?[\d.]+', arg)]
        if cmd == 'M': x, y = n; p.moveTo(x, y)
        elif cmd == 'L': x, y = n; p.lineTo(x, y)
        elif cmd == 'V': y = n[0]; p.lineTo(x, y)
        elif cmd == 'C':
            for i in range(0, len(n), 6): p.cubicTo(*n[i:i + 6]); x, y = n[i + 4:i + 6]
        elif cmd == 'Z': p.close()
    return p
load_mark()
def logo(c, x, y, size, a=1.):
    """mark + wordmark centred at x"""
    f = font(size, 'Bold'); tw = f.measureText('Dynavids'); m = size * 1.25; X = x - (m * .72 + size * .22 + tw) / 2
    c.save(); c.translate(X - m * .125, y - m / 2); c.scale(m / 128, m / 128)
    for i, q in enumerate(MARK): p = P(); p.setShader(lin(30, 20, 90, 105, [LIME, TEAL])); p.setAlphaf(a * (.55, .8, 1)[i]); c.drawPath(q, p)
    c.restore(); text(c, 'Dynavids', X + m * .72 + size * .22, y, size, 'Bold', a=a, align=0)
@functools.lru_cache(24)
def clip(k, i): return skia.Image.open(f'{D}clips/{k}{i:04d}.jpg')
def card(c, k, t, x, y, w, rot=0., a=1., dim=0.):
    h = w * 16 / 9; i = 1 + int(cl(t, 0, 5.9) * FPS); c.save(); c.translate(x, y); c.rotate(rot); r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); R_ = skia.RRect.MakeRectXY(r, w * .075, w * .075)
    c.drawRRect(skia.RRect.MakeRectXY(r.makeOffset(0, 18), w * .075, w * .075), P(0xFF000000, .5 * a, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)))
    c.save(); c.clipRRect(R_, True); c.drawImageRect(clip(k, i), r, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(Alphaf=a))
    if dim: c.drawRect(r, P(0xFF04100C, dim))
    c.restore(); c.drawRRect(R_, P(WHITE, .9 * a, Style=skia.Paint.kStroke_Style, StrokeWidth=5)); c.restore()
def burst(c, x, y, t, R_, k, seed, N=54):
    if t < 0 or t > 1.7: return
    rd = random.Random(seed); e = 1 - math.exp(-3.2 * t); a = (1 - t / 1.7) ** 1.3
    spr(c, glow(k), x, y, R_ * 1.1 * (1 - t / 1.7), .5 * a)
    for i in range(N):
        th = i / N * 2 * math.pi + rd.random() * .2; q = R_ * rd.choice((.55, .78, 1.)) * rd.uniform(.92, 1.05); kk = k if i % 3 else 0xFFFFF0C0
        for j in range(4):
            tt = max(0, t - j * .045); ee = 1 - math.exp(-3.2 * tt); X = x + q * ee * math.cos(th); Y = y + q * ee * math.sin(th) + 95 * tt * tt
            spr(c, glow(kk), X, Y, (15 - 2.6 * j), a * (1 - j * .23))

# ---------- scenes (T = global time, t = local) ----------
def word(T, vo, at, d=.32): return cl((T - VO[vo] - at) / d)
def s1(c, t, T):
    pop = .38; cx = W / 2; by = 1500 if V else 985; s = 215 if V else 130; o = t - pop
    amp = ss(t / pop) if o < 0 else 0; wob = amp * math.sin(t * 46) * 5
    if o > 0:   # beam
        a = out(o / .25) * (.75 + .1 * math.sin(t * 7)); top = 300 if V else 150; y0 = by - s * 1.5
        for w, k, aa in ((2.6, 0xFFFFD27A, .34), (1.5, LIME, .20)):
            p = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)); p.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, top)], [col(k, aa * a), col(k, 0)])); c.drawPath(poly([(cx - s * .75, y0), (cx + s * .75, y0), (cx + s * w, top), (cx - s * w, top)]), p)
    def toks():
        if o < 0: return
        rd = random.Random(11)
        for i in range(40):
            d = rd.random() * 1.1; q = o - d
            if q < 0: rd.random(); rd.random(); rd.random(); continue
            vx = rd.uniform(-1, 1) * (620 if V else 640); vy = rd.uniform(1000, 1750) * (1 if V else .72); sp = rd.uniform(3, 7)
            X = cx + vx * q * (1 / (1 + .28 * q)); Y = by - s * 1.3 - vy * q + 1150 * (1 if V else .8) * q * q
            if Y < H + 60: token(c, X, Y, (30 if V else 24) * (1 + .4 * (i % 3 == 0)), sp * q + i, 1, vx * q * .06)
    c.save(); c.translate(cx, by); c.rotate(wob); c.translate(-cx, -by)
    sq = 1 + (.10 * math.exp(-7 * o) * math.cos(26 * o) if o > 0 else -.05 * amp)
    gift(c, cx, by, s, .62 + .05 * math.sin(t), 'red', 1 if o > 0 else 0, (520 * o, -3300 * o, 260 * o) if o > 0 else (0, 0, 0), out(o / .2) if o > 0 else 0, toks, sq); c.restore()
    if o > 0: burst(c, cx, by - s * 1.5, o, 420 if V else 330, 0xFFFFD27A, 3, 40)
    ny, ns, nu, uy = (700, 330, 480, 905) if V else (345, 235, 185, 490); u = back(o / .5, 1.6) if o > 0 else 0; yy = lerp(by - s * 1.6, ny, out(o / .42)) if o > 0 else 0
    if o > 0:
        text(c, '+50%', cx - 6, yy, ns, 'Black', sh='brand', sc=max(.05, u) * (1 + .012 * math.sin(t * 4)), gl=34, glc=0xFFB6F24A)
        text(c, 'UP TO', cx, nu, 74 if V else 54, 'ExtraBold', a=out((o - .18) / .25), sh='gold')
        text(c, 'more video credits', cx, uy, 84 if V else 62, 'Bold', a=out((T - VO['s1'] - .95) / .3))
    q = word(T, 's1', 2.27)
    if q > 0:
        w = 420 if V else 330; h = 104 if V else 80; y = 1045 if V else 592; c.save(); c.translate(cx, y); k = back(q); c.scale(k, k); rr(c, -w / 2, -h / 2, w, h, h / 2, P(WHITE)); text_plain(c, 'Same price', 0, 0, h * .54, 0xFF0B1F18); c.restore()
def text_plain(c, txt, x, y, size, color, w='ExtraBold', a=1., align=.5):
    f = font(size, w); c.drawString(txt, x - f.measureText(txt) * align, y + size * .364, f, P(color, a))
def s2(c, t, T):
    cx = W / 2; tree(c, cx, 1640 if V else 985, 900 if V else 560, T, ss(t / .7) if t < .7 else 1)
    a = out((t - .15) / .3); logo(c, cx, 360 if V else 150, 74 if V else 58, a); k = back((t - .3) / .45)
    if t > .3: text(c, 'Holiday Sale', cx, 520 if V else 268, fit('Holiday Sale', 900 if V else 760, 'Black'), 'Black', sh='gold', sc=k, gl=26, glc=0xFFFFB02E)
def s3(c, t, T):
    cx = W / 2; topic = 'How ChatGPT actually works'; bw, bh, by = (880, 118, 400) if V else (800, 92, 190); a = out(t / .3)
    rr(c, cx - bw / 2, by - bh / 2 + 24 * (1 - a), bw, bh, bh / 2, P(WHITE, a)); n = int(cl((t - .2) / 1.0) * len(topic)); sz = bh * .42; f = font(sz, 'Bold'); x0 = cx - bw / 2 + bh * .5
    y = by + 24 * (1 - a); text_plain(c, topic[:n], x0, y, sz, 0xFF0B1F18, 'Bold', a, 0)
    if t < 1.5 and int(t * 4) % 2 == 0: rr(c, x0 + f.measureText(topic[:n]) + 5, y - sz * .55, 5, sz * 1.1, 2, P(0xFF1FA96B, a))
    pr = 1 - .14 * math.sin(math.pi * cl((t - 1.28) / .22)); token(c, cx + bw / 2 - bh * .5, y, bh * .36 * pr, 0, a)
    g = t - 1.45; w, cy = (468, 960) if V else (338, 590)
    if g > 0:
        q = out((g - .25) / .55); off = (330 if V else 320) * q
        if q > 0:
            card(c, 'b', t - 1.5, cx - off, cy + 26, w * .80, -9 * q, q, .28); card(c, 'c', t - 1.5, cx + off, cy + 26, w * .80, 9 * q, q, .28)
        k = max(.05, back(g / .5, 1.3)); card(c, 'a', t - 1.45, cx, lerp(by, cy, out(g / .4)), w * k)
    wy, fs = (1470, 58) if V else (972, 48); names = ['Script', 'Voice', 'Animation']; at = [0, .39, .95]; f = font(fs, 'ExtraBold'); pad = fs * .62; ws = [f.measureText(n) + 2 * pad for n in names]; gap = 22; X = cx - (sum(ws) + 2 * gap) / 2
    for n, u, ww in zip(names, at, ws):
        q = word(T, 's3b', u)
        if q > 0:
            c.save(); c.translate(X + ww / 2, wy); k = back(q); c.scale(k, k); p = P(); p.setShader(brand(-ww / 2, ww / 2)); hh = fs * 1.75; rr(c, -ww / 2, -hh / 2, ww, hh, hh / 2, p); text_plain(c, n, 0, 0, fs, 0xFF06201A); c.restore()
        X += ww + gap
def plans(c, t, T, vo, names, pals, ats, pct, num_at):
    cx = W / 2; n = len(names); q = word(T, vo, num_at, .55); up0 = (-330 if V else -170) * (1 - ss((T - VO[vo] - num_at + .25) / .40)); c.save(); c.translate(0, up0); s = (116 if n == 2 else 96) if V else (84 if n == 2 else 74); gx = (400 if n == 2 else 318) if V else (360 if n == 2 else 310); gy, ly = (1430, 1552) if V else (858, 934)
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * gx; d = out((t - .05 - .08 * i) / .35); hop = word(T, vo, ats[i], .5); jump = math.sin(math.pi * hop) * (92 if V else 55); joy = math.sin(math.pi * cl((q - .1 * i) * 1.2)) * (40 if V else 24)
        gift(c, x, gy - jump - joy - (1 - d) * 500, s, .62 + .5 * out(hop) * (1 if i % 2 else -1) * .0 + .12 * math.sin(T * 1.6 + i), pals[i], sq=1 + .05 * math.sin(math.pi * 2 * hop))
        if hop > 0: text(c, names[i], x, ly, (66 if n == 2 else 58) if V else (54 if n == 2 else 48), 'ExtraBold', a=out(hop * 2))
    # credit bar: extra part drawn to scale against the plan's own credits
    bw, bh, by = (580, 92, 985) if V else (560, 70, 545); full = bw * (1 + pct / 100); e = out(q); x0 = cx - lerp(bw, full, e) / 2; a = out((t - .1) / .3)
    if e > 0:
        ew = bw * pct / 100 * e; p = P(); p.setShader(brand(x0 + bw, x0 + full)); path = skia.Path(); path.addRoundRect(skia.Rect.MakeXYWH(x0 + bw - bh, by - bh / 2, ew + bh, bh), bh / 2, bh / 2)
        spr(c, glow(LIME), x0 + bw + ew / 2, by, 240, .5 * e); c.drawPath(path, p)
    rr(c, x0, by - bh / 2, bw, bh, bh / 2, P(WHITE, a)); text_plain(c, 'Your plan’s credits', x0 + bw / 2, by, bh * .46, 0xFF0B1F18, 'Bold', a)
    if e > 0: text_plain(c, 'Extra', x0 + bw + bw * pct / 200 + 2, by, bh * .46, 0xFF06201A, 'ExtraBold', cl(q * 2 - 1))
    c.restore()
    if e > 0:
        ny, ns, ey = (600, 330, 800) if V else (290, 230, 432); v = int(round(pct * out(q * 1.15)))
        text(c, f'+{v}%', cx - 6, ny, ns, 'Black', sh='brand', sc=max(.05, back(q, 1.4)), gl=34, glc=0xFFB6F24A); text(c, 'extra credits', cx, ey, 92 if V else 68, 'Bold', a=cl(q * 2 - .6))
        k = T - VO[vo] - num_at; burst(c, cx, ny, k, 520 if V else 420, GOLD, pct, 48)
def s4(c, t, T): plans(c, t, T, 's4', ['Lite', 'Starter'], ['red', 'green'], [.22, .62], 30, 1.80)
def s5(c, t, T): plans(c, t, T, 's5', ['Pro', 'Studio', 'Business'], ['red', 'green', 'navy'], [.26, .60, 1.15], 50, 2.05)
def s6(c, t, T):
    cx = W / 2; w, h, y = (800, 150, 620) if V else (720, 118, 290); a = out(t / .3); y += (330 if V else 230) * (1 - ss((T - VO['s6'] - 1.75) / .45)); u = ss(cl((T - VO['s6'] - 1.08) / .3)); rr(c, cx - w / 2, y - h / 2, w, h, h / 2, P(0xFF0A1F19, .85 * a)); rr(c, cx - w / 2, y - h / 2, w, h, h / 2, P(WHITE, .35 * a, Style=skia.Paint.kStroke_Style, StrokeWidth=3))
    tx = cx - w / 2 + 10 + u * (w / 2 - 10); p = P(); p.setShader(brand(tx, tx + w / 2)); p.setAlphaf(a); rr(c, tx, y - h / 2 + 10, w / 2 - 10, h - 20, h / 2 - 10, p)
    for i, n in enumerate(('Monthly', 'Yearly')): on = 1 - u if i == 0 else u; text_plain(c, n, cx + (i - .5) * (w / 2), y, h * .40, mix(WHITE, 0xFF06201A, on), 'ExtraBold', a)
    q = cl((T - VO['s6'] - 2.05) / .55)
    if q > 0:
        k = 1 if V else .72; ly = y + h / 2 + 10; tl = (170 if V else 90); sw = 13 * math.exp(-1.1 * (q * .55)) * math.sin((T - VO['s6'] - 2.05) * 5.2) * math.exp(-.9 * (T - VO['s6'] - 2.05)); c.save(); c.translate(cx, ly); c.rotate(sw); c.scale(1, 1); dy = (1 - back(q, 1.2)) * -160; al = out(q * 2)
        c.drawLine(0, 0, 0, tl + dy, P(GOLD, al, Style=skia.Paint.kStroke_Style, StrokeWidth=6)); c.translate(0, tl + dy); c.scale(k, k); w2, h2 = 350, 420; tag = poly([(-90, 0), (90, 0), (w2, 130), (w2, h2), (-w2, h2), (-w2, 130)])
        g = P(a=al); g.setShader(goldsh(0, h2)); g.setAlphaf(al); g.setPathEffect(skia.CornerPathEffect.Make(38)); c.drawPath(tag, P(0xFF000000, .4 * al, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30))); c.drawPath(tag, g); c.drawCircle(0, 58, 20, P(0xFF0B1F18, al)); text_plain(c, 'Same', 0, 190, 128, 0xFF2A1903, 'Black', al); text_plain(c, 'price', 0, 318, 128, 0xFF2A1903, 'Black', al); c.restore()
def s7(c, t, T):
    cx = W / 2; w, h, cy = (640, 700, 1010) if V else (470, 510, 640); text(c, 'Offer ends', cx, 480 if V else 235, 130 if V else 92, 'ExtraBold', a=out(t / .3), sc=max(.05, back(t / .4, 1.2)))
    pages = [('DECEMBER', '29'), ('DECEMBER', '30'), ('DECEMBER', '31'), ('JANUARY', '1')]; f0, fd = .30, .30; k = (t - f0) / fd; i = int(cl(math.floor(k), 0, 3)); u = cl(k - i) if k > 0 and i < 3 else 0; a = out(t / .25); y0 = cy - h / 2
    c.drawRoundRect(skia.Rect.MakeXYWH(cx - w / 2, y0 + 26, w, h), 44, 44, P(0xFF000000, .5 * a, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 34)))
    def page(j, sy=1., sh=0.):
        c.save(); c.translate(cx, y0); c.scale(1, sy); m, d = pages[j]; R_ = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, 0, w, h), 44, 44); c.save(); c.clipRRect(R_, True); c.drawRect(skia.Rect.MakeXYWH(-w / 2, 0, w, h), P(0xFFFDFBF4, a)); hd = h * .24; p = P(); p.setShader(lin(0, 0, 0, hd, [0xFFF04A5C, 0xFFB51C33] if j < 3 else [0xFFFFDB7A, 0xFFE09A25])); p.setAlphaf(a); c.drawRect(skia.Rect.MakeXYWH(-w / 2, 0, w, hd), p)
        text_plain(c, m, 0, hd * .56, hd * .42, WHITE if j < 3 else 0xFF2A1903, 'ExtraBold', a); text_plain(c, d, 0, hd + (h - hd) * .5, h * .52, 0xFF10231C if j < 3 else 0xFF0B1F4A, 'Black', a)
        if sh: c.drawRect(skia.Rect.MakeXYWH(-w / 2, 0, w, h), P(0xFF000000, sh))
        c.restore(); c.restore()
    if i < 3 and u > 0: page(i + 1); page(i, max(.01, math.cos(u * math.pi / 2)), .4 * u)
    else: page(i if k < 3 else 3)
    for x in (-w * .27, w * .27): rr(c, cx + x - 11, y0 - 34, 22, 74, 11, P(0xFFD5DCE6, a))
def s8(c, t, T):
    cx = W / 2; logo(c, cx, 400 if V else 185, 84 if V else 64, out(t / .3)); k = back((t - .1) / .5, 1.3)
    if t > .1: text(c, 'Start 2027', cx, 600 if V else 335, fit('Start 2027', 840 if V else 660, 'Black'), 'Black', sh='gold', sc=max(.05, k), gl=30, glc=0xFFFFB02E)
    text(c, 'with more videos', cx, 760 if V else 462, 96 if V else 74, 'ExtraBold', a=word(T, 's8a', .85))
    q = word(T, 's8b', 0, .4)
    if q > 0:
        w, h, y = (820, 150, 990) if V else (680, 120, 640); k = back(q) * (1 + .018 * math.sin((T - VO['s8b']) * 4.4)); c.save(); c.translate(cx, y); c.scale(k, k); spr(c, glow(LIME), 0, 0, w * .62, .35); p = P(); p.setShader(brand(-w / 2, w / 2)); rr(c, -w / 2, -h / 2, w, h, h / 2, p); text_plain(c, 'app.dynavids.com', 0, 0, h * .47, 0xFF06201A); c.restore()
    a = cl((T - VO['s8b'] - .5) / .4); fs, y = (36, 1130) if V else (28, 752); text(c, 'Until 1 January 2027, 11:59 PM IST', cx, y, fs, 'SemiBold', a=.92 * a); text(c, 'Paid plans, once per user. Top-up packs not included.', cx, y + fs * 1.5, fs, 'Medium', a=.75 * a)
SCN = [s1, s2, s3, s4, s5, s6, s7, s8]
FW = [(24.30, .24, .20, .30, GOLD), (24.55, .80, .16, .26, 0xFF8FB0FF), (26.0, .16, .30, .24, GOLD), (26.5, .86, .26, .28, 0xFFFF9AA8), (27.3, .5, .10, .26, 0xFFB6F24A), (28.4, .14, .17, .24, 0xFF8FB0FF), (29.0, .87, .38, .22, GOLD), (29.8, .28, .09, .26, GOLD), (30.5, .8, .13, .28, 0xFFB6F24A), (31.2, .15, .36, .24, 0xFFFF9AA8), (31.6, .6, .08, .24, GOLD)]
def frame(T):
    s = skia.Surface(W, H); c = s.getCanvas(); n = ss((T - 24.0) / .7); backdrop(c, T, n)
    for t0, x, y, r, k in FW: burst(c, x * W, y * H + (60 if V else 30), T - t0, r * W, k, int(t0 * 10))
    snowfall(c, T, n, False); two(c, GR, n) if n in (0, 1) else (c.drawImage(GR[0], 0, 0), c.drawImage(GR[1], 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=n)))
    if T > SC[7]:
        g = ss((T - SC[7]) / .9)
        for x in ((.17, .83) if V else (.10, .90)): tree(c, x * W, (1690 if V else 1000), 430 if V else 330, T, g if g < 1 else 1, True, 240)
    lights(c, T, n)
    for i, f in enumerate(SCN):
        a, b = SC[i], SC[i + 1]
        if a <= T < b:
            o = 1. if i == 7 else cl((b - T) / .16); lay = o < 1
            if lay: c.saveLayerAlphaf(None, o) if hasattr(c, 'saveLayerAlphaf') else c.saveLayerAlpha(None, int(255 * o)); c.translate(0, -36 * (1 - o))
            f(c, T - a, T)
            if lay: c.restore()
    snowfall(c, T, n, True); return s
def raw(i): return frame(i / FPS).toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3].tobytes()
if __name__ == '__main__':
    if sys.argv[2] == 'still':
        for q in sys.argv[3:]: frame(float(q)).makeImageSnapshot().save(f'{D}chk/{sys.argv[1]}_{float(q):05.2f}.png', skia.kPNG)
    else:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', D + 'mix.wav', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', str(TOT), '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
        with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 4) as p:
            for b in p.imap(raw, range(int(TOT * FPS)), 4): ff.stdin.write(b)
        ff.stdin.close(); sys.exit(ff.wait())
