#!/usr/bin/env python3
"""Motion graphics for the Austin edit.
  gfx.py intro  -> _work/v2/intro.mp4   (UBC press-scroll intro, 14 beats @140bpm)
  gfx.py outro  -> _work/v2/outro.mp4   (DVB logo + partners carousel)
  gfx.py still intro|outro t1 t2 ...   -> preview stills
"""
import os, sys, math, glob, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/mnt/austin-edit/_work")
A = os.path.join(ROOT, "assets"); OUTD = os.path.join(ROOT, "v2")
W, H, FPS = 1920, 1080, 30
BEAT = 60 / 140
ORANGE = (236, 134, 68)          # UBC orange (RGB)
INK = (24, 24, 24)
FD = "/usr/share/fonts/opentype/urw-base35/"
FONT = {k: FD + v for k, v in dict(
    serifB="C059-Bold.otf", serif="C059-Roman.otf", pallB="P052-Bold.otf", pall="P052-Roman.otf",
    sansB="NimbusSans-Bold.otf", sans="NimbusSans-Regular.otf", narrowB="NimbusSansNarrow-Bold.otf",
    romanB="NimbusRoman-Bold.otf", roman="NimbusRoman-Regular.otf", gothB="URWGothic-Demi.otf",
    goth="URWGothic-Book.otf", mono="NimbusMonoPS-Regular.otf", bookB="URWBookman-Demi.otf",
    book="URWBookman-Light.otf").items()}
_fc = {}
def F(k, s):
    if (k, s) not in _fc: _fc[(k, s)] = ImageFont.truetype(FONT[k], s)
    return _fc[(k, s)]

def ease_out(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 3
def ease_in(p): p = min(max(p, 0), 1); return p ** 3
def ease_io(p): p = min(max(p, 0), 1); return 3 * p * p - 2 * p ** 3
rng = np.random.default_rng(11)

# ======================= INTRO =======================
PHRASE = "University Blockchain Conference"
CARDS = [  # (crumb, headline, above, pre, post, below)
    ("Events  /  Web3  /  Austin", "UBC 2026 Returns to UT Austin",
     ["A student-run gathering with a global reach."], "This November, the", "opens its doors for a third year.",
     ["Two days of talks, workshops and networking", "bring clubs, protocols and investors together."]),
    ("Campus  /  Crypto", "Built by Students, for Students",
     ["What started in the heartland of Ann Arbor"], "has grown into the", ", a national movement.",
     ["Now spanning 100+ universities, including", "schools in South America and Europe."]),
    ("News  /  Conferences", "1,000+ Builders Head to Texas",
     ["Doors open at 9:00 AM on November 20."], "Inside the", ", talent meets opportunity.",
     ["Recruiters, founders and researchers", "share the same hallway for two days."]),
    ("Programs  /  Hackathon", "Hackathon, Research Comp & More",
     ["Teams shipped products in under 36 hours."], "On stage at the", ", judges picked their winners.",
     ["Bounties from leading protocols", "rewarded the sharpest student builders."]),
    ("Live  /  Day One", "GM Everyone! It's Conference Day",
     ["Badges, coffee and a packed main room."], "Lines formed early outside the", "in downtown Austin.",
     ["Panels on DeFi, stablecoins and AI", "filled the AT&T Conference Center."]),
    ("Features  /  Talent", "Where Talent Meets Opportunity",
     ["Formerly the Midwest Blockchain Conference,"], "the new", "keeps the same mission.",
     ["Connecting top university talent", "with the blockchain industry and beyond."]),
    ("Recap  /  Nov 20-21", "Two Days That Moved Web3 Forward",
     ["Student clubs from every corner of the map."], "This year's", "was the biggest yet.",
     ["Over 50 companies and a full", "agenda of keynotes and workshops."]),
]
FILLER = ["Student builders from over a hundred campuses", "met founders, investors and protocol teams",
          "for two days of keynotes, panels and demos.", "The hackathon closed with live pitches on stage."]
STYLES = [  # head font, body font, crumb font, body size, head size
    ("serifB", "serif", "sans", 92, 124), ("sansB", "sans", "mono", 88, 118), ("pallB", "pall", "sans", 92, 122),
    ("gothB", "goth", "mono", 86, 116), ("romanB", "roman", "sans", 96, 128), ("bookB", "book", "mono", 84, 114),
    ("narrowB", "sans", "sans", 92, 132),
]
# card schedule (seconds): 4 x beat, 6 x half, 4 x quarter
SCHED = []; t = 0.0
for d in [BEAT] * 4 + [BEAT / 2] * 6 + [BEAT / 4] * 4:
    SCHED.append((t, t + d)); t += d
T_CARDS_END = t                      # 3.43
T_ZOOM_END = T_CARDS_END + BEAT      # 3.86
T_WORDS = [T_ZOOM_END + i * BEAT for i in range(3)]  # 3.86, 4.29, 4.71
T_MORPH = T_ZOOM_END + 3 * BEAT      # 5.14
T_END = 14 * BEAT                    # 6.0

def paper(w, h, seed):
    r = np.random.default_rng(seed)
    low = cv2.resize(r.normal(0, 1, (5, 8)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    mid = cv2.resize(r.normal(0, 1, (40, 64)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    p = 226 + low * 9 + mid * 3
    cre = np.zeros((h, w), np.float32)
    for _ in range(4):
        x0, y0 = r.integers(0, w), r.integers(0, h); ang = r.uniform(0, np.pi)
        L = r.uniform(400, 1400); x1, y1 = int(x0 + L * np.cos(ang)), int(y0 + L * np.sin(ang))
        cv2.line(cre, (int(x0), int(y0)), (x1, y1), 1.0, 2, cv2.LINE_AA)
    cre = cv2.GaussianBlur(cre, (0, 0), 1.6)
    sh = cv2.GaussianBlur(np.roll(cre, 3, 0), (0, 0), 4)
    p = p - cre * 26 + sh * 10
    return p.clip(0, 255)

PAPERS = None

def text_w(d, s, f): return d.textlength(s, font=f)

def make_card(i):
    """returns (sharp_rgb, blurred_rgb, hl_box) on canvas 2*W x 2*H? -> (H+400) x (W) ; phrase centered."""
    crumb, head, above, pre, post, below = CARDS[i % len(CARDS)]
    hf, bf, cf, bs, hs = STYLES[i % len(STYLES)]
    CW, CH = W + 200, H + 400
    pap = PAPERS[i % len(PAPERS)][:CH, :CW]
    img = Image.fromarray(np.dstack([pap] * 3).astype(np.uint8)); d = ImageDraw.Draw(img)
    fb = F(bf, bs); fbp = F(hf if hf != "narrowB" else "sansB", bs)
    cx, cy = CW / 2, CH / 2
    pw = text_w(d, PHRASE, fbp); prew = text_w(d, pre + " ", fb)
    x0 = cx - prew - pw / 2
    lh = int(bs * 1.32)
    asc = fb.getmetrics()[0]
    ybase = cy - asc * 0.62  # top of key line text
    # highlight box (drawn later, animated) -> return geometry
    hx0, hx1 = x0 + prew - 12, x0 + prew + pw + 12
    hy0, hy1 = ybase + bs * 0.10, ybase + bs * 1.08
    # key line
    d.text((x0, ybase), pre + " ", font=fb, fill=INK)
    # (phrase drawn separately over highlight)
    d.text((x0 + prew + pw + text_w(d, " ", fb), ybase), post, font=fb, fill=INK)
    # lines above / below
    y = ybase
    for ln in reversed(above):
        y -= lh; d.text((x0, y), ln, font=fb, fill=INK)
    y -= int(hs * 1.45); d.text((x0, y), head, font=F(hf, hs), fill=INK)
    y -= int(hs * 0.62); d.text((x0, y), crumb, font=F(cf, int(bs * 0.48)), fill=(110, 110, 110))
    y = ybase
    for ln in below:
        y += lh; d.text((x0, y), ln, font=fb, fill=INK)
    for ln in FILLER[i % len(FILLER):] + FILLER[:i % len(FILLER)]:
        y += lh; d.text((x0, y), ln, font=fb, fill=(60, 60, 60))
    base = np.asarray(img).astype(np.uint8)
    # phrase layer (ink) separately
    ph = Image.new("L", (CW, CH), 0); ImageDraw.Draw(ph).text((x0 + prew, ybase), PHRASE, font=fbp, fill=255)
    ph = np.asarray(ph).astype(np.float32)[..., None] / 255
    blur = cv2.GaussianBlur(base, (0, 0), 7)
    blur = cv2.filter2D(blur, -1, np.ones((23, 1), np.float32) / 23)  # vertical smear
    # DOF mask: sharp band around key line
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    m = np.exp(-((yy - (hy0 + hy1) / 2) / 85) ** 2) * np.exp(-((xx - cx) / 900) ** 2)
    m = np.clip(m * 1.3, 0, 1)[..., None]
    sharp_mix = (base * m + blur * (1 - m)).astype(np.uint8)
    rough = rng.normal(0, 3, 12)
    return dict(img=sharp_mix, ph=ph, box=(hx0, hy0, hx1, hy1), rough=rough, c=(cx, (hy0 + hy1) / 2))

def draw_card(card, u, dur, idx, zoom=1.0):
    img = card["img"].astype(np.float32).copy()
    hx0, hy0, hx1, hy1 = card["box"]
    # marker sweep
    sweep = 1.0 if dur < 0.3 else ease_out(u / (dur * 0.45))
    if idx == 0: sweep = ease_out((u - 0.08) / 0.3)
    if sweep > 0:
        mask = np.zeros(img.shape[:2], np.uint8)
        xe = hx0 + (hx1 - hx0) * sweep; r = card["rough"]
        pts = np.array([[hx0 + r[0], hy0 + r[1]], [xe, hy0 + r[2]], [xe + r[3], hy1 + r[4]], [hx0 + r[5], hy1 + r[6]]], np.int32)
        cv2.fillPoly(mask, [pts], 255, cv2.LINE_AA)
        mk = cv2.GaussianBlur(mask, (0, 0), 1.2).astype(np.float32)[..., None] / 255 * 0.93
        img = img * (1 - mk) + np.array(ORANGE, np.float32) * mk * (img / 230)
    img = img * (1 - card["ph"]) + np.array(INK, np.float32) * card["ph"]
    # motion: drift up + tiny rotation, entry punch
    CH, CW = img.shape[:2]
    drift = 40 - 80 * (u / max(dur, 1e-3))
    ent = 1.0 + 0.05 * (1 - ease_out(u / 0.12))
    ang = [1.2, -0.8, 0.6, -1.4, 0.9, -0.5, 1.6][idx % 7]
    cx, cy = card["c"]
    s = ent * zoom
    M = cv2.getRotationMatrix2D((cx, cy), ang, s)
    M[0, 2] += W / 2 - cx; M[1, 2] += H / 2 - cy + drift * (1 if zoom == 1 else 0)
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if u < 1.5 / FPS and idx > 0:   # entry smear
        out = cv2.filter2D(out, -1, np.ones((61, 1), np.float32) / 61)
    return out

def dark_bg(t):
    yy, xx = np.mgrid[0:H, 0:W]
    bg = np.full((H, W, 3), (18, 17, 16), np.float32)
    g = ((xx % 72) < 2) | ((yy % 72) < 2)
    bg[g] = (30, 29, 28)
    glow = np.exp(-(((xx - W / 2) / 900) ** 2 + ((yy - H * 1.05) / 420) ** 2))[..., None]
    bg = bg * (1 - glow * 0.75) + np.array(ORANGE, np.float32) * glow * 0.55
    return bg

DARK = None
WORDS = [("UNIVERSITY", ORANGE), ("BLOCKCHAIN", (245, 245, 245)), ("CONFERENCE", (245, 245, 245))]
WSIZE = 230
def word_img(wd, col):
    f = F("narrowB", WSIZE); d0 = ImageDraw.Draw(Image.new("L", (10, 10)))
    bb = d0.textbbox((0, 0), wd, font=f)
    im = Image.new("RGBA", (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), wd, font=f, fill=col + (255,))
    return np.asarray(im).astype(np.float32)

def paste(dst, rgba, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0: return dst
    im = cv2.resize(rgba, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    h, w = im.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return dst
    sub = im[ya - y0:yb - y0, xa - x0:xb - x0]
    a = sub[..., 3:] / 255 * alpha
    dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - a) + sub[..., :3] * a
    return dst

LOGO = None
def load_logo():
    full = cv2.cvtColor(cv2.imread(os.path.join(A, "ubc_full.png"), -1), cv2.COLOR_BGRA2RGBA).astype(np.float32)
    wht = cv2.cvtColor(cv2.imread(os.path.join(A, "ubc_white.png"), -1), cv2.COLOR_BGRA2RGBA).astype(np.float32)
    org = cv2.cvtColor(cv2.imread(os.path.join(A, "ubc_orange.png"), -1), cv2.COLOR_BGRA2RGBA).astype(np.float32)
    s = 1480 / full.shape[1]
    rs = lambda im: cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    full, wht, org = rs(full), rs(wht), rs(org)
    lh, lw = full.shape[:2]; ox, oy = (W - lw) / 2, (H - lh) / 2 - 20
    sym_w = int(1188 * s) + 2
    sym_white = wht[:, :sym_w]; orgsym = org[:, :sym_w]
    sq = []  # the two orange squares (top, mid)
    a = orgsym[..., 3] > 0; n, lab, st, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8))
    for k in sorted(range(1, n), key=lambda k: st[k][1]):
        x, y, w, h, _ = st[k]; crop = orgsym[y:y + h, x:x + w].copy(); crop[..., 3] *= (lab[y:y + h, x:x + w] == k)
        sq.append((crop, ox + x + w / 2, oy + y + h / 2))
    lines = []
    al = full[..., 3] > 0; txt = al[:, sym_w + 4:]
    rows = np.where(txt.sum(1) > 0)[0]; bands = []; st0 = rows[0]; pv = rows[0]
    for y in rows[1:]:
        if y > pv + 3: bands.append((st0, pv)); st0 = y
        pv = y
    bands.append((st0, pv))
    for (y0, y1) in bands:
        cols = np.where(txt[y0:y1 + 1].sum(0) > 0)[0]
        x0, x1 = sym_w + 4 + cols[0] - 2, sym_w + 4 + cols[-1] + 3; y0, y1 = max(0, y0 - 2), y1 + 3
        lines.append((full[y0:y1, x0:x1], ox + (x0 + x1) / 2, oy + (y0 + y1) / 2, y1 - y0))
    return dict(full=full, sym=sym_white, sq=sq, lines=lines, ox=ox, oy=oy, symc=(ox + sym_w / 2, oy + lh / 2))

def intro_frame(fi):
    global PAPERS, DARK, LOGO
    t = (fi + 0.5) / FPS
    if t < T_CARDS_END:
        k = next(i for i, (a, b) in enumerate(SCHED) if a <= t < b)
        a, b = SCHED[k]
        return draw_card(CARD_CACHE(k), t - a, b - a, k)
    if t < T_ZOOM_END:
        k = len(SCHED) - 1; a, b = SCHED[k]
        p = (t - T_CARDS_END) / BEAT
        z = 1 + 22 * ease_in(p)
        out = draw_card(CARD_CACHE(k), b - a, b - a, k, zoom=z)
        out = cv2.filter2D(out, -1, np.ones((1, 1 + int(40 * p)), np.float32) / (1 + int(40 * p))) if p > 0.2 else out
        return out
    out = DARK.copy()
    if t < T_MORPH:
        n = sum(1 for tw in T_WORDS if t >= tw)
        ys = [H / 2 - 245, H / 2, H / 2 + 245]
        for j in range(n):
            u = t - T_WORDS[j]; s = 1 + 0.45 * (1 - ease_out(u / 0.14))
            wi = WIMG[j]
            out = paste(out, wi, W / 2, ys[j], s * 1.0)
            if u < 2 / FPS: out = out * 0.75 + 255 * 0.25
        if any(0 <= t - tw < 2 / FPS for tw in T_WORDS):
            out = np.roll(out, int(rng.integers(-14, 14)), 1)
        return out
    # morph to official logo
    p = (t - T_MORPH) / (0.34)
    ys = [H / 2 - 245, H / 2, H / 2 + 245]
    for j in range(3):
        img, lcx, lcy, lhh = LOGO["lines"][j]
        wi = WIMG[j]; e = ease_io(p)
        s0 = 1.0; s1 = lhh / (wi.shape[0] - 20) * 1.0
        cx = W / 2 + (lcx - W / 2) * e; cy = ys[j] + (lcy - ys[j]) * e
        sc = s0 + (s1 - s0) * e
        mix = np.clip((p - 0.55) / 0.45, 0, 1)
        out = paste(out, wi, cx, cy, sc, 1 - mix)
        if mix > 0:
            sc2 = (lhh / img.shape[0]) * (sc / s1) if s1 else 1
            out = paste(out, img, cx, cy, 1.0 * (0.85 + 0.15 * e), mix)
    # symbol: radial wipe reveal
    u = t - T_MORPH
    sym = LOGO["sym"].copy(); h, w = sym.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    rad = np.hypot(xx - w / 2, yy - h / 2) / np.hypot(w / 2, h / 2)
    rv = ease_out(u / 0.38)
    sym[..., 3] *= np.clip((rv * 1.15 - rad) / 0.12, 0, 1)
    scx, scy = LOGO["symc"]
    out = paste(out, sym, scx, scy, 1.0)
    for j, (sqi, sx, sy) in enumerate(LOGO["sq"]):
        ts = T_MORPH + (0.22 if j == 0 else 0.43)
        if t >= ts:
            uu = t - ts; sc = 1 + 0.6 * math.exp(-uu * 14) * math.cos(uu * 30) if uu < 0.4 else 1
            out = paste(out, sqi, sx, sy, max(0.05, min(1.6, ease_out(uu / 0.08) * sc)))
    # end: slow push + glitch + flash
    tail = t - (T_END - 3 / FPS)
    if tail > 0:
        b, g, r = out[..., 0], out[..., 1], out[..., 2]
        out = np.dstack([np.roll(b, 18, 1), g, np.roll(r, -18, 1)])
        out = out * (1 - tail * 6) + 255 * min(1, tail * 6)
    return out

_cc = {}
def CARD_CACHE(k):
    if k not in _cc: _cc.clear(); _cc[k] = make_card(k)
    return _cc[k]

def init_intro():
    global PAPERS, DARK, LOGO, WIMG
    PAPERS = [paper(W + 200, H + 400, s) for s in range(3)]
    DARK = dark_bg(0); LOGO = load_logo()
    WIMG = [word_img(w, c) for w, c in WORDS]

# ======================= OUTRO =======================
O_BLACK = 0.25; O_LOGO_END = 2.35; O_END = 6.5
def init_outro():
    global DVB, SP, UBCS
    im = cv2.imread(glob.glob(os.path.join(os.path.dirname(ROOT), "logo", "*"))[0])
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32)
    s = 1180 / im.shape[1]; DVB = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    lum = DVB.max(2); al = np.clip((lum - 38) / 40, 0, 1) * 255
    DVB = np.dstack([DVB, al.astype(np.float32)])
    SP = []
    for f in sorted(glob.glob(os.path.join(A, "sponsors", "*.png"))):
        a = cv2.imread(f, -1).astype(np.float32)
        hh = 96 if "solana" not in f and "uscmarshall" not in f and "franklin" not in f and "superteam" not in f else 118
        sc = hh / a.shape[0]; a = cv2.resize(a, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA); SP.append(a)
    u = cv2.cvtColor(cv2.imread(os.path.join(A, "ubc_full.png"), -1), cv2.COLOR_BGRA2RGBA).astype(np.float32)
    sc = 110 / u.shape[0]; UBCS = cv2.resize(u, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)

def strip(items, gap=110):
    h = max(i.shape[0] for i in items); w = sum(i.shape[1] for i in items) + gap * len(items)
    st = np.zeros((h, w, 4), np.float32); x = 0
    for i in items:
        y = (h - i.shape[0]) // 2; st[y:y + i.shape[0], x:x + i.shape[1]] = i; x += i.shape[1] + gap
    return st

ROWS = None
def outro_frame(fi):
    global ROWS
    t = (fi + 0.5) / FPS
    out = np.full((H, W, 3), 6, np.float32)
    if t < O_BLACK: return out
    if t < O_LOGO_END:
        u = t - O_BLACK
        sc = 1.10 - 0.10 * ease_out(u / 0.5)
        lg = DVB.copy()
        # gold sheen sweep
        hh, ww = lg.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]
        pos = -300 + (ww + 600) * ease_io((u - 0.35) / 0.9)
        band = np.exp(-(((xx + yy * 0.6) - pos) / 70) ** 2)[..., None]
        lum = lg[..., :3].mean(2, keepdims=True) / 255
        lg[..., :3] = np.clip(lg[..., :3] + band * lum * 120, 0, 255)
        out = paste(out, lg, W / 2, H / 2, sc, min(1, u / 0.06))
        if u < 3 / FPS:   # glitch-in slices
            for _ in range(6):
                y0 = int(rng.integers(0, H - 40)); hgt = int(rng.integers(8, 40))
                out[y0:y0 + hgt] = np.roll(out[y0:y0 + hgt], int(rng.integers(-60, 60)), 1)
            out = out * 0.6 + 255 * 0.4 * (1 - u / (3 / FPS))
        out_t = t - (O_LOGO_END - 0.12)
        if out_t > 0: out *= max(0, 1 - out_t / 0.12)
        return out
    u = t - O_LOGO_END
    if ROWS is None:
        n = len(SP); k = math.ceil(n / 3)
        ROWS = [strip(SP[i * k:(i + 1) * k] * 3) for i in range(3)]
    a_in = ease_out(u / 0.35); a_out = 1 - ease_io((t - (O_END - 0.8)) / 0.8)
    out = paste(out, UBCS, W / 2, 190, 1.0, a_in)
    f = ImageFont.truetype(FONT["sans"], 30)
    txt = "2 0 2 6     P A R T N E R S"
    im = Image.new("RGBA", (900, 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((450 - d.textlength(txt, font=f) / 2, 6), txt, font=f, fill=(200, 200, 200, 255))
    out = paste(out, np.asarray(im).astype(np.float32), W / 2, 300, 1.0, a_in)
    speeds = [260, -300, 280]; ys = [480, 660, 840]
    for r, (row, sp, y) in enumerate(zip(ROWS, speeds, ys)):
        L = row.shape[1] / 3
        x0 = -((u * sp + r * 400) % L)
        layer = np.zeros((row.shape[0], W, 4), np.float32)
        xs = int(x0)
        seg = row[:, -xs:-xs + W] if -xs + W <= row.shape[1] else row[:, -xs:]
        layer[:, :seg.shape[1]] = seg
        # stagger fade in per row
        ar = ease_out((u - r * 0.12) / 0.35)
        out = paste(out, layer, W / 2, y, 1.0, ar)
    # edge fades
    xx = np.arange(W, dtype=np.float32)
    fade = np.clip(np.minimum(xx, W - xx) / 320, 0, 1)[None, :, None]
    band = np.zeros((H, 1, 1), np.float32); band[400:930] = 1
    out = out * (1 - band) + (6 + (out - 6) * fade) * band
    return out * a_out + 6 * (1 - a_out)

# ======================= runner =======================
def run(kind, still_ts=None):
    if kind == "intro": init_intro(); fn, dur = intro_frame, T_END
    else: init_outro(); fn, dur = outro_frame, O_END
    n = int(round(dur * FPS))
    if still_ts:
        ims = []
        for ts in still_ts:
            fr = np.clip(fn(int(float(ts) * FPS)), 0, 255).astype(np.uint8)
            fr = cv2.resize(fr, (640, 360)); cv2.putText(fr, ts, (8, 22), 0, 0.7, (255, 255, 0), 2)
            ims.append(cv2.cvtColor(fr, cv2.COLOR_RGB2BGR))
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        rows = [np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)]
        cv2.imwrite(os.path.join(OUTD, f"{kind}_stills.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82]); return
    tmp = os.path.join(OUTD, f"{kind}.tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(n):
        p.stdin.write(np.clip(fn(fi), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); os.replace(tmp, os.path.join(OUTD, f"{kind}.mp4")); print(kind, "ok", n, "frames")

if __name__ == "__main__":
    if sys.argv[1] == "still": run(sys.argv[2], sys.argv[3:])
    else: run(sys.argv[1])
