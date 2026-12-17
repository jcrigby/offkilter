#!/usr/bin/env bash
# Installs what the dome router's film needs, each in its own Python
# environment under $FILM_TOOLS (default ~/.cache/dome-film), at the
# versions it was made with:
#
#   tts/      Piper 1.9.1, and the voice de_DE-thorsten-high in voices/
#   blender/  bpy 5.3.1 (Blender as a Python module; needs Python 3.13) and numpy
#
# The flat shots use Node's Playwright and its Chromium (set
# PW_CHROMIUM to use another); ffmpeg comes from the system.
set -euo pipefail
TOOLS="${FILM_TOOLS:-$HOME/.cache/dome-film}"
PY="${PYTHON:-python3.13}"
mkdir -p "$TOOLS"
[ -x "$TOOLS/tts/bin/python" ] || "$PY" -m venv "$TOOLS/tts"
"$TOOLS/tts/bin/pip" install -q "piper-tts==1.9.1"
mkdir -p "$TOOLS/voices"
[ -f "$TOOLS/voices/de_DE-thorsten-high.onnx" ] || \
    "$TOOLS/tts/bin/python" -m piper.download_voices de_DE-thorsten-high --download-dir "$TOOLS/voices"
[ -x "$TOOLS/blender/bin/python" ] || "$PY" -m venv "$TOOLS/blender"
"$TOOLS/blender/bin/pip" install -q "bpy==5.3.1" numpy
command -v ffmpeg >/dev/null || echo "!! ffmpeg is not installed: apt install ffmpeg"
echo "export FILM_TOOLS=$TOOLS"
echo "export PIPER_VOICES=$TOOLS/voices PIPER_PYTHON=$TOOLS/tts/bin/python"
