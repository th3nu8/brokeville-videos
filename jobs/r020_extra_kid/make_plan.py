"""Build plan.json for r020_extra_kid (Leo's Town twist thriller: every class has one extra kid)."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
script = open(os.path.join(HERE, "script.txt")).read()
CAST = {"leo": "red", "jax": "jax", "remy": "remy", "hale": "teacher", "june": "lunchlady", "dot": "grandma",
        "jmom": "mom", "dex": "dex", "milo": "milo", "lily": "lily", "kai": "kai", "nora": "nora", "zoe": "zoe",
        "theo": "theo", "ivy": "ivy", "ben": "ben"}
NIGHT, DUSK = "night", "dusk"
RULES, RED, GREEN, WHITE = "#facc15", "#f87171", "#4ade80", "#ffffff"
SIGN = [0, -7, 9.6]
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


def line(names, y=-1.0, x0=-6.0, gap=2.6, yaw=0):
    return {n: [x0 + i * gap, y, yaw] for i, n in enumerate(names)}


HALL = "school_hall"
HALLN = "school_hall_night"
G = 3.3
CLASS_WAIVER = {"class": "the class lined up in the dark school hallway (school_hall_night)"}


def row(names, y=-2.0, x0=None, gap=G):
    if x0 is None:
        x0 = -(len(names) - 1) * gap / 2
    return {n: [round(x0 + i * gap, 2), y, 0] for i, n in enumerate(names)}


# ---- 1. hook: a dark hallway, the class in a line, an extra kid sparkles in and runs into the gap
p = row(["ben", "lily", "kai", "nora"], x0=-8.25)
p["dex"] = [7.5, -5.0, 40]
beat("In this town, every class has one extra kid.", HALLN, p,
     [D("dex", "show", 0), D("dex", "run", 0, to=[5.4, -2.0]), D("dex", "face", 0, face="smug"),
      D("nora", "face", "w5", face="worried"), D("kai", "face", "w6", face="sus")],
     [sh("dex", "medium", 0, 0, move="push", amount=0.45, world_az=True, follow=True),
      sh(["kai", "nora", "dex"], "medium", 10, "w6", world_az=True)],
     sfx=[["bell", 0, 0.9], ["sparkle", 0, 0.6]], not_shown=CLASS_WAIVER)
p = row(["lily", "kai", "nora", "dex", "milo"], x0=-4.95)
beat("By Friday, they take somebody's place.", HALLN, p,
     [D("milo", "vanish", "w3"), D("dex", "walk", "w3+0.3", to=[8.25, -2.0]), D("dex", "face", "w3", face="smug"),
      D("nora", "face", "w3", face="shock"), D("lily", "face", "w4", face="blank")],
     [sh(["dex", "milo"], "medium", -15, 0, world_az=True), sh("nora", "close", 20, "w4")],
     sfx=[["bell", "w3", 0.8]])
beat("Nobody knows who.", HALLN, {"leo": [0, 1.0, 0]},
     [D("leo", "face", 0, face="sus"), D("leo", "look", "w1", turn=-30)],
     [sh("leo", "close", 10, 0, move="push", amount=0.35)])

# ---- 2. the rules, on a sign by the school doors
beat("The rules are on a sign by the school doors.", "school_front", {"leo": [0, 2.0, 0], "ivy": [-5, 1.0, 20]},
     [D("leo", "look", "w5", turn=10)], [sh("leo", "wide", 0, 0, height="ground"), sh("leo", "medium", 25, "w6")],
     look=DUSK, life=(2, 1), signs=[sign("THE RULES", 0.7)])
p = row(["kai", "nora", "lily", "ben"], y=-1.0, x0=-1.5)
p["leo"] = [-6.0, 2.5, 30]
beat("One: count your class every morning.", HALL, p,
     [D("leo", "point", "w1", xy=[-1.5, -1.0]), D("leo", "point", "w3", xy=[1.8, -1.0]),
      D("leo", "point", "w5", xy=[5.1, -1.0], face="sus")],
     [sh("leo", "medium", 20, 0), sh(["kai", "nora", "lily"], "medium", -10, "w4", world_az=True)],
     signs=[sign("1. COUNT", 0.9)])
p = row(["kai", "nora", "lily", "dex", "theo"], y=-1.0)
beat("Two: if there's one too many, the extra kid takes somebody's place at Friday's last bell.", HALL, p,
     [D("theo", "vanish", "w10"), D("dex", "walk", "w10+0.3", to=[6.6, -1.0]), D("lily", "face", "w10", face="shock"),
      D("lily", "pose", "w11", pose="hands_on_face", face="terror"), D("dex", "face", "w12", face="smug")],
     [sh(["lily", "dex", "theo"], "medium", 0, 0), sh("dex", "medium", 15, "w6"), sh("lily", "medium", -20, "w11")],
     sfx=[["bell", "w14", 0.8]], signs=[sign("2. ONE TOO MANY", 0.55)])
beat("Three: point at them and say, you're not from here, and they're gone.", HALL,
     {"kai": [-3.0, 1.0, 40], "dex": [3.0, 0.0, -40]},
     [D("kai", "point", "w1", xy=[3.0, 0.0], face="angry"), D("kai", "face", "w5", face="talk"),
      D("dex", "face", "w5", face="shock"), D("dex", "vanish", "w12"), D("kai", "face", "w12+0.3", face="shock")],
     [sh(["kai", "dex"], "medium", 0, 0, world_az=True), sh("dex", "medium", -40, "w6", world_az=True), sh("kai", "close", 40, "w11", world_az=True), sh(["kai", "dex"], "medium", 0, "w12", world_az=True)],
     sfx=[["sparkle", "w12", 0.7]], signs=[sign("3. POINT. SAY IT.", 0.5)])
beat("Sounds easy.", HALL, {"leo": [0, 1.0, 0]}, [D("leo", "pose", 0, pose="shrug", face="smug")],
     [sh("leo", "close", -15, 0)])
beat("Except the extra kid has a desk, a locker, and a mom who loves them.", HALL,
     {"dex": [0, -4.5, 0], "jmom": [3.3, -3.5, -20]},
     [D("dex", "face", 0, face="happy"), D("jmom", "face", "w11", face="love"), D("dex", "face", "w11", face="joy")],
     [sh("dex", "medium", 15, 0), sh(["dex", "prop:desk"], "medium", -10, "w5"), sh(["dex", "jmom"], "medium", -10, "w10")],
     props=[{"prop": "homework_desk", "name": "desk", "pos": [-3.5, -4.6, 0]}], life=(2, 1))
beat("Nobody can tell.", HALL, {"leo": [0, 1.0, 20]}, [D("leo", "face", 0, face="worried")],
     [sh("leo", "close", 20, 0)], life=(1, 1))

# ---- 3. everybody's trick (daytime montage)
beat("So everybody here has a trick.", "school_front",
     {"leo": [0, 2.5, 0], "ben": [-6, 0.5, 30], "kai": [6, 1.0, -40]},
     [D("leo", "pose", "w2", pose="hips", face="talk")], [sh(["leo", "ben", "kai"], "wide", 0, 0)], life=(2, 1))
p = row(["ben", "lily", "kai", "nora"], y=-3.5, gap=3.8)
p["hale"] = [6.5, 4.5, 135]
beat("Mr. Hale, our teacher, only counts us in photos, because the extra kid never shows up in pictures.",
     "school_front", p,
     [D("hale", "photo", "w6", face="sus"), D("lily", "face", "w6", face="happy"), D("nora", "face", "w7", face="grin")],
     [sh("hale", "close", 20, 0), sh(["ben", "lily", "kai", "nora"], "medium", 20, "w5", world_az=True),
      sh("hale", "close", -30, "w12")], life=(0, 0))
beat("Miss June, the lunch lady, makes exactly twenty-five trays, and watches who goes hungry.", "cafeteria",
     {"june": [0, 1.0, 0], "ivy": [-4.5, 2.0, 30]},
     [D("june", "hold", 0, item="tray", face="sus"), D("ivy", "hold", 0, item="tray"),
      D("june", "look", "w10", turn=-30)],
     [sh("june", "medium", 15, 0), sh("june", "medium", -25, "w8")], life=(2, 1),
     signs=[sign("25 TRAYS", 0.9, WHITE, pos=[0, -7, 9.0])])
beat("And Grandma Dot counts her grandkids twice a day.", "school_front",
     {"dot": [0, 3.0, 0], "zoe": [-3.8, 1.0, 20], "theo": [3.8, 1.0, -20]},
     [D("dot", "point", "w3", xy=[-3.8, 1.0], face="sus"), D("dot", "point", "w5", xy=[3.8, 1.0])],
     [sh(["dot", "zoe", "theo"], "medium", 0, 0), sh("dot", "medium", -30, "w6", world_az=True)], life=(2, 1),
     signs=[{"text": "2 A DAY", "over": "dot", "z": 7.0, "color": WHITE, "size": 1.0, "show": "w6"}])
beat("Once by name. Once by hugs.", "school_front", {"dot": [-1.2, -0.9, 50], "zoe": [1.4, 1.6, -125]},
     [D("dot", "face", 0, face="talk"), D("dot", "hug", "w3", to="zoe", face="love")],
     [sh("dot", "close", 15, 0), sh("dot", "medium", -15, "w3")], life=(1, 1))

# ---- 4. the stake: twenty-six, and Jax fading
p = row(["jax", "lily", "kai", "nora", "dex"], y=-1.0, x0=-4.0)
p["leo"] = [-8.5, 1.5, -40]
beat("On Monday, I counted our line.", HALL, p,
     [D("leo", "point", "w2", xy=[-4.0, -1.0], face="sus"), D("leo", "point", "w4", xy=[2.6, -1.0])],
     [sh("leo", "medium", -20, 0, world_az=True), sh(["jax", "lily", "kai"], "medium", 0, "w4", world_az=True)],
     signs=[sign("MONDAY", 1.0, WHITE)])
beat("Twenty-six.", HALL, {"leo": [0, 1.0, 0]}, [D("leo", "face", 0, face="shock")],
     [sh("leo", "close", 0, 0, move="push", amount=0.35)], signs=[sign("26", 1.4, RED, pos=[0, -6, 9])])
beat("I counted again. Twenty-six.", HALL, p,
     [D("leo", "point", 0, xy=[-4.0, -1.0], face="worried"), D("leo", "point", "w1", xy=[5.9, -1.0]),
      D("leo", "face", "w3", face="terror")],
     [sh(["kai", "nora", "dex"], "medium", 0, 0, world_az=True), sh("leo", "close", -20, "w3", world_az=True)],
     signs=[sign("26", 1.4, RED, pos=[0, -6, 9])])
beat("On Tuesday, Jax's mom walked right past him at pickup.", "school_front",
     {"jax": [-1.0, 3.5, 0], "jmom": [-6.0, -3.0, -65]},
     [D("jmom", "walk", 0, to=[5.0, 2.0]), D("jmom", "face", 0, face="happy"), D("jax", "wave", "w5", face="happy"),
      D("jax", "face", "w7", face="sad")],
     [sh("jmom", "medium", 0, 0, follow=True), sh("jax", "close", -20, "w7")], look=DUSK, life=(1, 0),
     signs=[sign("TUESDAY", 0.9, WHITE)])
beat("She waved at the kid behind him.", "school_front",
     {"jax": [5.0, 2.5, -20], "jmom": [-4.0, -2.0, 30], "dex": [1.0, -2.5, -10]},
     [D("jmom", "wave", "w1", face="happy"), D("dex", "wave", "w3", face="smug"), D("jax", "face", "w5", face="teary")],
     [sh(["jmom", "dex"], "medium", -10, 0, world_az=True), sh("jax", "close", 0, "w5")], look=DUSK, life=(1, 0))
beat("On Wednesday, his name was scratched off his locker.", HALL, {"jax": [0, -5.0, 0]},
     [D("jax", "look", "w5", turn=20), D("jax", "face", "w5", face="worried")],
     [sh("jax", "medium", 15, 0), sh("jax", "close", -10, "w6")], life=(2, 1),
     signs=[sign("JAX", 1.2, WHITE, pos=[0, -7, 8.2], hide="w5"), sign("WEDNESDAY", 0.8, WHITE, pos=[0, -7, 9.8])],
     sfx=[["thud", "w5", 0.4]])
beat("Nobody in the hall even noticed.", HALL, {"jax": [0, -4.5, 0]},
     [D("jax", "face", 0, face="sad")], [sh("jax", "wide", -20, 0), sh("jax", "medium", 30, "w4")], life=(3, 1))
beat("On Thursday, Miss June ran out of trays, and Jax was the one who went hungry.", "cafeteria",
     {"june": [-3.0, 1.0, 20], "jax": [3.0, 2.5, -30], "ivy": [6.5, 0.5, -30]},
     [D("june", "pose", "w5", pose="shrug", face="sad"), D("ivy", "hold", 0, item="tray"),
      D("jax", "face", "w9", face="cry")],
     [sh("june", "medium", 15, 0), sh("june", "close", -20, "w4"), sh("jax", "close", -20, "w9")], life=(2, 1),
     signs=[sign("THURSDAY", 0.9, WHITE, pos=[0, -7, 9.0])],
     not_shown={"ran": "'ran out of trays', nobody runs"})
beat("Somebody was taking Jax's place.", "school_front", {"leo": [0, 2.0, 0], "jax": [3.5, 0.5, -30]},
     [D("leo", "face", 0, face="worried"), D("jax", "face", 0, face="sad")],
     [sh("leo", "close", 15, 0), sh("jax", "close", -20, "w3")], look=DUSK)
beat("And the last bell rings at three fifteen.", "school_front", {"leo": [0, 2.0, 0]},
     [D("leo", "look", "w3", turn=-20), D("leo", "face", "w5", face="terror")],
     [sh("leo", "medium", -10, 0, height="ground"), sh("leo", "medium", 15, "w5")], look=DUSK,
     sfx=[["bell", "w3", 0.5]], signs=[sign("3:15 PM", 1.2, RED, pos=[0, -6, 9])])

# ---- 5. the deadline: the playground at dusk
PG = "playground"
p = row(["kai", "lily", "nora", "ben"], y=0.5, x0=-1.0)
p["leo"] = [-8.0, 3.5, -60]
beat("Friday, three ten.", PG, p, [D("leo", "run", 0, to=[-4.5, 3.5]), D("leo", "face", 0, face="worried")],
     [sh("leo", "medium", 0, 0, follow=True)], look=DUSK, signs=[sign("3:10 PM", 1.2, RED, pos=[0, -8, 7.5])])
beat("I checked every face in the line.", PG, dict(p, leo=[-4.5, 3.5, -90]),
     [D("leo", "walk", 0, to=[6.0, 3.5]), D("leo", "face", 0, face="sus")],
     [sh("leo", "medium", 30, 0, follow=True), sh("leo", "close", 30, "w4")], look=DUSK)
beat("Then I saw him.", PG, {"leo": [0, 2.5, 0]}, [D("leo", "face", "w1", face="shock")],
     [sh("leo", "close", 0, 0, move="push", amount=0.4)], look=DUSK)
beat("Remy, the quiet kid by the fence.", PG, {"remy": [0, -5.5, 0]}, [D("remy", "face", 0, face="blank")],
     [sh("remy", "wide", 10, 0), sh("remy", "medium", -15, "w3")], look=DUSK)
beat("Nobody remembered when he moved here. Not even Remy.", PG, {"remy": [0, -5.5, 0]},
     [D("remy", "face", 0, face="blank"), D("remy", "look", "w4", turn=-30), D("remy", "face", "w6", face="sad")],
     [sh("remy", "close", 20, 0), sh("remy", "close", -25, "w6")], look=DUSK)
beat("At three fourteen, I walked up, pointed at him, and said it.", PG,
     {"leo": [-6.0, -3.0, -50], "remy": [2.5, 0.0, 90]},
     [D("leo", "walk", "w2", to=[-2.5, 0.0]), D("leo", "point", "w6", xy=[2.5, 0.0], face="angry")],
     [sh("leo", "medium", 0, 0, follow=True), sh("leo", "medium", 45, "w6")], look=DUSK,
     signs=[sign("3:14 PM", 1.2, RED, pos=[0, -8, 7.5])])
LR = {"leo": [-2.5, 0.0, -90], "remy": [2.5, 0.0, 90]}
beat("You're not from here.", PG, LR,
     [D("leo", "point", 0, xy=[2.5, 0.0], face="talk")], [sh("leo", "close", 45, 0, move="push", amount=0.4)],
     look=DUSK)
beat("Remy just looked at me, like he felt sorry for me.", PG, LR,
     [D("remy", "face", 0, face="sad"), D("remy", "nod", "w7")],
     [sh("remy", "close", -45, 0), sh("remy", "medium", -55, "w6")], look=DUSK)
beat("Then he was gone.", PG, LR,
     [D("remy", "vanish", "w2"), D("leo", "face", "w2+0.2", face="shock")],
     [sh("remy", "medium", -45, 0), sh("leo", "close", 45, "w3")], look=DUSK,
     sfx=[["bell", "w2", 0.9]])

# ---- 6. the win
p = row(["kai", "lily", "nora", "ben", "jax"], y=0.5, x0=-4.0)
p["leo"] = [-8.0, 3.5, -60]
beat("The bell rang. I counted. Twenty-five.", PG, p,
     [D("leo", "point", "w3", xy=[0.0, 0.5], face="sus"), D("leo", "face", "w5", face="happy")],
     [sh(["lily", "nora", "ben"], "wide", 0, 0, world_az=True), sh("leo", "close", -40, "w4", world_az=True)], look=DUSK,
     sfx=[["bell", 0, 0.8]], signs=[sign("25", 1.4, GREEN, pos=[0, -8, 7.5], show="w5")])
beat("Jax's mom ran over and hugged him.", PG, {"jax": [1.4, 1.6, -125], "jmom": [-4.0, -3.2, -53]},
     [D("jmom", "run", 0, to=[-1.2, -0.9]), D("jmom", "hug", "w4", to="jax", face="cry")],
     [sh("jmom", "medium", 0, 0, follow=True), sh("jmom", "close", -15, "w4")], look=DUSK)
beat("She said his name three times. Then Jax hugged me.", PG,
     {"leo": [0, -1.0, 0], "jax": [0.3, 1.8, 180], "jmom": [4.0, -2.5, -30]},
     [D("jax", "face", 0, face="joy"), D("jmom", "face", 0, face="cry"), D("jax", "hug", "w7", to="leo", face="joy"), D("leo", "face", "w8", face="joy")],
     [sh("jmom", "close", 10, 0), sh("leo", "close", 30, "w7", world_az=True)], look=DUSK,
     signs=[sign("JAX JAX JAX", 0.45, WHITE, pos=[5.5, -8, 8.5], show="w2")])

# ---- 7. the reversal: the class photo
p = row(["kai", "lily", "jax", "nora", "ben", "leo"], y=-4.0, gap=4.0)
p["hale"] = [2.0, 4.5, 165]
beat("On Monday, Mr. Hale took our class photo.", HALL, p,
     [D("hale", "photo", "w6", face="happy"), D("leo", "pose", "w5", pose="tada", face="grin"),
      D("lily", "face", "w5", face="happy")],
     [sh("hale", "close", 25, 0), sh(["nora", "ben", "leo"], "medium", -35, "w5", world_az=True)])
beat("I counted the faces. Twenty-four.", HALL, {"leo": [0, 1.0, 0]},
     [D("leo", "hold", 0, item="homework", face="sus"), D("leo", "face", "w4", face="worried")],
     [sh("leo", "medium", 20, 0), sh("leo", "close", -15, "w4")], signs=[sign("24", 1.4, RED, pos=[0, -6, 9], show="w4")])
beat("I counted again. Twenty-four.", HALL, {"leo": [0, 1.0, 0]},
     [D("leo", "hold", 0, item="homework", face="worried")],
     [sh("leo", "close", 10, 0, move="push", amount=0.35)], signs=[sign("24", 1.4, RED, pos=[0, -6, 9])])
beat("I wasn't in it.", HALL, {"leo": [0, 1.0, 0]},
     [D("leo", "hold", 0, item="homework", face="shock"), D("leo", "face", "w2", face="terror")],
     [sh("leo", "close", 0, 0)], signs=[sign("NO LEO", 1.2, RED, pos=[0, -6, 9], show="w2")])
beat("So I read rule two again.", "school_front", {"leo": [0, 2.0, 0]},
     [D("leo", "look", "w3", turn=10, face="worried")], [sh("leo", "medium", 0, 0, height="ground"), sh("leo", "close", 20, "w4")],
     look=NIGHT, life=(1, 1), signs=[sign("2. ONE TOO MANY", 0.55)])
beat("The extra kid takes somebody's place.", "school_front", {"leo": [0, 2.0, 0]},
     [D("leo", "face", 0, face="sus")], [sh("leo", "medium", -25, 0)], look=NIGHT,
     signs=[sign("TAKES A PLACE", 0.6)])
beat("It never says the extra kid knows.", "school_front", {"leo": [0, 2.0, 0]},
     [D("leo", "face", "w3", face="shock"), D("leo", "pose", "w5", pose="hands_on_head", face="terror")],
     [sh("leo", "medium", 15, 0), sh("leo", "medium", -15, "w5")], look=NIGHT, sfx=[["bell", 0, 0.5]],
     signs=[sign("THEY DON'T KNOW", 0.55, RED)])
beat("Remy wasn't extra. I was.", HALLN, {"leo": [0, 1.0, 0]},
     [D("leo", "face", 0, face="sad"), D("leo", "face", "w3", face="terror")],
     [sh("leo", "close", 0, 0, move="push", amount=0.45)])
beat("And I'd just picked whose place to take.", HALLN, {"leo": [0, 1.0, 0], "jax": [3.5, -1.5, -30]},
     [D("leo", "look", "w2", turn=30), D("leo", "face", "w4", face="cry"), D("jax", "face", 0, face="happy")],
     [sh("jax", "medium", -15, 0), sh("leo", "close", 20, "w4")])

# ---- 8. the photos at home, then the loop
PHOTOS = [{"prop": "shelf_photo", "name": "photos", "on": "dining_table", "x": x, "scale": 1.7} for x in (-5, 0, 5)]
beat("Mom keeps a photo of every Christmas on the shelf.", "dining_room", {"leo": [-6, -2.5, -80]},
     [D("leo", "walk", 0, to=[2.0, -1.2]), D("leo", "face", 0, face="worried")],
     [sh(["leo", "prop:photos"], "wide", -40, 0, world_az=True), sh("leo", "medium", -30, "w6", world_az=True)], props=PHOTOS)
beat("Eleven Christmases.", "dining_room", {"leo": [2.0, -1.2, 0]}, [D("leo", "face", 0, face="sus")],
     [sh("leo", "medium", -20, 0)], props=PHOTOS, signs=[sign("11", 1.4, WHITE, pos=[3.5, -9, 8.5])])
beat("I'm not in a single one.", "dining_room", {"leo": [2.0, -1.2, 0]},
     [D("leo", "face", 0, face="sad"), D("leo", "face", "w4", face="teary")],
     [sh("leo", "close", 15, 0)], props=PHOTOS)
beat("I always thought I was the one holding the camera.", "dining_room", {"leo": [2.0, -1.2, 0]},
     [D("leo", "hold", 0, item="camera", face="sad"), D("leo", "face", "w8", face="cry")],
     [sh("leo", "medium", 20, 0), sh("leo", "close", -15, "w6")], props=PHOTOS)
beat("So tonight, count your family. Then check the photos.", "bedroom", {"leo": [0, 1.0, 0]},
     [D("leo", "point", "w2", xy=[0, 8], face="worried"), D("leo", "hold", "w5", item="homework", face="sad")],
     [sh("leo", "close", 0, 0), sh("leo", "medium", 20, "w5")], look="hall_night",
     props=[{"prop": "shelf_photo", "name": "photos", "pos": [3.5, -6.5, 0.1]}])
p = row(["ben", "lily", "kai", "nora", "leo"], x0=-8.25)
beat("Because in this town, every class has one extra kid.", HALLN, p,
     [D("leo", "face", 0, face="blank"), D("lily", "face", "w6", face="happy"), D("leo", "vanish", "w9")],
     [sh(["kai", "nora", "leo"], "medium", 10, 0, world_az=True), sh("leo", "medium", 0, "w6", move="push", amount=0.45)],
     sfx=[["bell", "w9", 0.9]], not_shown=CLASS_WAIVER)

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
