#!/yt-vids/.venv/bin/python
"""Pawsome Ranks clip tool. Runs on the owner's server (silver-sheep); Claude drives it through the Server files connector.

    /yt-vids/pawsome/rank COMMAND ...

  search TERM [TERM ...] [--limit N] [--max-seconds S] [--min-views V]
                               Creative Commons clips only, never ones used in an earlier ranking
  info ID [ID ...]             licence, channel, description (at most 6 per call)
  get ID [ID ...]              background download (720p) into /yt-vids/pawsome/dl; refuses non-CC clips
  status                       how the download is going
  sheet ID [--from S] [--to S] a 4x4 contact sheet of the clip, printed as base64 JPEG (decode it, then look at it)
  cut NAME NN ID START DUR     cut a segment into pawsome/jobs/NAME/clips/NN.mp4 (and remember the credit)
  push NAME                    commit pawsome/jobs/NAME and push; that starts the "Pawsome render" workflow
  used                         every clip used in a ranking so far
  log NAME TITLE POST_ID       add the posted video to pawsome/episodes.md and push

The repo is a sparse clone of th3nu8/brokeville-videos at /yt-vids/pawsome/repo (only pawsome/ is checked out).
Downloads here are separate from the grandma clips in /yt-vids/animal-vids.
"""
import argparse, base64, fcntl, json, os, re, shutil, subprocess, sys, tempfile
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode

import deno
import yt_dlp

HOME = Path("/yt-vids/pawsome")
DL = HOME / "dl"
REPO = HOME / "repo"
LIB = HOME / "library.json"          # downloaded clips: id -> {title, channel, url, license, file}
USED = REPO / "pawsome" / "used.json"  # ids already used in a ranking (kept in git so every run sees it)
LOG = HOME / "download.log"
CC_FILTER = "EgYQARgBMAE"            # YouTube search filter: short videos, Creative Commons
QUIET = {"quiet": True, "no_warnings": True, "noprogress": True, "noplaylist": True,
         "js_runtimes": {"deno": {"path": deno.find_deno_bin()}}}
FFMPEG = shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()


def vid_id(text):
    m = re.fullmatch(r"(?:.*(?:youtu\.be/|v=|/shorts/|/embed/))?([\w-]{11})(?:[?&].*)?", text.strip())
    if not m:
        raise argparse.ArgumentTypeError("not a YouTube id or link: %s" % text)
    return m.group(1)


def one(text, n):
    return " ".join(str(text or "").split())[:n]


def jload(p, default):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return default


def jsave(p, data):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp"); tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False)); tmp.replace(p)


def is_cc(v):
    return "creative commons" in str(v.get("license") or "").lower()


def cmd_search(a):
    skip = set(jload(USED, {})) | set(jload(LIB, {}))
    for term in a.terms:
        print("\n## %s\nid | seconds | views | channel | title" % term)
        try:
            with yt_dlp.YoutubeDL({**QUIET, "extract_flat": True, "playlistend": 60}) as y:
                found = y.extract_info("https://www.youtube.com/results?" + urlencode({"search_query": term, "sp": CC_FILTER}), download=False)
        except yt_dlp.utils.DownloadError as e:
            print("search failed:", e); continue
        rows = 0
        for v in (found or {}).get("entries") or []:
            s, views = int(v.get("duration") or 0), v.get("view_count") or 0
            if not v.get("id") or v["id"] in skip or not 6 <= s <= a.max_seconds or views < a.min_views:
                continue
            skip.add(v["id"])
            print("%s | %d | %d | %s | %s" % (v["id"], s, views, one(v.get("channel"), 40), one(v.get("title"), 110)))
            rows += 1
            if rows >= a.limit:
                break
        if not rows:
            print("(nothing new)")


def cmd_info(a):
    for i in a.ids[:6]:
        try:
            with yt_dlp.YoutubeDL(QUIET) as y:
                v = y.extract_info("https://www.youtube.com/watch?v=" + i, download=False)
        except yt_dlp.utils.DownloadError as e:
            print("\n%s: %s" % (i, e)); continue
        print("\n%s | %ss | %s\n  channel: %s | views: %s | license: %s%s\n  tags: %s\n  description: %s" % (
            i, v.get("duration"), one(v.get("title"), 150), one(v.get("channel"), 60), v.get("view_count"),
            v.get("license"), "" if is_cc(v) else "  <-- NOT Creative Commons, can't be used",
            one(", ".join(v.get("tags") or []), 200), one(v.get("description"), 300)), flush=True)


def cmd_get(a):
    lib = jload(LIB, {})
    todo = [i for i in dict.fromkeys(a.ids) if not (i in lib and (DL / lib[i].get("file", "")).is_file())]
    if not todo:
        print("all already here"); return
    lock = open(HOME / ".dl.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit("A download is already running. Check status.")
    with LOG.open("w") as log:
        subprocess.Popen(["nice", sys.executable, __file__, "_worker", "--", *todo], stdin=subprocess.DEVNULL,
                         stdout=log, stderr=log, start_new_session=True, pass_fds=[lock.fileno()])
    print("Downloading %d clips in the background (about 10 s each). Check with: status" % len(todo))


def cmd_worker(a):
    DL.mkdir(parents=True, exist_ok=True)
    opts = {**QUIET, "outtmpl": str(DL / "%(id)s.%(ext)s"), "format": "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4]",
            "format_sort": ["res:1080"], "merge_output_format": "mp4", "ffmpeg_location": FFMPEG,
            "sleep_interval": 1, "max_sleep_interval": 3, "retries": 3, "age_limit": 17}
    done = 0
    for n, i in enumerate(a.ids, 1):
        try:
            with yt_dlp.YoutubeDL(QUIET) as y:
                meta = y.extract_info("https://www.youtube.com/watch?v=" + i, download=False)
            if not is_cc(meta):
                print("[%d/%d] SKIPPED %s: licence is %r, not Creative Commons" % (n, len(a.ids), i, meta.get("license")), flush=True)
                continue
            with yt_dlp.YoutubeDL(opts) as y:
                v = y.extract_info("https://www.youtube.com/watch?v=" + i, download=True)
            path = Path(v["requested_downloads"][0]["filepath"])
        except Exception as e:  # noqa: BLE001 - report and go on
            print("[%d/%d] FAILED %s: %r" % (n, len(a.ids), i, e), flush=True); continue
        lib = jload(LIB, {})
        lib[i] = {"title": v.get("title"), "channel": v.get("channel"), "url": "https://youtu.be/" + i,
                  "license": v.get("license"), "seconds": v.get("duration"), "file": path.name,
                  "added": datetime.now().isoformat(timespec="seconds")}
        jsave(LIB, lib); done += 1
        print("[%d/%d] saved %s %.1f MB %ss %s" % (n, len(a.ids), i, path.stat().st_size / 1e6, v.get("duration"), one(v.get("title"), 70)), flush=True)
    print("FINISHED: %d of %d saved" % (done, len(a.ids)), flush=True)


def cmd_status(a):
    with open(HOME / ".dl.lock", "a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); running = False
        except BlockingIOError:
            running = True
    print("A download is running." if running else "No download is running. Last one:")
    print(LOG.read_text()[-3000:] if LOG.exists() else "(no log)")


def src(i):
    e = jload(LIB, {}).get(i)
    if not e or not (DL / e["file"]).is_file():
        sys.exit("%s is not downloaded (run get first)" % i)
    return e, DL / e["file"]


def duration(p):
    out = subprocess.run([FFMPEG, "-i", str(p)], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0


def cmd_sheet(a):
    e, p = src(a.id)
    d = duration(p)
    t0, t1 = max(0.0, a.start), min(d, a.end or d)
    step = max(0.5, (t1 - t0) / 16)
    with tempfile.TemporaryDirectory() as td:
        for q, w in ((6, 240), (10, 220), (16, 200), (22, 180)):
            out = Path(td) / "s.jpg"
            subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", "%.2f" % t0, "-t", "%.2f" % (t1 - t0), "-i", str(p),
                            "-vf", "fps=1/%.3f,scale=%d:-2,tile=4x4" % (step, w), "-frames:v", "1", "-q:v", str(q), str(out)], check=True)
            if out.stat().st_size < 40000:
                break
        print("clip %s: %.1f s long. Sheet = 16 frames, left to right then down, one every %.2f s starting at %.1f s." % (a.id, d, step, t0))
        print("BASE64_JPEG_START")
        print(base64.b64encode(out.read_bytes()).decode())
        print("BASE64_JPEG_END")


def cmd_cut(a):
    if not re.fullmatch(r"[a-z0-9_]+", a.name):
        sys.exit("job names are lowercase letters, digits and _")
    e, p = src(a.id)
    d = duration(p)
    start = max(0.0, min(a.start, d - 1)); dur = max(1.0, min(a.dur, d - start))
    out = REPO / "pawsome" / "jobs" / a.name / "clips" / ("%02d.mp4" % a.nn)
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["nice", FFMPEG, "-v", "error", "-y", "-ss", "%.2f" % start, "-t", "%.2f" % dur, "-i", str(p),
                    "-vf", "scale='min(1280,iw)':-2,fps=30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ac", "2", "-ar", "44100", "-movflags", "+faststart",
                    str(out)], check=True)
    cred = jload(out.parent.parent / "credits.json", {})
    cred["%02d" % a.nn] = {"id": a.id, "title": e.get("title"), "channel": e.get("channel"), "url": e.get("url"),
                           "license": e.get("license"), "start": round(start, 2), "dur": round(dur, 2)}
    jsave(out.parent.parent / "credits.json", cred)
    print("cut %s -> %s (%.1f s from %.1f s, %.1f MB)" % (a.id, out.relative_to(REPO), dur, start, out.stat().st_size / 1e6))


def git(*args, check=True):
    r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True)
    if check and r.returncode:
        sys.exit("git %s failed: %s" % (" ".join(args), (r.stderr or r.stdout)[-800:]))
    return r.stdout


def cmd_push(a):
    git("pull", "-q", "--rebase", "origin", "main", check=False)
    job = REPO / "pawsome" / "jobs" / a.name
    plan = jload(job / "plan.json", None)
    if not plan:
        sys.exit("write %s first" % (job / "plan.json"))
    missing = [it["clip"] for it in plan["items"] if not (job / it["clip"]).is_file()]
    if missing:
        sys.exit("missing clips: %s" % missing)
    used = jload(USED, {})
    for k, c in jload(job / "credits.json", {}).items():
        used[c["id"]] = a.name
    jsave(USED, used)
    git("add", "pawsome/jobs/" + a.name, "pawsome/used.json")
    git("-c", "user.name=th3nu8", "-c", "user.email=blueboltgamingyt@gmail.com", "commit", "-q", "-m", "Pawsome job " + a.name)
    for k in range(4):
        git("pull", "-q", "--rebase", "origin", "main", check=False)
        if subprocess.run(["git", "-C", str(REPO), "push", "-q", "origin", "HEAD:main"]).returncode == 0:
            print("pushed", git("rev-parse", "HEAD").strip()); return
    sys.exit("push failed")


def cmd_log(a):
    ep = REPO / "pawsome" / "episodes.md"
    if not ep.exists():
        ep.write_text("# Pawsome Ranks episodes\n\n| date | job | title | Metricool post |\n|---|---|---|---|\n")
    with ep.open("a") as f:
        f.write("| %s | %s | %s | %s |\n" % (datetime.now().strftime("%Y-%m-%d"), a.name, a.title.replace("|", "/"), a.post))
    git("add", "pawsome/episodes.md")
    git("-c", "user.name=th3nu8", "-c", "user.email=blueboltgamingyt@gmail.com", "commit", "-q", "-m", "Pawsome log " + a.name)
    for k in range(4):
        git("pull", "-q", "--rebase", "origin", "main", check=False)
        if subprocess.run(["git", "-C", str(REPO), "push", "-q", "origin", "HEAD:main"]).returncode == 0:
            print("logged"); return
    sys.exit("push failed")


def cmd_used(a):
    for i, n in jload(USED, {}).items():
        print(i, n)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("search"); s.add_argument("terms", nargs="+"); s.add_argument("--limit", type=int, default=12)
    s.add_argument("--max-seconds", type=int, default=600); s.add_argument("--min-views", type=int, default=0)
    for name in ("info", "get"):
        s = sp.add_parser(name); s.add_argument("ids", nargs="+", type=vid_id)
    s = sp.add_parser("_worker"); s.add_argument("ids", nargs="+")
    sp.add_parser("status"); sp.add_parser("used")
    s = sp.add_parser("sheet"); s.add_argument("id", type=vid_id); s.add_argument("--from", dest="start", type=float, default=0); s.add_argument("--to", dest="end", type=float, default=0)
    s = sp.add_parser("cut"); s.add_argument("name"); s.add_argument("nn", type=int); s.add_argument("id", type=vid_id); s.add_argument("start", type=float); s.add_argument("dur", type=float)
    s = sp.add_parser("push"); s.add_argument("name")
    s = sp.add_parser("log"); s.add_argument("name"); s.add_argument("title"); s.add_argument("post")
    a = ap.parse_args()
    HOME.mkdir(parents=True, exist_ok=True)
    globals()["cmd_" + a.cmd.lstrip("_")](a)


if __name__ == "__main__":
    main()
