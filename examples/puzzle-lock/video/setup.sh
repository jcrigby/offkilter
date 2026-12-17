#!/usr/bin/env bash
# Installs what the Worm Algebra film needs, each in its own Python
# environment under $FILM_TOOLS (default ~/.cache/worm-film), at the
# versions the committed film was made with:
#
#   tts/      Piper 1.9.1, and the voice de_DE-thorsten-high in voices/
#   blender/  bpy 5.3.1 (Blender as a Python module; needs Python 3.13) and numpy
#   flat/     Playwright 1.66.0 and its Chromium
#   fonts/    Noto Sans Cham (SIL Open Font License), for the worm's
#             symbol in shot 34; flat.py embeds it
#
# ffmpeg comes from the system (apt install ffmpeg). It prints the
# environment variables the film's scripts read when it is done.
set -euo pipefail
TOOLS="${FILM_TOOLS:-$HOME/.cache/worm-film}"
PY="${PYTHON:-python3.13}"
mkdir -p "$TOOLS"

step() { echo; echo "== $*"; }

step "Piper, and the German voice that reads the English"
[ -x "$TOOLS/tts/bin/python" ] || "$PY" -m venv "$TOOLS/tts"
"$TOOLS/tts/bin/pip" install -q "piper-tts==1.9.1"
mkdir -p "$TOOLS/voices"
[ -f "$TOOLS/voices/de_DE-thorsten-high.onnx" ] || \
    "$TOOLS/tts/bin/python" -m piper.download_voices de_DE-thorsten-high --download-dir "$TOOLS/voices"

step "Blender as a Python module"
[ -x "$TOOLS/blender/bin/python" ] || "$PY" -m venv "$TOOLS/blender"
"$TOOLS/blender/bin/pip" install -q "bpy==5.3.1" numpy

step "Playwright, for the flat drawings"
[ -x "$TOOLS/flat/bin/python" ] || "$PY" -m venv "$TOOLS/flat"
"$TOOLS/flat/bin/pip" install -q "playwright==1.66.0"
if [ -z "${PW_CHROMIUM:-}" ]; then
    "$TOOLS/flat/bin/python" -m playwright install chromium
fi

step "Noto Sans Cham, for the worm's symbol"
mkdir -p "$TOOLS/fonts"
[ -f "$TOOLS/fonts/NotoSansCham-Regular.ttf" ] || curl -sSfL -o "$TOOLS/fonts/NotoSansCham-Regular.ttf" \
    https://raw.githubusercontent.com/notofonts/notofonts.github.io/main/fonts/NotoSansCham/hinted/ttf/NotoSansCham-Regular.ttf

command -v ffmpeg >/dev/null || echo "!! ffmpeg is not installed: apt install ffmpeg"

step "Done. The scripts read:"
echo "export FILM_TOOLS=$TOOLS"
echo "export PIPER_VOICES=$TOOLS/voices"
