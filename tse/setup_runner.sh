#!/usr/bin/env bash
# Prepare a GitHub runner: GL/EGL libs for Blender's EEVEE (software), ffmpeg, Python packages, pinned engine checkout.
set -euo pipefail
retry() { for k in 1 2 3 4; do "$@" && return 0; echo "retry $k: $*"; sleep $((k * 10)); done; echo "::error title=setup failed::$*"; return 1; }
# packages.microsoft.com sometimes answers 403 on hosted runners and fails `apt-get update`; we only need Ubuntu's own
# packages, so drop the Microsoft apt sources first (2026-12-15: two render shards lost to this).
for f in $(grep -ls packages.microsoft.com /etc/apt/sources.list.d/* 2>/dev/null || true); do sudo rm -f "$f"; done
if [ -z "${VOICE_ONLY:-}" ]; then
retry sudo apt-get update -qq
retry sudo apt-get install -y -qq --no-install-recommends ffmpeg libegl1 libegl-mesa0 libgl1 libgl1-mesa-dri libglx-mesa0 \
  libgbm1 libvulkan1 mesa-vulkan-drivers libxkbcommon0 libsm6 libxi6 libxrender1 libxxf86vm1 libxfixes3 >/dev/null
retry pip install -q "bpy==$(cat tse/BPY)" numpy scipy pillow opencv-python-headless soundfile
else
retry pip install -q edge-tts numpy scipy soundfile kokoro-onnx
command -v ffmpeg >/dev/null || { retry sudo apt-get update -qq; retry sudo apt-get install -y -qq --no-install-recommends ffmpeg >/dev/null; }
fi
SHA=$(cat tse/ENGINE_SHA)
if [ ! -d engine/.git ]; then
  git init -q engine && git -C engine remote add origin https://github.com/CocajolaOffical/town-story-engine.git
fi
retry git -C engine fetch -q --depth 1 origin "$SHA"; git -C engine checkout -q FETCH_HEAD
python - <<PY
import json
json.dump({"voice": {"provider": "kokoro", "speed": 1.1, "kokoro_voice": "am_puck"},
           "blender": "$GITHUB_WORKSPACE/tse/bin/blender", "render_jobs": 1}, open("engine/settings.json", "w"), indent=1)
PY
chmod +x tse/bin/blender
