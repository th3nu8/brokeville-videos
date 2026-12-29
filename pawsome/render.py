"""Pawsome Ranks renderer: plan.json + short clips -> a 1080x1920 "Ranking The Best ..." Short.

    python pawsome/render.py <name>            (run by .github/workflows/pawsome.yml; also works locally)

The look copies the owner's own channel and the Rank_Wolf style he picked: a black title bar at the top
("Ranking The Best" / "<Topic>" in white, yellow and cyan), the clip filling the rest of the screen, a big
1. 2. 3. 4. 5. list down the left that fills in with a short label as each clip is revealed (5 first, 1 last),
and the voice line as word-by-word captions in a white box. No scores.

Reads  pawsome/jobs/<name>/plan.json and clips/NN.mp4 (cut on the server by server_tool.py cut)
Makes  pawsome/jobs/<name>/vo/*.mp3 + *.json   ElevenLabs "Adam" lines with word timings (kept if already there)
       videos/pawsome/<name>.mp4               the Short
       pawsome/jobs/<name>/result.json, sheet.jpg, description.txt (with the CC BY credits)

plan.json:
{
 "topic": "Dogs Stealing Food",          # line 2 of the title; the last word is white, the rest cyan
 "top": "Ranking The Best",              # line 1 (optional): "Ranking" white, the rest yellow
 "intro": "Ranking dogs who steal food.", # optional, spoken over the first clip before its line (<= 7 words)
 "items": [                              # in the order shown: #5 first, #1 last (5 items; 3-7 work)
   {"rank": 5, "label": "Almost", "clip": "clips/05.mp4", "cx": 0.5,
    "line": "Number five. Smooth, but mom saw everything."},
   ...
 ],
 "outro": "Comment your number one!",    # optional, spoken at the very end
 "voice": {"id": "pNInz6obpgDQGcFmaJgB", "speed": 1.1}     # optional (Adam is the default)
}
cx = where the animal is across the clip (0 = left edge, 0.5 = middle, 1 = right edge): the clip is cropped to fill
the tall screen around that point. While Adam says the line the clip plays blurred and quiet; then it restarts from
its first frame, sharp and loud, for "play" seconds (default 6.5, at most the clip's length). Cut clips 8-10 s long
with the action in the first 6-7 s.
"""
import base64, json, math, os, re, shutil, subprocess, sys, tempfile, urllib.error, urllib.request, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(__file__).resolve().parent / "fonts"
W, H = 1080, 1920
BAR = 300                                   # black title bar height; the clip fills BAR..H
ADAM = "pNInz6obpgDQGcFmaJgB"
WHITE, YELLOW, CYAN, INK = (255, 255, 255), (232, 240, 64), (34, 211, 238), (10, 10, 12)
RANK_COL = {1: (255, 200, 30), 2: (215, 220, 230), 3: (226, 140, 64), 4: (255, 255, 255), 5: (255, 255, 255)}
ROWS_Y0, ROW_GAP = 470, 205                 # first list row centre and spacing (5 rows end at ~1290)


def font(name, size, weight=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:  # noqa: BLE001 - not a variable font
            pass
    return f


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("command failed: %s\n%s" % (" ".join(map(str, cmd[:8])), r.stderr[-2000:]))
    return r.stdout


def probe(p):
    out = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
                          "-of", "json", str(p)]))
    st = out.get("streams", [])
    v = next((s for s in st if s.get("codec_type") == "video"), {})
    return float(out["format"]["duration"]), any(s.get("codec_type") == "audio" for s in st), v.get("width"), v.get("height")


# ---------------------------------------------------------------- voice (ElevenLabs, with word timings)
def tts(text, mp3, js, voice):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("ELEVENLABS_API_KEY is not set")
    body = dict(text=text, model_id="eleven_multilingual_v2",
                voice_settings=dict(stability=0.4, similarity_boost=0.8, style=0.35,
                                    speed=max(0.7, min(1.2, float(voice.get("speed", 1.1))))))
    req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/%s/with-timestamps" % voice.get("id", ADAM),
                                 data=json.dumps(body).encode(),
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    for k in range(3):
        try:
            res = json.loads(urllib.request.urlopen(req, timeout=120).read())
            mp3.write_bytes(base64.b64decode(res["audio_base64"]))
            js.write_text(json.dumps(words_from(res.get("alignment") or {}), indent=1))
            return
        except urllib.error.HTTPError as e:
            msg = e.read()[:300].decode("utf8", "replace")
            if e.code < 500 and e.code != 429:
                sys.exit("ElevenLabs said no (HTTP %d): %s" % (e.code, msg))
        except urllib.error.URLError:
            pass
    sys.exit("ElevenLabs kept failing")


def words_from(al):
    chars, st, en = al.get("characters") or [], al.get("character_start_times_seconds") or [], al.get("character_end_times_seconds") or []
    words, cur, s0, e0 = [], "", None, None
    for c, s, e in zip(chars, st, en):
        if c.isspace():
            if cur:
                words.append([cur, s0, e0]); cur = ""
            continue
        if not cur:
            s0 = s
        cur += c; e0 = e
    if cur:
        words.append([cur, s0, e0])
    return words


def even_words(text, dur):
    ws = text.split()
    step = dur / max(1, len(ws))
    return [[w, i * step, (i + 1) * step] for i, w in enumerate(ws)]


def voices(job, plan):
    vo = job / "vo"; vo.mkdir(exist_ok=True)
    voice = plan.get("voice", {})
    lines = ([("intro", plan["intro"])] if plan.get("intro") else []) + \
            [("%02d" % it["rank"], it["line"]) for it in plan["items"]] + ([("outro", plan["outro"])] if plan.get("outro") else [])
    out = {}
    for k, text in lines:
        mp3, js = vo / (k + ".mp3"), vo / (k + ".json")
        if not mp3.exists() or mp3.stat().st_size < 1000:
            tts(text, mp3, js, voice)
        dur = probe(mp3)[0]
        words = json.loads(js.read_text()) if js.exists() else even_words(text, dur)
        out[k] = {"mp3": mp3, "dur": dur, "words": words or even_words(text, dur)}
    return out


# ---------------------------------------------------------------- pictures
def title_bar(plan):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, BAR), fill=(0, 0, 0, 255))
    top = plan.get("top", "Ranking The Best").split(" ", 1)
    topic = plan["topic"].rsplit(" ", 1)
    l1 = [(top[0], WHITE)] + ([(" " + top[1], YELLOW)] if len(top) > 1 else [])
    l2 = ([(topic[0] + " ", CYAN)] if len(topic) > 1 else []) + [(topic[-1], WHITE)]
    for line, y in ((l1, 150), (l2, 240)):
        size = 80
        while True:
            f = font("Fredoka-var.ttf", size, 700)
            tw = sum(f.getlength(t) for t, _ in line)
            if tw <= 1020 or size <= 40:
                break
            size -= 3
        x = (W - tw) / 2
        for t, col in line:
            d.text((x, y), t, font=f, fill=col, anchor="ls", stroke_width=3, stroke_fill=INK)
            x += f.getlength(t)
    return im


def row_y(rank, n):
    gap = ROW_GAP if n <= 5 else int(ROW_GAP * 5 / n)
    return ROWS_Y0 + (rank - 1) * gap


def num_font(n):
    return font("Montserrat-900.ttf", 112 if n <= 5 else 84)


def label(d, text, y, n):
    x0 = 28 + num_font(n).getlength("0.") + 14
    size = 60
    while size > 30:
        f = font("Fredoka-var.ttf", size, 700)
        if f.getlength(text) <= 900 - x0:
            break
        size -= 3
    d.text((x0, y + 6), text, font=f, fill=WHITE, anchor="lm", stroke_width=6, stroke_fill=INK)


def list_layer(plan, revealed, skip=None):
    """The 1. 2. 3. ... list with labels for the revealed ranks (skip = the one that pops in separately)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    n = len(plan["items"]); nf = num_font(n)
    for it in plan["items"]:
        r, y = it["rank"], row_y(it["rank"], n)
        d.text((28, y), "%d." % r, font=nf, fill=RANK_COL.get(r, WHITE), anchor="lm", stroke_width=9, stroke_fill=INK)
        if r in revealed and r != skip:
            label(d, it["label"], y, n)
    return im


def label_layer(plan, rank):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    it = next(i for i in plan["items"] if i["rank"] == rank)
    label(d, it["label"], row_y(rank, len(plan["items"])), len(plan["items"]))
    return im


def chunks(words, max_words=3, max_chars=16):
    out, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or len(" ".join(x[0] for x in cur + [w])) > max_chars or cur[-1][0][-1] in ".!?,"):
            out.append(cur); cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return out


def caption_png(text, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    size = 58
    while size > 34:
        f = font("Fredoka-var.ttf", size, 700)
        if f.getlength(text) <= 820:
            break
        size -= 3
    tw = f.getlength(text)
    cx, cy = W // 2, BAR + 56
    d.rounded_rectangle((cx - tw / 2 - 34, cy - 46, cx + tw / 2 + 34, cy + 46), 22, fill=(255, 255, 255, 255))
    d.text((cx, cy + 2), text, font=f, fill=INK, anchor="mm")
    im.save(path)


# ---------------------------------------------------------------- sound effect for each reveal
def write_sfx(path):
    sr = 44100
    t = np.arange(int(0.8 * sr)) / sr
    noise = np.random.RandomState(1).randn(len(t))
    whoosh = noise * np.exp(-((t - 0.1) / 0.08) ** 2) * 0.16
    ding = np.zeros_like(t); m = t >= 0.12; tt = t[m] - 0.12
    ding[m] = (np.sin(2 * np.pi * 1318.5 * tt) + 0.6 * np.sin(2 * np.pi * 1975.5 * tt)) * np.exp(-tt * 7) * 0.2
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((np.clip(whoosh + ding, -1, 1) * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- render
def segment(clip, cx, layers, pop, caps, vo_files, phases, out, sfx):
    """One ranked clip, built from phases: ("talk", dur) = the clip blurred and quiet while Adam speaks,
    ("play", dur) = the clip restarted from its first frame, sharp and at full sound. A talk phase after a play
    phase (the outro) carries on from where the clip got to. layers: static PNG; pop: PNG that fades in at 0.1 s;
    caps: [(png, start, end)]; vo_files: [(mp3, start, dur)], times measured from the start of the segment."""
    d, has_a, cw, ch = probe(clip)
    seg = sum(x for _, x in phases)
    area = H - BAR
    cmd = ["ffmpeg", "-v", "error", "-y"]
    f, offs, pos = [], [], 0.0
    for i, (kind, dur) in enumerate(phases):
        off = 0.0 if kind == "play" or i == 0 else pos      # play restarts the clip; a later talk continues it
        offs.append(off)
        cmd += ["-stream_loop", "-1", "-ss", "%.3f" % (off % max(d, 0.1)), "-t", "%.3f" % dur, "-i", str(clip)]
        pos = (off + dur) if kind == "play" else pos
    n = len(phases)
    cmd += ["-loop", "1", "-t", "%.3f" % seg, "-i", str(layers), "-loop", "1", "-t", "%.3f" % seg, "-i", str(pop)]
    for p, _, _ in caps:
        cmd += ["-loop", "1", "-t", "%.3f" % seg, "-i", str(p)]
    ai = n + 2 + len(caps)
    for p, _, _ in vo_files:
        cmd += ["-i", str(p)]
    cmd += ["-i", str(sfx)]
    crop = "scale=-2:%d:flags=lanczos,crop=%d:%d:'max(0,min(iw-%d,iw*%.3f-%d))':0" % (area, W, area, W, cx, W // 2)
    cat = []
    for i, (kind, dur) in enumerate(phases):
        v = "[%d:v]fps=30,setsar=1,%s,trim=duration=%.3f,setpts=PTS-STARTPTS" % (i, crop, dur)
        if kind == "talk":   # soft blur (done small, so it's cheap) and a little darker, so the words stand out
            v += ",scale=270:%d,boxblur=7:2,scale=%d:%d,eq=brightness=-0.12" % (area // 4, W, area)
        f.append(v + ",setsar=1[pv%d]" % i)
        if has_a:
            f.append("[%d:a]aresample=44100,aformat=channel_layouts=stereo,atrim=duration=%.3f,asetpts=PTS-STARTPTS,apad,atrim=duration=%.3f,volume=%s[pa%d]"
                     % (i, dur, dur, "0.12" if kind == "talk" else "0.85", i))
        else:
            f.append("anullsrc=r=44100:cl=stereo,atrim=duration=%.3f[pa%d]" % (dur, i))
        cat.append("[pv%d][pa%d]" % (i, i))
    f.append("%sconcat=n=%d:v=1:a=1[cl][ca]" % ("".join(cat), n))
    f += ["color=c=black:s=%dx%d:r=30,trim=duration=%.3f[base]" % (W, H, seg),
          "[base][cl]overlay=0:%d:shortest=1[v0]" % BAR,
          "[v0][%d:v]overlay=0:0[v1]" % n,
          "[%d:v]format=rgba,fade=t=in:st=0.08:d=0.18:alpha=1[pp]" % (n + 1),
          "[v1][pp]overlay=0:0[v2]"]
    last = "v2"
    for i, (_, st, en) in enumerate(caps):
        f.append("[%s][%d:v]overlay=0:0:enable='between(t,%.3f,%.3f)'[c%d]" % (last, n + 2 + i, st, en, i)); last = "c%d" % i
    f.append("[%s]format=yuv420p[vout]" % last)
    mix = ["[ca]"]
    for i, (p, st, _) in enumerate(vo_files):
        f.append("[%d:a]aresample=44100,aformat=channel_layouts=stereo,adelay=%d|%d,volume=1.7[vo%d]" % (ai + i, st * 1000, st * 1000, i))
        mix.append("[vo%d]" % i)
    # whoosh + ding on the reveal, and again when the clip restarts
    play_at = sum(x for k, x in phases[:[k for k, _ in phases].index("play")]) if any(k == "play" for k, _ in phases) else 0
    f.append("[%d:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.7,asplit=2[sx0][sx1]" % (ai + len(vo_files)))
    f.append("[sx1]adelay=%d|%d,volume=0.6[sx2]" % (play_at * 1000, play_at * 1000))
    mix += ["[sx0]", "[sx2]"]
    f.append("%samix=inputs=%d:duration=first:normalize=0,atrim=0:%.3f,asetpts=N/SR/TB[aout]" % ("".join(mix), len(mix), seg))
    run(cmd + ["-filter_complex", ";".join(f), "-map", "[vout]", "-map", "[aout]", "-t", "%.3f" % seg,
               "-c:v", "libx264", "-preset", os.environ.get("X264_PRESET", "veryfast"), "-crf", "19", "-r", "30",
               "-c:a", "aac", "-b:a", "192k", "-ar", "44100", str(out)])
    return seg


def main():
    name = sys.argv[1]
    if not re.fullmatch(r"[a-z0-9_]+", name):
        sys.exit("bad job name")
    job = ROOT / "pawsome" / "jobs" / name
    plan = json.loads((job / "plan.json").read_text())
    items = plan["items"]
    vo = voices(job, plan)
    td = Path(tempfile.mkdtemp())
    sfx = td / "sfx.wav"; write_sfx(sfx)
    bar = title_bar(plan)
    segs, revealed, t_total, timeline = [], set(), 0.0, []
    for k, it in enumerate(items):
        r = it["rank"]
        layers = td / ("L%02d.png" % k)
        Image.alpha_composite(bar, list_layer(plan, revealed | {r}, skip=r)).save(layers)
        pop = td / ("P%02d.png" % k); label_layer(plan, r).save(pop)
        revealed.add(r)
        parts, t = [], 0.3
        if k == 0 and "intro" in vo:
            parts.append(("intro", t)); t += vo["intro"]["dur"] + 0.15
        parts.append(("%02d" % r, t)); t += vo["%02d" % r]["dur"]
        talk = t + 0.35
        clip_len = probe(job / it["clip"])[0]
        play = max(3.0, min(clip_len, float(it.get("play", 6.5))))
        phases = [("talk", talk), ("play", play)]
        if k == len(items) - 1 and "outro" in vo:
            parts.append(("outro", talk + play + 0.2)); phases.append(("talk", vo["outro"]["dur"] + 0.9))
        caps, vfiles, ci = [], [], 0
        for key, st in parts:
            v = vo[key]; vfiles.append((v["mp3"], st, v["dur"]))
            ch = chunks(v["words"])
            for j, c in enumerate(ch):
                s0 = st + c[0][1]
                e = st + (ch[j + 1][0][1] if j + 1 < len(ch) else c[-1][2] + 0.25)
                p = td / ("C%02d_%03d.png" % (k, ci)); ci += 1
                caption_png(" ".join(w[0] for w in c), p); caps.append((p, s0, e))
        out = td / ("S%02d.mp4" % k)
        seg = segment(job / it["clip"], float(it.get("cx", 0.5)), layers, pop, caps, vfiles, phases, out, sfx)
        segs.append(out); timeline.append({"rank": r, "start": round(t_total, 2), "dur": round(seg, 2)}); t_total += seg
        print("segment %d/%d  #%d  %.1f s" % (k + 1, len(items), r, seg), flush=True)
    lst = td / "list.txt"; lst.write_text("".join("file '%s'\n" % s for s in segs))
    dest = ROOT / "videos" / "pawsome" / (name + ".mp4"); dest.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:v", "copy",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", str(dest)])
    dur, has_a, vw, vh = probe(dest)
    frames = []
    for i, tl in enumerate(timeline):
        fp = td / ("f%02d.jpg" % i)
        run(["ffmpeg", "-v", "error", "-y", "-ss", "%.2f" % (tl["start"] + min(2.5, tl["dur"] * 0.4)), "-i", str(dest),
             "-frames:v", "1", "-vf", "scale=270:480", str(fp)])
        frames.append(Image.open(fp))
    cols = min(5, len(frames)); rows = math.ceil(len(frames) / cols)
    sheet = Image.new("RGB", (270 * cols, 480 * rows))
    for i, im in enumerate(frames):
        sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
    sheet.save(job / "sheet.jpg", quality=82)
    credits = json.loads((job / "credits.json").read_text()) if (job / "credits.json").exists() else {}
    desc = ["%s %s" % (plan.get("top", "Ranking The Best"), plan["topic"]), "",
            "Clips used under the Creative Commons Attribution licence (CC BY):"]
    for it in items:
        c = credits.get(Path(it["clip"]).stem, {})
        if c:
            desc.append("#%d: \"%s\" by %s %s" % (it["rank"], c.get("title"), c.get("channel"), c.get("url")))
    (job / "description.txt").write_text("\n".join(desc) + "\n")
    res = {"video": str(dest.relative_to(ROOT)), "seconds": round(dur, 2), "size": [vw, vh], "audio": has_a,
           "voice_lines": {k: round(v["dur"], 2) for k, v in vo.items()}, "timeline": timeline}
    (job / "result.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))
    shutil.rmtree(td, ignore_errors=True)


if __name__ == "__main__":
    main()
