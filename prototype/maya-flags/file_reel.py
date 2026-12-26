"""Copy a finished reel and its captions into reels/ at the repo root."""
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
reel = json.loads(Path(sys.argv[1]).read_text())
slug = reel["slug"]
src = ROOT / "prototype" / "out" / slug / "reel.mp4"
if not src.exists():
    sys.exit(f"No video at {src}")
dest = ROOT / "reels"
dest.mkdir(exist_ok=True)
shutil.copyfile(src, dest / f"{slug}.mp4")
text = "\n\n".join(f"== {k.upper()} ==\n{v}" for k, v in reel.get("post_text", {}).items())
(dest / f"{slug}.txt").write_text(text + "\n")
print(f"filed reels/{slug}.mp4 and reels/{slug}.txt")
