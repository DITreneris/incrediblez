# Tiger & Dragon — a seamless yin-yang loop

![cover](tiger_dragon_yinyang_cover.png)

A white tiger and a red dragon curled into a gold-rimmed yin-yang. The disc makes one full
revolution per loop, so each beast takes the top in turn: the tiger at 0:00, the dragon at 0:03,
back to the tiger at 0:06, where the loop begins again. It is one picture turning, not two animals
exchanging places - at the halfway point both are upside down; see Status. 6.0 s, 9:16, 1080×1920,
30 fps, for TikTok, Reels and Shorts.

As with *Every Night at Midnight*, the picture is an **AI-generated emblem** made by Tomas, not
drawn from code. The code here squares the disc, turns it, lights it, and synthesizes the music.

## The loop

Every moving thing is a function of the frame clock with a period that divides 180 frames, so
frame 180 **is** frame 0 — the loop is exact by construction, not by matching a join
(`docs/rules-loops.md` §3 in the animator repo).

| | |
|---|---|
| Length | 180 frames at 30 fps = 6.0 s = four bars of 4/4 at 160 BPM (45 frames a bar) |
| Turn | the disc rotates 360° over the loop, one step a frame |
| Light | a gold glint runs the rim once per loop, travelling with the music's stereo sweep |
| Beat | the red half and the pale half take the downbeat in turn, crossfaded on a two-bar cosine |
| Ground | the smoke field counter-rotates behind the disc; 46 embers on paths that repeat exactly |
| Sound | a gong and a taiko on each bar line, over a drone of A1 / E2 / A2 |

**The source disc is an ellipse** — 882 × 903 px in the artwork. Rotating that wobbles once a turn,
so `disc_from()` de-squashes it to a true circle before anything else happens.

**The disc sits at 45.5 % of the frame height**, which leaves the top band for the credit and keeps
the emblem out of the bottom ~400 px that the platforms cover with the caption.

## Build

```bash
python3 src/music.py                      # emblem_loop.wav (+ _x3): 6.0 s, four bars
python3 src/loop.py A --size 1080 --credit  # build/f_A: the 180 frames
python3 src/encode.py                     # the posted cut, the ×3, and the cover
python3 ../../tools/loop_gate.py build/tiger_dragon_yinyang_1080.mp4 --bpm 160 --beats 4 --bars 4
```

About two minutes. `src/loop.py B` builds the motion that was not chosen (the emblem holds upright,
the light turns around it) from the same sources.

| Step | Script | Output |
|---|---|---|
| 1 | `music.py` | `emblem_loop.wav`, `_x3`: written over three cycles, the middle kept, so the gong and the reverb tails cross the seam |
| 2 | `loop.py` | `f_A/`: the frames — turn, rim glint, half-swell, smoke, embers, vignette, grain |
| 3 | `encode.py` | `tiger_dragon_yinyang_1080.mp4` (posted), `_1080_x3.mp4` (where a player will not loop), `_cover.png` (frame 90, the swap) |

## Sources (not in the repo)

The emblem PNGs stay local; `sources/` is git-ignored. The build reads `sources/emblem_12.png`.
Thirty variants were generated; #12 was chosen on a measurement at feed size: two-tone separation
(mean redness, upper half against lower) **26.3**, against 23.9 for the runner-up and a median of 7
across the set. That number is what makes the circle read as a yin-yang on a phone rather than as a
single mass of fur. Several variants failed it outright — both halves had become the same
tiger-dragon hybrid. `sources/emblem_11.png` and `emblem_10.png` are the alternates.

## Status

v01 delivered 29 Nov; **the motion is not settled**. Renders live in `build/`, which the repo
ignores, so rebuild with `build.sh` rather than looking for an MP4 here. Loop gate PASS: the seam steps 12.74 against a worst interior step of 12.69 —
the join is one more frame of the turn and nothing else. 180 frames decoded and declared,
BT.709 tagged, −15.5 LUFS, true peak −1.3 dBFS, 6.0 s = four whole bars. Audio wrap step 0.05 after
AAC (0.0025 in the WAV).

Known and deliberate: the gate's L2 subject check runs in advisory mode here — its automatic box
measures a rotating picture, so it reports a size change at the join that the rigid disc does not
have. The loudness took three passes: AAC overshot the WAV's true peak by 1.7 dB under a hard
saturator, so the mix leans on the sustained drone rather than on the struck sounds
(`HIT` / `BED` / `DRIVE` in `music.py`).

**Open: does the pair actually change places?** Geometrically yes - at 3.0 s the tiger's comma
stands where the dragon's was. But it is one picture turning, so both animals are upside down at
that moment, and on their sides at 1.5 s and 4.5 s. A true swap with both staying upright cannot be
built from this one flat emblem: the halves interlock, and counter-rotating each one tears the
circle. It would need the same emblem generated again with the animals swapped, plus in-betweens.

Three motions exist, all gate-clean, none chosen:

| | |
|---|---|
| `loop.py A` | one turn per loop - what v01 delivers |
| `loop.py A --turns 3` | three turns per loop: the inversion reads as speed, not as a wrong-way-up picture |
| `loop.py C --rock 22` | rocks 22 degrees each way and never inverts; the glint and the half-swell carry it |
| `loop.py B` | the emblem holds upright, the light and the smoke turn around it |

Not yet shown to anyone with sound on. No title: only the `PROMPTANATOMY.APP` credit in the top band.
