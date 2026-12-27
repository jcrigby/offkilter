"""Speak the narration, then cut the film from the rendered frames.

    python3 examples/puzzle-lock/video/make.py speak     # narration/NN.flac, or narration.txt spoken -> out/narr/NN.wav, out/narration.json
    python3 examples/puzzle-lock/video/make.py cut [shots]  # frames + wavs -> out/clips/NN.mp4 -> out/worm-algebra.mp4
    python3 examples/puzzle-lock/video/make.py subs         # out/worm-algebra.en.srt, and the film with them burnt in

The notation of the paper's §0 is laid over the shots as each idea is
named: `notation.py` says which symbols and when, `flat.py chips`
draws them, and `cut` puts them top left.

Subtitles are the narration, a sentence at a time, timed by the
pauses Piper leaves between sentences in each take; `cut` writes them
too and puts them in the film as a track a player can switch on.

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
import re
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
    35: "CORRESPONDENCE",
    37: "THEOREM 9 · LEVEL PLUNGERS",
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


def sentences(words):
    """A line's sentences, and any too long for two lines of subtitle
    halved at the comma nearest the middle."""
    out = []
    for x in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", words):
        if len(x) > 100:
            commas = [m.end() for m in re.finditer(r",\s", x)]
            if commas:
                i = min(commas, key=lambda c: abs(c - len(x) / 2))
                out += [x[:i].strip(), x[i:].strip()]
                continue
        out.append(x)
    return out


def pauses(wav):
    """The silences inside a take: (start, end) in seconds."""
    log = subprocess.run(["ffmpeg", "-i", wav, "-af", "silencedetect=n=-35dB:d=0.3", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(v) for v in re.findall(r"silence_start: ([0-9.]+)", log)]
    ends = [float(v) for v in re.findall(r"silence_end: ([0-9.]+)", log)]
    return list(zip(starts, ends))


def cues():
    """(start, end, text) for the whole film. A sentence runs from the
    end of the pause before it to the start of the pause after it; a
    sentence halved at a comma, or a take whose pauses do not match its
    sentences, is shared out by letters."""
    d, said, t0, out = durations(), json.load(open(os.path.join(OUT, "narration.json")))["seconds"], 0.0, []
    for n, words in shots().items():
        spoken = said[str(n)]
        whole = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", words)
        gaps = sorted(sorted(pauses(os.path.join(NARR, f"{n:02d}.wav")), key=lambda g: g[0] - g[1])[:len(whole) - 1])
        if len(gaps) != len(whole) - 1:
            print(f"shot {n:2d}: {len(gaps)} pauses for {len(whole)} sentences, timed by letters")
            gaps = []
        spans, a = [], 0.0
        for g in gaps:
            spans.append((a, g[0]))
            a = g[1]
        spans.append((a, spoken))
        if not gaps:
            total, a, spans = sum(len(x) for x in whole), 0.0, []
            for x in whole:
                spans.append((a, a + spoken * len(x) / total))
                a = spans[-1][1]
        for x, (a, b) in zip(whole, spans):
            halves = sentences(x)
            total = sum(len(h) for h in halves)
            for h in halves:
                e = a + (b - a) * len(h) / total
                out.append((t0 + a, t0 + e + (0.25 if h == halves[-1] else 0.0), h, n))
                a = e
        t0 += d[n]
    return out


def srt_time(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt():
    path = os.path.join(OUT, "worm-algebra.en.srt")
    with open(path, "w") as f:
        for i, (a, b, text, _) in enumerate(cues(), 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{text}\n\n")
    return path


def ass_time(t):
    cs = round(t * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def burn():
    """The film with the subtitles burnt in, white on a dark band at the
    foot, lifted clear of the captions on the shots that have them."""
    ass = os.path.join(OUT, "worm-algebra.en.ass")
    with open(ass, "w") as f:
        f.write(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {SIZE[0]}\nPlayResY: {SIZE[1]}\nWrapStyle: 0\n\n"
                "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, "
                "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"
                "Style: Foot,DejaVu Sans,30,&H00FFFFFF,&H80000000,&H80000000,0,0,3,8,0,2,140,140,30\n"
                "Style: Lifted,DejaVu Sans,30,&H00FFFFFF,&H80000000,&H80000000,0,0,3,8,0,2,140,140,118\n\n"
                "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
        for a, b, text, n in cues():
            style = "Lifted" if n in CAPTIONS else "Foot"
            f.write(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{style},,0,0,0,,{text}\n")
    film, out = os.path.join(OUT, "worm-algebra.mp4"), os.path.join(OUT, "worm-algebra.subtitled.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", film, "-map", "0:v", "-map", "0:a",
                    "-vf", f"subtitles={ass}", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                    "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    print(f"{out}: subtitles burnt in")


def notation_overlay(shot, T, filters):
    """The shot's video chain, with the notation labels of `notation.py`
    (drawn by `flat.py chips`) laid over it top left, one under another,
    each fading in with the sentence that names its idea."""
    from notation import NOTATION, PLACE
    labels = NOTATION.get(shot, [])
    chips = [os.path.join(OUT, "chips", f"{shot:02d}_{i}.png") for i in range(len(labels))]
    if not labels or not all(os.path.exists(c) for c in chips):
        if labels:
            print(f"shot {shot:2d}: no notation labels; run flat.py chips")
        return f"[0:v]{filters},format=yuv420p[v]", []
    starts = sentence_starts()[shot]
    x, y, way = PLACE.get(shot, (28, 24, "down"))
    extra, chain = [], [f"[0:v]{filters}[b0]"]
    for i, ((cue, _, _), chip) in enumerate(zip(labels, chips)):
        t0 = starts[cue] + 0.15
        extra += ["-loop", "1", "-framerate", str(FPS), "-t", f"{T:.3f}", "-i", chip]
        chain.append(f"[{i + 2}:v]format=rgba,fade=in:st={t0:.2f}:d=0.45:alpha=1[c{i}]")
        chain.append(f"[b{i}][c{i}]overlay={x}:{y}:enable='gte(t,{t0:.2f})'[b{i + 1}]")
        if way == "down":
            y += 58
        else:
            with open(chip, "rb") as f:
                x += int.from_bytes(f.read(24)[16:20], "big") + 16      # the PNG's width, from its header
    chain.append(f"[b{len(labels)}]format=yuv420p[v]")
    return ";".join(chain), extra


def sentence_starts():
    """Each shot's subtitle cues, as seconds from the start of the shot."""
    d, t0, at = durations(), 0.0, {}
    for n in sorted(d):
        at[n] = t0
        t0 += d[n]
    starts = {}
    for a, _, _, n in cues():
        starts.setdefault(n, []).append(a - at[n])
    return starts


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
        chain, extra = notation_overlay(shot, T, ",".join(filters))
        clip = os.path.join(CLIPS, f"{shot:02d}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
                        "-framerate", str(fps), "-i", os.path.join(folder, "%05d.png"),
                        "-i", os.path.join(NARR, f"{shot:02d}.wav"), *extra,
                        "-filter_complex", f"{chain};[1:a]apad,atrim=0:{T:.3f},asetpts=PTS-STARTPTS[a]",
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
    srt = write_srt()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", srt,
                    "-map", "0", "-map", "1", "-c", "copy", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
                    "-movflags", "+faststart", film], check=True)
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", film]))
    print(f"{film}: {len(clips)} shots, {total:.0f}s")


if __name__ == "__main__":
    if sys.argv[1] == "speak":
        speak()
    elif sys.argv[1] == "subs":
        print(write_srt())
        burn()
    else:
        cut(tuple(int(a) for a in sys.argv[2:]))
