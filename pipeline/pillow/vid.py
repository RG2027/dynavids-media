import sys, os, math, subprocess, wave
import numpy as np
from lib import *
VID = sys.argv[1]; OUT = sys.argv[2]

if V:
    HDR_Y = 120; HB = (70, 250, 940, 340); VB = (90, 650, 900, 980); HF = 92
else:
    HDR_Y = 40; HB = (60, 118, 960, 200); VB = (150, 352, 780, 650); HF = 64
s = VB[2] / 900

def header(fr, a):
    if a <= 0: return
    lsz = 58 if V else 44; f = font('d', 44 if V else 34); txt = timg('Dynavids', f)
    tw = lsz + 14 + txt.width; x0 = (W - tw) / 2
    put(fr, logo(lsz), x0, HDR_Y, a); put(fr, txt, x0 + lsz + 14, HDR_Y + (lsz - txt.height) / 2 - 2, a)
    if V: ctext(fr, 'app.dynavids.com', font('m', 34), W / 2, 1730, SOFT, a)

def pill(txt, f, fg=DARK, bg_=LIME, padx=34, h=None, outline=None, ck=False):
    t = timg(txt, f, fg); h = h or int(t.height * 1.7); cw = int(h * 0.55) if ck else 0
    w = int(t.width + 2 * padx + cw)
    im = rrect(w, h, h / 2, bg_, outline, 2 if outline else 0)[0].copy()
    if ck: check(ImageDraw.Draw(im), padx * 0.8, h * 0.3, h * 0.4, fg)
    im.alpha_composite(t, (int(padx + cw), int((h - t.height) / 2)))
    return im

def kick(fr, txt, y, lt, oa):
    e = eb(pr(lt, 0.0, 0.4))
    if e > 0.01: putc(fr, pill(txt, font('s', 34 if V else 28), ck=False), W / 2, y, oa * clamp(e), e)

def outro(fr, lt, oa, dur, head, foot):
    if V: lsz, lcy, wm, wy, hs_, hy, by_, fy = 230, 560, 130, 720, 74, 900, 1100, 1300
    else: lsz, lcy, wm, wy, hs_, hy, by_, fy = 170, 220, 96, 345, 56, 485, 620, 790
    e = eb(pr(lt, 0.0, 0.5)); putc(fr, logo_glow, W / 2, lcy, 0.9 * eo(pr(lt, 0, 0.5)), 0.6 + 0.6 * e * lsz / 300)
    putc(fr, logo(lsz), W / 2, lcy, eo(pr(lt, 0, 0.3)), max(0.05, e))
    ew = eo(pr(lt, 0.2, 0.65)); ctext(fr, 'Dynavids', font('d', wm), W / 2, wy + (1 - ew) * 40, INK, ew)
    headline(fr, head, hs_, (60, hy, W - 120, hs_ * 2.4), lt, 1.0, t0=0.4, valign='t')
    pe = eb(pr(lt, 0.8, 1.25))
    if pe > 0.01:
        f = font('d', 56 if V else 44); t = timg('app.dynavids.com', f, DARK); pw_, ph_ = t.width + (100 if V else 80), (120 if V else 96)
        p = gradient(int(pw_), int(ph_)); p.putalpha(rmask(int(pw_), int(ph_), int(ph_ / 2))); p.alpha_composite(t, (int((pw_ - t.width) / 2), int((ph_ - t.height) / 2)))
        pulse = 1 + 0.025 * math.sin(max(0, lt - 1.3) * 4.2)
        putc(fr, glow_pill(int(pw_), int(ph_)), W / 2, by_ + 60 + ph_ / 2, 0.6 * clamp(pe), pe * pulse)
        putc(fr, p, W / 2, by_ + 60 + ph_ / 2, clamp(pe), pe * pulse)
    fe = eo(pr(lt, 1.2, 1.7))
    if fe > 0: ctext(fr, foot, font('m', 34 if V else 28), W / 2, fy + 60, SOFT, fe)

def row(fr, x, y, w, h, txt, a, ok=True, sub=None, color=LIME):
    im = rrect(w, h, 20 * s, CARD, LINE, 2)[0].copy(); d = ImageDraw.Draw(im)
    if ok: check(d, 24 * s, h * 0.33, h * 0.34, color)
    t = timg(txt, font('s', 34 * s)); im.alpha_composite(t, (int(70 * s), int((h - t.height) / 2 - (12 * s if sub else 0))))
    if sub:
        t2 = timg(sub, font('m', 24 * s), SOFT); im.alpha_composite(t2, (int(70 * s), int(h / 2 + 6 * s)))
    put(fr, im, x, y, a)

# ================= VIDEO A: Projects =================
def a_hook(fr, lt, oa, dur):
    kick(fr, 'NEW IN DYNAVIDS', 300 if V else 120, lt, oa)
    headline(fr, 'Still re-typing your *brand* *rules* for every video?', 100 if V else 70, (70, 420 if V else 190, 940, 360 if V else 250), lt, oa, t0=0.2)
    x, y, w, h = (130, 900, 820, 760) if V else (230, 500, 620, 460)
    ch = int(h / 3.6)
    for k in range(3):
        e = eo(pr(lt, 0.6 + k * 0.28, 1.1 + k * 0.28)); cy = y + k * (ch * 1.12) + (1 - e) * 60
        im = rrect(w, ch, 24 * s, CARD, LINE, 2)[0].copy(); d = ImageDraw.Draw(im)
        f = font('m', 30 * (1.0 if V else 0.8))
        d.text((30, 22), f'Video {k + 1} prompt', font=f, fill=SOFT)
        for j, lw in enumerate([0.85, 0.7, 0.5]):
            d.rounded_rectangle((30, 76 + j * 34 * (1 if V else .8), 30 + (w - 60) * lw, 92 + j * 34 * (1 if V else .8)), 8, fill=SKEL)
        put(fr, im, x, cy, e * oa)
        if k > 0:
            se = eo(pr(lt, 1.0 + k * 0.28, 1.3 + k * 0.28))
            if se > 0:
                t = timg('same again', font('s', 30 if V else 24), ORANGE); put(fr, t, x + w - t.width - 30, cy + 18, se * oa)

def a_instr(fr, lt, oa, dur):
    headline(fr, 'Save your instructions *once*', HF, HB, lt, oa)
    x, y, w, h = VB
    e = eo(pr(lt, 0.1, 0.55)); a = e * oa; cy = y + (1 - e) * 50
    card(fr, x, cy, w, h, 30 * s, a=a)
    ic = rrect(int(70 * s), int(70 * s), 18 * s, LIME)[0]; put(fr, ic, x + 34 * s, cy + 32 * s, a)
    put(fr, timg('Product launch', font('d', 46 * s)), x + 124 * s, cy + 34 * s, a)
    put(fr, timg('Project', font('m', 26 * s), SOFT), x + 126 * s, cy + 88 * s, a)
    tx = x + 34 * s; ty = cy + 150 * s
    for k, tab in enumerate(['Overview', 'Videos', 'Instructions', 'References', 'Chat']):
        on = k == 2
        t = timg(tab, font('s', 26 * s), DARK if on else SOFT); tw = t.width + 36 * s
        if tx + tw > x + w - 20 * s: break
        if on: card(fr, tx, ty, tw, 52 * s, 26 * s, LIME, None, 0, a=a)
        put(fr, t, tx + 18 * s, ty + (52 * s - t.height) / 2, a); tx += tw + 10 * s
    items = ['Guidelines', 'Audience and goal', 'Script and writing style', 'Narration and voice', 'Visual style', 'Language']
    rh = (h - 260 * s) / len(items)
    for k, it in enumerate(items):
        ek = eb(pr(lt, 0.7 + k * 0.32, 1.1 + k * 0.32))
        if ek <= 0.01: continue
        row(fr, x + 34 * s + (1 - ek) * 50, cy + 236 * s + k * rh, w - 68 * s, rh - 16 * s, it, clamp(ek) * oa)
    se = eb(pr(lt, 3.0, 3.35))
    if se > 0.01:
        p = pill('Saved', font('s', 28 * s), ck=True); putc(fr, p, x + w - 34 * s - p.width / 2, cy + 66 * s, clamp(se) * oa, se)

def a_videos(fr, lt, oa, dur):
    headline(fr, 'Every new video *follows* *them*', HF, HB, lt, oa)
    x, y, w, h = VB
    n = 3; g = 26 * s; tw = int((w - (n - 1) * g) / n); th = int(tw * 16 / 9)
    if th > h * 0.72: th = int(h * 0.72); tw = int(th * 9 / 16)
    x0 = x + (w - (n * tw + (n - 1) * g)) / 2; ty = y + 20 * s
    for k, nm in enumerate(['r3d-finance', 'r3d-story', 'r3d-architecture']):
        ek = eo(pr(lt, 0.2 + k * 0.2, 0.7 + k * 0.2))
        im = tile(cf(clip(nm, tw, th, 1 + k, int(dur * FPS) + 4), lt), int(22 * s))
        put(fr, im, x0 + k * (tw + g), ty + (1 - ek) * 120, ek * oa)
        pe = eb(pr(lt, 1.1 + k * 0.25, 1.45 + k * 0.25))
        if pe > 0.01:
            p = pill('Follows', font('s', 24 * s), ck=True, padx=18 * s)
            putc(fr, p, x0 + k * (tw + g) + tw / 2, ty + th - 30 * s, clamp(pe) * oa, pe)
    le = eo(pr(lt, 2.0, 2.4))
    if le > 0:
        f = font('m', 32 * s)
        ctext(fr, 'In Auto mode and step by step', f, x + w / 2, ty + th + 40 * s, INK, le * oa)
        ctext(fr, 'References too: links, PDFs, docs, notes', f, x + w / 2, ty + th + 92 * s, SOFT, le * oa)

def bubble(txt_lines, f, maxw, me):
    lh = f.size * 1.32; tw = max(f.getlength(l) for l in txt_lines); pad = 26 * s
    w = int(min(maxw, tw + 2 * pad + 6)); h = int(len(txt_lines) * lh + 2 * pad - (lh - f.size * 1.1))
    im = rrect(w, h, 26 * s, (34, 46, 40) if me else CARD, None if me else LINE, 0 if me else 2)[0].copy(); d = ImageDraw.Draw(im)
    for i, l in enumerate(txt_lines): d.text((pad, pad + i * lh - 4), l, font=f, fill=INK)
    return im

def a_chat(fr, lt, oa, dur):
    headline(fr, 'Chat with AI that *knows* *your* *project*', HF, HB, lt, oa)
    x, y, w, h = VB; f = font('m', 32 * s)
    e1 = eo(pr(lt, 0.25, 0.65))
    b1 = bubble(['Plan a 5-part series', 'for launch week'], f, w * 0.8, True)
    by = y + 10 * s; put(fr, b1, x + w - b1.width + (1 - e1) * 60, by, e1 * oa)
    at = eo(pr(lt, 0.5, 0.9))
    if at > 0:
        t = timg('3 videos attached', font('m', 24 * s), SOFT); put(fr, t, x + w - t.width - 8 * s, by + b1.height + 10 * s, at * oa)
    lines = ['1. The problem we solve', '2. How it works', '3. Behind the build', '4. Customer story', '5. Launch day']
    nshow = int(clamp((lt - 1.1) / 1.6) * len(lines) + 0.999) if lt > 1.1 else 0
    ty = by + b1.height + 60 * s
    if lt > 0.9:
        if nshow == 0:
            dots = bubble(['. . .'], f, w, False); put(fr, dots, x, ty, oa)
        else:
            b2 = bubble(lines[:nshow], f, w * 0.86, False); put(fr, b2, x, ty, oa)
    be = eb(pr(lt, 2.9, 3.25))
    if be > 0.01:
        b2h = bubble(lines, f, w * 0.86, False).height
        press = 1 - 0.06 * math.sin(math.pi * pr(lt, 3.45, 3.7))
        p = pill('Make video', font('s', 34 * s), padx=40 * s, ck=False)
        putc(fr, glow_pill(p.width, p.height), x + p.width / 2, ty + b2h + 40 * s + p.height / 2, 0.5 * clamp(be) * oa, be)
        putc(fr, p, x + p.width / 2, ty + b2h + 40 * s + p.height / 2, clamp(be) * oa, be * press)

def a_out(fr, lt, oa, dur): outro(fr, lt, oa, dur, '*Projects.* One workspace for every video.', 'Start free · 150 credits')

# ================= VIDEO B: reliable narration + first video =================
def wave_img(w, h, lt, mode, fixp=0.0):
    im = Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); nb = 44; bw = w / nb
    for i in range(nb):
        tt = i / (nb - 1); speech = tt < 0.28 or tt < fixp
        if speech:
            amp = 0.25 + 0.75 * abs(math.sin(i * 1.7 + lt * 3) * math.sin(i * 0.53 + 1.1))
            col = tuple(int(LIME[c] * (1 - tt) + TEAL[c] * tt) for c in range(3))
        else:
            amp = 0.22 + 0.12 * (i % 4 == 0)
            col = ORANGE if mode == 'flag' else (80, 96, 90)
        bh = h * amp
        d.rounded_rectangle((i * bw + bw * 0.22, (h - bh) / 2, i * bw + bw * 0.78, (h + bh) / 2), bw * 0.25, fill=col)
    return im

def b_hook(fr, lt, oa, dur):
    kick(fr, 'FIXED IN DYNAVIDS', 300 if V else 120, lt, oa)
    headline(fr, 'Captions on screen, but *no* *voice?*', 104 if V else 72, (70, 420 if V else 190, 940, 340 if V else 230), lt, oa, t0=0.2)
    x, y, w, h = (140, 900, 800, 700) if V else (240, 470, 600, 470)
    e = eo(pr(lt, 0.5, 1.0)); a = e * oa
    card(fr, x, y + (1 - e) * 50, w, h, 30 * s, a=a)
    yy = y + (1 - e) * 50
    ctext(fr, '“...and that is why', font('d', 52 * (1 if V else .78)), x + w / 2, yy + h * 0.22, INK, a)
    ctext(fr, 'the price dropped.”', font('d', 52 * (1 if V else .78)), x + w / 2, yy + h * 0.22 + 64 * (1 if V else .78), INK, a)
    wi = wave_img(w - 80, h * 0.26, lt, 'flag' if lt > 1.4 else 'plain'); put(fr, wi, x + 40, yy + h * 0.55, a)
    fe = eb(pr(lt, 1.5, 1.9))
    if fe > 0.01:
        p = pill('Voice gone after 0:04', font('s', 30 if V else 24), fg=DARK, bg_=ORANGE)
        putc(fr, p, x + w / 2, yy + h * 0.88, clamp(fe) * a, fe)

def b_check(fr, lt, oa, dur):
    headline(fr, 'Every take is now *listened* *to*', HF, HB, lt, oa)
    x, y, w, h = VB
    e = eo(pr(lt, 0.1, 0.5)); a = e * oa
    cy = y + h * 0.04
    card(fr, x, cy, w, h * 0.5, 28 * s, a=a)
    put(fr, timg('Speech check', font('s', 38 * s)), x + 36 * s, cy + 30 * s, a)
    fixp = eo(pr(lt, 2.9, 3.7)) * 1.01
    mode = 'flag' if lt > 1.9 else 'plain'
    wv = wave_img(w - 72 * s, h * 0.24, lt, mode, fixp); wx, wy = x + 36 * s, cy + 110 * s
    put(fr, wv, wx, wy, a)
    if lt < 2.9:
        sp = eo(pr(lt, 0.4, 1.9)); lx = wx + (w - 72 * s) * sp
        d = ImageDraw.Draw(fr); d.line((lx, wy - 14 * s, lx, wy + h * 0.24 + 14 * s), fill=INK + (int(220 * a),), width=int(5 * s))
    ry = cy + h * 0.5 + 34 * s; rh = 110 * s
    steps = [(1.9, 'No speech after 0:04', 'Music or noise, not a voice', ORANGE, 2.9),
             (2.8, 'Recorded again', 'With another voice if needed', LIME, 99),
             (3.7, 'Voice all the way through', 'Then the video is made', LIME, 99)]
    for k, (t0, tx, sub, col, t1) in enumerate(steps):
        ek = eb(pr(lt, t0, t0 + 0.35)) * (1 - 0.55 * pr(lt, t1, t1 + 0.3))
        if ek <= 0.01: continue
        row(fr, x + (1 - clamp(ek)) * 50, ry + k * (rh + 18 * s), w, rh, tx, clamp(ek) * oa, ok=True, sub=sub, color=col)

def b_credits(fr, lt, oa, dur):
    headline(fr, 'Your first video fits your *150* *free* *credits*', HF, HB, lt, oa)
    x, y, w, h = VB
    e = eo(pr(lt, 0.1, 0.5)); a = e * oa; cy = y + h * 0.06
    card(fr, x, cy, w, 330 * s, 28 * s, a=a)
    put(fr, timg('Starter credits', font('s', 38 * s)), x + 36 * s, cy + 30 * s, a)
    t = timg('150', font('d', 64 * s), grad=True); put(fr, t, x + w - 36 * s - t.width, cy + 18 * s, a)
    bx, by, bw, bh = x + 36 * s, cy + 150 * s, w - 72 * s, 40 * s
    card(fr, bx, by, bw, bh, bh / 2, (30, 40, 36), None, 0, a=a)
    fe = eo(pr(lt, 0.6, 1.6)); fw = int(bw * 0.62 * fe)
    if fw > bh:
        g = gradient(fw, int(bh)); g.putalpha(rmask(fw, int(bh), int(bh / 2))); put(fr, g, bx, by, a)
    le = eo(pr(lt, 1.5, 1.9))
    if le > 0:
        put(fr, timg('First video', font('m', 28 * s), SOFT), bx, by + bh + 20 * s, a * le)
        p = pill('Fits', font('s', 28 * s), ck=True); put(fr, p, bx + bw - p.width, by + bh + 14 * s, a * le)
    ry = cy + 380 * s
    for k, (t0, tx, sub) in enumerate([(2.0, 'HD look', 'Kept on the free video'), (2.35, 'Premium styles', 'Kept on the free video'),
                                        (2.7, 'Your plan\'s own AI models', 'Write and narrate it')]):
        ek = eb(pr(lt, t0, t0 + 0.35))
        if ek <= 0.01: continue
        row(fr, x + (1 - clamp(ek)) * 50, ry + k * 128 * s, w, 110 * s, tx, clamp(ek) * oa, sub=sub)

def b_out(fr, lt, oa, dur): outro(fr, lt, oa, dur, 'Better videos from the *very* *first* *try.*', 'Start free · 150 credits')

PLANS = {'A': [(a_hook, 3.0), (a_instr, 4.3), (a_videos, 3.6), (a_chat, 4.2), (a_out, 2.7)],
         'B': [(b_hook, 3.2), (b_check, 5.0), (b_credits, 4.0), (b_out, 2.7)]}
import json as _j
import os; VO = os.environ.get("VO_DIR", "vo"); os.makedirs(VO, exist_ok=True)
VOD = _j.load(open(f'{VO}/{VID}.json')); LEAD = 0.35
PLAN = [(fn, LEAD + VOD[i] + (1.3 if i == len(PLANS[VID]) - 1 else 0.4)) for i, (fn, _) in enumerate(PLANS[VID])]
ST = []; t = 0
for _, d in PLAN: ST.append(t); t += d
T = t; HOOKLESS = {0, len(PLAN) - 1}

def frame(t):
    fr = bg.copy()
    put(fr, blob1, W * 0.18 - 560 + 120 * math.sin(t * 0.33), H * 0.22 - 560 + 90 * math.cos(t * 0.29))
    put(fr, blob2, W * 0.88 - 620 + 110 * math.cos(t * 0.27), H * 0.8 - 620 + 100 * math.sin(t * 0.31))
    i = max(k for k in range(len(PLAN)) if ST[k] <= t + 1e-9); lt = t - ST[i]; dur = PLAN[i][1]
    oa = 1.0 if i == len(PLAN) - 1 else 1 - eo(pr(lt, dur - 0.3, dur))
    header(fr, pr(t, ST[1], ST[1] + 0.35) * (1 - pr(t, ST[-1] - 0.3, ST[-1])))
    wp = min(1.0, PLANS[VID][i][1] / dur)
    PLAN[i][0](fr, lt * wp, oa, dur * wp)
    return fr.convert('RGB')

def music(path):
    SR = 44100; n = int(T * SR); rng = np.random.default_rng(11); tt = np.arange(n) / SR
    bed = np.zeros(n)
    chords = [[110, 164.81, 220, 261.63, 329.63], [87.31, 130.81, 174.61, 220, 261.63], [130.81, 196, 261.63, 329.63, 392], [98, 146.83, 196, 246.94, 293.66]]
    bar = 60 / 112 * 4
    for ci in range(int(T / bar) + 1):
        a, b = int(ci * bar * SR), min(n, int((ci + 1) * bar * SR + 0.3 * SR))
        if a >= n: break
        seg = np.zeros(b - a); ts = np.arange(b - a) / SR
        for j, f in enumerate(chords[ci % 4]): seg += (1 - j * 0.12) * np.sin(2 * np.pi * f * ts + j)
        env = np.minimum(1, ts / 0.25) * np.minimum(1, (b - a - np.arange(b - a)) / (0.3 * SR))
        bed[a:b] += seg * env
    bed /= np.abs(bed).max(); bed *= 0.22
    beat = 60 / 112; kl = int(0.3 * SR); kt = np.arange(kl) / SR
    kick_ = np.sin(2 * np.pi * (48 * kt + 3.8 * (1 - np.exp(-kt / 0.05)))) * np.exp(-kt / 0.1)
    hl = int(0.05 * SR); hat = rng.standard_normal(hl) * np.exp(-np.arange(hl) / SR / 0.012); hat = np.diff(hat, prepend=0)
    b = 0.0
    while b < T - 1.2:
        a = int(b * SR); bed[a:a + kl] += 0.5 * kick_[:n - a]
        a2 = int((b + beat / 2) * SR)
        if a2 + hl < n: bed[a2:a2 + hl] += 0.18 * hat
        b += beat
    for st in ST[1:]:
        wl = int(0.5 * SR); a = int((st - 0.42) * SR); noise = rng.standard_normal(wl)
        for _ in range(3): noise = np.convolve(noise, np.ones(8) / 8, 'same')
        env = np.concatenate([np.linspace(0, 1, int(wl * 0.8)) ** 2, np.linspace(1, 0, wl - int(wl * 0.8))])
        bed[a:a + wl] += 0.35 * noise / np.abs(noise).max() * env
    fl = int(1.0 * SR); bed[-fl:] *= np.linspace(1, 0, fl); bed[:200] *= np.linspace(0, 1, 200)
    bed *= 0.9 / np.abs(bed).max()
    import soundfile as sf
    vo = np.zeros(n)
    for i in range(len(PLAN)):
        v, vsr = sf.read(f'{VO}/{VID}{i}.wav')
        v = np.interp(np.arange(int(len(v) * SR / vsr)) * vsr / SR, np.arange(len(v)), v)
        a = int((ST[i] + LEAD) * SR); vo[a:a + len(v)] += v[:n - a]
    vo *= 0.95 / np.abs(vo).max()
    envv = np.convolve(np.abs(vo), np.ones(4410) / 4410, 'same'); duck = 1 - 0.72 * np.clip(envv / 0.04, 0, 1)
    bed = vo + 0.32 * bed * duck; bed *= 0.95 / np.abs(bed).max()
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((bed * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    if OUT == 'prev':
        for tt in sys.argv[3:]: frame(float(tt)).save(f'prev_{VID}{FMT}_{tt}.png')
        sys.exit()
    wav = f'{OUT}.wav'; music(wav)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                          '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for k in range(int(T * FPS)): p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait(); print(OUT, round(T, 2))
