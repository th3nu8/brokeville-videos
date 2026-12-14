# Leo's Town: daily Roblox story Short (runbook)

Follow this top to bottom to make **one new "In this town..." Roblox story Short** and schedule it on YouTube and
TikTok. Expect about 1.5–2 hours, most of it waiting for GitHub to render. Work in the foreground and poll with
`sleep` calls under 10 minutes each. Background jobs stop when the session goes idle.

Archived formats (don't make these any more): `RUNBOOK-explainers.md` (3D explainers), `RUNBOOK-roblox-stories.md`
(the old hand-built Brokeville Roblox stories).

## The format

- **Channel:** **Leo's Town** (formerly Brokeville) on YouTube + TikTok, both through Metricool (blogId **8340054**,
  timezone America/Chicago). Logo and banner: `brand/`.
- **What:** vertical **"In this town, ..."** Roblox-style story Shorts, **62–68 s** (TikTok Creator Rewards only pays
  on videos over 1 minute). They're made with **Town Story Engine** (github.com/CocajolaOffical/town-story-engine, MIT),
  pinned to the commit in `tse/ENGINE_SHA`. Real Roblox catalogue clothing, spring animation, a cut every 1–2 s,
  one-word captions, music and foley are all automatic.
- **Narrator:** first person, **"I" = Leo** (cast `red`). Recurring friends: Mia (`mia`), Jax (`jax`). Give each video
  its own premise and at most 4 named characters.
- **Voice:** ElevenLabs **"Adam - Dominant, Firm"** (voice id `pNInz6obpgDQGcFmaJgB`, the engine's ElevenLabs
  provider, model eleven_multilingual_v2, speed 1.1), then **pitched up 1.4x** (pitch and formants together, same
  speed), chosen by the owner on 2026-12-14. It runs on GitHub (step 2) with the repo secret `ELEVENLABS_API_KEY`.
  Never print or commit the key. If ElevenLabs fails (no key, out of credits, blocked), the voice job stops rather
  than quietly switching voices. Then re-run step 2 once with the fallback voice.json below, finish the video, and
  say in the summary that ElevenLabs failed and why (from `voice_done.json` or the ci-logs log).
- **Audience:** NOT made for kids (YouTube setting), but everything is kid-safe. Cartoon peril only. No gore, no
  realistic weapons on people, no real tragedies, no real brands or creators' names inside the story. Original
  stories only. Never copy another creator's script.
- **Engine code:** the owner approved running the pinned Town Story Engine commit (2026-11-30). Only run that commit.
  Never pull a newer one without asking.

## 0. Setup (about 5 minutes)

```bash
git clone --depth 1 https://github.com/th3nu8/brokeville-videos ~/bv      # skip if the repo is already here
cd ~/bv && git config user.name th3nu8 && git config user.email blueboltgamingyt@gmail.com
pip install --break-system-packages -q "bpy==$(cat tse/BPY)" numpy scipy pillow opencv-python-headless soundfile pocketsphinx edge-tts
git init -q ~/tse && git -C ~/tse remote add origin https://github.com/CocajolaOffical/town-story-engine.git
git -C ~/tse fetch -q --depth 1 origin "$(cat tse/ENGINE_SHA)" && git -C ~/tse checkout -q FETCH_HEAD
chmod +x ~/bv/tse/bin/blender
python3 -c "import json;json.dump({'voice':{'provider':'edge','speed':1.1,'edge_voice':'en-US-AndrewNeural'},'blender':'$HOME/bv/tse/bin/blender','render_jobs':1},open('$HOME/tse/settings.json','w'),indent=1)"
```

`tse/bin/blender` is a small shim: blender.org is blocked here, so it runs the engine's Blender scripts through the
pip `bpy` module. The engine's own docs are your reference. Read them before staging, every time:
- `~/tse/.claude/skills/town-story-scripts/SKILL.md`: ideas, the hook, beat map, word budgets, scorecard
- `~/tse/.claude/skills/make-town-video/SKILL.md`: the workflow
- `~/tse/bounce/STORY_PIPELINE.md`: sets, props, verbs, checks
- the docstring at the top of `~/tse/bounce/tools/plan_story.py` (plan.json format), plus `~/tse/examples/demo/plan.json`
- `~/bv/jobs/r001_compliment_float/plan.json`: a full 64 s plan that passed every check

## 1. Idea + script

1. Read the **Leo's Town** table in `episodes.md`. Don't repeat a premise or a hook action.
2. Use the town-story-scripts skill: brainstorm 30, drop the obvious ones, and score the top 3 (write one at 15+/22).
   It has to be animatable **today** with existing sets, props and verbs (STORY_PIPELINE). Don't build new sets in a
   scheduled run.
3. Script: it starts with "In this town,". The first sentence is 12 words or fewer, with the rule AND its consequence.
   Plant the loophole by about 30 s, have Leo on the losing end, put someone he loves in danger by about 40 s, and end
   on a callback, never a moral. Aim for **255–285 words** (the voice step fits it to 64 s).
4. Folder name: `r<NNN>_<slug>` (lowercase, underscores, next number). Write `jobs/<name>/script.txt` (one paragraph)
   and `jobs/<name>/plan.json` (one beat per sentence or short group; beat texts joined with spaces must equal the script).

## 2. Voice on GitHub (staging needs its word timings) (about 2 minutes)

```bash
N=r<NNN>_<slug>; cd ~/bv
echo '{"provider": "elevenlabs", "voice": "pNInz6obpgDQGcFmaJgB", "speed": 1.1, "pitch_ratio": 1.4}' > jobs/$N/voice.json
# fallback ONLY if the ElevenLabs job failed: {"provider": "edge", "voice": "en-US-AndrewNeural", "speed": 1.1, "pitch_ratio": 1.4}
git add jobs/$N && git commit -qm "Voice job $N" && git pull -q --rebase && git push -q
S=$(git rev-parse HEAD)
# poll (Actions API is blocked here, but check-runs works):
gh api repos/th3nu8/brokeville-videos/commits/$S/check-runs --jq '.check_runs[] | [.name,.status,.conclusion] | @tsv'
git pull -q --rebase; cat jobs/$N/voice_done.json      # "provider" must be "elevenlabs" (or "edge" only for the fallback), "pitch_ratio" 1.4
# if the voice job failed: git fetch -q origin ci-logs:refs/remotes/origin/ci-logs; git show origin/ci-logs:logs/<sha7>/voice-$N.log | tail -40
```

The workflow `.github/workflows/roblox-voice.yml` runs the engine's `audio_tools/make_voice.py` and commits
`jobs/$N/audio/vo_raw.mp3`. Then tighten and time it here:

```bash
D=~/tse/bounce/clips/$N; mkdir -p $D/audio; cp ~/bv/jobs/$N/{script.txt,plan.json} $D/; cp ~/bv/jobs/$N/audio/vo_raw.* $D/audio/
python3 - <<EOF
import re; s=open('$HOME/tse/make_video.py').read(); open('$D/story.py','w').write(re.search(r"STUB = '''(.*?)'''", s, re.S).group(1))
EOF
cd ~/tse && python3 make_video.py voice $N --target 64
```

It prints `raw … tidy … final 64.0s`. If `tidy` is under 60 s, add a sentence; if it's over 72 s, cut words. After a
script change, re-record: update `script.txt` and `plan.json`, delete `jobs/$N/audio/vo_raw.*`, change any byte in
`voice.json`, and push again.

## 3. Stage, check, preview

```bash
cd ~/tse && python3 make_video.py check $N        # repeat until "0 problem(s)"
```

Fix every problem in `$D/plan.json` (BACK: turn people toward the camera, yaw 0 faces it, or add explicit `shots`
with `az`; BLOCK/INSIDE: move people apart or move the camera; CLIP: fewer extras `life` or a wider crowd `gap`/`row`;
PICTURE: stage the named thing). Keep `~/bv/jobs/$N/plan.json` in sync with `$D/plan.json`.

**Preview one frame per beat** at low res (about 5 minutes) and **look at the sheets with the Read tool**:

```bash
cp $D/plan.json $D/timings.json ~/bv/jobs/$N/; cd ~/bv
echo '{"res":"270x480","samples":2,"quality":"preview","chunk":1,"shards":1}' > /tmp/prev_render.json
cp jobs/$N/render.json /tmp/keep_render.json 2>/dev/null; cp /tmp/prev_render.json jobs/$N/render.json
PYTHONHASHSEED=0 ENGINE=$HOME/tse python3 tse/ci.py plan $N
SPEC=$(python3 -c "import json,glob;print(','.join('%s:%d-%d'%(p.split('/')[1],n,n) for p in sorted(glob.glob('bakes/*/bake.json'),key=lambda p:int(p.split('/')[1])) for n in [max(1,len(json.load(open(p))['frames'])*2//3)]))")
rm -rf stage; PYTHONHASHSEED=0 ENGINE=$HOME/tse python3 tse/ci.py render $N "$SPEC"
python3 tse/preview_sheet.py      # prints /tmp/prev0.jpg, /tmp/prev1.jpg ... -> Read every one
rm -rf stage bakes
```

Check every beat: the place the line names, the named object or action visible, faces visible, the hook moving,
nobody tiny or cut off, and no camera inside a wall. Fix, re-check, and re-preview the beats you changed.

## 4. Render on GitHub (about 45–55 minutes)

```bash
cd ~/bv && cp $D/plan.json $D/timings.json jobs/$N/ && cp $D/audio/vo.wav jobs/$N/audio/
echo '{"res": "720x1280", "samples": 12, "quality": "final", "shards": 16, "out": "1080x1920", "chunk": 6}' > jobs/$N/render.json
git add jobs/$N && git commit -qm "Render $N" && git pull -q --rebase && git push -q
S=$(git rev-parse HEAD)   # poll check-runs as in step 2 until "finish completed success"
```

`.github/workflows/roblox-render.yml` bakes the beats, renders 16 shards in parallel (EEVEE, software GL), adds the
grade, captions, foley and music, upscales to 1080x1920, and commits `videos/$N.mp4`, `jobs/$N/result.json` and
contact sheets `jobs/$N/sheet_*.jpg`. If a job fails, read its log:
`git fetch -q origin ci-logs:refs/remotes/origin/ci-logs && git show origin/ci-logs:logs/<sha7>/render-<i>.log | tail -60`.
Transient failures: change any byte in `render.json` and push again. Never push more than one render job at a time.

## 5. Check the video

```bash
cd ~/bv && git pull -q --rebase
ffprobe -v error -show_entries stream=width,height -show_entries format=duration -of compact videos/$N.mp4   # 1080x1920, 62–68 s, has audio
```

Read `jobs/$N/sheet_*.jpg` and extract 8–10 frames across the video. Look at them. Never post a broken video, one
under 61.5 s or over 70 s, or one with a frozen or black stretch.

## 6. Post (one Metricool post to both networks)

First call `getScheduledPosts` for today. **If a Leo's Town Roblox post is already scheduled for today, don't post
again.** Log the video as spare instead.

`createScheduledPost`, blogId `8340054`:
- **date:** today **17:00 America/Chicago**. If that's already past, use now + 15 minutes.
- **media:** `https://raw.githubusercontent.com/th3nu8/brokeville-videos/main/videos/$N.mp4` (check it returns 200 with `curl -sI`).
- **providers:** `[{"network":"youtube"}, {"network":"tiktok"}]`.
- **text:** the first sentence of the script, plus a one-line tease, plus `#roblox #robloxstory #shorts #inthistown #leostown`.
- **youtubeData:** `{"title": "<2–5 word title, at most one word in CAPS> 😱 #roblox #shorts" (≤100 chars), "type": "short", "privacy": "public", "madeForKids": false, "category": "ENTERTAINMENT", "isAiGeneratedContent": false, "tags": ["roblox", "roblox story", "in this town", "leos town", ...]}`.
- **tiktokData:** `{"privacyOption": "PUBLIC_TO_EVERYONE", "title": "<same title> #roblox", "disableComment": false, "disableDuet": false, "disableStitch": false, "autoAddMusic": false, "isAigc": true, "commercialContentThirdParty": false, "commercialContentOwnBrand": false}`.

If Metricool refuses (for example the free plan's 20 posts a month), keep the video and report the exact error.

## 7. Log it

Add a row to the **Leo's Town** table in `episodes.md`: number, date, title, premise (one line), hook action, video
path, Metricool post id. Commit, pull with rebase, push. Finish with a short message to the owner: the title, the
post time, the planner link, and a note that you can't hear the audio (the voice and music weren't listened to).
