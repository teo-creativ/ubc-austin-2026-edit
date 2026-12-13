#!/usr/bin/env python3
"""Austin UBC edit engine v2 — 1080p from original rushes.
usage: engine2.py prep [budget] | render [budget] | audio | mux NAME | sheet NAME
"""
import os, sys, time, math, subprocess, glob, hashlib, importlib.util
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/mnt/austin-edit/_work")
SRC = os.path.dirname(ROOT)
OUT = os.path.join(ROOT, "render3"); os.makedirs(OUT, exist_ok=True)
HQ = os.path.join(ROOT, "hq"); os.makedirs(HQ, exist_ok=True)
spec = importlib.util.spec_from_file_location("edl3", os.path.join(ROOT, "edl3.py"))
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)

W, H, FPS = 1920, 1080, 30
K = 1.5  # scale factor vs 720p design
NF = int(round(E.CARD_END * FPS))
CHUNK = 60
rng = np.random.default_rng(7)

# ---------------- looks ----------------
def scurve(k, lo, hi, g):
    x = np.clip((np.arange(256) / 255 - lo) / (hi - lo), 0, 1) ** g
    y = 1 / (1 + np.exp(-k * (x - 0.5))); y = (y - y.min()) / (y.max() - y.min())
    return (y * 255).astype(np.uint8)
LUT_BW = scurve(6.0, 0.0, 1.0, 1.6)
LUT_SOFT = scurve(3.6, 0.0, 1.0, 1.45)
LEV = {}

def levels(g):
    s = g[::8, ::8]
    lo, hi = np.percentile(s, 1.0), np.percentile(s, 99.3)
    return float(lo), float(max(hi, lo + 40))

def look(img, lk, key=None):
    if lk == "none": return img
    if lk == "color":
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); hsv[..., 1] = (hsv[..., 1] * 0.45).astype(np.uint8)
        return cv2.LUT(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR), LUT_SOFT)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    if key is not None:
        if key not in LEV: LEV[key] = levels(g)
        lo, hi = LEV[key]
        g = cv2.convertScaleAbs(g, alpha=255 / (hi - lo), beta=-lo * 255 / (hi - lo))
    if lk == "soft": l = cv2.LUT(g, LUT_SOFT)
    elif lk == "neg": l = 255 - cv2.LUT(g, LUT_BW)
    else: l = cv2.LUT(g, LUT_BW)
    if lk == "green":
        lf = l.astype(np.float32)
        return np.dstack([lf * 0.62, lf * 1.0, lf * 0.30]).clip(0, 255).astype(np.uint8)
    return cv2.merge([l, l, l])

GRAIN = [cv2.resize(rng.normal(0, 11, (H // 2, W // 2)).astype(np.float32), (W, H)) for _ in range(8)]
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.38 * ((((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2) ** 1.1).clip(0.55, 1).astype(np.float32)[..., None]
del yy, xx

# ---------------- sources ----------------
def rot(img, r):
    if r == "ccw": return cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)
    if r == "cw": return cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)
    if r == "180": return cv2.rotate(img, cv2.ROTATE_180)
    return img

def original(name):
    if name == "H": return os.path.join(SRC, "IMG_4038-001.MOV")
    if name.startswith("D:"):
        return glob.glob(os.path.join(SRC, "Rushs drone Austin (videos)", "*", f"*_{name[2:]}_D.MP4"))[0]
    if name.startswith("X:"): return os.path.join(ROOT, "v2", name[2:] + ".mp4")
    if name.startswith("X3:"): return os.path.join(ROOT, "v3", name[3:] + ".mp4")
    return os.path.join(SRC, name + ".MOV")

def seg_key(name, t, dur):
    return hashlib.md5(f"{name}|{t:.3f}|{dur:.3f}".encode()).hexdigest()[:12]

def needed():
    """list of (name, t, dur_src) segments to extract"""
    segs = []
    for sh in E.S:
        dur = sh["b"] - sh["a"]; sp = sh.get("sp", 1.0)
        if sh["src"] in ("BLACK",) or sh["src"].startswith(("P:", "X:", "X3:")): continue
        items = sh["panels"] if sh["src"] == "SPLIT" else [(sh["src"], sh["t"])]
        for n, t in items: segs.append((n, t, round(round(dur * sp, 3) + 0.25, 3)))
    return segs

def cmd_prep(budget):
    st = time.time(); todo = needed(); done = 0
    for n, t, d in todo:
        o = os.path.join(HQ, seg_key(n, t, d) + ".mp4")
        if os.path.exists(o): done += 1; continue
        if time.time() - st > budget: break
        vf = "scale='if(gt(iw,ih),1920,-2)':'if(gt(iw,ih),-2,1920)':flags=lanczos"
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t}", "-t", f"{d}", "-i", original(n), "-map", "0:v:0",
                            "-vf", vf, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "13", "-an", o + ".tmp.mp4"])
        if r.returncode == 0: os.replace(o + ".tmp.mp4", o); done += 1
        else: print("FAIL", n, t)
    print(f"{done}/{len(todo)} segments ({time.time()-st:.0f}s)")

def load_clip(name, t, dur_src, r=None):
    if name.startswith("P:"):
        im = cv2.imread(os.path.join(ROOT, "photos_hq", name[2:] + ".jpg"))
        if im is None: im = cv2.imread(os.path.join(ROOT, "photos", name[2:] + ".jpg"))
        return [rot(im, r)], None
    if name.startswith(("X:", "X3:")):
        path, t0 = original(name), t
    else:
        path, t0 = os.path.join(HQ, seg_key(name, t, round(dur_src + 0.25, 3)) + ".mp4"), 0.0
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    if t0: cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000)
    n = int(dur_src * fps) + 3; fr = []
    for _ in range(n):
        ok, f = cap.read()
        if not ok: break
        fr.append(rot(f, r))
    if not fr: raise RuntimeError(f"no frames {name} @ {t} ({path})")
    return fr, fps

def pick(frames, fps, u_src):
    if fps is None: return frames[0]
    return frames[min(len(frames) - 1, max(0, int(u_src * fps)))]

def cover(img, w, h, z=1.0, y=0.5, x=0.5):
    ih, iw = img.shape[:2]; s = max(w / iw, h / ih) * z
    cw, ch = w / s, h / s
    cx = min(max(x * iw, cw / 2), iw - cw / 2); cy = min(max(y * ih, ch / 2), ih - ch / 2)
    x0, y0 = int(round(cx - cw / 2)), int(round(cy - ch / 2))
    crop = img[max(0, y0):y0 + int(round(ch)), max(0, x0):x0 + int(round(cw))]
    return cv2.resize(crop, (w, h), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)

def ease(p): return 1 - (1 - p) ** 3

# ---------------- text ----------------
FONTS = {"mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
         "bold": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"}
_fc = {}
def font(kind, size):
    if (kind, size) not in _fc: _fc[(kind, size)] = ImageFont.truetype(FONTS[kind], size)
    return _fc[(kind, size)]

def spaced(draw, xy, text, f, sp, fill, center=False):
    widths = [draw.textlength(c, font=f) for c in text]
    total = sum(widths) + sp * (len(text) - 1); x, y = xy
    if center: x -= total / 2
    for c, wd in zip(text, widths): draw.text((x, y), c, font=f, fill=fill); x += wd + sp

def draw_text(img, txt, style, u, dur, fi):
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    if style in ("tl", "bl"):
        f = font("mono", int(19 * K)); n = min(len(txt), int(len(txt) * min(1, u / 0.35)) + 1)
        s = txt[:n] + ("_" if (fi // 4) % 2 == 0 and n < len(txt) + 1 else " ")
        y = 34 * K if style == "tl" else H - 58 * K
        spaced(d, (44 * K + 2, y + 2), s, f, 4, (0, 0, 0)); spaced(d, (44 * K, y), s, f, 4, (240, 240, 240))
    elif style == "c_type":
        f = font("bold", int(66 * K)); n = min(len(txt), int(len(txt) * min(1, u / (dur * 0.55))) + 1)
        s = txt[:n]
        spaced(d, (W / 2 + 4, H / 2 - 56), s, f, 24, (0, 0, 0), True)
        spaced(d, (W / 2, H / 2 - 60), s, f, 24, (255, 255, 255), True)
    return cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2BGR)

# ---------------- fx ----------------
def shift(img, dx, dy=0):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)

def mblur(img, k):
    k = int(k) | 1
    if k < 3: return img
    return cv2.filter2D(img, -1, np.full((1, k), 1 / k, np.float32))

def rgbsplit(img, a):
    b, g, r = cv2.split(img)
    return cv2.merge([np.roll(b, a, 1), g, np.roll(r, -a, 1)])

def shot_frame(sh, cache, u, i, n, fi):
    dur = sh["b"] - sh["a"]; sp = sh.get("sp", 1.0); fx = sh.get("fx", [])
    p = u / dur if dur > 0 else 0
    us = u * sp
    if "stutter" in fx: us = (math.floor(i / 3) * 3 / FPS) * sp
    src = sh["src"]
    if src == "BLACK": return np.zeros((H, W, 3), np.uint8)
    z0, z1 = sh.get("z", (1.0, 1.0)); z = z0 + (z1 - z0) * ease(p)
    if src == "SPLIT":
        panels = sh["panels"]; m = len(panels); gap = 9
        pw = (W - gap * (m - 1)) // m
        canvas = np.zeros((H, W, 3), np.uint8)
        for j, (pname, pt) in enumerate(panels):
            if u < j * sh.get("stagger", 0): continue
            frames, fps = cache[(id(sh), j)]
            img = cover(pick(frames, fps, us), pw, H, z=sh.get("pz", 1.0) * z, y=0.45)
            x0 = j * (pw + gap); canvas[:, x0:x0 + pw] = img
        img = canvas
    else:
        frames, fps = cache[id(sh)]
        f = pick(frames, fps, us + (sh["t"] if src.startswith("X:") else 0) * 0)
        img = f if src.startswith(("X:", "X3:")) else cover(f, W, H, z=z, y=sh.get("y", 0.5))
    lk = sh.get("look", "bw")
    if "neg_head" in fx and i < 2: lk = "neg"
    if "strobe" in fx and (i // 2) % 2 == 1: lk = "neg" if lk != "neg" else "bw"
    img = look(img, lk, key=id(sh))
    r = np.random.default_rng(fi)
    if "shake" in fx: img = shift(cv2.resize(img, None, fx=1.04, fy=1.04)[21:21 + H, 38:38 + W], r.integers(-18, 19), r.integers(-12, 13))
    if "shake_s" in fx: img = shift(img, r.integers(-6, 7), r.integers(-4, 5))
    if "whip_out" in fx and i >= n - 4:
        a = (i - (n - 5)) / 4; img = mblur(shift(img, -a * W * 0.22), a * 135)
    if "whip_in" in fx and i < 4:
        a = (4 - i) / 4; img = mblur(shift(img, a * W * 0.22), a * 135)
    if "rgb" in fx and (i < 4 or "strobe" in fx): img = rgbsplit(img, 13)
    if "flash" in fx and i < 4:
        a = [0.95, 0.6, 0.3, 0.12][i]; img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)
    return img

def finish(img, fi, light=False):
    f = img.astype(np.float32)
    f += GRAIN[fi % len(GRAIN)][..., None] * (0.55 if light else 1.0)
    if not light: f *= VIG
    return f.clip(0, 255).astype(np.uint8)

# ---------------- render ----------------
def shots_in(f0, f1):
    a, b = f0 / FPS, f1 / FPS
    return [s for s in E.S if s["a"] < b and s["b"] > a]

def preload(shots, f0, f1):
    cache = {}
    for sh in shots:
        dur = sh["b"] - sh["a"]; sp = sh.get("sp", 1.0)
        if sh["src"] == "BLACK": continue
        if sh["src"].startswith(("X:", "X3:")):
            a = max(sh["a"], f0 / FPS) - sh["a"]; b = min(sh["b"], f1 / FPS) - sh["a"]
            fr, fps = load_clip(sh["src"], sh["t"] + a, b - a + 0.1)
            cache[id(sh)] = (fr, fps, a); continue
        if sh["src"] == "SPLIT":
            for j, (pn, pt) in enumerate(sh["panels"]):
                cache[(id(sh), j)] = load_clip(pn, pt, round(dur * sp, 3), sh.get("rot"))
        else:
            cache[id(sh)] = load_clip(sh["src"], sh["t"], round(dur * sp, 3), sh.get("rot"))
    return cache

def render_chunk(ci):
    f0, f1 = ci * CHUNK, min(NF, (ci + 1) * CHUNK)
    shots = shots_in(f0, f1); cache = preload(shots, f0, f1)
    tmp = os.path.join(OUT, f"c{ci:03d}.tmp.mp4"); out = os.path.join(OUT, f"c{ci:03d}.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", tmp],
                         stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        t = (fi + 0.5) / FPS
        sh = next((s for s in E.S if s["a"] <= t < s["b"]), None)
        light = False
        if sh is None: img = np.zeros((H, W, 3), np.uint8)
        elif sh["src"].startswith(("X:", "X3:")):
            fr, fps, a0 = cache[id(sh)]
            img = fr[min(len(fr) - 1, max(0, int((t - sh["a"] - a0) * fps)))]; light = True
        else:
            u = t - sh["a"]; i = int(round(u * FPS - 0.5)); n = max(1, int(round((sh["b"] - sh["a"]) * FPS)))
            img = shot_frame(sh, cache, u, i, n, fi)
            for (ta, tb, txt, st) in E.TXT:
                if ta <= t < tb: img = draw_text(img, txt, st, t - ta, tb - ta, fi)
        p.stdin.write(finish(img, fi, light).tobytes())
    p.stdin.close(); p.wait(); os.replace(tmp, out)

def cmd_render(budget):
    st = time.time(); nch = math.ceil(NF / CHUNK); done = 0
    for ci in range(nch):
        if os.path.exists(os.path.join(OUT, f"c{ci:03d}.mp4")): done += 1; continue
        if time.time() - st > budget: break
        render_chunk(ci); done += 1; print(f"chunk {ci} ({time.time()-st:.0f}s)", flush=True)
    print(f"{done}/{nch} chunks")

# ---------------- audio ----------------
SR = 48000
def bandnoise(n, lo, hi, seed=0):
    x = np.random.default_rng(seed).normal(0, 1, n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0; y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)

def sine_glide(n, f0, f1):
    fr = np.linspace(f0, f1, n); return np.sin(2 * np.pi * np.cumsum(fr) / SR)

def sfx(kind, d=None, seed=0):
    if kind in ("impact", "impact_s", "boom_end", "boom_soft"):
        L = {"impact": 1.4, "impact_s": 0.7, "boom_end": 3.0, "boom_soft": 1.8}[kind]
        n = int(L * SR); t = np.arange(n) / SR
        f0, f1, dec = {"impact": (75, 36, 3.0), "impact_s": (95, 50, 6), "boom_end": (60, 30, 1.4), "boom_soft": (55, 40, 2.2)}[kind]
        y = sine_glide(n, f0, f1) * np.exp(-t * dec)
        if kind != "boom_soft": y += 0.55 * bandnoise(n, 60, 2500, 1) * np.exp(-t * 22)
        else: y *= np.minimum(1, t / 0.08)
        y = np.tanh(y * 1.6); vol = {"impact": 0.95, "impact_s": 0.6, "boom_end": 0.9, "boom_soft": 0.55}[kind]
        y = y / np.abs(y).max() * vol; return np.stack([y, y], 1)
    if kind == "whoosh":
        n = int(0.5 * SR); t = np.arange(n) / n
        env = np.sin(np.pi * np.clip(t / 0.75, 0, 1) * 0.5) ** 2 * np.where(t > 0.75, np.exp(-(t - 0.75) * 18), 1)
        y = (bandnoise(n, 150, 1200, 2) * (1 - t) + bandnoise(n, 1200, 7000, 3) * t) * env * 0.5
        return np.stack([y * (1 - t * 0.7), y * (0.3 + t * 0.7)], 1)
    if kind == "shutter":
        n = int(0.16 * SR); y = np.zeros(n)
        for st, a in ((0, 1.0), (int(0.065 * SR), 0.7)):
            m = int(0.012 * SR); y[st:st + m] += a * bandnoise(m, 1500, 12000, st) * np.exp(-np.arange(m) / (0.002 * SR))
        y *= 0.55; return np.stack([y, y], 1)
    if kind == "tick":   # paper flick
        n = int(0.09 * SR); t = np.arange(n) / SR
        y = bandnoise(n, 900, 9000, 40 + seed) * np.exp(-t * 55) * 0.32
        y += bandnoise(n, 120, 600, 60 + seed) * np.exp(-t * 80) * 0.18
        return np.stack([y, np.roll(y, 30)], 1)
    if kind == "pop":
        n = int(0.14 * SR); t = np.arange(n) / SR
        y = sine_glide(n, 520, 260) * np.exp(-t * 30) * 0.45
        return np.stack([y, y], 1)
    if kind == "glitch":
        n = int(0.28 * SR); y = np.zeros(n); r = np.random.default_rng(5); seg = int(0.028 * SR)
        for s in range(0, n, seg):
            if r.random() < 0.75:
                fr = r.uniform(180, 1400); tt = np.arange(min(seg, n - s)) / SR
                y[s:s + len(tt)] = np.sign(np.sin(2 * np.pi * fr * tt)) * r.uniform(0.3, 1)
        y = np.round(y * 4) / 4 * 0.22; return np.stack([y, np.roll(y, 40)], 1)
    if kind == "riser":
        n = int(d * SR); t = np.arange(n) / n
        y = (bandnoise(n, 300, 1500, 7) * (1 - t) + bandnoise(n, 1500, 9000, 8) * t) * 0.45 + 0.25 * sine_glide(n, 180, 1100)
        y *= t ** 2.2 * 0.6; return np.stack([y, y], 1)
    raise ValueError(kind)

def read_track(t0, dur):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0}", "-t", f"{dur}", "-i", os.path.join(ROOT, "audio", "music_full.wav"),
                          "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)

def cmd_audio():
    n = int(E.CARD_END * SR); mus = np.zeros((n, 2))
    segs = E.MUSIC + [(E.CARD_END, None)]
    xf = int(0.012 * SR)
    for (o0, tr0), (o1, _) in zip(segs[:-1], segs[1:]):
        L = int((o1 - o0) * SR); y = read_track(tr0, (o1 - o0) + 0.05)[:L + xf]
        s0 = int(o0 * SR)
        ramp = np.ones(len(y)); ramp[:xf] = np.linspace(0, 1, xf) if o0 > 0 else 1
        if len(y) > L: ramp[L:] = np.linspace(1, 0, len(y) - L)
        m = min(len(y), n - s0); mus[s0:s0 + m] += (y * ramp[:, None])[:m]
    t = np.arange(n) / SR
    if getattr(E, "LOWPASS", None):
        la, lb = E.LOWPASS; s0, s1 = int(la * SR), int(lb * SR)
        seg = mus[s0:s1].copy(); y = np.zeros_like(seg); state = seg[0].copy()
        fc = 280 * (6500 / 280) ** (np.linspace(0, 1, len(seg)) ** 2.2)       # cutoff opens towards the drop
        al = 1 - np.exp(-2 * np.pi * fc / SR)
        for _ in range(2):                                                        # 2-pole one-pole cascade
            st = seg[0].copy()
            for i0 in range(0, len(seg), 4096):
                blk = slice(i0, i0 + 4096)
                for k in range(i0, min(len(seg), i0 + 4096)):
                    st = st + al[k] * (seg[k] - st); y[k] = st
            seg = y.copy()
        mus[s0:s1] = seg * 1.25
    a, b = E.MUSIC_FADE
    mus *= (np.clip((b - t) / (b - a), 0, 1) ** 1.6)[:, None]
    mus *= np.clip(t / 0.3, 0, 1)[:, None]
    mus /= np.abs(mus).max() + 1e-9; mus *= 0.85
    fx = np.zeros((n, 2))
    for k, e in enumerate(E.SFX):
        tt, kind = e[0], e[1]
        y = sfx(kind, (e[2] - tt) if kind == "riser" else None, seed=k)
        s0 = int(tt * SR) - (int(0.37 * SR) if kind == "whoosh" else 0)
        s0 = max(0, s0); m = min(len(y), n - s0); fx[s0:s0 + m] += y[:m]
    mix = np.tanh((mus + fx * 0.6) * 1.15) * 0.92
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_s16le", os.path.join(OUT, "mix.wav")], input=mix.astype(np.float64).tobytes())
    print("audio ok", mix.shape[0] / SR)

def cmd_mux(name):
    chunks = sorted(glob.glob(os.path.join(OUT, "c[0-9][0-9][0-9].mp4")))
    lst = os.path.join(OUT, "list.txt"); open(lst, "w").write("".join(f"file '{c}'\n" for c in chunks))
    dst = os.path.join(SRC, name)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(OUT, "mix.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", dst], check=True)
    print("wrote", dst)

def cmd_sheet(name):
    cap = cv2.VideoCapture(os.path.join(SRC, name)); tiles = []; fi = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        if fi % 8 == 0:
            s = cv2.resize(f, (240, 135)); cv2.putText(s, f"{fi/30:.2f}", (4, 14), 0, 0.42, (0, 255, 255), 1); tiles.append(s)
        fi += 1
    while len(tiles) % 10: tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + 10]) for i in range(0, len(tiles), 10)]
    half = (len(rows) + 1) // 2
    cv2.imwrite(os.path.join(ROOT, "v2", "sheet_a.jpg"), np.vstack(rows[:half]), [cv2.IMWRITE_JPEG_QUALITY, 78])
    cv2.imwrite(os.path.join(ROOT, "v2", "sheet_b.jpg"), np.vstack(rows[half:]), [cv2.IMWRITE_JPEG_QUALITY, 78])

if __name__ == "__main__":
    c = sys.argv[1]; arg = sys.argv[2] if len(sys.argv) > 2 else None
    if c == "prep": cmd_prep(float(arg or 140))
    elif c == "render": cmd_render(float(arg or 130))
    elif c == "chunk": render_chunk(int(arg))
    elif c == "audio": cmd_audio()
    elif c == "mux": cmd_mux(arg or "austin_edit_v3.mp4")
    elif c == "sheet": cmd_sheet(arg or "austin_edit_v3.mp4")
