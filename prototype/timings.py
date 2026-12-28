"""Word-level timings for the narration with mlx-whisper.

Run with the spike voice env:
    spike/envs/voice/bin/python prototype/timings.py
"""

import json
import sys
import time
from pathlib import Path

import mlx_whisper

HERE = Path(__file__).parent
# optional: path to another reel file (default: reel.json); its outputs go to out/<slug>/
REEL = Path(next((a for a in sys.argv[1:] if a.endswith(".json")), HERE / "reel.json"))
OUT = HERE / "out" if REEL.resolve() == (HERE / "reel.json").resolve() else HERE / "out" / json.loads(REEL.read_text())["slug"]
MODEL = "mlx-community/whisper-small.en-mlx"

reel = json.loads(REEL.read_text())
script = " ".join(b["narration"] for b in reel["beats"])

t0 = time.time()
result = mlx_whisper.transcribe(
    str(OUT / "narration.wav"),
    path_or_hf_repo=MODEL,
    word_timestamps=True,
    initial_prompt=script,  # spelling hints: Prept, rollbacks
    language="en",
)
words = [
    {"w": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)}
    for seg in result["segments"]
    for w in seg["words"]
]
(OUT / "words.json").write_text(json.dumps(words, indent=1))
print(f"{len(words)} words in {time.time() - t0:.1f}s (script has {len(script.split())})")
print(" ".join(w["w"] for w in words))
