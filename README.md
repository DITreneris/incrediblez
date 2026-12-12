# incrediblez

**Incredible Toolz**: seamless 9:16 loops by [promptanatomy.app](https://promptanatomy.app). Split out of [DITreneris/animator](https://github.com/DITreneris/animator) so that series can stay put.

Most frames are drawn from code and most sounds are synthesized. Posted cuts stay on this machine (`build/` is git-ignored). Some films also need local source frames (`sources/`, `data/`).

## Films

| Folder | Film | Length | Status |
|---|---|---|---|
| [`nose-loop/`](nose-loop/) | **Breathe** | 7.5 s | Source |
| [`ear-loop/`](ear-loop/) | **Echo Chamber** | 7.5 s | Source |
| [`heart-loop/`](heart-loop/) | **The Heart That Operates Itself** | 7.5 s | Source |
| [`pain-loop/`](pain-loop/) | **Pain** | 7.5 s | Source |
| [`phone-loop/`](phone-loop/) | **Cold Call** | 7.5 s | Source |
| [`blackout-loop/`](blackout-loop/) | **Blackout** | 7.5 s | Source |
| [`confessional-loop/`](confessional-loop/) | **Full Disclosure** | 7.5 s | Source |
| [`flood-loop/`](flood-loop/) | **Waterworks** | 7.5 s | Source |
| [`shakespeare-loop/`](shakespeare-loop/) | **Self-Made Man** | 7.5 s | Source |
| [`lullaby-loop/`](lullaby-loop/) | **Lullaby** | 7.5 s | Source |
| [`tongue-loop/`](tongue-loop/) | **Slip of the Tongue** | 7.5 s | Source |
| [`hand-loop/`](hand-loop/) | **Snooze** | 7.5 s | WIP |
| [`taste-loop/`](taste-loop/) | **Sweet Tooth** | 7.5 s | Source |
| [`alarm-loop/`](alarm-loop/) | **Hold the Fort** | 7.5 s | Source |
| [`tiger-dragon-loop/`](tiger-dragon-loop/) | **Tiger & Dragon** | 6 s | WIP (motion unset) |
| [`walk-loop/`](walk-loop/) | **Autopilot** | 7.5 s | Source (L2 advisory) |
| [`smoking-loop/`](smoking-loop/) | **Last One.** | 7.5 s | Source |
| [`overclock-loop/`](overclock-loop/) | **Coffee Fix.** | 7.5 s | Source |
| [`cooling-loop/`](cooling-loop/) | **No Sweat.** | 7.5 s | Source |
| [`hear-loop/`](hear-loop/) | **Did You Hear?** | 7.5 s | Source |
| [`archive-loop/`](archive-loop/) | **Memory Archive** | 7.5 s | Source |
| [`smell-check/`](smell-check/) | **Smell Check.** | 7.5 s | Source |
| [`overthinker-loop/`](overthinker-loop/) | **Overthinker** | 7.5 s | WIP |

## Where to look

| Question | Page |
|---|---|
| What a finished loop has to satisfy | [`docs/rules-loops.md`](docs/rules-loops.md) |
| The picture seam gate | [`tools/loop_gate.py`](tools/loop_gate.py) |
| Clock seam helpers (used by timelines + CI) | [`tools/seam.py`](tools/seam.py), [`tools/phone_travel.py`](tools/phone_travel.py) |
| Shared maker plate | [`tools/plate_title_lib.py`](tools/plate_title_lib.py) |
| YouTube and TikTok paste for Breathe | [`docs/youtube-breathe-en.md`](docs/youtube-breathe-en.md) |
| Echo Chamber | [`docs/youtube-echo-chamber-en.md`](docs/youtube-echo-chamber-en.md) |
| The Heart That Operates Itself | [`docs/youtube-heart-operates-itself-en.md`](docs/youtube-heart-operates-itself-en.md) |
| Pain | [`docs/youtube-pain-en.md`](docs/youtube-pain-en.md) |
| Blackout | [`docs/youtube-blackout-en.md`](docs/youtube-blackout-en.md) |
| Full Disclosure | [`docs/youtube-full-disclosure-en.md`](docs/youtube-full-disclosure-en.md) |
| Self-Made Man | [`docs/youtube-self-made-man-en.md`](docs/youtube-self-made-man-en.md) |
| Lullaby | [`docs/youtube-lullaby-en.md`](docs/youtube-lullaby-en.md) |
| Coffee Fix. | [`docs/youtube-coffee-fix-en.md`](docs/youtube-coffee-fix-en.md) |
| Last One. | [`docs/youtube-last-one-en.md`](docs/youtube-last-one-en.md) |
| Sweet Tooth | [`docs/youtube-sweet-tooth-en.md`](docs/youtube-sweet-tooth-en.md) |
| Did You Hear? | [`docs/youtube-did-you-hear-en.md`](docs/youtube-did-you-hear-en.md) |
| Memory Archive | [`docs/youtube-memory-archive-en.md`](docs/youtube-memory-archive-en.md) |

Paste docs are not yet written for Cold Call, Waterworks, Slip of the Tongue, Snooze, Hold the Fort, Tiger & Dragon, Autopilot, No Sweat, Smell Check, or Overthinker.

## Quick start

Needs Python 3.10+, ffmpeg, and bash. On Windows use Git Bash or WSL. Most films use `./build.sh`; *Hold the Fort*, *Waterworks* and *Slip of the Tongue* use `bash src/encode.sh` (thin `build.sh` wrappers document the gate).

```bash
pip install -r requirements.txt
python3 tools/loop_gate.py --help
```

CI (`.github/workflows/clocks.yml`) runs timeline self-checks and `tools/seam.py` / `phone_travel` — not `loop_gate.py`. Run the picture gate locally on every render; pass `--subject` on seamless one-set films; run `--validate` when proving the gate still bites.

`fonts/Cinzel.ttf` is Cinzel, © 2020 The Cinzel Project Authors, SIL Open Font License 1.1 ([`fonts/Cinzel-OFL.txt`](fonts/Cinzel-OFL.txt)). *Echo Chamber*, *Sweet Tooth*, *Full Disclosure* and *Self-Made Man* load that file from the repo root. Importing a plate script does not change the working directory. A copy of the same file stays in animator for *Every Night at Midnight*.

OpenCV (`cv2`) is imported by the gate and by several rigs. If `python3 tools/loop_gate.py --help` fails on `import cv2`, install `opencv-python` from `requirements.txt`. This README does not install it for you.

Optional: *Hold the Fort* voice lines need `kokoro-onnx` and `soundfile` (not in `requirements.txt`).
