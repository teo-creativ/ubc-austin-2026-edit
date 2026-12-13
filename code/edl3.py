# EDL v3 — Austin UBC edit: ~22.7 s edit + 6 s outro. 140 BPM grid.
BEAT = 60 / 140
T0 = 10 * BEAT            # 4.29  drop (end of text-match-cut intro)
TRACK_DROP = 12.72        # drop position in the original clip audio


def B(k):
    return round(T0 + k * BEAT, 4)


CCW = "ccw"
MAIN = 27                 # beats of main montage, then splice to the break (bar-aligned)
END = B(MAIN + 16)        # break (8) + final burst (8)
CARD_END = END + 6.0      # outro length

MUSIC = [(0.0, TRACK_DROP - T0), (B(MAIN), TRACK_DROP + 87 * BEAT)]
MUSIC_FADE = (CARD_END - 2.4, CARD_END)
LOWPASS = (0.0, T0)       # music filtered during the intro, opens on the drop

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


add(0.0, T0, "X3:intro", 0.0, look="none")

# ---- DROP / AUSTIN ----
add(B(0), B(2), "D:0035", 2.0, sp=3, z=(1.18, 1.0), fx=["flash", "rgb"])
add(B(2), B(3), "IMG_4050", 1.0, sp=0.25, y=0.62, z=(1.3, 1.1))
rapid(3, 0.5, [("IMG_7486", 2.4, {"rot": CCW}), ("IMG_7525", 6.3)])
add(B(4), B(5), "D:0050", 3.0, sp=3, z=(1.0, 1.08))
rapid(5, 0.5, [("IMG_7530", 6.4), ("IMG_9786", 0.3, {"fx": ["whip_out"]})])
# ---- CONFERENCE ----
add(B(6), B(7), "H", 5.0, z=(1.0, 1.12), fx=["whip_in"])
rapid(7, 0.5, [("IMG_4017", 2.0), ("IMG_4018", 47.5, {"fx": ["stutter"]})])
add(B(8), B(10), "P:IMG_4082", 0, z=(1.3, 1.08), y=0.5, fx=["flash", "neg_head", "shake_s"])
add(B(10), B(11), "SPLIT", 0, panels=[("H", 102.0), ("H", 155.0)], stagger=BEAT / 2, pz=1.6)
add(B(11), B(12), "IMG_9722", 8.0)
# ---- NIGHT ----
add(B(12), B(13), "SPLIT", 0, panels=[("IMG_4072", 3.0), ("IMG_4070", 5.0), ("IMG_4073", 3.0)], stagger=BEAT / 4, look="green")
add(B(13), B(14), "IMG_4033", 1.5)
add(B(14), B(15), "IMG_9761", 4.0, sp=0.3)
add(B(15), B(16), "IMG_9697", 6.0, fx=["flash"])
rapid(16, 0.5, [("IMG_9759", 1.0), ("IMG_9759", 2.0, {"look": "neg"}), ("IMG_9777", 0.5), ("IMG_9777", 2.0, {"look": "green"})])
add(B(18), B(19), "IMG_9762", 5.0)
add(B(19), B(20), "IMG_9696", 3.0, y=0.45)
add(B(20), B(21), "SPLIT", 0, panels=[("IMG_9696", 5.0), ("IMG_7489", 3.0), ("IMG_9688", 1.0)], stagger=BEAT / 4, fx=["strobe"])
add(B(21), B(22), "IMG_9760", 3.0, fx=["whip_out"])
add(B(22), B(23), "D:0057", 12.0, sp=3, fx=["whip_in"])
add(B(23), B(24), "IMG_9699", 10.0, rot=CCW)
add(B(24), B(27), "D:0048", 4.0, sp=2, look="soft", z=(1.0, 1.1))
# ---- BREAK — HUGO / AWARD ----
add(B(27), B(31), "H", 243.0, sp=0.6, z=(1.7, 1.95), y=0.42)
add(B(31), B(33), "H", 316.0, sp=0.7, z=(1.7, 1.85), y=0.42)
add(B(33), B(35), "IMG_9722", 1.5, z=(1.0, 1.45), look="soft", fx=["stutter", "rgb"])
# ---- FINAL BURST ----
rapid(35, 0.5, [
    ("IMG_9783", 0.5, {"fx": ["flash"]}), ("IMG_9782", 2.0, {"y": 0.45}), ("IMG_9845", 1.0),
    ("IMG_9846", 2.0, {"look": "neg"}), ("IMG_9813", 1.0), ("D:0053", 8.0, {"sp": 3}),
    ("IMG_7525", 10.0), ("IMG_9697", 4.0, {"look": "neg"}), ("IMG_9761", 7.0), ("IMG_9962", 3.0),
    ("D:0035", 15.0, {"sp": 3}), ("IMG_4050", 2.0),
])
add(B(41), END, "P:IMG_4082", 0, z=(1.25, 1.15), fx=["flash", "rgb"])
# ---- OUTRO ----
add(END, CARD_END, "X3:outro", 0.0, look="none")

TXT = [
    (B(0), B(2), "AUSTIN, TX  //  30.2672 N  97.7431 W", "bl"),
    (B(8), B(10), "DEVINCI BLOCKCHAIN", "bl"),
    (B(10), B(12), "ARDOISE  —  LIVE ON STAGE", "bl"),
    (B(27), B(31), "ARDOISE", "c_type"),
    (B(31), B(33), "BEST USE OF ARC", "c_type"),
]
SFX = []   # v3: no synthetic sound effects, music only
