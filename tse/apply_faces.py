"""Put the Leo's Town face set (tse/faces_rbx) into the engine checkout before rendering.

    python tse/apply_faces.py [engine_dir]

Overwrites <engine>/assets/generated/faces/<expr>.png (the per-frame expression swaps) and every
<engine>/assets/avatars_classic/*/face.png (the resting face baked into the head) with the flat
classic-Roblox-style decals, and adds tse/sfx/*.wav to <engine>/assets/sfx. Idempotent; the original engine faces are kept as *.orig.png once.
"""
import glob, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("ENGINE", os.path.join(HERE, "..", "engine")))
SRC = os.path.join(HERE, "faces_rbx")
n = 0
for p in glob.glob(os.path.join(SRC, "*.png")):
    dst = os.path.join(ENG, "assets", "generated", "faces", os.path.basename(p))
    if os.path.exists(dst) and not os.path.exists(dst[:-4] + ".orig.png"):
        shutil.copy(dst, dst[:-4] + ".orig.png")
    shutil.copy(p, dst); n += 1
for f in glob.glob(os.path.join(ENG, "assets", "avatars_classic", "*", "face.png")):
    if not os.path.exists(f[:-4] + ".orig.png"):
        shutil.copy(f, f[:-4] + ".orig.png")
    shutil.copy(os.path.join(SRC, "neutral.png"), f); n += 1
for p in glob.glob(os.path.join(HERE, "sfx", "*.wav")):          # extra story sounds (bell, ...)
    shutil.copy(p, os.path.join(ENG, "assets", "sfx", os.path.basename(p))); n += 1
print("apply_faces: %d files" % n)
