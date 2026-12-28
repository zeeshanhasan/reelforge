# Maya flag reels

Each reel is about 19 seconds, 1080x1920, in two parts:

1. **Maya's real footage and voice** (about 6 s): "Red flag, green flag, interview edition,
   go.", then one interview answer and her verdict.
2. **The Mock room** (about 13 s): a drawn Meet-style call with the mint "M" tile for Maya
   and a candidate on video, headlines that follow the voice, a sample score card, and an
   end card. The voice is a clone of Maya's, used for audio only.

Five reel files are here, one per answer in the clip `prept-7.mp4`:
`reel.json`, `reel-2.json` ... `reel-5.json`.

## Make them

Run these from `prototype/`.

1. One-time setup (Apple Silicon Mac, Homebrew): `./setup.sh`
2. Copy the raw clips into `prototype/clips/`. They are not in git because they are large.
   Ask Zeeshan for the "Prept-Videos/Raw" folder. These reels need `prept-7.mp4` (Maya)
   and `prept-5.mp4` (the candidate).
3. Make one reel, or all of them:

   ```
   ./maya-flags/make.sh reel-3
   ./maya-flags/make.sh all
   ```

The video lands in `out/<slug>/reel.mp4` (about 2 minutes per reel on an M-series Air).
Ready-to-paste captions for Instagram, TikTok and LinkedIn are under `post_text` in the
reel file.

## Make a new version

Copy a reel file, give it a new `slug`, and change:

| Key | What it is |
| --- | --- |
| `clips.maya`, `clips.candidate` | File names in `prototype/clips/` |
| `part1.intro` | Source frames `[from, to)` of the shared opener |
| `part1.answer` | Source frames `[from, to)` of the answer plus Maya's verdict |
| `part1.verdict_at` | Second in the source clip where she says "Red" or "Green" |
| `vars.quote`, `vars.flag`, `vars.why` | The answer on the card, `red` or `green`, and her reason. Must match what she says: each shows on its spoken word |
| `vars.ask`, `vars.reply` | What Maya and the candidate say in the drawn call |
| `vars.topic`, `vars.note`, `vars.fix` | The sample score card |
| `voiceover.lines` | The new spoken lines. Keep the same five ids |
| `post_text` | Captions per platform |

To find frame numbers and times in a clip:

```
.venv/bin/python maya-flags/words.py clips/prept-7.mp4
```

Cut in the silence between words, not on a word. After `make.sh`, the render step prints
how many spoken words it tied to on-screen text; if `vars.why` is missing from the count,
its first word was not found in the audio.

## Things to know

- **Voice takes are shared.** All five files read the cloned lines from
  `out/maya-flags/vo_*_raw.wav` (`voiceover.takes`), so they sound identical. `out/` is
  not in git, so a new machine makes its own takes on the first build of `reel.json`;
  they will differ slightly from the originals. Build `reel.json` first. To re-voice a
  line, delete its `vo_N_raw.wav` and build again.
- **Listen before posting.** Nothing here checks how the cloned voice sounds. A build can
  give a bad take; delete it and rebuild.
- **The call and the score card are drawn samples**, not screen recordings. The card says
  "Sample".
- **No generated video of Maya.** Lip-sync was tried and rejected (it looked wrong). Use
  her real clips only, and keep her to the opening.
- **A new layout is a new scene.** `scene.html` exposes `init(data)` and `seek(t)`;
  `render.py` screenshots it frame by frame. `maya-intro/` holds two earlier Maya layouts.
