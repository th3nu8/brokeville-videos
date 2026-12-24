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

## 1. Idea + script (read this whole section; it's where views are won or lost)

### 1a. Learn from the numbers first (about 3 minutes)

Call Metricool `getAnalyticsDataByMetrics` (brandId `8340054`, from the first Leo's Town day 2026-11-30 to today)
with TikTok metrics `["TKPO01","TKPO05","TKPO07","TKPO08","TKPO10","TKPO13","TKPO15"]`. YouTube
`["YTVP01","YTVP17","YTVP06","YTVP08"]` too, when it returns numbers. Ignore videos under 3 days old because they're
still growing. Rewrite the **Performance** section at the top of `episodes.md`: the top 3 and bottom 3 videos by views,
each with one line on why (premise type, transformation, story shape), plus anything new you notice. **Copy what the
top 3 have in common; avoid what the bottom 3 share.** **Ride a hit:** if any video from the last 7 days has at least 2x
the median views of all Leo's Town videos, today's video is its **Part 2** (same rule, same cast, shape E2, title
"... (Part 2)", first line a one-sentence recap). Do at most one Part 2 per hit; a Part 3 only if Part 2 also hits. As of 2026-12-18 the lesson was:
- **Winners:** an everyday kid moment everyone has lived (getting picked last, faking sick, being complimented) plus
  a **visible, funny body change** (pigeon 1,098 views, bug 903, floating 664).
- **Losers:** abstract or invisible consequences (falling asleep 277, following someone in a line 282, vanishing 429),
  plus the same story shape every day.

### 1b. Pick the premise (score it before writing)

Brainstorm 30 rules (town-story-scripts skill), then **score the top 5 out of 10** and only write one that scores 8+:
- **+3 relatable trigger:** something nearly every kid does every week (school, lunch, siblings, chores, bedtime,
  phones and games, parents, pets, homework, birthdays, sports). Not a rare situation.
- **+3 visible transformation:** the rule-breaker turns into an animal, object, food, giant or tiny person, a color, or
  floats or flies. The change happens on screen and gets worse in stages. Never "falls asleep", "vanishes",
  "follows someone" or "is stuck", or anything the camera can't show changing.
- **+2 "wait, what happens if...?":** viewers instantly imagine breaking the rule themselves, and could argue a loophole
  in the comments.
- **+2 animatable today** with existing sets, props and verbs (STORY_PIPELINE). Don't build new sets in a scheduled run.

Don't repeat a premise, a transformation used in the last 10 videos, or a hook action (check the Leo's Town table).

### 1c. Story shape: rotate, never the same shape twice in a row

The old shape ("Leo is the worst at X, Mia is in danger, Leo's flaw saves her") ran 15 times in a row and views fell.
Pick one of these, and log which one in the table's Premise column as `[shape A]` etc.:
- **A, Leo breaks it:** Leo breaks the rule by accident in the first 5 s and spends the video trying to undo it.
- **B, backfire:** Jax tries to use the rule to get ahead or bully someone, and it backfires on him in a big, funny way.
- **C, the reason:** everyone obeys a weird rule; Leo finds out *why* it exists, and the last line reveals it as a twist.
- **D, escalation:** a whole crowd breaks it (a class, a party, the whole school) and chaos spreads. Show counts
  ("by lunch, 40 pigeons").
- **E, Part 1 (at most once a week):** end on a real cliffhanger ("...and that's when my mom walked in. Part 2
  tomorrow."). The next run must make Part 2 (`[shape E2]`), titled "... (Part 2)", which opens with a one-line recap.
Mia is the one in danger **at most 2 days in 5**. Leo isn't always "the worst at X" either. Vary the characters.

### 1d. Script rules

- **First frame and first sentence = the payoff of the rule.** The video opens on the transformation already
  happening (a kid mid-poof into a pigeon), never a wide establishing shot or a calm walk. The first sentence starts
  "In this town," and has the rule AND its consequence in **10 words or fewer**.
- **By 3 s** the viewer must know the rule, see it, and see that it's about to happen to someone.
- **Something visibly changes every 2–3 s.** Every beat moves the story; cut any line that only describes.
- **Escalate with specific numbers and stakes** ("three bites and you float away", "the sun sets in one minute").
- **Plant the loophole by ~30 s**, so the clever ending feels fair.
- **Last line = a loop.** End on a short line that flows back into the opening rule, so the replay feels continuous
  (end on "...which is why, in this town," or a callback that repeats the first sentence's key word). Never end on a
  moral or a "thanks for watching".
- **Aim for 255–285 words** (the voice step fits it to 64 s).

### 1e. Title and caption (decide them now, while the idea is fresh)

- **Title:** 3–6 words that tease the transformation or the twist, with one CAPS word and no "Don't ___" template.
  Use at most one "Don't" title in any 5 days. Good: "My Brother Turned Into a PIGEON", "Why We Can't Say BORED",
  "The Whole School Became BALLOONS". Then add ` #roblox #shorts`.
- **Caption (TikTok and the post text):** the first sentence of the script, then a question that gets comments
  ("Would you survive this town? 👇" / "What rule should my town have next?"), then
  `#roblox #robloxstory #inthistown #leostown`.

### 1f. Files

Folder name: `r<NNN>_<slug>` (lowercase, underscores, next number). Write `jobs/<name>/script.txt` (one paragraph)
and `jobs/<name>/plan.json` (one beat per sentence or short group; beat texts joined with spaces must equal the
script). In plan.json, **beat 1's first shot must be a close or medium shot of the transformation**, not a wide one.
Also write `jobs/<name>/style.json`: `{"hook_text": "<the rule in 4-9 words, CAPS, e.g. SAY MINE = YOU'RE A PIGEON>",
"punch": ["<3-8 key words to show in yellow: the transformation, the trigger word, numbers>"]}`. The render's
final pass (`tse/post_style.py`) shows hook_text as a big yellow headline at the top while the first sentence is
spoken, and draws the one-word captions bigger with those words in yellow.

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

**Animation rules (from what top "In this town" channels do; follow them when you write plan.json):**
- **Hero readable within 1.5 s:** beat 1 is a close or medium shot of the transformation happening, with a big push-in
  (`"move": "push", "amount": 0.45`). Never open on scenery.
- **Cut every 1.5–2.5 s and vary the angle every cut:** wide, then medium, then close, from different `az`. About 70%
  of shots are wide or medium (the story must read on mute); save close-ups for shock, reactions and the payoff.
- **No empty "toy town":** other people (named cast, `life` extras or `followers` crowds) are in about half the shots.
  Every outdoor beat gets at least `"life": [2, 1]` unless the check says CLIP.
- **2–3 locations per video, not 6.** Fewer, richer places read better than a tour of every set.
- **Mood through light:** at least one beat changes the look for the turn of the story: a `"look": "night"` beat for a
  spooky or desperate moment, or sunset for the ending.
- **Faces and framing:** the speaker's face is visible in every shot (no backs; `check` flags BACK). Keep heads inside
  the frame and the subject centered, since phones crop the sides.
- **The transformation gets its own beats:** show it in at least 3 stages over the video (first sign, halfway, full),
  each with an `sfx` and a shock face on someone watching.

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
  Why 17:00: YouTube Studio's "When your viewers are on" (last 28 days, checked 2026-12-18) peaks **5–8 PM Chicago
  every day**. The brightest hours are 5–7 PM, strongest on Tue and Fri. Posting at 5 PM puts the first, most important
  hours inside that peak. If the run is late, posting any time up to **7:30 PM** is still fine. After 8 PM, schedule
  it for **5 PM the next day** instead, unless that day already has a post (then post now).
- **media:** `https://raw.githubusercontent.com/th3nu8/brokeville-videos/main/videos/$N.mp4` (check it returns 200 with `curl -sI`).
- **providers:** `[{"network":"youtube"}, {"network":"tiktok"}]`.
- **text:** the caption from step 1e.
- **youtubeData:** `{"title": "<the title from step 1e> #roblox #shorts" (≤100 chars), "type": "short", "privacy": "public", "madeForKids": false, "category": "ENTERTAINMENT", "isAiGeneratedContent": false, "tags": ["roblox", "roblox story", "in this town", "leos town", ...]}`.
- **tiktokData:** `{"privacyOption": "PUBLIC_TO_EVERYONE", "title": "<same title> #roblox", "disableComment": false, "disableDuet": false, "disableStitch": false, "autoAddMusic": false, "isAigc": true, "commercialContentThirdParty": false, "commercialContentOwnBrand": false}`.

If Metricool refuses (for example the free plan's 20 posts a month), keep the video and report the exact error.

## 7. Log it

Add a row to the **Leo's Town** table in `episodes.md`: number, date, title, premise (one line), hook action, video
path, Metricool post id. Commit, pull with rebase, push. Finish with a short message to the owner: the title, the
post time, the planner link, and a note that you can't hear the audio (the voice and music weren't listened to).
