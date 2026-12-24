# Leo's Town: daily Roblox story Short (runbook)

Follow this top to bottom to make **one new "In this town..." Roblox story Short** and schedule it on YouTube and
TikTok. Expect about 2–2.5 hours, most of it waiting for GitHub to render. Work in the foreground and poll with
`sleep` calls under 10 minutes each. Background jobs stop when the session goes idle.

Archived formats (don't make these any more): `RUNBOOK-explainers.md` (3D explainers), `RUNBOOK-roblox-stories.md`
(the old hand-built Brokeville Roblox stories).

## The format

- **Channel:** **Leo's Town** (formerly Brokeville) on YouTube + TikTok, both through Metricool (blogId **8340054**,
  timezone America/Chicago). Logo and banner: `brand/`.
- **What:** vertical **"In this town, ..."** Roblox-style **twist thrillers**, **95–110 s** (Shorts allow up to 3 min;
  TikTok Creator Rewards pays over 1 minute). Since 2026-12-24 the owner wants the style of the reference Short
  "The Twins" (butter blox, 155K likes): a creepy town rule with a deadline, told first person, with a twist and an
  ending that loops into the hook. See `jobs/ex02_forgotten/` for the worked example (script, plan, style, music). They're made with **Town Story Engine** (github.com/CocajolaOffical/town-story-engine, MIT),
  pinned to the commit in `tse/ENGINE_SHA`. Real Roblox catalogue clothing, spring animation, a cut every 1–2 s,
  one-word captions, music and foley are all automatic.
- **Narrator:** first person, **"I" = Leo** (cast `red`). Recurring friends: Mia (`mia`), Jax (`jax`). Give each video
  its own premise and at most 4 named characters.
- **Voice:** ElevenLabs **"Adam - Dominant, Firm"** (voice id `pNInz6obpgDQGcFmaJgB`, the engine's ElevenLabs
  provider, model eleven_multilingual_v2, speed 1.1), then **pitched up 1.6x with the formants kept**
  (`"pitch_ratio": 1.6, "formant": "preserved"`). That lands on the reference narrator's pitch (~175 Hz) while keeping
  a natural voice (owner chose Adam on 2026-12-14; matched to the reference voice on 2026-12-24). It runs on GitHub (step 2) with the repo secret `ELEVENLABS_API_KEY`.
  Never print or commit the key. If ElevenLabs fails (no key, out of credits, blocked), the voice job stops rather
  than quietly switching voices. Then re-run step 2 once with the fallback voice.json below, finish the video, and
  say in the summary that ElevenLabs failed and why (from `voice_done.json` or the ci-logs log).
- **Look and sound (automatic):** flat classic Roblox faces (`tse/faces_rbx`, put into the engine by
  `tse/apply_faces.py` on every render), a dark music bed (`tse/make_music.py`, step 1f), a church bell sound
  (`"sfx": [["bell", "w0", 0.9]]`, from `tse/sfx/`).
- **Audience:** NOT made for kids (YouTube setting), but everything is kid-safe. Creepy, never gory: people get
  forgotten, swapped, locked out, turned to stone; nobody is hurt on screen and no blood. No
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
- `~/bv/jobs/ex02_forgotten/`: a full ~100 s twist-thriller (plan.json, style.json, make_plan.py) that passed every check

## 1. Idea + script (read this whole section; it's where views are won or lost)

### 1a. Learn from the numbers first (about 3 minutes)

Call Metricool `getAnalyticsDataByMetrics` (brandId `8340054`, from the first Leo's Town day 2026-11-30 to today)
with TikTok metrics `["TKPO01","TKPO05","TKPO07","TKPO08","TKPO10","TKPO13","TKPO15"]`. YouTube
`["YTVP01","YTVP17","YTVP06","YTVP08"]` too, when it returns numbers. Ignore videos under 3 days old because they're
still growing. Rewrite the **Performance** section at the top of `episodes.md`: the top 3 and bottom 3 videos by views,
each with one line on why (premise, cost, twist, story shape), plus anything new you notice. **Copy what the
top 3 have in common; avoid what the bottom 3 share.** **Ride a hit:** if any video from the last 7 days has at least 2x
the median views of all Leo's Town videos, today's video is its **Part 2** (same rule, same cast, shape E2, title
"... (Part 2)", first line a one-sentence recap). Do at most one Part 2 per hit; a Part 3 only if Part 2 also hits. As of 2026-12-18 the lesson was:
- **Winners (old comedy format):** an everyday kid moment plus a visible, funny body change (pigeon 1,098 views,
  bug 903, floating 664). The comedy format stalled around 1k, so the owner switched to twist thrillers on 2026-12-24;
  compare the new videos against each other, not against the comedy ones.
- **Losers:** abstract or invisible consequences (falling asleep 277, following someone in a line 282, vanishing 429),
  plus the same story shape every day.

### 1b. Pick the premise (score it before writing)

Brainstorm 20 creepy town rules, then **score the top 5 out of 10** and only write one that scores 8+:
- **+3 a rule with a deadline and a cost:** something happens to someone at a set time unless they do something
  ("every night at 3 AM, somebody gets forgotten"; "on your 13th birthday, your reflection gets one day to replace you").
  The cost is creepy, not violent: forgotten, swapped, replaced, locked in, turned to stone, frozen, erased from photos.
- **+3 a twist hiding in the rules:** a hidden or misread rule that flips the ending (ex02: rule four, "every name given
  back is a name taken"). The viewer should want to rewatch to catch it.
- **+2 "what would I do?":** viewers instantly plan their own trick and want to argue it in the comments.
- **+2 animatable today** with existing sets, props, verbs and looks (STORY_PIPELINE). Don't build new sets in a
  scheduled run.

Don't repeat a premise or a twist used before (check the Leo's Town table).

### 1c. Story shape (the reference's structure, in this order)

1. **Hook, 0–4 s:** "In this town, <the rule and its cost>." then a 2–3 word punch ("Not killed. Forgotten.").
2. **The rules, 4–15 s:** where they're written, then 3 numbered rules, each shown on a sign.
3. **The catch, one line:** why the rules are harder than they sound.
4. **How the town copes, 15–30 s:** 3 named townspeople and their oddly specific tricks, one line each.
5. **The personal stake, 30–50 s:** it happens to Leo's family or friend. Small, eerie clues (an extra plate, an
   empty desk, a jacket that fits nobody).
6. **The deadline, 50–70 s:** a clock time on screen, Leo searching, a discovery.
7. **The reversal, 70–90 s:** Leo wins, then the hidden rule flips it (planted in step 2 or 4 so it feels fair).
8. **The loop, last 5 s:** an unsettling final image, then the last line repeats the hook line word for word so the
   replay is seamless. A line that invites comments fits here (ex02: "So if you're watching this, say it.").
Rotate who the stake is about (a sibling, a parent, Mia, Jax, Leo himself) and the cost; never two days the same.

### 1d. Script rules

- **First person, Leo telling it**, past tense, calm and matter-of-fact. Creepy comes from the details, not from
  shouting. Short sentences. Fragments are fine ("Pink backpack. My eyes.").
- **Specific details** beat general ones: names (Mrs. Pike, the Brooks brothers), times (2:58), counts (four plates).
- **Write numbers so the voice reads them right:** "3 AM", "two fifty-eight". No "a.m." (it breaks the timings).
- **Every line must be stageable** (sets, props, verbs, signs) or carry a `not_shown` waiver in plan.json.
- **Aim for 380–420 words** (the voice step fits it to ~100 s).

### 1e. Title and caption (decide them now, while the idea is fresh)

- **Title:** 3–6 words that tease the rule or the twist, with one CAPS word and no "Don't ___" template.
  Use at most one "Don't" title in any 5 days. Good: "My Brother Turned Into a PIGEON", "Why We Can't Say BORED",
  "The Whole School Became BALLOONS". Then add ` #roblox #shorts`.
- **Caption (TikTok and the post text):** the first sentence of the script, then a question that gets comments
  ("What would your trick be? 👇" / "Would you have said the name?"), then
  `#roblox #robloxstory #inthistown #leostown`.

### 1f. Files

Folder name: `r<NNN>_<slug>` (lowercase, underscores, next number). Write `jobs/<name>/script.txt` (one paragraph)
and `jobs/<name>/plan.json` (one beat per sentence or short group; beat texts joined with spaces must equal the
script). In plan.json, **beat 1's first shot must be a medium shot of the threat happening**, not a wide one.
Also write `jobs/<name>/style.json`: `{"hook_text": "<the rule in 4-9 words, CAPS, e.g. EVERY NIGHT AT 3 AM, SOMEBODY GETS FORGOTTEN>",
"punch": ["<6-12 key words to show in yellow: the threat, names, numbers, the twist word>"], "music_db": 13}`.
Then make the music bed (a new seed each video, e.g. the episode number, so tracks differ):
`python3 tse/make_music.py jobs/$N/audio/music.wav 120 --seed <NNN>` (use `--no-tick` if a clock tick doesn't fit). The render's
final pass (`tse/post_style.py`) shows hook_text as a big yellow headline at the top while the first sentence is
spoken, and draws the one-word captions bigger with those words in yellow.

## 2. Voice on GitHub (staging needs its word timings) (about 2 minutes)

```bash
N=r<NNN>_<slug>; cd ~/bv
echo '{"provider": "elevenlabs", "voice": "pNInz6obpgDQGcFmaJgB", "speed": 1.1, "pitch_ratio": 1.6, "formant": "preserved"}' > jobs/$N/voice.json
# fallback ONLY if the ElevenLabs job failed: {"provider": "edge", "voice": "en-US-AndrewNeural", "speed": 1.1, "pitch_ratio": 1.3, "formant": "preserved"}
git add jobs/$N && git commit -qm "Voice job $N" && git pull -q --rebase && git push -q
S=$(git rev-parse HEAD)
# poll (Actions API is blocked here, but check-runs works):
gh api repos/th3nu8/brokeville-videos/commits/$S/check-runs --jq '.check_runs[] | [.name,.status,.conclusion] | @tsv'
git pull -q --rebase; cat jobs/$N/voice_done.json      # "provider" must be "elevenlabs" (or "edge" only for the fallback), "pitch_ratio" 1.6
# if the voice job failed: git fetch -q origin ci-logs:refs/remotes/origin/ci-logs; git show origin/ci-logs:logs/<sha7>/voice-$N.log | tail -40
```

The workflow `.github/workflows/roblox-voice.yml` runs the engine's `audio_tools/make_voice.py` and commits
`jobs/$N/audio/vo_raw.mp3`. Then tighten and time it here:

```bash
D=~/tse/bounce/clips/$N; mkdir -p $D/audio; cp ~/bv/jobs/$N/{script.txt,plan.json,style.json} $D/; cp ~/bv/jobs/$N/audio/vo_raw.* ~/bv/jobs/$N/audio/music.wav $D/audio/
python3 ~/bv/tse/apply_faces.py ~/tse          # the flat classic faces + bell sound, so previews match the final
python3 - <<EOF
import re; s=open('$HOME/tse/make_video.py').read(); open('$D/story.py','w').write(re.search(r"STUB = '''(.*?)'''", s, re.S).group(1))
EOF
cd ~/tse && python3 make_video.py voice $N --target 100
```

It prints `raw … tidy … final 100.0s`. If `speed` is over 1.25, cut words; if `tidy` is under 92 s, add a line. After a
script change, re-record: update `script.txt` and `plan.json`, delete `jobs/$N/audio/vo_raw.*`, change any byte in
`voice.json`, and push again.

## 3. Stage, check, preview

**Animation rules (from what top "In this town" channels do; follow them when you write plan.json):**
- **Hero readable within 1.5 s:** beat 1 shows the threat happening (someone vanishing, the clock striking, Leo
  running) in a medium shot with a big push-in (`"move": "push", "amount": 0.45`). Never open on scenery.
- **Moody light is the default:** most beats at `"look": "night"` or `"dusk"`, bedrooms at night `"look": "hall_night"`.
  Daytime only for the "how the town copes" montage and normal-life contrast. Never `"look": "interior"` on
  `dining_room` (it blows out to white); leave the dining room on its own look.
- **Signs carry the rules and clues** (`"signs"`): short text only, about `chars x size <= 9` (e.g. "1. THE BELL"
  size 0.6, "MIA CARTER" size 0.5). Put them above and behind the actors (`"pos": [0, -7, 9.6]`), not over a
  close-up's head, or they get cut off.
- **Close-ups for faces:** the flat classic faces only read in close and medium shots. Use them for every reaction.
- **Cut every 1.5–2.5 s and vary the angle every cut:** wide, then medium, then close, from different `az`. About 70%
  of shots are wide or medium (the story must read on mute); save close-ups for shock, reactions and the payoff.
- **No empty "toy town":** other people (named cast, `life` extras or `followers` crowds) are in about half the shots.
  Every outdoor beat gets at least `"life": [2, 1]` unless the check says CLIP.
- **2–3 locations per video, not 6.** Fewer, richer places read better than a tour of every set.
- **Mood through light:** at least one beat changes the look for the turn of the story: a `"look": "night"` beat for a
  spooky or desperate moment, or sunset for the ending.
- **Faces and framing:** the speaker's face is visible in every shot (no backs; `check` flags BACK). Keep heads inside
  the frame and the subject centered, since phones crop the sides.
- **The threat gets its own beats:** every time the rule strikes (someone vanishes, the bell rings), give it a beat with
  `vanish`/`show`, an `sfx` (bell, sparkle) and a shock face on someone watching.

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

## 4. Render on GitHub (about 70–95 minutes for ~100 s)

```bash
cd ~/bv && cp $D/plan.json $D/timings.json jobs/$N/ && cp $D/audio/vo.wav jobs/$N/audio/   # music.wav and style.json are already in jobs/$N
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
ffprobe -v error -show_entries stream=width,height -show_entries format=duration -of compact videos/$N.mp4   # 1080x1920, 95–110 s, has audio
```

Read `jobs/$N/sheet_*.jpg` and extract 8–10 frames across the video. Look at them. Never post a broken video, one
under 90 s or over 120 s, or one with a frozen or black stretch.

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
