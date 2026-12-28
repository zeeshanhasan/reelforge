"""Print what is said in a raw clip, word by word, with the frame each word starts on.

Use it to choose the cuts for a new reel file ("intro", "answer", "verdict_at").

    .venv/bin/python maya-flags/words.py clips/prept-7.mp4
"""

import subprocess
import sys
import tempfile

import mlx_whisper

FPS = 24  # the raw clips' frame rate
with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-ar", "16000", "-ac", "1", wav.name], check=True)
    result = mlx_whisper.transcribe(wav.name, path_or_hf_repo="mlx-community/whisper-small.en-mlx",
                                    word_timestamps=True, language="en")
print(f"{'frame':>5}  {'start':>6}  {'end':>6}  word")
for seg in result["segments"]:
    for w in seg["words"]:
        print(f"{round(w['start'] * FPS):>5}  {w['start']:>6.2f}  {w['end']:>6.2f}  {w['word'].strip()}")
