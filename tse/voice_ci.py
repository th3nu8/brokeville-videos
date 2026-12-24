"""Record jobs/<name>/script.txt with the engine's voice program (audio_tools/make_voice.py) on a GitHub runner."""
import glob, json, os, shutil, subprocess, sys, time
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.join(REPO, "engine")
name = sys.argv[1]
job = os.path.join(REPO, "jobs", name)
v = {"provider": "edge", "voice": "en-US-AndrewNeural", "speed": 1.1}
v.update(json.load(open(os.path.join(job, "voice.json"))))
key = {"edge": "edge_voice", "kokoro": "kokoro_voice", "elevenlabs": "elevenlabs_voice"}[v["provider"]]
s = json.load(open(os.path.join(ENG, "settings.json")))
s["voice"] = {"provider": v["provider"], "speed": v["speed"], key: v["voice"]}
json.dump(s, open(os.path.join(ENG, "settings.json"), "w"), indent=1)
clip = os.path.join(ENG, "bounce", "clips", name)
os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
shutil.copy(os.path.join(job, "script.txt"), clip)
for f in glob.glob(os.path.join(clip, "audio", "vo_raw.*")): os.remove(f)
if v["provider"] == "edge" and v.get("pitch"):
    # same call as the engine's make_voice.edge(), plus edge-tts's pitch option (only used when voice.json sets a pitch)
    import asyncio, edge_tts
    text = open(os.path.join(clip, "script.txt"), encoding="utf8").read().strip()
    rate = "%+d%%" % round((float(v["speed"]) - 1.0) * 100)
    out = os.path.join(clip, "audio", "vo_raw.mp3")
    asyncio.run(edge_tts.Communicate(text, v["voice"], rate=rate, pitch=v["pitch"]).save(out))
    class R: pass
    r = R(); r.returncode = 0 if os.path.getsize(out) > 2000 else 1
    r.stdout = "voice made with edge (%s, pitch %s) -> %s\n" % (v["voice"], v["pitch"], out); r.stderr = ""
else:
    r = subprocess.run([sys.executable, os.path.join(ENG, "audio_tools", "make_voice.py"), clip], capture_output=True, text=True)
print(r.stdout[-3000:], r.stderr[-3000:])
got = glob.glob(os.path.join(clip, "audio", "vo_raw.*"))
if r.returncode or not got: sys.exit("voice failed")
import re
m = re.search(r"voice made with (\w+) \(([^),]*)", r.stdout)
used = m.group(1) if m else "?"
if used != v["provider"]:
    # make_voice.py falls back to the free voices when the chosen one fails; never ship a different voice silently
    print("::error title=voice provider fallback::asked for %s but got %s. %s" % (v["provider"], used, (r.stdout + r.stderr)[-500:].replace("\n", "%0A")))
    sys.exit("voice provider fallback: asked for %s, got %s" % (v["provider"], used))
ratio = float(v.get("pitch_ratio", 1.0))
if abs(ratio - 1.0) > 1e-3:
    # pitch the whole voice up/down by `ratio` (pitch and formants together, tempo unchanged)
    src = got[0]; pitched = os.path.join(clip, "audio", "vo_pitched.mp3")
    filters = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    fm = ":formant=preserved" if v.get("formant") == "preserved" else ""     # keep the voice's own timbre, only raise pitch
    af = ("rubberband=pitch=%s%s" % (ratio, fm)) if " rubberband " in filters else \
         ("asetrate=44100*%s,aresample=44100,atempo=%s" % (ratio, round(1.0 / ratio, 6)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ar", "44100", "-af", af, "-c:a", "libmp3lame", "-q:a", "2", pitched], check=True)
    os.rename(src, os.path.join(clip, "audio", "vo_unpitched" + os.path.splitext(src)[1]))
    out = os.path.join(clip, "audio", "vo_raw.mp3"); os.rename(pitched, out)
    got = [out]; print("pitched x%s with %s" % (ratio, af.split("=")[0]))
os.makedirs(os.path.join(job, "audio"), exist_ok=True)
for f in glob.glob(os.path.join(job, "audio", "vo_raw.*")): os.remove(f)
for f in got: shutil.copy(f, os.path.join(job, "audio"))
for f in glob.glob(os.path.join(clip, "audio", "vo_unpitched.*")): shutil.copy(f, os.path.join(job, "audio"))   # for re-pitching later
json.dump({"requested": v, "provider": used, "pitch_ratio": ratio, "voice": m.group(2) if m else "?", "log": (r.stdout + r.stderr)[-600:], "files": [os.path.basename(f) for f in got],
           "finished": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}, open(os.path.join(job, "voice_done.json"), "w"), indent=1)
print("voice ok:", got)
