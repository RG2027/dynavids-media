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

MINT=(120,240,190); ROSE=(255,120,160); SKY=(110,190,255)
def bubble(txt_lines, f, maxw, me):
    lh = f.size * 1.32; tw = max(f.getlength(l) for l in txt_lines); pad = 26 * s
    w = int(min(maxw, tw + 2 * pad + 6)); h = int(len(txt_lines) * lh + 2 * pad - (lh - f.size * 1.1))
    im = rrect(w, h, 26 * s, (34, 46, 40) if me else CARD, None if me else LINE, 0 if me else 2)[0].copy(); d = ImageDraw.Draw(im)
    for i, l in enumerate(txt_lines): d.text((pad, pad + i * lh - 4), l, font=f, fill=INK)
    return im

# ================= VIDEO C: Projects, one per brand =================
def c_hook(fr, lt, oa, dur):
    kick(fr, 'MAKING VIDEOS FOR MANY BRANDS?', 300 if V else 120, lt, oa)
    headline(fr, 'Three brands. *One* *messy* prompt.', 100 if V else 70, (70, 420 if V else 190, 940, 360 if V else 250), lt, oa, t0=0.2)
    x, y, w, h = (130, 880, 820, 760) if V else (230, 480, 620, 470)
    ch = int(h / 3.6)
    items = [('Bloom Cafe', MINT, 'wrong voice'), ('FitNest Gym', ROSE, 'wrong colours'), ('ByteLab', SKY, 'wrong audience')]
    for k, (nm, col, bad) in enumerate(items):
        e = eo(pr(lt, 0.6 + k * 0.25, 1.1 + k * 0.25)); cy = y + k * (ch * 1.12) + (1 - e) * 60
        rot = (k - 1) * 2.2 * (1 - eo(pr(lt, 2.6, 3.0)))
        im = rrect(w, ch, 24 * s, CARD, LINE, 2)[0].copy(); d = ImageDraw.Draw(im)
        d.rounded_rectangle((28, 28, 28 + 56 * s, 28 + 56 * s), 14, fill=col)
        d.text((28 + 76 * s, 30), nm, font=font('d', 40 * s), fill=INK)
        for j, lw in enumerate([0.8, 0.55]):
            d.rounded_rectangle((30, ch * 0.55 + j * 30 * s, 30 + (w - 60) * lw, ch * 0.55 + j * 30 * s + 14 * s), 7, fill=SKEL)
        if abs(rot) > 0.05: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        put(fr, im, x, cy, e * oa)
        se = eb(pr(lt, 1.4 + k * 0.3, 1.75 + k * 0.3))
        if se > 0.01:
            p = pill(bad, font('s', 26 * s), fg=DARK, bg_=ORANGE, padx=22 * s)
            putc(fr, p, x + w - p.width / 2 - 24, cy + 52 * s, clamp(se) * oa, se)

def c_brands(fr, lt, oa, dur):
    headline(fr, 'One *Project* for each brand', HF, HB, lt, oa)
    x, y, w, h = VB; ch = (h - 40 * s) / 3
    items = [('Bloom Cafe', MINT, 'Warm, friendly · Hindi'), ('FitNest Gym', ROSE, 'High energy · English'), ('ByteLab', SKY, 'Clear, expert · English')]
    for k, (nm, col, rule) in enumerate(items):
        e = eb(pr(lt, 0.25 + k * 0.3, 0.65 + k * 0.3))
        if e <= 0.01: continue
        cy = y + k * (ch + 20 * s)
        im = rrect(w, ch, 26 * s, CARD, LINE, 2)[0].copy(); d = ImageDraw.Draw(im)
        d.rounded_rectangle((30 * s, 30 * s, 30 * s + 74 * s, 30 * s + 74 * s), 18 * s, fill=col)
        d.text((124 * s, 28 * s), nm, font=font('d', 42 * s), fill=INK)
        d.text((126 * s, 80 * s), 'Project', font=font('m', 24 * s), fill=SOFT)
        d.text((30 * s, ch - 62 * s), rule, font=font('m', 28 * s), fill=INK)
        put(fr, im, x + (1 - clamp(e)) * 60, cy, clamp(e) * oa)
        pe = eb(pr(lt, 1.6 + k * 0.3, 1.95 + k * 0.3))
        if pe > 0.01:
            p = pill('Rules saved', font('s', 24 * s), ck=True, padx=18 * s)
            putc(fr, p, x + w - p.width / 2 - 26 * s, cy + 66 * s, clamp(pe) * oa, pe)
    le = eo(pr(lt, 2.8, 3.2))
    if le > 0: ctext(fr, 'Audience · script style · voice · visuals · language', font('m', 30 * s), x + w / 2, y + h + 30 * s, SOFT, le * oa)

def c_chat(fr, lt, oa, dur):
    headline(fr, 'New rule? *Tell* *the* *chat*', HF, HB, lt, oa)
    x, y, w, h = VB; f = font('m', 38 * s)
    e1 = eo(pr(lt, 0.25, 0.65))
    b1 = bubble(['From now on, keep every', 'FitNest video under 60s'], f, w * 0.85, True)
    by = y + 10 * s; put(fr, b1, x + w - b1.width + (1 - e1) * 60, by, e1 * oa)
    ty = by + b1.height + 50 * s
    if lt > 0.9:
        if lt < 1.5: put(fr, bubble(['. . .'], f, w, False), x, ty, oa)
        else:
            b2 = bubble(['Here is the change to', 'Script & writing style:', '"Keep every video under', '60 seconds."'], f, w * 0.86, False); put(fr, b2, x, ty, oa)
            be = eb(pr(lt, 2.1, 2.45))
            if be > 0.01:
                done = lt > 3.0
                press = 1 - 0.06 * math.sin(math.pi * pr(lt, 2.7, 2.95))
                p = pill('Saved' if done else 'Save to instructions', font('s', 38 * s), padx=40 * s, ck=done)
                cx_ = x + p.width / 2; cy_ = ty + b2.height + 40 * s + p.height / 2
                putc(fr, glow_pill(p.width, p.height), cx_, cy_, 0.5 * clamp(be) * oa, be)
                putc(fr, p, cx_, cy_, clamp(be) * oa, be * press)
                if done:
                    ctext(fr, 'Every next video follows it', font('m', 30 * s), x + w / 2, cy_ + p.height / 2 + 30 * s, SOFT, eo(pr(lt, 3.1, 3.5)) * oa)

def c_dup(fr, lt, oa, dur):
    headline(fr, 'New client? *Duplicate* *it*', HF, HB, lt, oa)
    x, y, w, h = VB; cw = w * 0.44; chh = 150 * s
    e = eo(pr(lt, 0.15, 0.55))
    def pcard(nm, col, sub):
        im = rrect(int(cw), int(chh), 24 * s, CARD, LINE, 2)[0].copy(); d = ImageDraw.Draw(im)
        d.rounded_rectangle((24 * s, 24 * s, 24 * s + 56 * s, 24 * s + 56 * s), 14 * s, fill=col)
        d.text((96 * s, 22 * s), nm, font=font('d', 32 * s), fill=INK); d.text((96 * s, 64 * s), sub, font=font('m', 22 * s), fill=SOFT)
        return im
    put(fr, pcard('ByteLab', SKY, '14 videos'), x, y + 20 * s, e * oa)
    ae = eo(pr(lt, 0.7, 1.1))
    if ae > 0:
        d = ImageDraw.Draw(fr); ax = x + cw + 20 * s; ay = y + 20 * s + chh / 2
        d.line((ax, ay, ax + (w - 2 * cw - 40 * s) * ae, ay), fill=LIME + (int(255 * oa),), width=int(6 * s))
    e2 = eb(pr(lt, 1.0, 1.4))
    if e2 > 0.01: putc(fr, pcard('Copy of ByteLab', SKY, 'Fresh start'), x + w - cw / 2, y + 20 * s + chh / 2, clamp(e2) * oa, e2)
    ry = y + chh + 70 * s
    for k, (tx, sub) in enumerate([('Same instructions', 'All seven sections'), ('Same references', 'Links, PDFs, notes'), ('Same brand and look', 'Colours, logo, style')]):
        ek = eb(pr(lt, 1.6 + k * 0.3, 1.95 + k * 0.3))
        if ek <= 0.01: continue
        row(fr, x + (1 - clamp(ek)) * 50, ry + k * 124 * s, w, 106 * s, tx, clamp(ek) * oa, sub=sub)
    le = eo(pr(lt, 2.9, 3.3))
    if le > 0: ctext(fr, 'No old chat, no old videos', font('m', 30 * s), x + w / 2, ry + 3 * 124 * s + 10 * s, SOFT, le * oa)

def c_out(fr, lt, oa, dur): outro(fr, lt, oa, dur, '*Projects.* Every brand kept apart.', 'Start free · 150 credits')

# ================= VIDEO D: one sentence to a 5-minute video =================
TOPIC = 'Why did the Roman Empire fall?'
def inputbox(fr, x, y, w, txt, a, caret=False, f=None):
    f = f or font('s', 40 * s); bh = 120 * s
    card(fr, x, y, w, bh, 28 * s, outline=LIME, width=3, a=a)
    t = timg(txt, f) if txt else None
    if t: put(fr, t, x + 36 * s, y + (bh - t.height) / 2, a)
    if caret:
        cx = x + 36 * s + (t.width if t else 0) + 4
        ImageDraw.Draw(fr).rectangle((cx, y + bh * 0.28, cx + 4 * s, y + bh * 0.72), fill=LIME + (int(255 * a),))
    return bh

def d_hook(fr, lt, oa, dur):
    kick(fr, 'AUTO MODE', 300 if V else 120, lt, oa)
    headline(fr, '*One* *sentence.* A 5-minute video.', 104 if V else 72, (70, 420 if V else 190, 940, 340 if V else 230), lt, oa, t0=0.2)
    x, w = (110, 860) if V else (160, 760); y = 1000 if V else 520
    e = eo(pr(lt, 0.6, 1.0)); n = int(len(TOPIC) * clamp((lt - 1.0) / 1.4))
    inputbox(fr, x, y + (1 - e) * 40, w, TOPIC[:n], e * oa, caret=(int(lt * 2.5) % 2 == 0), f=font('s', (40 if V else 32)))
    pe = eb(pr(lt, 2.6, 3.0))
    if pe > 0.01:
        p = pill('5:00 video', font('d', 44 if V else 34), padx=40)
        putc(fr, glow_pill(p.width, p.height), W / 2, y + 260 * (1 if V else .7), 0.6 * clamp(pe) * oa, pe)
        putc(fr, p, W / 2, y + 260 * (1 if V else .7), clamp(pe) * oa, pe)

def d_input(fr, lt, oa, dur):
    headline(fr, 'Type it. Pick *5* *minutes.*', HF, HB, lt, oa)
    x, y, w, h = VB
    e = eo(pr(lt, 0.1, 0.5)); a = e * oa
    card(fr, x, y, w, h, 30 * s, a=a)
    put(fr, timg('Topic', font('s', 28 * s), SOFT), x + 36 * s, y + 34 * s, a)
    inputbox(fr, x + 30 * s, y + 80 * s, w - 60 * s, TOPIC, a, f=font('s', 34 * s))
    put(fr, timg('Length', font('s', 28 * s), SOFT), x + 36 * s, y + 240 * s, a)
    opts = ['30s', '1m', '90s', '3m', '5m', '10m']; gx = x + 36 * s; gw = (w - 72 * s - 5 * 12 * s) / 6
    sel = lt > 1.4
    for k, o in enumerate(opts):
        on = sel and o == '5m'; ek = eo(pr(lt, 0.5 + k * 0.08, 0.8 + k * 0.08))
        sc = 1 + 0.12 * eb(pr(lt, 1.4, 1.7)) * (1 - pr(lt, 1.7, 2.0)) if o == '5m' else 1
        im = rrect(int(gw), int(76 * s), 20 * s, LIME if on else CARD, None if on else LINE, 0 if on else 2)[0].copy()
        t = timg(o, font('s', 30 * s), DARK if on else INK); im.alpha_composite(t, (int((gw - t.width) / 2), int((76 * s - t.height) / 2)))
        putc(fr, im, gx + k * (gw + 12 * s) + gw / 2, y + 330 * s, ek * a, sc)
    be = eb(pr(lt, 2.0, 2.4))
    if be > 0.01:
        press = 1 - 0.06 * math.sin(math.pi * pr(lt, 2.8, 3.1))
        f = font('d', 44 * s); t = timg('Automatic', f, DARK); pw_, ph_ = t.width + 120 * s, 110 * s
        p = gradient(int(pw_), int(ph_)); p.putalpha(rmask(int(pw_), int(ph_), int(ph_ / 2))); p.alpha_composite(t, (int((pw_ - t.width) / 2), int((ph_ - t.height) / 2)))
        cy_ = y + h - 110 * s
        putc(fr, glow_pill(int(pw_), int(ph_)), x + w / 2, cy_, 0.5 * clamp(be) * oa, be * press)
        putc(fr, p, x + w / 2, cy_, clamp(be) * oa, be * press)

def d_steps(fr, lt, oa, dur):
    headline(fr, 'It does *every* *step* for you', HF, HB, lt, oa)
    x, y, w, h = VB
    steps = [('Research', 'Reads sources on the topic'), ('Story', 'A clear beginning, middle and end'), ('Narration', 'The full script, timed to 5 minutes'),
             ('Scenes', 'A visual plan for every part'), ('Voice', 'Recorded and checked')]
    rh = 118 * s
    for k, (tx, sub) in enumerate(steps):
        t0 = 0.3 + k * 0.55; ek = eb(pr(lt, t0, t0 + 0.35))
        if ek <= 0.01: continue
        done = lt > t0 + 0.45
        row(fr, x + (1 - clamp(ek)) * 50, y + k * (rh + 14 * s), w, rh, tx, clamp(ek) * oa, ok=done, sub=sub)
        if not done:
            sp = (lt * 6) % (2 * math.pi); cx_, cy_ = x + 42 * s, y + k * (rh + 14 * s) + rh / 2; r = 16 * s
            ImageDraw.Draw(fr).arc((cx_ - r, cy_ - r, cx_ + r, cy_ + r), math.degrees(sp), math.degrees(sp) + 260, fill=TEAL + (int(255 * oa),), width=int(5 * s))

def d_render(fr, lt, oa, dur):
    headline(fr, 'Then the *full* *video* renders', HF, HB, lt, oa)
    x, y, w, h = VB
    n = 3; g = 26 * s; tw = int((w - (n - 1) * g) / n); th = int(tw * 16 / 9)
    if th > h * 0.68: th = int(h * 0.68); tw = int(th * 9 / 16)
    x0 = x + (w - (n * tw + (n - 1) * g)) / 2; ty = y + 10 * s
    for k, nm in enumerate(['r3d-story', 'r3d-architecture', 'r3d-finance']):
        ek = eo(pr(lt, 0.15 + k * 0.2, 0.6 + k * 0.2))
        im = tile(cf(clip(nm, tw, th, 2 + k, int(dur * FPS) + 4), lt), int(22 * s))
        put(fr, im, x0 + k * (tw + g), ty + (1 - ek) * 120, ek * oa)
    by = ty + th + 50 * s; bw = w; bh = 26 * s
    pe = eo(pr(lt, 0.6, 2.8)); be = eo(pr(lt, 0.4, 0.7))
    card(fr, x, by, bw, bh, bh / 2, fill=SKEL, outline=None, width=0, a=be * oa)
    if pe > 0.01:
        gimg = gradient(max(2, int(bw * pe)), int(bh)); gimg.putalpha(rmask(max(2, int(bw * pe)), int(bh), int(bh / 2))); put(fr, gimg, x, by, be * oa)
    mm = int(300 * pe); lab = 'Ready to post' if pe > 0.999 else f'Rendering {mm // 60}:{mm % 60:02d} / 5:00'
    ctext(fr, lab, font('s', 32 * s), x + w / 2, by + 50 * s, LIME if pe > 0.999 else INK, be * oa)
    le = eo(pr(lt, 2.9, 3.3))
    if le > 0: ctext(fr, 'With music and sound design', font('m', 30 * s), x + w / 2, by + 110 * s, SOFT, le * oa)

def d_out(fr, lt, oa, dur): outro(fr, lt, oa, dur, 'One sentence in. *A* *full* *video* *out.*', '5-minute videos on Starter and up')
PLANS = {'C': [(c_hook, 3.4), (c_brands, 4.2), (c_chat, 4.0), (c_dup, 3.8), (c_out, 2.7)],
         'D': [(d_hook, 3.4), (d_input, 3.6), (d_steps, 3.4), (d_render, 3.6), (d_out, 2.7)]}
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
