"""Build the assets for the "red flag, then Mock room" reel.

Part 1 is Maya's raw footage and voice. Part 2 is new lines in a clone of her voice
(Chatterbox Turbo, MIT) over a drawn Mock room call, with a real candidate clip in one tile.

Makes, in out/<slug>/: frames/ (Maya), cand/ (candidate), narration.wav, beats.json, words.json.

The two clips are named under "clips" in the reel file and are looked for in prototype/clips/
(not in git: they are large). Normally run through maya-flags/make.sh.

    .venv/bin/python maya-flags/build.py maya-flags/reel.json
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import mlx_whisper
import numpy as np
import soundfile as sf
from mlx_audio.tts.utils import load_model

HERE = Path(__file__).parent
REEL = json.loads(Path(sys.argv[1]).read_text())
CLIPS = HERE.parent / "clips"
MAYA, CAND = (str(CLIPS / REEL["clips"][k]) for k in ("maya", "candidate"))
for clip in (MAYA, CAND):
    if not Path(clip).exists():
        sys.exit(f"Missing clip: {clip}\nCopy the raw Maya clips into prototype/clips/ (see maya-flags/README.md).")
OUT = HERE.parent / "out" / REEL["slug"]
FPS, SR = 24, 48_000
P1, VO = REEL["part1"], REEL["voiceover"]
TAKES = HERE.parent / VO.get("takes", f"out/{REEL['slug']}")  # every version shares one set of voice takes


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def load(path):
    audio, sr = sf.read(path, dtype="float32")
    assert sr == SR, path
    return audio


def level(audio):
    """Loudness of the spoken parts only, so pauses do not drag it down."""
    win = audio[: len(audio) // 2400 * 2400].reshape(-1, 2400)
    rms = np.sqrt((win**2).mean(axis=1))
    return float(np.sqrt((rms[rms > rms.max() * 0.2] ** 2).mean()))


OUT.mkdir(parents=True, exist_ok=True)
for name in ("frames", "cand"):
    shutil.rmtree(OUT / name, ignore_errors=True)
    (OUT / name).mkdir()
INTRO, ANS = P1["intro"], P1["answer"]  # source frames [from, to): the shared opener, then one answer
ff("-i", MAYA, "-filter_complex",
   f"[0:v]trim=start_frame={INTRO[0]}:end_frame={INTRO[1]},setpts=PTS-STARTPTS[v0];"
   f"[0:v]trim=start_frame={ANS[0]}:end_frame={ANS[1]},setpts=PTS-STARTPTS[v1];[v0][v1]concat=n=2:v=1[v];"
   f"[0:a]atrim={INTRO[0] / FPS:.4f}:{INTRO[1] / FPS:.4f},asetpts=PTS-STARTPTS[a0];"
   f"[0:a]atrim={ANS[0] / FPS:.4f}:{ANS[1] / FPS:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01[a1];"
   f"[a0][a1]concat=n=2:v=0:a=1,afade=t=out:st={(INTRO[1] - INTRO[0] + ANS[1] - ANS[0]) / FPS - 0.03:.4f}:d=0.03[a]",
   "-map", "[v]", "-q:v", "2", "-start_number", "1", str(OUT / "frames" / "f_%05d.jpg"),
   "-map", "[a]", "-ar", str(SR), "-ac", "1", str(OUT / "part1.wav"))
c = REEL["candidate"]
ff("-i", CAND, "-vf", f"trim=start_frame={c['from']}:end_frame={c['to']},setpts=PTS-STARTPTS",
   "-q:v", "2", "-start_number", "1", str(OUT / "cand" / "f_%05d.jpg"))
part1 = load(OUT / "part1.wav")
target = level(part1)

# part 2: new lines in her voice, cloned from a stretch of the same clip
ref = VO["ref"]
ff("-i", MAYA, "-af", f"atrim={ref['from']}:{ref['to']},asetpts=PTS-STARTPTS", "-ar", "24000", "-ac", "1", str(OUT / "voice_ref.wav"))
model = load_model(VO["model"])
audio = [part1]
t = len(part1) / SR
q = (INTRO[1] - INTRO[0]) / FPS  # the answer starts here
v = round(q + P1["verdict_at"] - ANS[0] / FPS - 0.12, 3)  # just before she gives the verdict
beats = [{"id": "flag", "start": 0, "end": round(q, 3)}, {"id": "quote", "start": round(q, 3), "end": v},
         {"id": "verdict", "start": v, "end": round(t, 3)}]
gap = np.zeros(int(VO["gap"] * SR), dtype=np.float32)
for i, line in enumerate(VO["lines"]):
    raw = TAKES / f"vo_{i}_raw.wav"
    if not raw.exists():  # keep a take once made, so a rebuild does not change the voice
        parts = [np.asarray(r.audio, dtype=np.float32).reshape(-1)
                 for r in model.generate(text=line["say"], ref_audio=str(OUT / "voice_ref.wav"))]
        sf.write(raw, np.concatenate(parts), 24_000)
    ff("-i", str(raw), "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
       "silenceremove=start_periods=1:start_threshold=-45dB,areverse,afade=t=in:d=0.01",
       "-ar", str(SR), "-ac", "1", str(OUT / f"vo_{i}.wav"))
    take = load(OUT / f"vo_{i}.wav")
    take = take * (target / level(take))
    lead = gap if i else np.zeros(int(VO["lead"] * SR), dtype=np.float32)
    start = t
    audio += [lead, take]
    t += (len(lead) + len(take)) / SR
    beats.append({"id": line["id"], "start": round(start, 3), "end": round(t, 3)})
mix = np.concatenate(audio)
sf.write(OUT / "narration.wav", np.clip(mix, -0.98, 0.98), SR)
(OUT / "beats.json").write_text(json.dumps(beats, indent=2))

result = mlx_whisper.transcribe(
    str(OUT / "narration.wav"), path_or_hf_repo="mlx-community/whisper-small.en-mlx",
    word_timestamps=True, language="en", initial_prompt="Maya. Mock Room. prept.fyi",
)
words = [
    {"w": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)}
    for seg in result["segments"] for w in seg["words"]
]
(OUT / "words.json").write_text(json.dumps(words, indent=1))
print(f"{len(list((OUT / 'frames').glob('f_*.jpg')))} Maya frames, {len(list((OUT / 'cand').glob('f_*.jpg')))} candidate frames, {t:.2f}s")
print(json.dumps(beats))
print(" ".join(f"{w['w']}[{w['start']}]" for w in words))
