# EDL — Austin UBC 2026 edit. Times in output seconds. Grid: 140 BPM, drop at T0.
BEAT = 60 / 140
T0 = 3.72


def B(k):
    return round(T0 + k * BEAT, 4)


CCW, CW, R180 = "ccw", "cw", "180"
END = B(102)          # cut to black
CARD_END = END + 3.0  # end card length

# shot: (start, end, src, t_in, opts)
#   src: proxy name "IMG_xxxx", "P:IMG_xxxx" for photo, "H:h_100" for Hugo extract, "BLACK", "SPLIT"
#   opts keys: sp speed, rot, y focus, z (z0,z1), look bw|soft|neg|green|color, fx list, panels
S = []


def add(a, b, src, t=0.0, **o):
    S.append(dict(a=a, b=b, src=src, t=t, **o))


def rapid(k0, step, items):
    k = k0
    for it in items:
        src, t = it[0], it[1]
        o = it[2] if len(it) > 2 else {}
        add(B(k), B(k + step), src, t, **o)
        k += step
    return k


# ---------------- INTRO (tension, before the drop) ----------------
add(0.00, 0.22, "BLACK")
add(0.22, 1.05, "IMG_4072", 2.0, mode="frame", look="green", fx=["shake_s"])
add(1.05, 1.75, "P:IMG_4060", 0, z=(1.0, 1.10), y=0.55)
add(1.75, 2.45, "P:IMG_4023", 0, z=(1.06, 1.16), y=0.45)
add(2.45, 2.95, "IMG_4070", 17.0, y=0.6, fx=["shake"])
add(2.95, 3.30, "IMG_7486", 1.5, rot=CCW, look="neg", z=(1.1, 1.2))
add(3.30, T0, "IMG_4050", 0.2, look="bw", fx=["strobe", "rgb"], y=0.6)

# ---------------- A — ARRIVAL / CITY (drop) ----------------
add(B(0), B(2), "IMG_4050_hfr", 1.0, sp=0.25, y=0.62, z=(1.35, 1.05), fx=["flash", "rgb"])
add(B(2), B(3), "IMG_7486", 2.4, rot=CCW, z=(1.0, 1.12))
add(B(3), B(4), "IMG_7525", 6.3)
rapid(4, 0.5, [("IMG_7523", 1.0), ("IMG_7530", 6.4), ("IMG_7524", 1.0, {"fx": ["neg_head"]}), ("IMG_7546", 0.2)])
add(B(6), B(8), "P:IMG_4058", 0, z=(1.35, 1.0), y=0.6, fx=["flash"])
add(B(8), B(10), "IMG_7531", 5.4, fx=["whip_out"])
add(B(10), B(11), "IMG_7547", 1.4, rot=CCW, fx=["whip_in"])
add(B(11), B(12), "IMG_7536", 3.4)
add(B(12), B(14), "SPLIT", 0, panels=[("IMG_9707", 0.6), ("IMG_9708", 2.4), ("IMG_7468", 1.0)], stagger=BEAT / 2)
rapid(14, 1, [("P:IMG_4061", 0, {"z": (1.0, 1.08)}), ("P:IMG_4062", 0, {"z": (1.08, 1.0)})])
rapid(16, 0.5, [("P:IMG_4063", 0, {"fx": ["neg_head"]}), ("IMG_7522", 4.0), ("IMG_7520", 5.0), ("IMG_7506", 1.0)])
add(B(18), B(20), "IMG_9786", 0.3, fx=["whip_out"])
add(B(20), B(21), "P:IMG_7549", 0, z=(1.15, 1.0), fx=["whip_in"])
add(B(21), B(22), "P:IMG_7563", 0, look="color", z=(1.0, 1.1))
add(B(22), B(24), "IMG_7540", 10.4, fx=["shake_s"])
add(B(24), B(26), "P:IMG_4040", 0, z=(1.0, 1.25), y=0.5, fx=["flash"])
add(B(26), B(28), "H:h_3", 2.0, z=(1.0, 1.12))
rapid(28, 0.5, [("IMG_4017", 2.0), ("IMG_4017", 7.0, {"look": "neg"}), ("IMG_4017", 11.0),
                ("IMG_4018", 10.0), ("IMG_4018", 25.0, {"look": "neg"}), ("IMG_4018", 40.0)])
add(B(31), B(32), "IMG_4018", 47.5, fx=["stutter"])

# ---------------- B — CONFERENCE ----------------
add(B(32), B(34), "P:IMG_4082", 0, z=(1.3, 1.08), y=0.5, fx=["flash", "neg_head", "shake_s"])
add(B(34), B(35), "P:IMG_4083", 0, z=(1.12, 1.0), fx=["flash"])
add(B(35), B(36), "P:IMG_7577", 0, z=(1.0, 1.1), fx=["flash"])
add(B(36), B(40), "SPLIT", 0, panels=[("H:h_100", 2.0), ("H:h_150", 5.0)], stagger=BEAT, pz=1.6)
add(B(40), B(42), "IMG_9722", 8.0, fx=["whip_out"])
add(B(42), B(44), "H:h_150", 15.0, z=(1.6, 1.9), y=0.45, fx=["whip_in"])
add(B(44), B(48), "SPLIT", 0, panels=[("IMG_4072", 3.0), ("IMG_4070", 5.0), ("IMG_4073", 3.0)], stagger=BEAT, look="green")
add(B(48), B(50), "IMG_4072", 6.0, y=0.55, fx=["shake_s"])
add(B(50), B(52), "IMG_4033", 1.5, z=(1.0, 1.1))
add(B(52), B(54), "IMG_9688", 3.0, y=0.5, fx=["neg_head"])
add(B(54), B(56), "IMG_9698", 1.0, z=(1.1, 1.0))
add(B(56), B(58), "IMG_9699", 10.0, rot=CCW)
add(B(58), B(60), "IMG_9749", 1.0, fx=["whip_out"])
add(B(60), B(62), "IMG_9750", 0.4, fx=["whip_in"])
add(B(62), B(64), "IMG_9761_hfr", 4.0, sp=0.3, z=(1.0, 1.08))

# ---------------- C — NIGHT / PARTY ----------------
add(B(64), B(65), "IMG_9697", 6.0, fx=["flash"])
add(B(65), B(66), "IMG_9696", 3.0, y=0.45)
rapid(66, 0.5, [("IMG_9759", 1.0), ("IMG_9759", 2.0, {"look": "neg"}), ("IMG_9777", 0.5), ("IMG_9777", 2.0, {"look": "green"})])
add(B(68), B(70), "IMG_9697", 10.0, fx=["shake_s"])
add(B(70), B(71), "IMG_7489", 1.0, y=0.4)
add(B(71), B(72), "IMG_9696", 7.0)
add(B(72), B(74), "IMG_9760", 3.0, fx=["whip_out"])
add(B(74), B(76), "IMG_9762", 5.0, fx=["whip_in"])
add(B(76), B(78), "IMG_9762", 9.0, z=(1.0, 1.15))
add(B(78), B(80), "SPLIT", 0, panels=[("IMG_9696", 5.0), ("IMG_7489", 3.0), ("IMG_9688", 1.0)], stagger=BEAT / 2, fx=["strobe"])
add(B(80), B(81), "IMG_9759", 4.0, fx=["rgb"])
add(B(81), B(82), "IMG_9777", 1.5, look="green")
add(B(82), B(84), "IMG_9760", 6.0)
add(B(84), B(87), "IMG_4070", 10.0, sp=0.6, y=0.55, look="soft")

# ---------------- BREAK — HUGO / AWARD ----------------
add(B(87), B(91), "H:h_240", 3.0, sp=0.6, z=(1.7, 1.95), y=0.42, look="soft")
add(B(91), B(93), "H:h_308", 8.0, sp=0.7, z=(1.7, 1.85), y=0.42, look="soft")
add(B(93), B(95), "IMG_9722", 1.5, z=(1.0, 1.45), look="soft", fx=["stutter", "rgb"])

# ---------------- FINAL BURST (re-drop) ----------------
k = rapid(95, 0.5, [
    ("IMG_9783", 0.5, {"fx": ["flash"]}), ("P:IMG_4046", 0, {"y": 0.35}), ("IMG_9782", 2.0, {"y": 0.45}),
    ("IMG_9845", 1.0), ("IMG_9846", 2.0, {"look": "neg"}), ("P:IMG_7553", 0, {"y": 0.35}),
    ("IMG_9813", 1.0), ("IMG_9786", 1.5), ("IMG_7525", 10.0), ("IMG_9697", 4.0, {"look": "neg"}),
    ("IMG_9761", 7.0), ("IMG_9962", 3.0),
])
add(B(101), END, "P:IMG_4083", 0, z=(1.25, 1.18), fx=["flash", "rgb"])
add(END, CARD_END, "CARD")

# ---------------- TEXT TRACK (a, b, text, style) ----------------
TXT = [
    (0.30, 1.05, "AUSTIN, TX", "tl"),
    (1.05, 2.45, "30.2672 N  /  97.7431 W", "bl"),
    (3.30, T0, "UNIVERSITY BLOCKCHAIN CONFERENCE", "c_glitch"),
    (B(6), B(8), "ATX  //  DAY 01", "bl"),
    (B(24), B(28), "UBC 2026  —  THE UNIVERSITY OF TEXAS AT AUSTIN", "bl"),
    (B(32), B(34), "DEVINCI BLOCKCHAIN", "bl"),
    (B(36), B(40), "ARDOISE  —  LIVE ON STAGE", "bl"),
    (B(64), B(66), "NIGHT 02", "tl"),
    (B(87), B(91), "ARDOISE", "c_type"),
    (B(91), B(95), "BEST USE OF ARC", "c_type"),
]

# ---------------- SFX (time, kind) ----------------
SFX = [(0.35, "riser", T0), (T0, "impact"), (B(6), "shutter"), (B(8) + 0.0, "whoosh"), (B(18) + 0.85, "whoosh"),
       (B(24), "glitch"), (B(32), "impact_s"), (B(32), "shutter"), (B(34), "shutter"), (B(35), "shutter"),
       (B(40) + 0.8, "whoosh"), (B(44), "glitch"), (B(58) + 0.8, "whoosh"), (B(64), "impact_s"),
       (B(72) + 0.8, "whoosh"), (B(78), "glitch"), (B(87), "boom_soft"), (B(91.0), "riser", B(95)),
       (B(95), "impact"), (B(101), "shutter"), (B(101), "impact_s"), (END, "boom_end")]
