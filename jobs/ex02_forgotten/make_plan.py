"""Build plan.json for ex02_forgotten (Leo's Town twist-thriller example)."""
import json, re, sys

script = open("/home/claude/brokeville-videos/jobs/ex02_forgotten/script.txt").read()
CAST = {"leo": "red", "mia": "zoe", "mom": "mom", "dad": "dad", "pike": "grandma", "kai": "kai", "theo": "theo",
        "mayor": "mayor", "lunchlady": "lunchlady", "teacher": "teacher", "zoe": "zoe", "ben": "ben", "lily": "lily"}
NIGHT = "night"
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


PLATES4 = [{"prop": "plate_stack", "name": "plates", "on": "dining_table", "x": x} for x in (-6, -2, 2, 6)]
PLATES3 = [{"prop": "plate_stack", "name": "plates", "on": "dining_table", "x": x} for x in (-7, 0, 7)]

# ---- hook: night, the bell, someone is erased
beat("In this town, every night at 3 AM, somebody gets forgotten.", "driveway",
     {"leo": [-4.0, -5.0, 0], "lily": [2.5, 1.0, 0]},
     [D("leo", "run", 0, to=[-1.5, 2.0]), D("leo", "face", 0, face="terror"), D("lily", "face", 0, face="worried"), D("leo", "look", "w5", turn=-25),
      D("lily", "pose", "w8", pose="hands_on_face", face="terror")],
     [sh("leo", "medium", 0, 0, move="push", amount=0.45, world_az=True, follow=True), sh(["leo", "lily"], "medium", 0, "w7", world_az=True)],
     look=NIGHT, sfx=[["bell", 0, 0.9]], signs=[{"text": "3:00 AM", "pos": [0, -6, 9], "color": "#f87171", "size": 1.3}])
beat("Not killed. Forgotten.", "driveway", {"leo": [-1.5, 2.0, 15], "lily": [2.5, 1.0, -20]},
     [D("lily", "vanish", "w2"), D("leo", "face", "w2", face="blank")],
     [sh("lily", "medium", -10, 0), sh("leo", "close", 20, "w2+0.4")], look=NIGHT)

# ---- the rules on the school
RULES = "#facc15"
beat("The rules are painted on the front of the school.", "school_front", {"leo": [0, 2.0, 0]},
     [D("leo", "look", "w4", turn=10)], [sh("leo", "wide", 0, 0, height="ground"), sh("leo", "medium", 25, "w5")],
     look="dusk", life=(2, 1), signs=[{"text": "THE RULES", "pos": [0, -7, 9.6], "color": RULES, "size": 0.7}])
beat("One: at 3 AM, the bell rings once.", "school_front", {"leo": [-3, 2.0, 0]},
     [D("leo", "face", 0, face="worried")], [sh("leo", "medium", 20, 0)], look="dusk", sfx=[["bell", "w5", 0.6]],
     signs=[{"text": "1. THE BELL", "pos": [0, -7, 9.6], "color": RULES, "size": 0.6}])
beat("Two: by morning, one person is gone from every memory and every list.", "school_front",
     {"leo": [-3, 2.0, 20], "ben": [1.5, 1.5, -10], "lily": [5, 0.5, -30]},
     [D("ben", "vanish", "w5"), D("leo", "face", "w5", face="shock"), D("lily", "face", "w6", face="blank")],
     [sh(["leo", "ben", "lily"], "medium", 0, 0), sh("lily", "close", -20, "w7")], look="dusk",
     signs=[{"text": "2. FORGOTTEN", "pos": [0, -7, 9.6], "color": RULES, "size": 0.55}])
beat("Three: say their full name out loud before the next bell, and they come back.", "school_front",
     {"leo": [-3, 2.0, 20], "ben": [1.5, 1.5, -10]},
     [D("leo", "pose", "w1", pose="point", face="talk"), D("ben", "show", "w12"), D("leo", "face", "w12", face="happy")],
     [sh("leo", "medium", 25, 0), sh(["leo", "ben"], "medium", -10, "w11")], look="dusk",
     sfx=[["sparkle", "w12", 0.6]],
     signs=[{"text": "3. SAY THE NAME", "pos": [0, -7, 9.6], "color": RULES, "size": 0.47}])
beat("Sounds easy. Except you can't say the name of someone you don't remember.", "school_front",
     {"leo": [-1, 2.0, 0]},
     [D("leo", "pose", 0, pose="shrug", face="smug"), D("leo", "pose", "w3", pose="think", face="sus")],
     [sh("leo", "close", -15, 0), sh("leo", "medium", 30, "w6")], look="dusk")

# ---- everybody's trick
beat("So everybody here has a trick.", "school_front",
     {"leo": [0, 2.5, 0], "ben": [-6, 0.5, 30], "kai": [6, 1.0, -40]},
     [D("leo", "pose", "w2", pose="hips", face="talk")], [sh(["leo", "ben", "kai"], "wide", 0, 0)], life=(2, 1))
beat("Mrs. Pike writes her kids' names on her arm every night.", "driveway", {"pike": [0, 2.0, 0]},
     [D("pike", "draw", "w1", until="w9", face="worried")], [sh("pike", "medium", 20, 0), sh("pike", "close", -20, "w6")],
     look="dusk", signs=[{"text": "SAM ROSE TED", "over": "pike", "z": 6.8, "color": "#ffffff", "size": 0.55, "show": "w4"}])
beat("The Brooks brothers never let go of each other's hands.", "park", {"kai": [-1.2, 2.0, 0], "theo": [1.2, 2.0, 0]},
     [D("kai", "walk", 0, to=[-1.2, 5.0]), D("theo", "walk", 0, to=[1.2, 5.0]), D("kai", "face", 0, face="worried"),
      D("theo", "face", 0, face="worried")],
     [sh(["kai", "theo"], "medium", 10, 0, follow=True)], life=(2, 1), contacts=[["kai", "theo", 0, "end"]],
     not_shown={"hands": "they walk holding hands (contacts), no handing over"})
beat("The mayor put his own name on every bench in town.", "park", {"mayor": [-6.0, -4.6, 0]},
     [D("mayor", "sit", 0, on="bench2", face="smug")], [sh("mayor", "medium", 10, 0), sh("mayor", "wide", -25, "w6")],
     life=(2, 1), signs=[{"text": "MAYOR DALE", "pos": [-6, -5.5, 5.2], "color": "#ffffff", "size": 0.7},
                         {"text": "MAYOR DALE", "pos": [10, -5.5, 5.2], "color": "#ffffff", "size": 0.7}])
beat("And at school, we write our names on everything.", "school_front",
     {"ben": [-4, 1.5, 15], "leo": [0, 2.5, 0], "lily": [4, 1.0, -15]},
     [D("leo", "face", 0, face="happy")], [sh(["ben", "leo", "lily"], "medium", 0, 0)], life=(3, 1),
     signs=[{"text": "BEN", "over": "ben", "color": "#ffffff", "size": 0.7, "show": "w5"},
            {"text": "LEO", "over": "leo", "color": "#ffffff", "size": 0.7, "show": "w6"},
            {"text": "LILY", "over": "lily", "color": "#ffffff", "size": 0.7, "show": "w7"}])
beat("Teachers call it neat handwriting. It's not. It's insurance.", "school_front",
     {"teacher": [-3, 1.0, 30], "leo": [3, 2.0, -30]},
     [D("teacher", "pose", 0, pose="point", face="happy"), D("leo", "face", "w5", face="sus"),
      D("leo", "face", "w7", face="worried")],
     [sh("teacher", "medium", 20, 0), sh("leo", "close", -20, "w5")], life=(2, 1))

# ---- the extra plate
beat("Last Tuesday, I came downstairs and Mom had set four plates.", "dining_room",
     {"mom": [3, -1.0, 0], "leo": [-7, 0.0, -60]},
     [D("leo", "walk", 0, to=[-3, 1.5]), D("mom", "face", 0, face="happy")],
     [sh(["leo", "prop:plates"], "wide", 20, 0), sh("mom", "medium", -15, "w8")], props=PLATES4)
beat("There are three of us. She stared at the extra plate like it owed her money.", "dining_room",
     {"mom": [3, -1.0, -20], "leo": [-3, 1.5, 30]},
     [D("leo", "pose", 0, pose="think", face="sus"), D("mom", "pose", "w5", pose="think", face="sus")],
     [sh("leo", "medium", 15, 0), sh("mom", "close", -20, "w5")], props=PLATES4)

# ---- the empty room
beat("Upstairs, there's a room nobody uses.", "bedroom", {"leo": [3, 4.0, 160]},
     [D("leo", "walk", 0, to=[1, 1.0]), D("leo", "face", 0, face="worried")],
     [sh("leo", "wide", 30, 0, follow=True)])
beat("A bed. A pink backpack. A jacket that fits nobody we know.", "bedroom", {"leo": [1, 1.0, -40]},
     [D("leo", "look", 0, turn=-40), D("leo", "look", "w3", turn=30), D("leo", "face", "w8", face="sus")],
     [sh("leo", "medium", 30, 0), sh("leo", "close", -15, "w6")])
beat("Somebody in my family was gone, and I didn't know who.", "bedroom", {"leo": [0, 1.0, 0]},
     [D("leo", "pose", 0, pose="hands_on_head", face="worried")], [sh("leo", "close", 0, 0, move="push", amount=0.3)])
beat("At school, the lunch lady makes one extra tray every day, and throws it away.", "cafeteria",
     {"lunchlady": [0, 1.0, 0]},
     [D("lunchlady", "hold", 0, item="tray", until="w11", face="sad"), D("lunchlady", "face", "w11", face="teary")],
     [sh("lunchlady", "medium", 15, 0), sh("lunchlady", "medium", -30, "w10")], life=(2, 1))

# ---- the deadline
beat("I had until 3 AM.", "bedroom", {"leo": [0, 1.0, 0]}, [D("leo", "face", 0, face="worried")],
     [sh("leo", "close", 15, 0)], look="hall_night",
     signs=[{"text": "2:41 AM", "pos": [0, -6, 8], "color": "#f87171", "size": 1.0}])
beat("At two fifty-eight, I was in that room, tearing it apart.", "bedroom", {"leo": [3, -2.0, -30]},
     [D("leo", "run", 0, to=[-2, 2.0]), D("leo", "face", 0, face="terror"), D("leo", "run", "w6", to=[3, 2.5])],
     [sh("leo", "wide", 0, 0, follow=True, world_az=True)], look="hall_night",
     signs=[{"text": "2:58 AM", "pos": [0, -6, 8], "color": "#f87171", "size": 1.0}])
beat("Nothing. Then I checked under the bed.", "bedroom", {"leo": [-3.0, 0.5, -90]},
     [D("leo", "pose", 0, pose="hands_on_head", face="cry"), D("leo", "lie", "w3", x=-4.0, y=0.8, z=0.4, yaw=-90, face="sus")],
     [sh("leo", "medium", 25, 0), sh("leo", "medium", 50, "w3", height="ground")], look="hall_night")
beat("Taped to the frame was a note, in my own handwriting.", "bedroom", {"leo": [-1.5, 1.0, 0]},
     [D("leo", "hold", 0, item="homework", face="shock")], [sh("leo", "close", 15, 0)], look="hall_night")
beat("If you're reading this, you forgot her. Her name is Mia Carter. Say it before the bell.", "bedroom",
     {"leo": [-1.5, 1.0, 0]}, [D("leo", "hold", 0, item="homework", face="worried")],
     [sh("leo", "medium", -20, 0), sh("leo", "close", 20, "w8")], look="hall_night",
     signs=[{"text": "MIA CARTER", "pos": [-1.5, -4.0, 8.6], "color": "#ffffff", "size": 0.5, "show": "w7"}])
beat("I don't remember writing it.", "bedroom", {"leo": [-1.5, 1.0, 0]},
     [D("leo", "hold", 0, item="homework", face="sad")], [sh("leo", "close", -10, 0)], look="hall_night")
beat("I said it. Mia Carter.", "bedroom", {"leo": [-1.5, 1.0, 20]}, [D("leo", "face", 0, face="talk")],
     [sh("leo", "close", 10, 0, move="push", amount=0.4)], look="hall_night")
beat("The bell rang, and a little girl was standing in the room.", "bedroom",
     {"leo": [-2.5, 1.0, 30], "mia": [2.0, 0.0, 0]},
     [D("mia", "show", "w4"), D("leo", "face", "w4", face="shock"), D("leo", "pose", "w5", pose="hands_on_face", face="shock")],
     [sh("leo", "medium", 20, 0), sh(["leo", "mia"], "medium", 0, "w4", world_az=True)], look="hall_night",
     sfx=[["bell", 0, 0.9], ["sparkle", "w4", 0.6]])
beat("Pink backpack. My eyes. She hugged me so hard I couldn't breathe.", "bedroom",
     {"leo": [1.4, 1.6, -125], "mia": [-1.2, -0.9, 50]},
     [D("mia", "face", 0, face="cry"), D("mia", "hug", "w5", to="leo", until="w11", face="joy")],
     [sh("mia", "close", 0, 0), sh("mia", "medium", -15, "w5")], look="hall_night")

# ---- the trade
beat("Next morning, Mom set the table.", "dining_room", {"mom": [0, -1.0, 0]},
     [D("mom", "face", 0, face="happy")], [sh("mom", "medium", 15, 0)], props=PLATES3)
beat("One plate for Mom. One for Dad. One for Mia. Three plates.", "dining_room",
     {"mom": [-8, -10.0, 0], "dad": [0, -10.0, 0], "mia": [8, -10.0, 0]},
     [D("mom", "sit", 0, on="chair1", face="happy"), D("dad", "sit", 0, on="chair3", face="happy"),
      D("mia", "sit", 0, on="chair5", face="joy")],
     [sh("mom", "close", 15, 0), sh("dad", "close", 0, "w4"), sh("mia", "close", -15, "w7"), sh("prop:plates", "medium", 0, "w10", height="high")],
     props=PLATES3)
beat("Nobody looked at me. Mia was sitting in my chair.", "dining_room",
     {"leo": [5, 2.0, -40], "mia": [8, -10.0, 0], "dad": [0, -10.0, 0]},
     [D("mia", "sit", 0, on="chair5", face="happy"), D("dad", "sit", 0, on="chair3", face="happy"),
      D("leo", "wave", 0, face="worried"), D("leo", "face", "w4", face="sad")],
     [sh("leo", "medium", -20, 0), sh("mia", "close", -30, "w4")], props=PLATES3)
beat("That's when I read the bottom of the rules, in tiny letters.", "school_front", {"leo": [0, 2.0, 0]},
     [D("leo", "look", "w6", turn=-10)], [sh("leo", "medium", 0, 0, height="ground"), sh("leo", "close", 20, "w6")],
     look="dusk", life=(1, 1))
beat("Rule four: every name given back is a name taken.", "school_front", {"leo": [0, 2.0, 0]},
     [D("leo", "face", "w2", face="terror"), D("leo", "pose", "w7", pose="hands_on_face", face="terror")],
     [sh("leo", "medium", 10, 0), sh("leo", "close", -15, "w7")], look="dusk", sfx=[["bell", 0, 0.5]],
     signs=[{"text": "4. A NAME FOR A NAME", "pos": [0, -7, 9.6], "color": "#f87171", "size": 0.38}])

# ---- the note
beat("That night, under my pillow, there was a note in Mia's handwriting.", "bedroom", {"leo": [-1.5, 1.0, 0]},
     [D("leo", "hold", "w5", item="homework", face="worried")], [sh("leo", "medium", 25, 0), sh("leo", "close", -10, "w9")],
     look="hall_night")
beat("If you're reading this, they forgot you. Your name is...", "bedroom", {"leo": [-1.5, 1.0, 0]},
     [D("leo", "hold", 0, item="homework", face="shock")], [sh("leo", "close", 15, 0, move="push", amount=0.4)],
     look="hall_night",
     signs=[{"text": "YOUR NAME IS...", "pos": [-1.5, -4.0, 8.6], "color": "#ffffff", "size": 0.42, "show": "w6"}])
beat("The rest was torn off.", "bedroom", {"leo": [-1.5, 1.0, 0]},
     [D("leo", "hold", 0, item="homework", face="cry")], [sh("leo", "medium", -20, 0)], look="hall_night")
beat("I think it's Leo. I'm almost sure it's Leo.", "bedroom", {"leo": [0, 1.0, 0]},
     [D("leo", "face", 0, face="sad"), D("leo", "face", "w4", face="teary")], [sh("leo", "close", 0, 0, move="push", amount=0.35)],
     look="hall_night", signs=[{"text": "LEO?", "over": "leo", "z": 6.8, "color": RULES, "size": 0.8, "show": "w3"}])
beat("So if you're watching this, say it. Before 3 AM.", "driveway", {"leo": [0, 3.0, 0]},
     [D("leo", "pose", "w5", pose="point", face="worried"), D("leo", "face", "w7", face="teary")],
     [sh("leo", "close", 0, 0)], look=NIGHT)
beat("Because in this town, every night at 3 AM, somebody gets forgotten.", "driveway", {"leo": [0, 3.0, 0]},
     [D("leo", "face", 0, face="blank"), D("leo", "vanish", "w10")],
     [sh("leo", "medium", 15, 0), sh("leo", "wide", -10, "w8")], look=NIGHT, sfx=[["bell", "w10", 0.9]])

plan = {"cast": CAST, "beats": B}
# sanity: beat text matches the script, in order
sw = re.sub(r"\s+", " ", script).strip().split(" ")
bw = " ".join(b["text"] for b in B).split(" ")
if sw != bw:
    for i, (a, b) in enumerate(zip(sw, bw)):
        if a != b:
            print("MISMATCH at word", i, repr(a), repr(b)); break
    print(len(sw), len(bw)); sys.exit(1)
json.dump(plan, open(sys.argv[1] if len(sys.argv) > 1 else "plan.json", "w"), indent=1)
print("beats", len(B), "words", len(bw))
