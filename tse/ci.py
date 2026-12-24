"""GitHub Actions driver for Town Story Engine renders (jobs/<name>/ -> videos/<name>.mp4).

    python tse/ci.py plan   <name>             prepare clip, bake every segment, print shard matrix (GITHUB_OUTPUT)
    python tse/ci.py render <name> <spec>      render frames for spec "seg:a-b,seg:a-b" into stage/
    python tse/ci.py finish <name>             merge stage/ frames, grade+captions+audio+encode -> videos/<name>.mp4
The engine checkout lives in $ENGINE (default ./engine). Settings for a job: jobs/<name>/render.json
  {"res": "720x1280", "samples": 12, "quality": "final", "shards": 16, "out": "1080x1920"}
"""
import glob, json, os, shutil, subprocess, sys, time
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.abspath(os.environ.get("ENGINE", os.path.join(REPO, "engine")))
B = os.path.join(ENG, "bounce")
STUB = '''import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import plan_story  # noqa: E402
FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))
'''
def cfg(name):
    c = {"res": "720x1280", "samples": 12, "quality": "final", "shards": 16, "out": "1080x1920"}
    p = os.path.join(REPO, "jobs", name, "render.json")
    if os.path.exists(p): c.update(json.load(open(p)))
    return c
def clip(name):
    d = os.path.join(B, "clips", name)
    if not os.path.exists(os.path.join(d, "story.py")):
        shutil.copytree(os.path.join(REPO, "jobs", name), d, dirs_exist_ok=True)
        open(os.path.join(d, "story.py"), "w").write(STUB)
    return d
def nseg(d):
    sys.path.insert(0, os.path.join(B, "tools"))
    import importlib.util
    spec = importlib.util.spec_from_file_location("story", os.path.join(d, "story.py"))
    st = importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
    return st
def plan(name):
    d = clip(name); st = nseg(d); c = cfg(name)
    counts = []
    for i in range(len(st.SEGMENTS)):
        r = subprocess.run([sys.executable, os.path.join(B, "run.py"), os.path.join(d, "story.py"), "--fps", str(st.FPS),
                            "--out", os.path.join(d, "segs", str(i)), "--curves"], env=dict(os.environ, SEG=str(i)),
                           capture_output=True, text=True)
        if r.returncode:
            print(r.stdout[-3000:], r.stderr[-3000:])
            print("::error title=bake failed %d::%s" % (i, (r.stderr or r.stdout)[-900:].replace("%", "%25").replace("\n", "%0A")))
            sys.exit("bake failed for segment %d" % i)
        counts.append(len(json.load(open(os.path.join(d, "segs", str(i), "bake.json")))["frames"]))
    total = sum(counts); n = max(1, min(int(c["shards"]), total // 12 or 1))
    per = -(-total // n)
    shards, cur, room = [], [], per
    for i, cnt in enumerate(counts):
        a = 1
        while a <= cnt:
            b = min(cnt, a + room - 1); cur.append("%d:%d-%d" % (i, a, b)); room -= b - a + 1; a = b + 1
            if room == 0: shards.append(",".join(cur)); cur, room = [], per
    if cur: shards.append(",".join(cur))
    os.makedirs(os.path.join(REPO, "bakes"), exist_ok=True)
    for i in range(len(counts)):
        os.makedirs(os.path.join(REPO, "bakes", str(i)), exist_ok=True)
        shutil.copy(os.path.join(d, "segs", str(i), "bake.json"), os.path.join(REPO, "bakes", str(i), "bake.json"))
    mat = [{"i": k, "spec": s} for k, s in enumerate(shards)]
    print("frames", total, "segments", counts, "shards", len(mat))
    if os.environ.get("GITHUB_OUTPUT"):
        open(os.environ["GITHUB_OUTPUT"], "a").write("shards=%s\nframes=%d\n" % (json.dumps(mat), total))
    return mat
def render(name, spec):
    d = clip(name); st = nseg(d); c = cfg(name)
    if c.get("faces", "rbx") == "rbx":   # Leo's Town flat classic faces (tse/faces_rbx)
        subprocess.run([sys.executable, os.path.join(REPO, "tse", "apply_faces.py"), ENG], check=True)
    sys.path.insert(0, os.path.join(B, "tools")); import post
    blender = os.path.join(REPO, "tse", "bin", "blender")
    stats = []
    for piece in spec.split(","):
        i, rng = piece.split(":"); i = int(i)
        sd = os.path.join(d, "segs", str(i)); bake = os.path.join(sd, "bake.json"); os.makedirs(sd, exist_ok=True)
        src = os.path.join(REPO, "bakes", str(i), "bake.json")
        if os.path.exists(src): shutil.copy(src, bake)
        fdir = os.path.join(sd, "frames"); os.makedirs(fdir, exist_ok=True)
        a, b = map(int, rng.split("-")); CH = int(c.get("chunk", 6)); t = time.time()
        for c0 in range(a, b + 1, CH):
            c1 = min(b, c0 + CH - 1)
            cmd = [blender, "-b", "--python", os.path.join(B, "render", "blender_render.py"), "--", bake, fdir,
                   "--res", c["res"], "--samples", str(c["samples"]), "--blur", "0.0", "--dof", "0", "--frames", "%d-%d" % (c0, c1)]
            if c.get("quality"): cmd += ["--quality", c["quality"]]
            for attempt in range(3):
                r = subprocess.run(cmd, capture_output=True, text=True)
                if "RENDERED" in r.stdout: break
                print("chunk %d:%d-%d exit %s (attempt %d)" % (i, c0, c1, r.returncode, attempt + 1), flush=True)
                print(r.stdout[-2500:], r.stderr[-2500:], flush=True)
            else:
                tail = ("exit %s " % r.returncode) + (r.stderr.strip() or r.stdout.strip())[-700:]
                print("::error title=render failed %d:%d-%d::%s" % (i, c0, c1, tail.replace("%", "%25").replace("\n", "%0A")))
                sys.exit("render failed %d:%d-%d" % (i, c0, c1))
            print("rendered %d:%d-%d in %.0fs" % (i, c0, c1, time.time() - t), flush=True)
        dt = time.time() - t
        stats.append({"piece": piece, "sec": round(dt, 1), "per_frame": round(dt / (b - a + 1), 2)})
        print(stats[-1], flush=True)
        data = json.load(open(bake))
        post.captions(fdir, data)          # same per-segment overlay pass run.py does after rendering
        out = os.path.join(REPO, "stage", "segs", str(i), "frames"); os.makedirs(out, exist_ok=True)
        for f in glob.glob(os.path.join(fdir, "*.png")):
            n = int(os.path.basename(f)[:-4])
            if a <= n <= b: shutil.copy(f, out)
    json.dump(stats, open(os.path.join(REPO, "stage", "stats_%s.json" % os.environ.get("SHARD", "0")), "w"))
def finish(name):
    d = clip(name)
    subprocess.run([sys.executable, os.path.join(REPO, "tse", "apply_faces.py"), ENG], check=True)   # extra sfx for the mix
    for i in sorted(glob.glob(os.path.join(REPO, "bakes", "*"))):
        os.makedirs(os.path.join(d, "segs", os.path.basename(i)), exist_ok=True)
        shutil.copy(os.path.join(i, "bake.json"), os.path.join(d, "segs", os.path.basename(i), "bake.json"))
    for f in glob.glob(os.path.join(REPO, "stage", "segs", "*", "frames", "*.png")):
        seg = f.split(os.sep)[-3]; dst = os.path.join(d, "segs", seg, "frames"); os.makedirs(dst, exist_ok=True)
        shutil.copy(f, dst)
    # engine post pass (grade, captions, foley, music, encode) with the Leo's Town caption look (tse/post_style.py)
    r = subprocess.run([sys.executable, os.path.join(REPO, "tse", "post_style.py"), d, os.path.join(REPO, "jobs", name)])
    if r.returncode:   # never lose the day's video over the caption look: fall back to the engine's own captions
        print("::warning title=post_style failed::falling back to the engine's plain captions")
        for seg in glob.glob(os.path.join(d, "segs", "*", "frames")): shutil.rmtree(seg)
        for f in glob.glob(os.path.join(REPO, "stage", "segs", "*", "frames", "*.png")):
            seg = f.split(os.sep)[-3]; dst = os.path.join(d, "segs", seg, "frames"); os.makedirs(dst, exist_ok=True)
            shutil.copy(f, dst)
        subprocess.run([sys.executable, os.path.join(B, "tools", "story_render.py"), d, "--only-post"], check=True)
    os.makedirs(os.path.join(REPO, "videos"), exist_ok=True)
    c = cfg(name); W, H = c.get("out", "1080x1920").split("x")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(d, "out.mp4"), "-vf",
                    "scale=%s:%s:flags=lanczos,unsharp=5:5:0.4" % (W, H), "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
                    os.path.join(REPO, "videos", name + ".mp4")], check=True)
    stats = []
    for s in glob.glob(os.path.join(REPO, "stage", "stats_*.json")): stats += json.load(open(s))
    pf = [s["per_frame"] for s in stats]
    res = {"video": "videos/%s.mp4" % name, "shards": len(glob.glob(os.path.join(REPO, "stage", "stats_*.json"))),
           "avg_sec_per_frame": round(sum(pf) / max(1, len(pf)), 2), "max_shard_sec": max([s["sec"] for s in stats] or [0]),
           "settings": cfg(name), "finished": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}
    json.dump(res, open(os.path.join(REPO, "jobs", name, "result.json"), "w"), indent=1)
    for p in glob.glob(os.path.join(d, "sheet*.jpg")) + glob.glob(os.path.join(d, "*sheet*.jpg")):
        shutil.copy(p, os.path.join(REPO, "jobs", name))
    print(res)
if __name__ == "__main__":
    cmd, name = sys.argv[1], sys.argv[2]
    {"plan": lambda: plan(name), "render": lambda: render(name, sys.argv[3]), "finish": lambda: finish(name)}[cmd]()
