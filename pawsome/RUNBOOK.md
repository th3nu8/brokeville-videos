# Pawsome Ranks: daily runbook

One YouTube Short a day on the owner's channel **Pawsome Ranks** (Metricool brand `8340054`, YouTube only, no
TikTok). Format: **"Ranking The Best <animal thing>"**: 5 real animal clips counted down from 5 to 1, a short
**Adam** voice line on every clip, word-by-word captions, a big 1-5 list on the left that fills in with a short
label. No scores ("8/10") anywhere. About **40-55 s** long (research: longer Shorts break out more often within a
channel, but a ranking has to stay punchy; 5 clips of ~8-10 s each).

The look copies the owner's own Pawsome Ranks video ("Ranking The Best Dogs Stealing Food") and the Rank_Wolf
Short he picked ("Ranking The Best Aura Crowd Moments"). `pawsome/render.py` draws it; you only choose and write.

## Where things run

- **The owner's server (silver-sheep)**, through the *Server files* connector (`run_command`, `read_file`,
  `write_file`): searching, downloading and cutting clips, writing `plan.json`, pushing the job. The tool is
  `/yt-vids/pawsome/rank` (source: `pawsome/server_tool.py`), working in a sparse clone at `/yt-vids/pawsome/repo`.
  Commands stop after 90 s, so downloads run in the background (`get`, then `status`).
  Don't touch anything else on that server. Never use `/yt-vids/animal_clips.py` or `/yt-vids/animal-vids`: those
  are the owner's grandma clips.
- **GitHub Actions** ("Pawsome render", `.github/workflows/pawsome.yml`): when the job's `plan.json` is pushed it
  records the voice lines (ElevenLabs Adam, key in the repo secret `ELEVENLABS_API_KEY`; never print it), renders,
  and commits `videos/pawsome/<name>.mp4`, `sheet.jpg`, `result.json` and `description.txt`. About 3-5 minutes.
- **Metricool** posts it to YouTube from the public raw URL.

## Copyright: only Creative Commons clips

Every clip must be **Creative Commons Attribution (CC BY)** on YouTube, and every video credits its clips in the
description (`description.txt`, written by the renderer). `rank search` only lists CC clips and `rank get` refuses
anything else. Even so, skip "CC" uploads that are obviously other people's footage: compilations, reuploads with
another channel's watermark, "funny fails 2017" mixes, TV clips. Prefer the people who filmed it: pet owners,
zoos, sanctuaries, slow-motion hobbyists.

## Steps

### 1. Pick today's topic

Read `pawsome/episodes.md` (topics already done) and, if available, Metricool's YouTube numbers for the last
videos. Pick a **specific, funny or impressive theme** with a clear "best" order, e.g. Cat Jumps, Dogs Stealing
Food, Animals Being Dramatic, Goat Screams, Dogs Seeing Snow, Parrots Talking, Animals Getting Zoomies, Ducklings
Following Mom, Dog Reactions To Magic, Cats vs Cucumbers (only if not cruel). Don't repeat a topic from the last
14 days. If one topic clearly beat the channel's median views, do a variant of it ("... Part 2" or a sister topic).

### 2. Find clips

```
/yt-vids/pawsome/rank search "cat jump fail" "cat jumping slow motion" "kitten jumping" --limit 10 --max-seconds 300
```
4-6 specific searches. Pick ~8 promising candidates from the original filmers; `rank info ID ...` (6 per call) if a
title leaves doubt. Then `rank get ID ID ...` and `rank status` until FINISHED (about 10 s a clip).

### 3. Look at every candidate

`rank sheet ID` prints a 4x4 contact sheet (16 frames across the clip; `--from S --to S` to zoom into a part)
as base64. Run it with `_save_result_to_file: true`, then decode and look with the Read tool:

```bash
python3 - <<'EOF' /path/the/connector/gave.txt /tmp/sheet.jpg
import sys, base64, re
s = open(sys.argv[1]).read()
m = re.search(r"BASE64_JPEG_START\s+([A-Za-z0-9+/=\s]+?)\s+BASE64_JPEG_END", s)
open(sys.argv[2], "wb").write(base64.b64decode(re.sub(r"\s", "", m.group(1))))
EOF
```
One sheet per call (the connector cuts output at ~60 KB). Reject: animated/CGI/AI clips, watermarked reuploads,
branded intros, very dark footage, an animal that's tiny or off to one side the whole time, anything with an
animal hurt, scared or in danger. Keep the 5 best and **order them**: #1 must be the most impressive/funniest.

For each kept clip note the best 10-12 s (where the action is) and **`cx`**, where the animal is across the frame
(0 = left edge, 0.5 = middle, 1 = right). The renderer crops the clip to the tall screen around `cx`, keeping only
about a third of a wide clip, so `cx` must follow the action. Prefer clips where the animal stays in one area.

### 4. Cut

```
/yt-vids/pawsome/rank cut <name> 5 <ID> <start_s> 10
... one per rank, 4 3 2 1 ...
```
`<name>` = `<topic>_<NN>` in lowercase with underscores (e.g. `cat_jumps_01`). This also writes `credits.json`.

### 5. Write plan.json (on the server)

`/yt-vids/pawsome/repo/pawsome/jobs/<name>/plan.json` (format in the docstring of `pawsome/render.py`):
```json
{"top": "Ranking The Best", "topic": "Cat Jumps", "intro": "Ranking the best cat jumps.",
 "items": [
  {"rank": 5, "label": "Tiny hop", "clip": "clips/05.mp4", "cx": 0.42, "line": "Number five. Tiny legs, big dreams, zero height."},
  ...
  {"rank": 1, "label": "Legendary", "clip": "clips/01.mp4", "cx": 0.5, "line": "And number one. Slow motion makes it even better."}],
 "outro": "Which jump was your favorite?", "voice": {"id": "pNInz6obpgDQGcFmaJgB", "speed": 1.1}}
```
- **topic:** 2-4 words, Title Case. The last word shows in white, the rest in cyan.
- **label:** 1-2 words in the owner's style: "Almost", "Perfect", "Loud silence", "Legendary", "Full send". No
  scores, no emojis (the font can't draw them).
- **line:** starts "Number five." ... "And number one.", then ONE funny, specific observation about what's on
  screen, 6-12 words. Write what's actually in the clip, not a guess. These keep people watching: make each one land.
- **intro:** at most 6 words. **outro:** a comment question ("Which one was your favorite?").

### 6. Render

`/yt-vids/pawsome/rank push <name>` prints the commit sha. Poll the render from here:
`gh api repos/th3nu8/brokeville-videos/commits/<sha>/check-runs --jq '.check_runs[] | [.name,.status,.conclusion] | @tsv'`
(the Actions API is blocked from Claude's workspace; GraphQL too). On failure:
`git fetch -q origin ci-logs:refs/remotes/origin/ci-logs && git show origin/ci-logs:logs/<sha7>/pawsome-<name>.log | tail -40`.

### 7. Check the video

Clone or pull th3nu8/brokeville-videos in your workspace (or fetch the files with `gh api`), then check
`videos/pawsome/<name>.mp4`: 1080x1920, 35-60 s, has audio. Read `pawsome/jobs/<name>/sheet.jpg` and pull 8-10
frames yourself: the animal must be in frame for every clip (wrong `cx` is the usual problem: fix `cx`, push the
plan again, re-render), captions readable, list filling in. Never post a broken video.

### 8. Post (YouTube only)

`getScheduledPosts` first: if today already has a Pawsome Ranks post, don't post again.
`createScheduledPost`, blogId `8340054`, providers `[{"network": "youtube"}]` only:
- **date:** today 17:00 America/Chicago (the channel's evening viewer peak); if that's past, now + 15 min.
- **media:** `https://raw.githubusercontent.com/th3nu8/brokeville-videos/main/videos/pawsome/<name>.mp4`
  (check it answers 200 first).
- **text / description:** one line hook ("Number 1 is unreal 😂"), a comment question, then the full contents of
  `pawsome/jobs/<name>/description.txt` (the CC BY credits are required by the licence), then
  `#shorts #animals #ranking #<animal>`.
- **youtubeData:** `{"title": "Ranking The Best <Topic> 🐾" (<=100 chars), "type": "short", "privacy": "public",
  "madeForKids": false, "category": "PETS_ANIMALS", "isAiGeneratedContent": false, "tags": ["animals", "ranking", ...]}`.
  (PETS_ANIMALS is a valid Metricool category.)

### 9. Log

`/yt-vids/pawsome/rank log <name> "<title>" <metricool post id>`. Then send the owner a short summary: title,
the 5 clips (rank, label, channel), length, post time, and that you can't hear the audio.
