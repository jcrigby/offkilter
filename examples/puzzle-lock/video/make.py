"""Speak the narration, then cut the film from the rendered frames.

    python3 examples/puzzle-lock/video/make.py speak     # narration/NN.flac, or narration.txt spoken -> out/narr/NN.wav, out/narration.json
    python3 examples/puzzle-lock/video/make.py cut [shots]  # frames + wavs -> out/clips/NN.mp4 -> out/worm-algebra.mp4

Speaking needs Piper (`pip install piper-tts`) and the voice
`de_DE-thorsten-high` in `$PIPER_VOICES` (README.md has how, and why
a German voice); cutting needs ffmpeg. The
frames come from `scene.py` (Blender) and `flat.py` (Playwright), which
read `out/narration.json` for each shot's length: speak first, render,
then cut. A shot's frames may be at any frame rate; the film is 24.

Captions are burnt in here, so a frame set is reusable when the words
change: the theorem names on the mechanism shots, and the inchworm's
move counter, which follows the same schedule as `scene.inchworm`.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
NARR = os.path.join(OUT, "narr")
TAKES = os.path.join(HERE, "narration")       # the committed takes, lossless: Piper does not say a line the same way twice
FRAMES = os.path.join(OUT, "frames")
CLIPS = os.path.join(OUT, "clips")
VOICE = "de_DE-thorsten-high"
LENGTH_SCALE = 1.12       # a little slower than the voice's default
SENTENCE_SILENCE = 0.45
BEAT = 0.8                # seconds of picture after the words (scene.py and flat.py agree)
FPS = 24
SIZE = (1280, 720)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"

# Captions: shot -> text, shown from `after` seconds in, at the foot.
CAPTIONS = {
    8: "IT TAKES TWO",
    11: "THEOREM 3 · NO REGRETS",
    12: "THEOREM 6 · THE INCHWORM",
    16: "LEMMA · ONE THREAD, ONE RATE",
    17: "THREE HANDS",
    18: "THEOREM 5 · THE PITCH CONGRUENCE",
}


def shots():
    """The narration, one paragraph a shot, numbered from 1."""
    text = open(os.path.join(HERE, "narration.txt")).read()
    paras = [p.strip().replace("\n", " ") for p in text.split("\n\n") if p.strip()]
    return {i + 1: p for i, p in enumerate(paras)}


def speak():
    os.makedirs(NARR, exist_ok=True)
    voices = os.environ.get("PIPER_VOICES", os.path.expanduser("~/.local/share/piper"))
    seconds = {}
    for n, words in shots().items():
        wav = os.path.join(NARR, f"{n:02d}.wav")
        take = os.path.join(TAKES, f"{n:02d}.flac")
        if not os.path.exists(wav) and os.path.exists(take):
            subprocess.run(["ffmpeg", "-v", "error", "-i", take, wav], check=True)
        elif not os.path.exists(wav):
            subprocess.run([sys.executable, "-m", "piper", "--model", os.path.join(voices, VOICE + ".onnx"),
                            "--length-scale", str(LENGTH_SCALE), "--sentence-silence", str(SENTENCE_SILENCE),
                            "--output-file", wav], input=words.encode(), check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-c:a", "flac", "-compression_level", "12", take], check=True)
        seconds[str(n)] = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                         "-of", "csv=p=0", wav]).strip())
        print(f"shot {n:2d}: {seconds[str(n)]:5.1f}s  {words[:60]}")
    json.dump({"voice": VOICE, "length_scale": LENGTH_SCALE, "seconds": seconds}, open(os.path.join(OUT, "narration.json"), "w"), indent=1)
    print(f"total {sum(seconds.values()) + BEAT * len(seconds):.0f}s with the beats")


def durations():
    d = json.load(open(os.path.join(OUT, "narration.json")))["seconds"]
    return {int(k): v + BEAT for k, v in d.items()}


def drawtext(text, y, size=30, alpha=1.0, enable=None, colour="white", shadow=True):
    esc = text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")
    f = f"drawtext=fontfile={SERIF}:text='{esc}':fontsize={size}:fontcolor={colour}@{alpha}:x=(w-text_w)/2:y={y}"
    if shadow:
        f += ":box=1:boxcolor=black@0.4:boxborderw=14"
    if enable:
        f += f":enable='{enable}'"
    return f


def counter(shot, T):
    """The inchworm's move counter, as `scene.inchworm` schedules it:
    shot 12 is 3 cycles (6 moves) after a 0.8 s hold, shot 13 is 40
    cycles (80 moves) with a second to spare at the end."""
    if shot == 12:
        hold, moves, span = 0.8, 6, T - BEAT - 0.8
    elif shot == 13:
        hold, moves, span = 0.0, 80, T - BEAT - 1.0
    else:
        return None
    step = span / moves
    expr = f"%{{eif\\:clip(floor((t-{hold})/{step:.5f}),0,{moves})\\:d}}"
    return (f"drawtext=fontfile={SERIF}:text='{expr}':fontsize=72:fontcolor=white@0.92:x=w-text_w-60:y=48"
            f":shadowcolor=black@0.55:shadowx=2:shadowy=2:enable='gte(t,{hold + 0.05})'")


def cut(only=()):
    os.makedirs(CLIPS, exist_ok=True)
    d = durations()
    clips = []
    for shot in sorted(d):
        if only and shot not in only:
            continue
        T = d[shot]
        folder = os.path.join(FRAMES, f"{shot:02d}")
        frames = sorted(f for f in os.listdir(folder) if f[0].isdigit()) if os.path.isdir(folder) else []
        if not frames:
            print(f"shot {shot:2d}: no frames, skipped")
            continue
        fps = round(len(frames) / T)
        filters = [f"scale={SIZE[0]}:{SIZE[1]}:flags=lanczos", f"fps={FPS}"]
        if shot in CAPTIONS:
            filters.append(drawtext(CAPTIONS[shot], SIZE[1] - 72, 28, 0.9, enable="gte(t,0.6)"))
        c = counter(shot, T)
        if c:
            filters.append(c)
        filters.append("format=yuv420p")
        clip = os.path.join(CLIPS, f"{shot:02d}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
                        "-framerate", str(fps), "-i", os.path.join(folder, "%05d.png"),
                        "-i", os.path.join(NARR, f"{shot:02d}.wav"),
                        "-filter_complex", f"[0:v]{','.join(filters)}[v];[1:a]apad,atrim=0:{T:.3f},asetpts=PTS-STARTPTS[a]",
                        "-map", "[v]", "-map", "[a]", "-t", f"{T:.3f}",
                        "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-r", str(FPS),
                        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", clip], check=True)
        clips.append(clip)
        print(f"shot {shot:2d}: {len(frames)} frames at {fps} fps, {T:.1f}s")
    lst = os.path.join(CLIPS, "list.txt")
    with open(lst, "w") as f:
        for c in clips:
            f.write(f"file '{c}'\n")
    film = os.path.join(OUT, "worm-algebra.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", "-movflags", "+faststart", film], check=True)
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", film]))
    print(f"{film}: {len(clips)} shots, {total:.0f}s")


if __name__ == "__main__":
    if sys.argv[1] == "speak":
        speak()
    else:
        cut(tuple(int(a) for a in sys.argv[2:]))
