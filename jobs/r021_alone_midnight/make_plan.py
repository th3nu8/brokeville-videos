"""Build plan.json for r021_alone_midnight (Leo's Town twist thriller: whoever is alone at midnight on New Year's freezes)."""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
script = open(os.path.join(HERE, "script.txt")).read()
CAST = {"leo": "red", "jax": "jax", "dad": "dad", "mom": "mom", "fogg": "fogg", "rose": "grandma", "gramps": "gary",
        "mayor": "mayor", "frozen": "doctor", "milo": "ben", "zoe": "zoe", "ben": "remy", "kai": "kai",
        "lily": "lily", "nora": "nora", "theo": "theo", "ivy": "ivy", "dex": "dex", "tess": "tess", "skye": "skye"}
NIGHT, DUSK, DAY = "night", "dusk", "day"
RULES, RED, ICE, WHITE = "#facc15", "#f87171", "#93c5fd", "#ffffff"
SIGN = [0, -6, 9.0]
B = []


def beat(text, set_, place, do=(), shots=None, look=None, life=(0, 0), **kw):
    b = {"text": text, "set": set_, "place": place, "do": list(do), "life": list(life)}
    if shots: b["shots"] = shots
    if look: b["look"] = look
    b.update(kw)
    B.append(b)


def sh(on, size="medium", az=15, at=0, height="chest", **kw):
    d = {"on": on, "size": size, "height": height, "az": az, "at": at}
    d.update(kw)
    return d


def D(who, verb, at=0, **kw):
    d = {"who": who, "do": verb, "at": at}
    d.update(kw)
    return d


def sign(text, size, color=RULES, pos=SIGN, **kw):
    d = {"text": text, "pos": list(pos), "color": color, "size": size}
    d.update(kw)
    return d


RAISE = 35
R_OUT = {"rarm.raise": RAISE}             # right arm out toward +x (for a camera-facing person)
L_OUT = {"larm.raise": RAISE}             # left arm out toward -x
BOTH = {"arms.raise": (RAISE, RAISE)}     # holding hands on both sides (chain / ring)
FROZEN = {"rarm.swing": 70, "rarm.raise": 25, "larm.swing": 15}   # frozen mid-reach


def pair(a, b, at=0, face=None):
    """a stands at the lower x, b at the higher x (both facing the camera): they hold hands."""
    return [D(a, "pose", at, pose=R_OUT, keep=True, **({"face": face} if face else {})),
            D(b, "pose", at, pose=L_OUT, keep=True, **({"face": face} if face else {}))]


def freeze(who, at, face="terror", pose=FROZEN):
    return [D(who, "cure", at), D(who, "pose", at, pose=pose, keep=True, face=face)]


def still(who, face="terror", pose=FROZEN):
    return [D(who, "pose", 0, pose=pose, keep=True, face=face)]


HOOK_PAIRS = {"zoe": [-10.0, -1.0, 10], "ben": [-5.0, -1.0, 10], "kai": [5.0, -1.5, -10], "lily": [10.0, -1.5, -10]}

# ---- 1. hook: midnight in the park, everyone in pairs; Milo runs, alone, and freezes mid-reach on the bell
p = dict(HOOK_PAIRS)
p["milo"] = [1.5, -2.5, 0]
beat("In this town, whoever is alone at midnight on New Year's freezes.", "park", p,
     [D("milo", "run", 0, to=[0.5, 2.5]), D("milo", "face", 0, face="terror"), D("milo", "face", "w5", face="scream"),
      *pair("zoe", "ben"), *pair("kai", "lily"), *freeze("milo", "w11"),
      D("ben", "face", "w11", face="shock"), D("kai", "face", "w11", face="shock")],
     [sh("milo", "medium", 0, 0, move="push", amount=0.45, world_az=True, follow=True),
      sh("milo", "medium", 20, "w11")],
     look=NIGHT, life=(2, 1), sfx=[["bell", "w11", 0.9]],
     signs=[sign("11:59 PM", 1.0, RED, pos=[0, -6, 9], hide="w7"), sign("12:00 AM", 1.0, RED, pos=[0, -6, 9], show="w7")],
     contacts=[["zoe", "ben", 0, "end"], ["kai", "lily", 0, "end"]])
p = dict(HOOK_PAIRS)
p["milo"] = [0.5, 2.5, 0]
beat("Not hurt. Frozen. For a whole year.", "park", p,
     [*still("milo"), *pair("zoe", "ben", 0, "shock"), *pair("kai", "lily", 0, "worried"),
      D("lily", "face", "w3", face="cry")],
     [sh("milo", "close", -20, 0), sh(["kai", "lily"], "medium", 15, "w3")], look=NIGHT, life=(2, 1),
     signs=[sign("FROZEN", 0.9, ICE, pos=[0, -6, 9], show="w2")],
     contacts=[["zoe", "ben", 0, "end"], ["kai", "lily", 0, "end"]])

# ---- 2. the rules on the old sign in the park
beat("The rules are on the old sign in the park.", "park", {"leo": [0, 2.0, 0], "jax": [6, 1.0, -20]},
     [D("leo", "look", "w5", turn=10), D("leo", "face", "w5", face="worried")],
     [sh("leo", "wide", 0, 0, height="ground"), sh("leo", "medium", 10, "w5")],
     look=DUSK, life=(2, 1), signs=[sign("THE RULES", 0.7)])
beat("One: when the bell rings twelve, hold a hand.", "park", {"leo": [-2.5, 2.0, 0], "jax": [2.5, 2.0, 0]},
     [D("leo", "face", 0, face="worried"), *pair("leo", "jax", "w6", "happy")],
     [sh(["leo", "jax"], "medium", 10, 0), sh(["leo", "jax"], "medium", -10, "w5")], look=DUSK, life=(2, 1),
     sfx=[["bell", "w3", 0.6]], signs=[sign("1. HOLD A HAND", 0.5)], contacts=[["leo", "jax", "w5", "end"]])
beat("Two: if you're alone at the last bell, you stay in the old year, frozen, until somebody takes your hand next New Year's.",
     "park", {"nora": [0, 1.5, 0], "theo": [7.5, -3.0, -30]},
     [D("nora", "face", 0, face="worried"), *freeze("nora", "w7", "shock"),
      D("theo", "walk", "w14", to=[5.0, 1.5]), D("theo", "turn", "w18", yaw=0),
      D("theo", "pose", "w19", pose=L_OUT, keep=True, face="happy"),
      D("nora", "cure", "w19"), D("nora", "pose", "w19", pose=R_OUT, keep=True, face="joy")],
     [sh("nora", "medium", 10, 0), sh("nora", "close", -15, "w7+0.2"), sh(["nora", "theo"], "medium", 5, "w16")],
     look=DUSK, life=(2, 1), sfx=[["bell", "w7", 0.8]],
     signs=[sign("2. ALONE = FROZEN", 0.5)], contacts=[["nora", "theo", "w18", "end"]])
beat("Three: one hand holds one hand. No more.", "park", {"leo": [-2.5, 2.0, 0], "jax": [2.5, 2.0, 0]},
     [*pair("leo", "jax", 0), D("leo", "face", 0, face="talk"), D("jax", "nod", "w6")],
     [sh(["leo", "jax"], "medium", 10, 0), sh("jax", "close", -20, "w6")], look=DUSK, life=(2, 1),
     signs=[sign("3. ONE HAND EACH", 0.45)], contacts=[["leo", "jax", 0, "end"]])
beat("Sounds easy. Except our town has three hundred and one people.", "park", {"leo": [0, 2.0, 0]},
     [D("leo", "pose", 0, pose="shrug", face="smug"), D("leo", "pose", "w2", pose="think", face="sus")],
     [sh("leo", "close", -15, 0), sh("leo", "medium", 5, "w3")], look=DUSK, life=(2, 1),
     signs=[sign("301", 1.6, RED, show="w5")])
p = {"zoe": [-12, -0.5, 10], "ben": [-7, -0.5, 10], "kai": [-2.5, 0.5, 0], "lily": [2.5, 0.5, 0],
     "ivy": [7, -0.5, -10], "dex": [12, -0.5, -10], "milo": [0, 5.0, 0]}
beat("An odd number. Somebody is always left over.", "park", p,
     [*pair("zoe", "ben"), *pair("kai", "lily"), *pair("ivy", "dex"), *still("milo", "sad", pose="rest")],
     [sh(["zoe", "kai", "lily", "dex", "milo"], "wide", 0, 0, height="high"), sh("milo", "close", 10, "w5")],
     look=DUSK, life=(0, 0), contacts=[["zoe", "ben", 0, "end"], ["kai", "lily", 0, "end"], ["ivy", "dex", 0, "end"]])

# ---- 3. how the town copes
beat("So everybody here has a trick.", "park", {"leo": [0, 2.5, 0], "jax": [-6, 0.5, 30], "nora": [6, 1.0, -40]},
     [D("leo", "pose", "w2", pose="hips", face="talk"), D("jax", "face", 0, face="smug")],
     [sh(["leo", "jax", "nora"], "wide", 0, 0)], look=DAY, life=(2, 0))
beat("Mr. Fogg, the mailman, shakes hands with everybody on December thirty-first, just in case.", "driveway",
     {"fogg": [0, 2.0, 0], "dad": [-5, -2.0, 20], "mom": [5, -2.5, -20]},
     [D("fogg", "hold", 0, item="mailbag", arm="down"), D("fogg", "face", 0, face="happy"),
      D("fogg", "pose", "w4", pose={"rarm.swing": 75, "rarm.twist": 10}, keep=True, face="grin"),
      D("dad", "wave", "w8", face="happy")],
     [sh("fogg", "medium", 20, 0), sh("fogg", "close", -15, "w4"), sh(["fogg", "dad", "mom"], "wide", 10, "w9")],
     look=DAY, life=(2, 1), signs=[sign("DEC 31", 0.9, WHITE, pos=[0, -6, 9])],
     not_shown={"hands": "Fogg holds his hand out to shake (offered to the camera)"})
beat("Grandma Rose hasn't let go of Grandpa's hand since Christmas morning.", "park",
     {"rose": [-2.5, 2.0, 0], "gramps": [2.5, 2.0, 0]},
     [*pair("rose", "gramps", 0, "happy"), D("gramps", "face", "w6", face="smug")],
     [sh(["rose", "gramps"], "medium", 15, 0), sh("rose", "close", -20, "w5")], look=DAY, life=(2, 1),
     signs=[sign("SINCE DEC 25", 0.6, WHITE)], contacts=[["rose", "gramps", 0, "end"]])
beat("And every year, the mayor counts heads and says the same thing.", "park",
     {"mayor": [-4, 2.5, 30], "kai": [2.5, 0.5, -10], "lily": [7.5, 0.5, -10], "ivy": [-9, -1.0, 20],
      "dex": [-4.5, -1.5, 15]},
     [D("mayor", "pose", "w5", pose="point", face="smug"), D("mayor", "look", "w7", turn=-25),
      *pair("kai", "lily"), *pair("dex", "ivy")],
     [sh("mayor", "medium", 20, 0), sh(["mayor", "kai", "lily"], "wide", -15, "w6")], look=DUSK, life=(2, 1),
     contacts=[["kai", "lily", 0, "end"], ["ivy", "dex", 0, "end"]])
beat("The old year never leaves alone.", "park", {"mayor": [0, 2.0, 0]},
     [D("mayor", "face", 0, face="evil")], [sh("mayor", "close", 0, 0, move="push", amount=0.35)],
     look=NIGHT, life=(1, 1), sfx=[["bell", 0, 0.4]])

# ---- 4. the stake: Dad's name is the leftover
beat("On the thirtieth, the mayor's list came in the mail.", "driveway", {"fogg": [-2.5, 1.5, 20], "leo": [2.5, 1.5, -20]},
     [D("fogg", "hold", 0, item="homework", until="w5", face="happy"), D("leo", "hold", "w5", item="homework"),
      D("leo", "face", "w8", face="worried")],
     [sh(["fogg", "leo"], "medium", 0, 0, world_az=True), sh("leo", "close", 0, "w8", world_az=True)], look=DUSK, life=(2, 1),
     signs=[sign("DEC 30", 0.9, WHITE, pos=[0, -6, 9])])
beat("Three hundred names, in pairs. At the bottom, all by itself, one name. Dad's.", "driveway",
     {"leo": [0, 2.0, 0]},
     [D("leo", "hold", 0, item="homework", face="sus"), D("leo", "face", "w8", face="worried"),
      D("leo", "face", "w13", face="shock")],
     [sh("leo", "medium", 20, 0), sh("leo", "close", -15, "w6"), sh("leo", "medium", 0, "w11", world_az=True)], look=DUSK, life=(1, 1),
     signs=[sign("301. DAD", 0.8, RED, pos=[0, -6, 9], show="w11")])
beat("Dad just smiled.", "driveway", {"dad": [0, 2.0, 0], "leo": [4.5, 3.0, -50]},
     [D("dad", "face", 0, face="happy")], [sh("dad", "close", 10, 0)], look=DUSK, life=(1, 1))
PLATES = [{"prop": "plate_stack", "name": "plates", "on": "dining_table", "x": x} for x in (-7, 0, 7)]
beat("That night at dinner, he sat perfectly still for a whole minute.", "dining_room",
     {"mom": [-8, -10.0, 0], "dad": [0, -10.0, 0], "leo": [8, -10.0, 0]},
     [D("mom", "sit", 0, on="chair1", face="worried"), D("dad", "sit", 0, on="chair3", face="blank"),
      D("leo", "sit", 0, on="chair5", face="worried")],
     [sh("dad", "medium", 0, 0, move="push", amount=0.3), sh("mom", "close", 15, "w8")], props=PLATES)
beat("He said he was practicing.", "dining_room",
     {"mom": [-8, -10.0, 0], "dad": [0, -10.0, 0], "leo": [8, -10.0, 0]},
     [D("mom", "sit", 0, on="chair1", face="sad"), D("dad", "sit", 0, on="chair3", face="happy"),
      D("leo", "sit", 0, on="chair5", face="sus")],
     [sh("dad", "close", -15, 0), sh("leo", "close", 20, "w3")], props=PLATES)
beat("Mom kept filling his plate, like it was his last.", "dining_room",
     {"mom": [-2, -1.0, 20], "dad": [0, -10.0, 0]},
     [D("dad", "sit", 0, on="chair3", face="happy"), D("mom", "hold", 0, item="tray", face="sad", until="w5"),
      D("mom", "face", "w5", face="teary")],
     [sh("mom", "medium", 15, 0), sh("mom", "close", -20, "w5")], props=PLATES)

# ---- 5. the deadline: 11:58 PM in the park
p = {"zoe": [-15, -1.0, 10], "ben": [-10, -1.0, 10], "ivy": [10, -1.0, -10], "dex": [15, -1.0, -10],
     "leo": [-2.5, 2.5, 0], "jax": [2.5, 2.5, 0], "kai": [-12, 4.0, 15], "lily": [-7, 4.0, 15],
     "tess": [7, 4.0, -15], "skye": [12, 4.0, -15]}
beat("At eleven fifty-eight, the whole town was in the park, in pairs.", "park", p,
     [*pair("zoe", "ben"), *pair("ivy", "dex"), *pair("leo", "jax", 0, "worried"), *pair("kai", "lily"),
      *pair("tess", "skye")],
     [sh(["zoe", "leo", "jax", "dex"], "wide", 0, 0, height="high"), sh(["leo", "jax"], "medium", 15, "w6")],
     look=NIGHT, life=(2, 1), signs=[sign("11:58 PM", 1.0, RED, pos=[0, -6, 9])],
     contacts=[["zoe", "ben", 0, "end"], ["ivy", "dex", 0, "end"], ["leo", "jax", 0, "end"],
               ["kai", "lily", 0, "end"], ["tess", "skye", 0, "end"]])
beat("Dad stood alone, next to the man who froze last year.", "park",
     {"dad": [-2.5, 2.0, 10], "frozen": [3.0, 1.0, -10]},
     [D("dad", "face", 0, face="sad"), *still("frozen", "terror", pose=R_OUT)],
     [sh("dad", "medium", 15, 0), sh(["dad", "frozen"], "medium", -20, "w5"), sh("frozen", "close", 10, "w8")],
     look=NIGHT, life=(2, 1), signs=[sign("FROZEN", 0.9, ICE, pos=[3, -6, 9], show="w8")])
beat("I was holding Jax's hand. If I let go, I'd freeze instead.", "park",
     {"leo": [-2.5, 2.0, 0], "jax": [2.5, 2.0, 0]},
     [*pair("leo", "jax", 0), D("leo", "face", 0, face="worried"), D("leo", "face", "w5", face="terror"),
      D("jax", "face", "w5", face="worried")],
     [sh("leo", "close", 15, 0), sh(["leo", "jax"], "medium", -15, "w5")], look=NIGHT, life=(2, 1),
     contacts=[["leo", "jax", 0, "end"]])
beat("Then I read rule three again. One hand holds one hand.", "park",
     {"leo": [-2.5, 2.0, 0], "jax": [2.5, 2.0, 0]},
     [*pair("leo", "jax", 0), D("leo", "look", 0, turn=15), D("leo", "face", "w6", face="sus")],
     [sh("leo", "medium", 20, 0), sh("leo", "close", -10, "w6")], look=NIGHT, life=(2, 1),
     signs=[sign("3. ONE HAND EACH", 0.5)], contacts=[["leo", "jax", 0, "end"]])
beat("Not one person. One hand. And everybody has two.", "park",
     {"leo": [-2.5, 2.0, 0], "jax": [2.5, 2.0, 0]},
     [*pair("leo", "jax", 0), D("leo", "face", 0, face="shock"),
      D("leo", "pose", "w7", pose={"rarm.raise": RAISE, "larm.swing": 160, "larm.raise": -20}, keep=True, face="joy")],
     [sh("leo", "close", -20, 0), sh("leo", "medium", 25, "w6")], look=NIGHT, life=(2, 1),
     signs=[sign("2 HANDS", 0.9, RULES, show="w8")], contacts=[["leo", "jax", 0, "end"]])
beat("I grabbed Dad with my other hand.", "park",
     {"jax": [-5.0, 2.0, 0], "leo": [0, 2.0, 0], "dad": [5.0, 2.0, 0]},
     [D("jax", "pose", 0, pose=R_OUT, keep=True, face="happy"), D("leo", "pose", 0, pose=L_OUT, keep=True, face="worried"),
      D("leo", "pose", "w1", pose=BOTH, keep=True, face="joy"), D("dad", "face", 0, face="sad"),
      D("dad", "pose", "w1", pose=L_OUT, keep=True, face="shock"), D("dad", "face", "w5", face="happy")],
     [sh(["leo", "dad"], "medium", -15, 0), sh("dad", "close", 15, "w4")], look=NIGHT, life=(2, 1),
     contacts=[["jax", "leo", 0, "end"], ["leo", "dad", 0, "end"]])
beat("Jax grabbed Grandma Rose. She grabbed the frozen man.", "park",
     {"frozen": [-15.0, 2.0, 0], "rose": [-10.0, 2.0, 0], "jax": [-5.0, 2.0, 0], "leo": [0, 2.0, 0]},
     [*still("frozen", "terror", pose=R_OUT), D("leo", "pose", 0, pose=L_OUT, keep=True, face="happy"),
      D("jax", "pose", 0, pose=R_OUT, keep=True, face="happy"), D("jax", "pose", "w1", pose=BOTH, keep=True),
      D("rose", "pose", "w1", pose=R_OUT, keep=True, face="happy"), D("rose", "pose", "w5", pose=BOTH, keep=True)],
     [sh(["jax", "rose"], "medium", 15, 0), sh(["rose", "frozen"], "medium", -15, "w4")], look=NIGHT, life=(2, 1),
     contacts=[["frozen", "rose", "w4", "end"], ["rose", "jax", 0, "end"], ["jax", "leo", 0, "end"]])
CHAIN = ["frozen", "rose", "jax", "leo", "dad", "mom", "fogg", "mayor"]
p = {n: [-17.5 + 5.0 * i, 2.0, 0] for i, n in enumerate(CHAIN)}
beat("The pairs turned into a chain,", "park", p,
     [D(n, "pose", 0, pose=BOTH, keep=True, face=("terror" if n == "frozen" else "happy")) for n in CHAIN],
     [sh(["rose", "leo", "fogg"], "wide", 0, 0, height="high")], look=NIGHT, life=(0, 0),
     contacts=[[CHAIN[i], CHAIN[i + 1], 0, "end"] for i in range(len(CHAIN) - 1)])

# ---- the ring: 14 people around (0, 14), facing out; Leo at the front
RING = ["frozen", "rose", "jax", "leo", "dad", "mom", "fogg", "mayor", "theo", "nora", "lily", "kai", "ben", "zoe"]
RC, RR = (0.0, 14.0), 14 * 5.0 / (2 * math.pi)


def ring_place():
    out = {}
    for i, n in enumerate(RING):
        phi = 90.0 + (i - 3) * 360.0 / len(RING)
        x = RC[0] + RR * math.cos(math.radians(phi))
        y = RC[1] + RR * math.sin(math.radians(phi))
        out[n] = [round(x, 2), round(y, 2), round(90.0 - phi, 1)]
    return out


RINGP = ring_place()
RINGC = [[RING[i], RING[(i + 1) % len(RING)], 0, "end"] for i in range(len(RING))]
RINGF = [{"name": "ring", "pos": [RC[0], RC[1], 0], "size": [2 * RR + 4, 2 * RR + 4, 6]}]


def ring_do(face="happy", frozen_face="terror"):
    return [D(n, "pose", 0, pose=BOTH, keep=True, face=(frozen_face if n == "frozen" else face)) for n in RING]


beat("and the chain turned into a ring.", "park", RINGP, ring_do(),
     [sh("prop:ring", "wide", 0, 0, height="top")], look=NIGHT, life=(0, 0), frames=RINGF, contacts=RINGC)
beat("Three hundred and one people. Not one hand left over.", "park", RINGP, ring_do(),
     [sh("leo", "medium", 0, 0), sh(["leo", "dad"], "medium", -20, "w5")], look=NIGHT, life=(0, 0),
     frames=RINGF, contacts=RINGC, signs=[sign("301", 1.6, RULES, pos=[0, 2, 10])])
beat("The bell rang twelve times. Nobody froze.", "park", RINGP,
     ring_do("worried") + [D(n, "face", "w5", face="joy") for n in RING if n != "frozen"],
     [sh("prop:ring", "wide", 20, 0, height="high"), sh("leo", "close", -10, "w5")], look=NIGHT, life=(0, 0),
     frames=RINGF, contacts=RINGC, sfx=[["bell", "w1", 0.9], ["bell", "w3", 0.6]],
     signs=[sign("12:00 AM", 1.0, RED, pos=[0, 2, 10])])
beat("Even the frozen man woke up.", "park", RINGP,
     ring_do("joy") + [D("frozen", "cure", "w3"), D("frozen", "face", "w3", face="joy")],
     [sh("frozen", "close", 10, 0)], look=NIGHT, life=(0, 0), frames=RINGF, contacts=RINGC)
beat("Dad squeezed my hand so hard I laughed.", "park", RINGP, ring_do("joy"),
     [sh("dad", "close", 15, 0), sh("leo", "close", -10, "w5")], look=NIGHT, life=(0, 0), frames=RINGF,
     contacts=RINGC)

# ---- 6. the reversal: it's still December 31
beat("Next morning, the calendar said December thirty-first.", "dining_room",
     {"leo": [-1, 1.5, 0], "mom": [4, -1.0, -20]},
     [D("leo", "look", "w2", turn=-15), D("leo", "face", 0, face="happy"), D("leo", "face", "w4", face="sus"),
      D("mom", "face", 0, face="happy")],
     [sh("leo", "close", 20, 0), sh("leo", "medium", 5, "w4")], props=PLATES,
     signs=[sign("DEC 31", 1.0, WHITE, pos=[-1, -12, 11])])
beat("The next morning, too. And the next.", "dining_room", {"leo": [-1, 1.5, 0], "dad": [4, -1.0, -20]},
     [D("leo", "face", 0, face="shock"), D("leo", "pose", "w4", pose="hands_on_head", face="terror"),
      D("dad", "face", 0, face="happy")],
     [sh("leo", "close", 20, 0), sh(["leo", "dad"], "medium", -20, "w4")], props=PLATES,
     signs=[sign("DEC 31", 1.0, RED, pos=[0, -12, 8.5])])
beat("Mr. Fogg brought the same letters.", "driveway", {"fogg": [-2.5, 1.5, 20], "leo": [2.5, 1.5, -20]},
     [D("fogg", "hold", 0, item="homework", until="w3", face="grin"), D("leo", "hold", "w3", item="homework"),
      D("leo", "face", "w4", face="sus")],
     [sh(["fogg", "leo"], "medium", 0, 0, world_az=True), sh("leo", "close", 0, "w4", world_az=True)], look=DAY, life=(2, 1),
     signs=[sign("DEC 31", 0.9, WHITE, pos=[0, -6, 9])])
beat("The mayor gave the same speech.", "park",
     {"mayor": [0, 2.0, 0], "kai": [-6, -0.5, 25], "lily": [6, -0.5, -25]},
     [D("mayor", "pose", 0, pose="both_arms_up", face="talk"), D("kai", "face", "w3", face="sus")],
     [sh("mayor", "medium", -20, 0), sh(["mayor", "kai", "lily"], "wide", 15, "w3")], look=DAY, life=(2, 1),
     not_shown={"gave": "gave a speech (the mayor talking, arms up), not an object"})
beat("That's when I remembered what the mayor always says.", "park", {"leo": [0, 2.0, 0]},
     [D("leo", "face", 0, face="sus"), D("leo", "look", "w4", turn=-15)],
     [sh("leo", "medium", 15, 0), sh("leo", "close", -15, "w5", move="push", amount=0.3)], look=NIGHT, life=(0, 0))
beat("The old year never leaves alone.", "park", {"mayor": [0, 2.0, 0]},
     [D("mayor", "face", 0, face="evil")], [sh("mayor", "close", 20, 0, move="push", amount=0.4)],
     look=NIGHT, life=(1, 1), sfx=[["bell", 0, 0.6]])
beat("It wasn't a saying. It was a rule. Somebody has to stay behind, or the year can't end.", "park",
     {"leo": [0, 2.0, 0]},
     [D("leo", "face", 0, face="shock"), D("leo", "pose", "w8", pose="hands_on_head", face="terror")],
     [sh("leo", "close", 15, 0), sh("leo", "medium", 5, "w8")], look=NIGHT, life=(0, 0),
     signs=[sign("4. SOMEONE STAYS", 0.5, RED, show="w5")])

# ---- 7. the loop
beat("It's been December thirty-first for nine days.", "driveway", {"leo": [-2.5, 2.0, 0], "dad": [2.5, 2.0, 0]},
     [*pair("leo", "dad", 0), D("leo", "face", 0, face="sad"), D("dad", "face", 0, face="happy")],
     [sh(["leo", "dad"], "wide", 0, 0), sh(["leo", "dad"], "medium", 20, "w4")], look=NIGHT, life=(1, 1),
     signs=[sign("DEC 31", 0.9, RED, pos=[0, -6, 9]), sign("DAY 9", 0.9, RED, pos=[0, -6, 7.6], show="w4")],
     contacts=[["leo", "dad", 0, "end"]])
beat("Tonight, Dad says he'll let go. I haven't let go of his hand since breakfast.", "driveway",
     {"leo": [-2.5, 2.0, 0], "dad": [2.5, 2.0, 0]},
     [*pair("leo", "dad", 0), D("dad", "face", 0, face="talk"), D("dad", "face", "w2", face="happy"),
      D("leo", "face", "w6", face="teary")],
     [sh("dad", "close", 15, 0), sh("leo", "close", -15, "w6")], look=NIGHT, life=(1, 1),
     contacts=[["leo", "dad", 0, "end"]], not_shown={"breakfast": "a time reference: he is holding Dad's hand now, at night"})
beat("So tell me. Would you let go?", "driveway", {"leo": [0, 3.0, 0]},
     [D("leo", "face", 0, face="worried"), D("leo", "pose", "w3", pose="point", face="teary")],
     [sh("leo", "close", 0, 0, move="push", amount=0.35)], look=NIGHT)
beat("Because in this town, whoever is alone at midnight on New Year's freezes.", "park",
     {"leo": [-2.5, 2.0, 0], "dad": [2.5, 2.0, 0]},
     [*pair("leo", "dad", 0, "worried"), D("dad", "pose", "w6", pose="rest", keep=True, face="sad"),
      D("leo", "face", "w6", face="shock"), *freeze("dad", "w12", "blank", pose=L_OUT),
      D("leo", "face", "w12", face="terror")],
     [sh(["leo", "dad"], "medium", 0, 0), sh("leo", "close", -15, "w6"), sh(["leo", "dad"], "medium", -10, "w10")], look=NIGHT, life=(2, 1),
     sfx=[["bell", "w12", 0.9]], signs=[sign("12:00 AM", 1.0, RED, pos=[0, -6, 9], show="w8")],
     contacts=[["leo", "dad", 0, "w6"]])

plan = {"cast": CAST, "beats": B}
sw = re.sub(r"\s+", " ", script).strip().split(" ")
bw = " ".join(b["text"] for b in B).split(" ")
if sw != bw:
    for i, (a, b) in enumerate(zip(sw, bw)):
        if a != b:
            print("MISMATCH at word", i, repr(a), repr(b)); break
    print(len(sw), len(bw)); sys.exit(1)
json.dump(plan, open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "plan.json"), "w"), indent=1)
print("beats", len(B), "words", len(bw))
