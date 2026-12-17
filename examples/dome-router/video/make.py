"""Speak the narration, then cut the film from the frames.

    python3 examples/dome-router/video/make.py speak       # narration/NN.flac, or narration.txt spoken -> out/narr/NN.wav, out/narration.json
    python3 examples/dome-router/video/make.py cut [shots]  # frames + wavs -> out/clips/NN.mp4 -> out/dome-router.mp4
    python3 examples/dome-router/video/make.py subs         # out/dome-router.en.srt, and the film with them burnt in

Subtitles are the narration, a sentence at a time, timed by the
pauses Piper leaves between sentences in each take; `cut` writes them
too and puts them in the film as a track a player can switch on. The
code is the Worm Algebra film's.

The same machinery as examples/puzzle-lock/video/make.py, the Worm
Algebra film's: Piper's German voice `de_DE-thorsten-high` reading
English in `$PIPER_VOICES`, a shot as long as its line and a beat,
captions burnt in by ffmpeg. A shot's frames are in out/frames/NN/,
either a sequence (an animated shot, at any frame rate) or one
still.png, which is held for the shot with a slow push in.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
NARR = os.path.join(OUT, "narr")
TAKES = os.path.join(HERE, "narration")
FRAMES = os.path.join(OUT, "frames")
CLIPS = os.path.join(OUT, "clips")
VOICE = "de_DE-thorsten-high"
LENGTH_SCALE = 1.12
SENTENCE_SILENCE = 0.45
BEAT = 0.8
FPS = 24
SIZE = (1280, 720)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"

CAPTIONS = {
    5: "THE PARALLELOGRAM",
    7: "CONCAVE · R 60",
    8: "CONVEX · R 61.5",
    10: "THEOREM · A SQUARE FITS EITHER WAY UP",
    11: "NONE · ONE · TWO",
    12: "SET · 6.54",
    13: "CHECK · 10.96",
    14: "THE STOP · 26°",
}


def shots():
    text = open(os.path.join(HERE, "narration.txt")).read()
    paras = [p.strip().replace("\n", " ") for p in text.split("\n\n") if p.strip()]
    return {i + 1: p for i, p in enumerate(paras)}


def speak():
    os.makedirs(NARR, exist_ok=True)
    os.makedirs(TAKES, exist_ok=True)
    voices = os.environ.get("PIPER_VOICES", os.path.expanduser("~/.cache/dome-film/voices"))
    piper = os.environ.get("PIPER_PYTHON", sys.executable)
    seconds = {}
    for n, words in shots().items():
        wav = os.path.join(NARR, f"{n:02d}.wav")
        take = os.path.join(TAKES, f"{n:02d}.flac")
        if not os.path.exists(wav) and os.path.exists(take):
            subprocess.run(["ffmpeg", "-v", "error", "-i", take, wav], check=True)
        elif not os.path.exists(wav):
            subprocess.run([piper, "-m", "piper", "--model", os.path.join(voices, VOICE + ".onnx"),
                            "--length-scale", str(LENGTH_SCALE), "--sentence-silence", str(SENTENCE_SILENCE),
                            "--output-file", wav], input=words.encode(), check=True, stderr=subprocess.DEVNULL)
            subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-c:a", "flac", "-compression_level", "12", take], check=True)
        seconds[str(n)] = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                         "-of", "csv=p=0", wav]).strip())
        print(f"shot {n:2d}: {seconds[str(n)]:5.1f}s  {words[:60]}")
    json.dump({"voice": VOICE, "length_scale": LENGTH_SCALE, "seconds": seconds}, open(os.path.join(OUT, "narration.json"), "w"), indent=1)
    print(f"total {sum(seconds.values()) + BEAT * len(seconds):.0f}s with the beats")


def durations():
    d = json.load(open(os.path.join(OUT, "narration.json")))["seconds"]
    return {int(k): v + BEAT for k, v in d.items()}


def drawtext(text, y, size=30, alpha=1.0, enable=None):
    esc = text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")
    f = f"drawtext=fontfile={SERIF}:text='{esc}':fontsize={size}:fontcolor=white@{alpha}:x=(w-text_w)/2:y={y}"
    f += ":box=1:boxcolor=black@0.4:boxborderw=14"
    if enable:
        f += f":enable='{enable}'"
    return f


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
    path = os.path.join(OUT, "dome-router.en.srt")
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
    ass = os.path.join(OUT, "dome-router.en.ass")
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
    film, out = os.path.join(OUT, "dome-router.mp4"), os.path.join(OUT, "dome-router.subtitled.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", film, "-map", "0:v", "-map", "0:a",
                    "-vf", f"subtitles={ass}", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                    "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    print(f"{out}: subtitles burnt in")


def cut(only=()):
    os.makedirs(CLIPS, exist_ok=True)
    d = durations()
    clips = []
    for shot in sorted(d):
        T = d[shot]
        clip = os.path.join(CLIPS, f"{shot:02d}.mp4")
        folder = os.path.join(FRAMES, f"{shot:02d}")
        if only and shot not in only:
            if os.path.exists(clip):
                clips.append(clip)
            continue
        still = os.path.join(folder, "still.png")
        frames = sorted(f for f in os.listdir(folder) if f[0].isdigit()) if os.path.isdir(folder) else []
        if os.path.exists(still):
            n = int(T * FPS) + 1
            # a slow push in: 4 % over the shot, centred
            src = ["-loop", "1", "-framerate", str(FPS), "-i", still]
            filters = [f"scale={SIZE[0] * 2}:{SIZE[1] * 2}:flags=lanczos",
                       f"zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={SIZE[0]}x{SIZE[1]}:fps={FPS}"]
        elif frames:
            fps = round(len(frames) / T)
            src = ["-framerate", str(fps), "-i", os.path.join(folder, "%05d.png")]
            filters = [f"scale={SIZE[0]}:{SIZE[1]}:flags=lanczos", f"fps={FPS}"]
        else:
            print(f"shot {shot:2d}: no frames, skipped")
            continue
        if shot in CAPTIONS:
            filters.append(drawtext(CAPTIONS[shot], SIZE[1] - 72, 28, 0.9, enable="gte(t,0.6)"))
        filters.append("format=yuv420p")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src,
                        "-i", os.path.join(NARR, f"{shot:02d}.wav"),
                        "-filter_complex", f"[0:v]{','.join(filters)}[v];[1:a]apad,atrim=0:{T:.3f},asetpts=PTS-STARTPTS[a]",
                        "-map", "[v]", "-map", "[a]", "-t", f"{T:.3f}",
                        "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-r", str(FPS),
                        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", clip], check=True)
        clips.append(clip)
        print(f"shot {shot:2d}: {'still' if os.path.exists(still) else f'{len(frames)} frames'}, {T:.1f}s")
    lst = os.path.join(CLIPS, "list.txt")
    with open(lst, "w") as f:
        for c in clips:
            f.write(f"file '{c}'\n")
    film = os.path.join(OUT, "dome-router.mp4")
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
