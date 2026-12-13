#!/usr/bin/env python3
"""Austin UBC edit engine — esdeeKid-style B&W hard-cut edit.
usage: engine.py render [budget_s] | audio | mux | sheet
"""
import os, sys, time, math, subprocess, glob, importlib.util
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/mnt/austin-edit/_work")
OUT = os.path.join(ROOT, "render"); os.makedirs(OUT, exist_ok=True)
spec = importlib.util.spec_from_file_location("edl", os.path.join(ROOT, "edl.py"))
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)

W, H, FPS = 1280, 720, 30
OW, OH = 1920, 1080
NF = int(round(E.CARD_END * FPS))
CHUNK = 90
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

# ---------------- grain / vignette ----------------
GRAIN = [cv2.resize(rng.normal(0, 11, (H // 2, W // 2)).astype(np.float32), (W, H)) for _ in range(8)]
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3).clip(0.3, 1).astype(np.float32)[..., None]

# ---------------- sources ----------------
def rot(img, r):
    if r == "ccw": return cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)
    if r == "cw": return cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)
    if r == "180": return cv2.rotate(img, cv2.ROTATE_180)
    return img

def src_path(name):
    if name.startswith("H:"): return os.path.join(ROOT, "hugo", name[2:] + ".mp4")
    return os.path.join(ROOT, "proxy", name + ".mp4")

def load_clip(name, t, dur_src, r=None):
    if name.startswith("P:"):
        im = cv2.imread(os.path.join(ROOT, "photos", name[2:] + ".jpg"))
        return [rot(im, r)], None
    cap = cv2.VideoCapture(src_path(name)); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    n = int(dur_src * fps) + 3; fr = []
    for _ in range(n):
        ok, f = cap.read()
        if not ok: break
        fr.append(rot(f, r))
    if not fr: raise RuntimeError(f"no frames {name} @ {t}")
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
FONTS = {
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "bold": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "light": "/usr/share/fonts/truetype/dejavu/DejaVuSans-ExtraLight.ttf",
}
for k, p in list(FONTS.items()):
    if not os.path.exists(p): FONTS[k] = FONTS["mono"]
_fc = {}
def font(kind, size):
    key = (kind, size)
    if key not in _fc: _fc[key] = ImageFont.truetype(FONTS[kind], size)
    return _fc[key]

def spaced(draw, xy, text, f, sp, fill, anchor_center=False):
    widths = [draw.textlength(c, font=f) for c in text]
    total = sum(widths) + sp * (len(text) - 1)
    x, y = xy
    if anchor_center: x = x - total / 2
    for c, wdt in zip(text, widths):
        draw.text((x, y), c, font=f, fill=fill); x += wdt + sp
    return total

def draw_text(img, txt, style, u, dur, fi):
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil)
    if style in ("tl", "bl"):
        f = font("mono", 19); n = min(len(txt), int(len(txt) * min(1, u / 0.35)) + 1)
        s = txt[:n] + ("_" if (fi // 4) % 2 == 0 and n < len(txt) + 1 else " ")
        y = 34 if style == "tl" else H - 58
        spaced(d, (44, y), s, f, 3, (240, 240, 240))
    elif style == "c_type":
        f = font("bold", 66); n = min(len(txt), int(len(txt) * min(1, u / (dur * 0.55))) + 1)
        s = txt[:n]
        spaced(d, (W / 2 + 3, H / 2 - 37), s, f, 16, (0, 0, 0), anchor_center=True)
        spaced(d, (W / 2, H / 2 - 40), s, f, 16, (255, 255, 255), anchor_center=True)
    elif style == "c_glitch":
        f = font("bold", 34)
        r = np.random.default_rng(fi)
        if r.random() > 0.15:
            ox = int(r.integers(-14, 15)) if r.random() < 0.4 else 0
            spaced(d, (W / 2 + ox + 3, H / 2 - 20), txt, f, 8, (255, 40, 40), True)
            spaced(d, (W / 2 + ox - 3, H / 2 - 20), txt, f, 8, (40, 255, 255), True)
            spaced(d, (W / 2 + ox, H / 2 - 20), txt, f, 8, (255, 255, 255), True)
    return cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2BGR)

def card(fi_local):
    a = min(1, fi_local / 10)
    pil = Image.new("RGB", (W, H), (6, 6, 6)); d = ImageDraw.Draw(pil)
    c = int(235 * a)
    # placeholder until the UBC logo design arrives
    spaced(d, (W / 2, H / 2 - 40), "UNIVERSITY BLOCKCHAIN CONFERENCE", font("bold", 34), 10, (c, c, c), True)
    spaced(d, (W / 2, H / 2 + 16), "AUSTIN  —  2026", font("mono", 20), 12, (int(c * .7),) * 3, True)
    spaced(d, (W / 2, H - 80), "DEVINCI BLOCKCHAIN", font("mono", 16), 9, (int(c * .5),) * 3, True)
    return cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2BGR)

# ---------------- fx ----------------
def shift(img, dx, dy=0):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)

def mblur(img, k):
    k = int(k) | 1
    if k < 3: return img
    ker = np.zeros((1, k), np.float32); ker[0, :] = 1 / k
    return cv2.filter2D(img, -1, ker)

def rgbsplit(img, a):
    b, g, r = cv2.split(img)
    return cv2.merge([np.roll(b, a, 1), g, np.roll(r, -a, 1)])

# ---------------- shot frame ----------------
def shot_frame(sh, cache, u, i, n, fi):
    dur = sh["b"] - sh["a"]; sp = sh.get("sp", 1.0); fx = sh.get("fx", [])
    p = u / dur if dur > 0 else 0
    us = u * sp
    if "stutter" in fx: us = (math.floor(i / 3) * 3 / FPS) * sp
    src = sh["src"]
    if src == "BLACK": return np.zeros((H, W, 3), np.uint8)
    z0, z1 = sh.get("z", (1.0, 1.0)); z = z0 + (z1 - z0) * ease(p)
    if src == "SPLIT":
        panels = sh["panels"]; m = len(panels); gap = 6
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
        f = pick(frames, fps, us)
        if sh.get("mode") == "frame":
            ih, iw = f.shape[:2]; s = H * 0.80 / ih; fr = cv2.resize(f, (int(iw * s), int(ih * s)))
            img = np.zeros((H, W, 3), np.uint8); y0 = (H - fr.shape[0]) // 2; x0 = (W - fr.shape[1]) // 2
            img[y0:y0 + fr.shape[0], x0:x0 + fr.shape[1]] = fr
        else:
            img = cover(f, W, H, z=z, y=sh.get("y", 0.5))
    lk = sh.get("look", "bw")
    if "neg_head" in fx and i < 2: lk = "neg"
    if "strobe" in fx and (i // 2) % 2 == 1: lk = "neg" if lk != "neg" else "bw"
    img = look(img, lk, key=id(sh))
    r = np.random.default_rng(fi)
    if "shake" in fx: img = shift(cv2.resize(img, None, fx=1.04, fy=1.04)[14:14 + H, 25:25 + W], r.integers(-12, 13), r.integers(-8, 9))
    if "shake_s" in fx: img = shift(img, r.integers(-4, 5), r.integers(-3, 4))
    if "whip_out" in fx and i >= n - 4:
        a = (i - (n - 5)) / 4; img = mblur(shift(img, -a * W * 0.22), a * 90)
    if "whip_in" in fx and i < 4:
        a = (4 - i) / 4; img = mblur(shift(img, a * W * 0.22), a * 90)
    if "rgb" in fx and (i < 4 or ("strobe" in fx)): img = rgbsplit(img, 9)
    if "flash" in fx and i < 4:
        a = [0.95, 0.6, 0.3, 0.12][i]; img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)
    return img

def finish(img, fi):
    f = img.astype(np.float32) + GRAIN[fi % len(GRAIN)][..., None]
    f *= VIG
    return f.clip(0, 255).astype(np.uint8)

# ---------------- render ----------------
def shots_in(f0, f1):
    a, b = f0 / FPS, f1 / FPS
    return [s for s in E.S if s["a"] < b and s["b"] > a]

def preload(shots):
    cache = {}
    for sh in shots:
        dur = sh["b"] - sh["a"]; sp = sh.get("sp", 1.0)
        if sh["src"] in ("BLACK", "CARD"): continue
        if sh["src"] == "SPLIT":
            for j, (pn, pt) in enumerate(sh["panels"]):
                cache[(id(sh), j)] = load_clip(pn, pt, dur * sp + 0.1, sh.get("rot"))
        else:
            cache[id(sh)] = load_clip(sh["src"], sh["t"], dur * sp + 0.1, sh.get("rot"))
    return cache

def render_chunk(ci):
    f0, f1 = ci * CHUNK, min(NF, (ci + 1) * CHUNK)
    shots = shots_in(f0, f1); cache = preload(shots)
    tmp = os.path.join(OUT, f"c{ci:03d}.tmp.mp4"); out = os.path.join(OUT, f"c{ci:03d}.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-vf", f"scale={OW}:{OH}:flags=lanczos", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "17", "-pix_fmt", "yuv420p", "-g", "30", tmp], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        t = (fi + 0.5) / FPS
        sh = next((s for s in E.S if s["a"] <= t < s["b"]), None)
        if sh is None: img = np.zeros((H, W, 3), np.uint8)
        elif sh["src"] == "CARD":
            img = card(int((t - sh["a"]) * FPS))
        else:
            u = t - sh["a"]; i = int(round(u * FPS - 0.5)); n = max(1, int(round((sh["b"] - sh["a"]) * FPS)))
            img = shot_frame(sh, cache, u, i, n, fi)
            for (ta, tb, txt, st) in E.TXT:
                if ta <= t < tb: img = draw_text(img, txt, st, t - ta, tb - ta, fi)
        img = finish(img, fi)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    os.replace(tmp, out)

def cmd_render(budget):
    st = time.time(); nchunks = math.ceil(NF / CHUNK); done = 0
    for ci in range(nchunks):
        if os.path.exists(os.path.join(OUT, f"c{ci:03d}.mp4")): done += 1; continue
        if time.time() - st > budget: break
        render_chunk(ci); done += 1; print(f"chunk {ci} ok ({time.time()-st:.0f}s)", flush=True)
    print(f"{done}/{nchunks} chunks")

# ---------------- audio ----------------
SR = 48000
def bandnoise(n, lo, hi, seed=0):
    x = np.random.default_rng(seed).normal(0, 1, n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0; y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)

def sine_glide(n, f0, f1):
    fr = np.linspace(f0, f1, n); return np.sin(2 * np.pi * np.cumsum(fr) / SR)

def sfx(kind, d=None):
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
        lo = bandnoise(n, 150, 1200, 2); hi = bandnoise(n, 1200, 7000, 3)
        y = (lo * (1 - t) + hi * t) * env * 0.5; pan = t
        return np.stack([y * (1 - pan * 0.7), y * (0.3 + pan * 0.7)], 1)
    if kind == "shutter":
        n = int(0.16 * SR); y = np.zeros(n)
        for st, a in ((0, 1.0), (int(0.065 * SR), 0.7)):
            m = int(0.012 * SR); y[st:st + m] += a * bandnoise(m, 1500, 12000, st) * np.exp(-np.arange(m) / (0.002 * SR))
        y *= 0.55; return np.stack([y, y], 1)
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

def cmd_audio():
    n = int(E.CARD_END * SR)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "9.0", "-t", f"{E.CARD_END}", "-i", os.path.join(ROOT, "audio", "music_full.wav"),
                          "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    mus = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()[:n]
    if len(mus) < n: mus = np.vstack([mus, np.zeros((n - len(mus), 2), np.float32)])
    t = np.arange(n) / SR
    fade = np.clip((E.CARD_END - t) / 2.2, 0, 1) ** 1.5; mus *= fade[:, None]
    mus *= np.clip(t / 0.25, 0, 1)[:, None]
    mus /= np.abs(mus).max() + 1e-9; mus *= 0.85
    fx = np.zeros((n, 2))
    for e in E.SFX:
        tt, kind = e[0], e[1]
        y = sfx(kind, (e[2] - tt) if kind == "riser" else None)
        s0 = int(tt * SR) - (len(y) if kind == "riser" else 0) * 0
        if kind == "whoosh": s0 = int(tt * SR) - int(0.37 * SR)
        s0 = max(0, s0); m = min(len(y), n - s0); fx[s0:s0 + m] += y[:m]
    mix = np.tanh((mus + fx * 0.6) * 1.15) * 0.92
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-c:a", "pcm_s16le", os.path.join(OUT, "mix.wav")], input=mix.astype(np.float64).tobytes())
    print("audio ok", mix.shape)

def cmd_mux(name):
    chunks = sorted(glob.glob(os.path.join(OUT, "c[0-9][0-9][0-9].mp4")))
    lst = os.path.join(OUT, "list.txt")
    open(lst, "w").write("".join(f"file '{c}'\n" for c in chunks))
    dst = os.path.join(os.path.dirname(ROOT), name)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(OUT, "mix.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", dst], check=True)
    print("wrote", dst)

def cmd_sheet():
    cap = cv2.VideoCapture(os.path.join(os.path.dirname(ROOT), sys.argv[2])); tiles = []; fi = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        if fi % 10 == 0:
            s = cv2.resize(f, (240, 135)); cv2.putText(s, f"{fi/30:.2f}", (4, 14), 0, 0.42, (0, 255, 255), 1); tiles.append(s)
        fi += 1
    while len(tiles) % 10: tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + 10]) for i in range(0, len(tiles), 10)]
    half = (len(rows) + 1) // 2
    cv2.imwrite(os.path.join(ROOT, "sheet_a.jpg"), np.vstack(rows[:half]), [cv2.IMWRITE_JPEG_QUALITY, 80])
    cv2.imwrite(os.path.join(ROOT, "sheet_b.jpg"), np.vstack(rows[half:]), [cv2.IMWRITE_JPEG_QUALITY, 80])

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "render": cmd_render(float(sys.argv[2]) if len(sys.argv) > 2 else 130)
    elif c == "chunk": render_chunk(int(sys.argv[2]))
    elif c == "audio": cmd_audio()
    elif c == "mux": cmd_mux(sys.argv[2] if len(sys.argv) > 2 else "austin_edit_v1.mp4")
    elif c == "sheet": cmd_sheet()
