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
r = subprocess.run([sys.executable, os.path.join(ENG, "audio_tools", "make_voice.py"), clip], capture_output=True, text=True)
print(r.stdout[-3000:], r.stderr[-3000:])
got = glob.glob(os.path.join(clip, "audio", "vo_raw.*"))
if r.returncode or not got: sys.exit("voice failed")
os.makedirs(os.path.join(job, "audio"), exist_ok=True)
for f in glob.glob(os.path.join(job, "audio", "vo_raw.*")): os.remove(f)
for f in got: shutil.copy(f, os.path.join(job, "audio"))
import re
m = re.search(r"voice made with (\w+) \(([^)]*)\)", r.stdout)
json.dump({"requested": v, "provider": m.group(1) if m else "?", "voice": m.group(2) if m else "?", "log": (r.stdout + r.stderr)[-600:], "files": [os.path.basename(f) for f in got],
           "finished": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}, open(os.path.join(job, "voice_done.json"), "w"), indent=1)
print("voice ok:", got)
