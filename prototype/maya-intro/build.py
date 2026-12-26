"""Re-cut the raw Maya intro clip so the strongest line comes first.

Makes, in out/<slug>/: frames/f_00001.jpg..., narration.wav, words.json, beats.json.
The cuts come from the reel file. Then render with render.py and the same reel file.

    .venv/bin/python maya-intro/build.py maya-intro/reel.json /path/to/prept-1.mp4
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import mlx_whisper

HERE = Path(__file__).parent
REEL = json.loads(Path(sys.argv[1]).read_text())
OUT = HERE.parent / "out" / REEL["slug"]
SRC = sys.argv[2]
FPS = 24  # the raw clip's frame rate; the reel keeps it
SPEED = REEL.get("speed", 1.0)  # speech plays this much faster; pitch is kept

# Each cut: beat id, source frames [from, to). "bounce": n plays a silent pause
# forward, backward, forward... n times, to hold a moment longer without a freeze.
CUTS = REEL["cuts"]

frames = OUT / "frames"
shutil.rmtree(frames, ignore_errors=True)
frames.mkdir(parents=True)

graph, durs = "", []
for i, c in enumerate(CUTS):
    a, b, n = c["from"], c["to"], c.get("bounce", 0)
    graph += f"[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS"
    if n:
        d = (b - a) / FPS * n
        graph += f",split={n}" + "".join(f"[s{i}_{k}]" for k in range(n)) + ";"
        for k in range(n):
            graph += f"[s{i}_{k}]{'reverse,' if k % 2 else ''}setpts=PTS-STARTPTS[p{i}_{k}];"
        graph += "".join(f"[p{i}_{k}]" for k in range(n)) + f"concat=n={n}:v=1[v{i}];"
        graph += f"aevalsrc=0:s=48000:d={d:.4f}[a{i}];"
    else:
        d = (b - a) / FPS / SPEED
        graph += f",setpts=PTS/{SPEED}[v{i}];"
        graph += (f"[0:a]atrim={a / FPS:.4f}:{b / FPS:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,"
                  f"afade=t=out:st={(b - a) / FPS - 0.02:.4f}:d=0.02,atempo={SPEED},aresample=48000[a{i}];")
    durs.append(d)
n = len(CUTS)
graph += "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv][a];[cv]fps={FPS}[v]"
subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", graph,
     "-map", "[v]", "-q:v", "2", "-start_number", "1", str(frames / "f_%05d.jpg"),
     "-map", "[a]", "-ar", "48000", "-ac", "1", str(OUT / "narration.wav")],
    check=True,
)

beats, t = [], 0.0
for c, d in zip(CUTS, durs):
    if beats and beats[-1]["id"] == c["beat"]:
        beats[-1]["end"] = round(t + d, 3)
    else:
        beats.append({"id": c["beat"], "start": round(t, 3), "end": round(t + d, 3)})
    t += d
(OUT / "beats.json").write_text(json.dumps(beats, indent=2))

result = mlx_whisper.transcribe(
    str(OUT / "narration.wav"), path_or_hf_repo="mlx-community/whisper-small.en-mlx",
    word_timestamps=True, language="en", initial_prompt="Hi, I'm Maya. Prept.",
)
words = [
    {"w": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)}
    for seg in result["segments"] for w in seg["words"]
]
(OUT / "words.json").write_text(json.dumps(words, indent=1))
print(f"{len(list(frames.glob('f_*.jpg')))} frames, {t:.2f}s")
print(" ".join(f"{w['w']}[{w['start']}]" for w in words))
