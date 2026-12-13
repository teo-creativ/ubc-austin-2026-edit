# EDL v2 — Austin UBC edit, 39.5 s. 140 BPM grid. Intro animation then drop at T0.
BEAT = 60 / 140
T0 = 14 * BEAT            # 6.0  drop (end of intro animation)
TRACK_DROP = 12.72        # drop position in the original clip audio


def B(k):
    return round(T0 + k * BEAT, 4)


CCW = "ccw"
END = B(63)               # final photo ends -> outro
CARD_END = END + 6.5      # outro length

# music: (out_start, track_start) segments, spliced on bar lines
MUSIC = [(0.0, TRACK_DROP - T0), (B(47), TRACK_DROP + 87 * BEAT)]
MUSIC_FADE = (CARD_END - 2.6, CARD_END)

S = []


def add(a, b, src, t=0.0, **o):
    S.append(dict(a=a, b=b, src=src, t=t, **o))


def rapid(k0, step, items):
    k = k0
    for it in items:
        o = it[2] if len(it) > 2 else {}
        add(B(k), B(k + step), it[0], it[1], **o)
        k += step
    return k


# ---------------- INTRO (motion design) ----------------
add(0.0, T0, "X:intro", 0.0, look="none", nograin=False)

# ---------------- DROP — AUSTIN ----------------
add(B(0), B(2), "D:0035", 2.0, sp=3, z=(1.18, 1.0), fx=["flash", "rgb"])
add(B(2), B(3), "IMG_4050", 1.0, sp=0.25, y=0.62, z=(1.3, 1.1))
rapid(3, 0.5, [("IMG_7486", 2.4, {"rot": CCW}), ("IMG_7525", 6.3)])
add(B(4), B(5), "D:0050", 3.0, sp=3, z=(1.0, 1.08))
rapid(5, 0.5, [("IMG_7523", 1.0), ("IMG_7530", 6.4)])
add(B(6), B(7), "IMG_7531", 5.4, fx=["whip_out"])
add(B(7), B(8), "D:0057", 12.0, sp=3, fx=["whip_in"])
rapid(8, 0.5, [("IMG_7524", 1.0, {"fx": ["neg_head"]}), ("IMG_7546", 0.2), ("IMG_7522", 4.0), ("IMG_9786", 0.3)])
add(B(10), B(11), "IMG_7547", 1.4, rot=CCW)
add(B(11), B(12), "D:0056", 2.0, sp=3, fx=["whip_out"])

# ---------------- CONFERENCE ----------------
add(B(12), B(14), "H", 5.0, z=(1.0, 1.12), fx=["whip_in"])
rapid(14, 0.5, [("IMG_4017", 2.0), ("IMG_4017", 7.0, {"look": "neg"}), ("IMG_4018", 25.0),
                ("IMG_4018", 47.5, {"fx": ["stutter"]})])
add(B(16), B(18), "P:IMG_4082", 0, z=(1.3, 1.08), y=0.5, fx=["flash", "neg_head", "shake_s"])
add(B(18), B(20), "SPLIT", 0, panels=[("H", 102.0), ("H", 155.0)], stagger=BEAT, pz=1.6)
add(B(20), B(21), "IMG_9722", 8.0, fx=["whip_out"])
add(B(21), B(22), "H", 165.0, z=(1.6, 1.9), y=0.45, fx=["whip_in"])

# ---------------- NIGHT ----------------
add(B(22), B(24), "SPLIT", 0, panels=[("IMG_4072", 3.0), ("IMG_4070", 5.0), ("IMG_4073", 3.0)], stagger=BEAT / 2, look="green")
add(B(24), B(25), "IMG_4033", 1.5)
add(B(25), B(26), "IMG_9688", 3.0, fx=["neg_head"])
add(B(26), B(27), "IMG_9699", 10.0, rot=CCW)
add(B(27), B(28), "IMG_9749", 1.0)
add(B(28), B(29), "IMG_9761", 4.0, sp=0.3)
add(B(29), B(30), "IMG_9750", 0.4)
add(B(30), B(31), "IMG_9697", 6.0, fx=["flash"])
add(B(31), B(32), "IMG_9696", 3.0, y=0.45)
rapid(32, 0.5, [("IMG_9759", 1.0), ("IMG_9759", 2.0, {"look": "neg"}), ("IMG_9777", 0.5), ("IMG_9777", 2.0, {"look": "green"})])
add(B(34), B(35), "IMG_9697", 10.0, fx=["shake_s"])
add(B(35), B(36), "IMG_7489", 1.0, y=0.4)
add(B(36), B(37), "IMG_9760", 3.0)
add(B(37), B(38), "IMG_9762", 5.0)
add(B(38), B(39), "IMG_9762", 9.0, z=(1.0, 1.15))
add(B(39), B(41), "SPLIT", 0, panels=[("IMG_9696", 5.0), ("IMG_7489", 3.0), ("IMG_9688", 1.0)], stagger=BEAT / 2, fx=["strobe"])
add(B(41), B(42), "IMG_9759", 4.0, fx=["rgb"])
add(B(42), B(43), "IMG_9777", 1.5, look="green")
add(B(43), B(44), "IMG_9760", 6.0)
add(B(44), B(47), "D:0048", 4.0, sp=2, look="soft", z=(1.0, 1.1))

# ---------------- BREAK — HUGO / AWARD ----------------
add(B(47), B(51), "H", 243.0, sp=0.6, z=(1.7, 1.95), y=0.42)
add(B(51), B(53), "H", 316.0, sp=0.7, z=(1.7, 1.85), y=0.42)
add(B(53), B(55), "IMG_9722", 1.5, z=(1.0, 1.45), look="soft", fx=["stutter", "rgb"])

# ---------------- FINAL BURST ----------------
rapid(55, 0.5, [
    ("IMG_9783", 0.5, {"fx": ["flash"]}), ("IMG_9782", 2.0, {"y": 0.45}), ("IMG_9845", 1.0),
    ("IMG_9846", 2.0, {"look": "neg"}), ("IMG_9813", 1.0), ("D:0053", 8.0, {"sp": 3}),
    ("IMG_7525", 10.0), ("IMG_9697", 4.0, {"look": "neg"}), ("IMG_9761", 7.0), ("IMG_9962", 3.0),
    ("D:0035", 15.0, {"sp": 3}), ("IMG_4050", 2.0),
])
add(B(61), END, "P:IMG_4082", 0, z=(1.25, 1.15), fx=["flash", "rgb"])

# ---------------- OUTRO ----------------
add(END, CARD_END, "X:outro", 0.0, look="none")

TXT = [
    (B(0), B(2), "AUSTIN, TX  //  30.2672 N  97.7431 W", "bl"),
    (B(12), B(14), "UBC 2026  —  THE UNIVERSITY OF TEXAS AT AUSTIN", "bl"),
    (B(16), B(18), "DEVINCI BLOCKCHAIN", "bl"),
    (B(18), B(20), "ARDOISE  —  LIVE ON STAGE", "bl"),
    (B(30), B(32), "NIGHT 02", "tl"),
    (B(47), B(51), "ARDOISE", "c_type"),
    (B(51), B(53), "BEST USE OF ARC", "c_type"),
]

# intro card starts (match gfx.py schedule)
_t = 0.0; _ticks = []
for _d in [BEAT] * 4 + [BEAT / 2] * 6 + [BEAT / 4] * 4:
    _ticks.append(_t); _t += _d
SFX = [(x, "tick") for x in _ticks]
SFX += [(_t, "riser", T0), (_t + BEAT, "impact_s"), (_t + 2 * BEAT, "impact_s"), (_t + 3 * BEAT, "impact_s"),
        (_t + 4 * BEAT, "glitch"), (_t + 4 * BEAT + 0.22, "pop"), (_t + 4 * BEAT + 0.43, "pop")]
SFX += [(T0, "impact"), (B(7), "whoosh"), (B(12), "whoosh"), (B(16), "impact_s"), (B(16), "shutter"),
        (B(21), "whoosh"), (B(22), "glitch"), (B(30), "impact_s"), (B(39), "glitch"), (B(47), "boom_soft"),
        (B(51), "riser", B(55)), (B(55), "impact"), (B(61), "shutter"), (B(61), "impact_s"), (END, "boom_end")]
