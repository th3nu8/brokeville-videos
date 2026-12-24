"""Leo's Town caption look, applied on top of the engine's post pass (no engine edits).

Run instead of `story_render.py <clip> --only-post`:
    python tse/post_style.py <clip_dir> <job_dir>
It patches the engine's tools/post.py in memory, then runs story_render.py --only-post in this process:
  * bigger one-word captions, a little lower (clear of faces, above the app buttons)
  * punch words in yellow: words listed in <job>/style.json "punch", plus any word with a digit
  * a hook headline at the top while the first sentence is spoken: <job>/style.json "hook_text"
    (default: the first sentence of script.txt, in capitals)
"""
import json, os, re, runpy, sys
clip, job = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
ENG_TOOLS = os.path.join(os.path.dirname(os.path.dirname(clip)), "tools")      # <engine>/bounce/tools
sys.path.insert(0, ENG_TOOLS)
import post  # noqa: E402  (the engine's module; story_render imports this same object)

style = {}
sp = os.path.join(job, "style.json")
if os.path.exists(sp):
    style = json.load(open(sp, encoding="utf8"))
script = open(os.path.join(job, "script.txt"), encoding="utf8").read().strip()
first = re.split(r"(?<=[.!?])\s", script, maxsplit=1)[0]
hook_text = style.get("hook_text") or first.upper()
punch = {w.lower().strip("'\".,!?") for w in style.get("punch", [])}
YELLOW, WHITE = (255, 214, 10), (255, 255, 255)

post.STYLES["word"].update(cap=52.0 / 540, base=0.67, stroke=6.5 / 540)
post.STYLES["hook"] = dict(fonts=post.WORD_FONTS, cap=27.0 / 540, base=0.165, pitch=40 / 960, stroke=5.0 / 540,
                           track=0.0, wrap=0.86, color=YELLOW, pop=True)

# hook headline runs until the first sentence has been spoken (2.0-3.6 s)
tm = json.load(open(os.path.join(clip, "timings.json")))
n_first = len(first.split())
t_hook = tm["times"][n_first][0] if n_first < len(tm["times"]) else 3.0
t_hook = max(2.0, min(3.6, t_hook + 0.25))

_orig_draw, _orig_captions = post._draw_caps, post.captions


def _draw(img, live, t, fps):
    for c in sorted(live, key=lambda c: c[3] != "hook"):
        if c[3] == "word":
            w = c[2].lower()
            post.STYLES["word"]["color"] = YELLOW if (w in punch or any(ch.isdigit() for ch in w)) else WHITE
        _orig_draw(img, [c], t, fps)


def _captions(fdir, data):
    caps = list(data.get("captions") or [])
    if caps and all(c[3] == "word" for c in caps):          # the story-level word pass, not a per-segment pass
        caps.insert(0, [0.0, t_hook, hook_text, "hook"])
    data = dict(data, captions=caps)
    return _orig_captions(fdir, data)


post._draw_caps, post.captions = _draw, _captions
print("post_style: hook %.1fs %r, punch %s" % (t_hook, hook_text, sorted(punch)))
sys.argv = [os.path.join(ENG_TOOLS, "story_render.py"), clip, "--only-post"] + (["--music-db", str(style["music_db"])] if "music_db" in style else [])
runpy.run_path(sys.argv[0], run_name="__main__")
