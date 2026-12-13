#!/usr/bin/env python3
"""Motion graphics v3 for the Austin edit.
  gfx3.py intro   -> _work/v3/intro.mp4  (text match cut, 10 beats @140 bpm = 4.29 s)
  gfx3.py outro   -> _work/v3/outro.mp4  (DVB logo + partners carousel over the waving flag, 6 s)
  gfx3.py still intro|outro t1 t2 ...  -> preview stills
"""
import os, sys, math, glob, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import gfx as G   # v2 helpers (fonts, paste, easing, sponsors)

ROOT = G.ROOT; A = G.A
OUTD = os.path.join(ROOT, "v3"); os.makedirs(OUTD, exist_ok=True)
W, H, FPS, BEAT = G.W, G.H, G.FPS, G.BEAT
ORANGE = G.ORANGE
F, paste, ease_out, ease_io = G.F, G.paste, G.ease_out, G.ease_io

# ============================ INTRO ============================
PHRASE = "University Blockchain Conference"
# fast schedule: 4 cards x half beat, 16 cards x quarter beat  -> 6 beats (2.57 s)
SCHED = []; _t = 0.0
for d in [BEAT / 2] * 4 + [BEAT / 4] * 16:
    SCHED.append((_t, _t + d)); _t += d
T_CARDS = _t                      # 2.571
T_END = 10 * BEAT                 # 4.286  (drop)

THEMES = [  # bg, ink, sub-ink
    ((250, 250, 248), (22, 22, 22), (120, 120, 120)),
    ((244, 240, 232), (30, 28, 26), (125, 118, 108)),
    ((255, 255, 255), (15, 15, 15), (135, 135, 135)),
    ((17, 17, 19), (236, 236, 236), (120, 120, 125)),
    ((236, 239, 243), (20, 24, 30), (110, 118, 128)),
]
FONTSETS = [("serifB", "serif"), ("sansB", "sans"), ("pallB", "pall"), ("gothB", "goth"), ("romanB", "roman"),
            ("bookB", "book"), ("narrowB", "sans"), ("sansB", "serif"), ("serifB", "sans")]
LINES = [
    "UBC 2026 returns to UT Austin for a third year,", "bringing together 1,000+ students and builders",
    "from over 100 universities across the world.", "Two days of keynotes, panels and workshops,",
    "a hackathon, a research competition and more.", "Where talent meets opportunity in Texas.",
    "Formerly the Midwest Blockchain Conference,", "now the largest student-run event of its kind.",
]
PRE = ["Welcome to the", "Inside the", "Live from the", "Highlights from the", "Tickets for the", "This year at the",
       "Builders head to the", "Recap of the", "Day one of the", "Speakers at the"]
POST = ["in Austin, Texas.", "2026 edition.", "at UT Austin.", "— Nov 20-21.", "this weekend.", "is now live.",
        "for its third year.", "draws record crowds.", "opens its doors.", "kicks off today."]

def make_card(i):
    bg, ink, sub = THEMES[(i * 2 + i // 3) % len(THEMES)]
    hf, bf = FONTSETS[i % len(FONTSETS)]
    size = [92, 84, 96, 88, 100, 86, 104, 90, 94][i % 9]
    CW, CH = W, H
    img = Image.new("RGB", (CW, CH), bg); d = ImageDraw.Draw(img)
    fb = F(bf, size); fp = F(hf if hf != "narrowB" else "sansB", size)
    pre, post = PRE[i % len(PRE)], POST[(i * 3) % len(POST)]
    pw = d.textlength(PHRASE, font=fp); prew = d.textlength(pre + " ", font=fb)
    cx, cy = CW / 2, CH / 2
    x0 = cx - prew - pw / 2
    asc = fb.getmetrics()[0]; ytop = cy - asc * 0.62
    lh = int(size * 1.34)
    hx0, hx1 = x0 + prew - 14, x0 + prew + pw + 14
    hy0, hy1 = ytop + size * 0.08, ytop + size * 1.10
    # page chrome on some cards
    if i % 3 == 0:
        d.rectangle([0, 0, CW, 64], fill=tuple(max(0, c - 8) for c in bg))
        d.text((40, 18), "universityblockchain.org / news", font=F("mono", 26), fill=sub)
    # highlight
    d.rectangle([hx0, hy0, hx1, hy1], fill=ORANGE)
    d.text((x0, ytop), pre + " ", font=fb, fill=ink)
    d.text((x0 + prew, ytop), PHRASE, font=fp, fill=(20, 20, 20))
    d.text((x0 + prew + pw + d.textlength(" ", font=fb), ytop), post, font=fb, fill=ink)
    k = i % len(LINES)
    for j in range(1, 5):
        d.text((x0, ytop - j * lh), LINES[(k + j) % len(LINES)], font=fb, fill=ink)
        d.text((x0, ytop + j * lh), LINES[(k + j + 3) % len(LINES)], font=fb, fill=ink)
    base = np.asarray(img).copy()
    # depth of field: blur everything except the key line (blur at quarter size = fast)
    small = cv2.resize(base, (CW // 4, CH // 4), interpolation=cv2.INTER_AREA)
    blur = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.2), (CW, CH), interpolation=cv2.INTER_LINEAR)
    yy = np.arange(CH, dtype=np.float32)[:, None]; xx = np.arange(CW, dtype=np.float32)[None, :]
    m = np.exp(-((yy - (hy0 + hy1) / 2) / 70) ** 2) * np.exp(-((xx - cx) / 1100) ** 2)
    m = np.clip(m * 1.4, 0, 1)
    m8 = (m * 255).astype(np.uint8)
    out = (base.astype(np.uint16) * m8[..., None] + blur.astype(np.uint16) * (255 - m8[..., None])) // 255
    return out.astype(np.uint8), ((hy0 + hy1) / 2)

CARDS = {}
def card(i):
    if i not in CARDS: CARDS[i] = make_card(i)
    return CARDS[i]

LOGO = None
def logo_layer():
    full = cv2.cvtColor(cv2.imread(os.path.join(A, "ubc_full.png"), -1), cv2.COLOR_BGRA2RGBA)
    s = 1240 / full.shape[1]
    return cv2.resize(full, None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32)

def intro_frame(fi):
    global LOGO
    t = (fi + 0.5) / FPS
    if t < T_CARDS:
        k = next(i for i, (a, b) in enumerate(SCHED) if a <= t < b)
        img, cyl = card(k)
        z = 1.0 + 0.16 * ease_io(t / T_CARDS)          # slow camera push across the whole sequence
        M = cv2.getRotationMatrix2D((W / 2, cyl), 0, z); M[1, 2] += H / 2 - cyl
        out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return out.astype(np.float32)
    # logo reveal: black, gradient wipe + opacity + slight settle
    if LOGO is None: LOGO = logo_layer()
    u = t - T_CARDS
    out = np.full((H, W, 3), 8, np.float32)
    if u < 2 / FPS: return out * 0 + 255 * (1 - u * FPS / 2) * 0.9   # flash on the cut
    lg = LOGO.copy(); h, w = lg.shape[:2]
    p = ease_out((u - 0.04) / 0.55)
    edge = -0.25 + 1.5 * p                                  # soft left->right gradient wipe
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    lg[..., 3] *= np.clip((edge - xs) / 0.25, 0, 1)
    sc = 0.965 + 0.035 * ease_out(u / 1.1)
    out = paste(out, lg, W / 2, H / 2 - 30, sc, 1.0)
    # sub line
    a2 = ease_out((u - 0.45) / 0.4)
    if a2 > 0:
        im = Image.new("RGBA", (1200, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        txt = "A U S T I N ,  T X     ·     N O V  2 0 - 2 1 ,  2 0 2 6"
        d.text((600 - d.textlength(txt, font=F("sans", 26)) / 2, 14), txt, font=F("sans", 26), fill=(170, 170, 170, 255))
        out = paste(out, np.asarray(im).astype(np.float32), W / 2, H / 2 + 230, 1.0, a2)
    tail = t - (T_END - 2 / FPS)
    if tail > 0: out = out * (1 - tail * 15) + 255 * min(1, tail * 15)
    return out

# ============================ OUTRO ============================
O_LOGO = (0.12, 2.0); O_END = 6.0
FLAG = None
def load_flag():
    cap = cv2.VideoCapture(os.path.join(A, "flag.mp4")); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        g = cv2.LUT(g, G_LUT)
        fr.append(cv2.cvtColor(g, cv2.COLOR_GRAY2RGB))
    return fr

def _scurve(k, g):
    x = (np.arange(256) / 255) ** g; y = 1 / (1 + np.exp(-k * (x - 0.5))); y = (y - y.min()) / (y.max() - y.min())
    return (y * 255).astype(np.uint8)
G_LUT = _scurve(6.5, 1.5)

def outro_frame(fi):
    global FLAG
    if FLAG is None: FLAG = load_flag(); G.init_outro()
    t = (fi + 0.5) / FPS
    if t < O_LOGO[0]: return np.full((H, W, 3), 6, np.float32)
    fl = FLAG[min(len(FLAG) - 1, int((t - O_LOGO[0]) * 0.88 * FPS))].astype(np.float32)
    dim = 0.42 if t < O_LOGO[1] else 0.30
    if O_LOGO[1] - 0.15 < t < O_LOGO[1] + 0.15: dim = 0.30 + 0.12 * (O_LOGO[1] + 0.15 - t) / 0.3
    yy = np.linspace(-1, 1, H, dtype=np.float32)[:, None, None]; vig = 1 - 0.35 * yy ** 2
    out = fl * dim * vig
    a_in = ease_out((t - O_LOGO[0]) / 0.25); out *= a_in
    if t < O_LOGO[1]:
        u = t - O_LOGO[0]
        lg = G.DVB.copy()
        hh, ww = lg.shape[:2]; yy2, xx2 = np.mgrid[0:hh, 0:ww]
        pos = -300 + (ww + 600) * ease_io((u - 0.3) / 0.9)
        band = np.exp(-(((xx2 + yy2 * 0.6) - pos) / 70) ** 2)[..., None]
        lg[..., :3] = np.clip(lg[..., :3] + band * lg[..., :3].mean(2, keepdims=True) / 255 * 110, 0, 255)
        sc = 1.06 - 0.06 * ease_out(u / 0.6)
        a = ease_out(u / 0.3) * (1 - ease_io((t - (O_LOGO[1] - 0.18)) / 0.18))
        return paste(out, lg, W / 2, H / 2, sc, a)
    u = t - O_LOGO[1]
    if G.ROWS is None:
        n = len(G.SP); k = math.ceil(n / 3)
        G.ROWS = [G.strip(G.SP[i * k:(i + 1) * k] * 3) for i in range(3)]
    a = ease_out(u / 0.35) * (1 - ease_io((t - (O_END - 0.7)) / 0.7))
    out = paste(out, G.UBCS, W / 2, 190, 1.0, a)
    im = Image.new("RGBA", (900, 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    txt = "2 0 2 6     P A R T N E R S"
    d.text((450 - d.textlength(txt, font=F("sans", 30)) / 2, 6), txt, font=F("sans", 30), fill=(215, 215, 215, 255))
    out = paste(out, np.asarray(im).astype(np.float32), W / 2, 300, 1.0, a)
    for r, (row, sp, y) in enumerate(zip(G.ROWS, [300, -340, 320], [480, 660, 840])):
        L = row.shape[1] / 3; x0 = int(-((u * sp + r * 400) % L))
        seg = row[:, -x0:-x0 + W]
        layer = np.zeros((row.shape[0], W, 4), np.float32); layer[:, :seg.shape[1]] = seg
        xx = np.arange(W, dtype=np.float32); fade = np.clip(np.minimum(xx, W - xx) / 300, 0, 1)
        layer[..., 3] *= fade[None, :]
        out = paste(out, layer, W / 2, y, 1.0, a * ease_out((u - r * 0.1) / 0.3))
    fo = ease_io((t - (O_END - 0.7)) / 0.7)
    return out * (1 - fo) + 6 * fo

# ============================ runner ============================
def run(kind, still_ts=None):
    fn, dur = (intro_frame, T_END) if kind == "intro" else (outro_frame, O_END)
    if still_ts:
        ims = []
        for ts in still_ts:
            fr = np.clip(fn(int(float(ts) * FPS)), 0, 255).astype(np.uint8)
            fr = cv2.resize(fr, (640, 360)); cv2.putText(fr, ts, (8, 22), 0, 0.7, (255, 255, 0), 2)
            ims.append(cv2.cvtColor(fr, cv2.COLOR_RGB2BGR))
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(os.path.join(OUTD, f"{kind}_stills.jpg"), np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)]),
                    [cv2.IMWRITE_JPEG_QUALITY, 82]); return
    n = int(round(dur * FPS)); tmp = os.path.join(OUTD, f"{kind}.tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(n): p.stdin.write(np.clip(fn(fi), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); os.replace(tmp, os.path.join(OUTD, f"{kind}.mp4")); print(kind, "ok", n)

if __name__ == "__main__":
    if sys.argv[1] == "still": run(sys.argv[2], sys.argv[3:])
    else: run(sys.argv[1])
