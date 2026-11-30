"""Record the same line with every English edge-tts voice (+ pitched-up variants of male/child voices).
Writes jobs/_voices/edge/<voice>[_p<Hz>].mp3 and jobs/_voices/edge_voices.json. Runs on a GitHub runner."""
import asyncio, json, os, sys
import edge_tts
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQ = json.load(open(os.path.join(REPO, "jobs", "_voices", "request.json")))
OUT = os.path.join(REPO, "jobs", "_voices", "edge"); os.makedirs(OUT, exist_ok=True)
TEXT = REQ["text"]; RATE = REQ.get("rate", "+10%")
async def main():
    vs = [v for v in await edge_tts.list_voices() if v["Locale"].startswith("en-")]
    meta = []
    if REQ.get("only"):                       # explicit [voice, pitch] pairs
        byname = {v["ShortName"]: v for v in vs}
        for name, p in REQ["only"]:
            f = os.path.join(OUT, "%s_p%s.mp3" % (name, p.replace("Hz", "").replace("+", "")))
            try: await edge_tts.Communicate(TEXT, name, rate=RATE, pitch=p).save(f); ok = os.path.getsize(f) > 2000
            except Exception as e: print("fail", name, p, e); ok = False
            meta.append({"voice": name, "pitch": p, "file": os.path.basename(f), "ok": ok}); print(meta[-1], flush=True)
        json.dump(meta, open(os.path.join(REPO, "jobs", "_voices", "edge_extra.json"), "w"), indent=1)
        return
    for v in vs:
        name = v["ShortName"]; kid = "Child" in str(v.get("VoiceTag", {})) or name.split("-")[-1].replace("Neural", "") in ("Ana", "Maisie")
        pitches = ["+0Hz"] + (REQ.get("pitches", ["+15Hz", "+30Hz"]) if (v["Gender"] == "Male" or kid) else [])
        for p in pitches:
            f = os.path.join(OUT, "%s%s.mp3" % (name, "" if p == "+0Hz" else "_p" + p.strip("+Hz")))
            for attempt in range(3):
                try:
                    await edge_tts.Communicate(TEXT, name, rate=RATE, pitch=p).save(f); break
                except Exception as e:
                    print("retry", name, p, e); await asyncio.sleep(3)
            meta.append({"voice": name, "pitch": p, "gender": v["Gender"], "locale": v["Locale"], "tags": v.get("VoiceTag"),
                         "file": os.path.basename(f), "ok": os.path.exists(f) and os.path.getsize(f) > 2000})
            print(meta[-1]["file"], meta[-1]["ok"], flush=True)
    json.dump(meta, open(os.path.join(REPO, "jobs", "_voices", "edge_voices.json"), "w"), indent=1)
asyncio.run(main())
