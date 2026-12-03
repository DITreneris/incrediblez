# SELF-MADE MAN

![cover](self_made_man_cover.png)

A seated anatomical Shakespeare is fed a tiny Shakespeare by a brass arm, swallows him, and the
passenger goes down the glass gullet into the boiler in his chest. A new one is already in the bowl.
7.5 s seamless loop, 9:16, 1080×1920, 30 fps, for TikTok, Reels and Shorts.

**Stage: v01 rendered 1 Dec (see Status at the end). Not yet shown to anyone with sound on.**
The concept, its open decisions and the one image to make next are in [`CONCEPT.md`](CONCEPT.md).

As with *Every Night at Midnight* and the tiger-dragon loop, the pictures are **AI-generated frames**
made by Tomas (16 PNGs, 1080×1920). They stay local in `sources/` (git-ignored) as
`frame_01.png` … `frame_16.png`. `board/` holds small review pictures only.

![the 16 frames](board/contact_sheet_16.jpg)

## What the 16 frames are (measured, `src/audit.py`, `src/probe.py`, `src/jitter.py`)

They are **one cycle on one set, already in order**, not 16 separate assets.

| | |
|---|---|
| Step between neighbours (266×266 mean abs diff, the `bridge.py` metric) | median 2.41, p80 3.05, worst 6.67 (04→05, the swallow) |
| The join 16→01 | **2.33**: smaller than the median step. The loop is already closed |
| Still areas between neighbours (robe / face / chair) | 2.5 / 3.5 / 3.3. **The whole painting boils**: each frame is its own generation |
| Brightness | frame 05 is 8 % brighter than the rest (67.6 against about 62.4): a flash on the swallow |

So this is loop kind 1 in `docs/rules-loops.md` §0 (seamless, one continuous action), and the
work is **not** the seam. It is the boil, the flash on frame 05, and making the small passenger
read at phone size.

| Frames | State | Use |
|---|---|---|
| 01–04 | A FEED: bowl at the lips, the passenger slides toward the mouth | cut-outs: arm, bowl, passenger |
| 05–06 | B SWALLOW: bowl empty; the passenger's head at the top of the glass tube | cut-outs; 05 regraded |
| 07–08 | C DESCENT: in the chest tube, then at the boiler's mouth | cut-out moved down the tube on the clock |
| 09–12 | D MACHINE: everything empty, the arm back | **the clean plate** (median of the four) |
| 13–16 | E RETURN: a new passenger in the bowl, the arm coming forward | cut-outs; 16 hands to 01 |

Found while looking: the big mouth is open in all 16 frames. It never closes; the plan does not
animate the jaw.

`board/plate_v0_540.png` is the first clean plate (median of 09–12), `board/action_zone_01_05_06_08.png`
the action zone in four key frames.

## The clock

225 frames at 30 fps = 7.5 s = **five bars of 3/4 at 120 BPM**: 45 frames a bar, 15 frames a beat,
so every accent is on a whole frame. The same scheme as *Every Night at Midnight*
(`every-night-at-midnight/src/music.py` can be reused).

| Time | Frames | Bar | Frames used | Picture | Sound (supports, never carries the joke) |
|---|---|---|---|---|---|
| 0.00–0.50 | 0–14 | 1, beat 1 | 01→03 | the bowl is at the lips at frame 0, arm still moving in; the bowl tips | boiler thump, the waltz starts |
| 0.50–0.70 | 15–20 | 1, beat 2 | 04→05 | **the swallow**: the passenger slides in over 4 frames; 2 px jolt | a gulp and a brass clang |
| 0.70–1.50 | 21–44 | 1, beat 3 | 05→06 | a lump goes down the glass; the head shows at the collar | hiss, gear click |
| 1.50–3.00 | 45–89 | 2 | 06→07 | descent, upper tube; the arm retracts with the empty bowl | pizzicato going down |
| 3.00–4.50 | 90–134 | 3 | 07→08 | descent, lower tube; behind two ribs; into the boiler at frame 120 | three thumps, a rattle |
| 4.50–6.00 | 135–179 | 4 | 08→12 | **the machine**: boiler glow up over 6 frames and down; the big gear turns 1/5; the crank kicks once | boom, steam, the waltz returns |
| 6.00–7.50 | 180–224 | 5 | 13→16 | **the next one**: a head over the rim, the arm swings forward, still moving at frame 224 | the waltz builds; the last beat is an upbeat |

The join: every moving value (arm angle, bowl tilt, camera, glow) is one function of `c / 225`
with the same value and the same speed at both ends. No easing per segment.

## Build (not started)

Route A, the repo's own: plate (`plate2.py`) → alpha from the difference to the plate (`comp.py`) →
placed cut-outs on the frame clock (`place2.py`) → one static grain layer → music over three cycles,
the middle kept → H.264 High, CRF 16 capped at 14 Mbit/s, BT.709, about −14.5 LUFS, peak under −1 dBFS.

Order of work, each step shown before the next:

1. the clean plate at full size and the seam close-up (16 against 01), as PNGs
2. cut-outs of the arm, bowl and both passengers on the plate: 16 stills, a 10 fps strip
3. one full-size 9:16 still with the title, judged at phone size
4. only then the 225 frames, the sound, and

```bash
python3 ../../tools/loop_gate.py build/shakespeare_loop_1080.mp4 --bpm 120 --beats 3 --bars 5 \
        --subject 200,230,660,820 --validate
```

5. two or three cold viewers on mute before it is called done (`docs/rules-loops.md` checklist).

Image-to-video prompts (five segments, first and last frame locked) are kept as route B in
`CONCEPT.md`; it redraws the face on every frame, so it is the fallback.

## Measure again

```bash
python3 src/audit.py  sources/frame_*.png   # steps, the join, what changes
python3 src/probe.py  sources/frame_*.png   # bowl / mouth / tube / chest per frame
python3 src/jitter.py sources/frame_*.png   # the boil in still areas, brightness
python3 src/sheet.py  board sources/frame_*.png   # contact sheet, plate v0, action zone
```

## Status: v05 rendered 1 Dec, the final

`bash build.sh` builds it; renders live in `build/` (git-ignored). The posted cut is
`self_made_man_1080.mp4` (7.5 s, 225 frames), `_x3` is for players that do not loop. What changed
since v01 is in `CONCEPT.md`: the head dips on the swallow, the camera pushes to 1.9× on the glass,
steam and a swell of light on the boom, the gold atlas title, the PROMPT ANATOMY plate on the boiler.

**v05, the final (Tomas: "render final").** v04 with the softer changes of drawing: the small man's
size normalised, upright → crouching through a press-down, a lean before he lies down, a slower rise
(`CONCEPT.md`, `board/v05_soft_*.jpg`). All 225 frames recomputed and checked fresh before the encode.

Loop gate on v05: **PASS** on all six (join 1.30 against a median step of 2.56; subject ×1.00, 0.1 px;
225 frames; BT.709; −14.5 LUFS, true peak −2.3 dBFS; five whole bars; audio wrap 0.032). The L2 pass
carries little weight: its figure height still reads 15, 23, 25, 15 on frames 221–224 and 15, 23, 23,
15 on frames 0–3, as on v04 where it failed. Measured on the frames, bowl box: 223→224 1.41,
**224→0 0.90**; whole frame 0.69; brightness 68.74 and 68.76. Nine frames pulled from the encoded
file: `board/v05_frames_from_the_file.png`.

**v04, Tomas: no "FIG. I" in the title: it does not belong to the concept, a relic.** The title is
SELF-MADE / MAN and the rule (`board/title_v4_no_fig.png`). Nothing else changed.

Loop gate on v04: L1, L3, L4, L5, L6 pass (the join 1.31 against a median step of 2.56; 225 frames;
BT.709; −14.5 LUFS, true peak −2.3 dBFS; five whole bars; audio wrap 0.032). **L2 fails (height
×1.67), and passed on v03 with the same moving pixels.** Traced: the gate's "figure" at the join is
not a stable measure on this film. Its height reads 25, 25, 25 on frames 222–224, then 15, 23, 15, 20
on frames 0, 1, 2, 4: it changes as much between any two frames after the join as across it (the
blob is cut against a median of the film, in which the small man is there part of the time). Measured
on the frames in the bowl's box: 223→224 1.41, **224→0 0.90**; whole frame 0.69; brightness 68.74 and
68.76. Not passed off as a pass: L2 needs a subject mask for a figure that comes and goes.

**The gate's own test is weak on this film: `--validate` catches 2 of 5 planted faults.**

- "a jump at the seam" walks through L1: with the camera push the film's own largest step is 12.9,
  and L1 only fails a join bigger than that.
- "a fade into the seam" walks through L5, "frozen card appended" through L4 (the last frame is almost
  frame 0, and the gate lets a frozen tail pass when it equals frame 0).

So the join was also measured directly on the frames: 224 against 0 differs by 0.69, 0 against 1 by
1.41; mean brightness 68.54 and 68.56; the last second moves (1.5); the sound's last 0.3 s is 4 dB
under the film, not faded. These are holes in `tools/loop_gate.py`, to fix there.

Found on the way: the light's swell on each downbeat first came on in one frame. At the join that was
a jump of light, and the gate's L2 read it as the figure changing size (×1.67). The swell now rises
over the last four frames of each bar, so frame 224 and frame 0 are lit the same.

Known: the big gear's spokes are doubled; the crank rocks; the 16 sources are 1080×1920 and the film
is framed at 1.5×–1.9×; the plate's lettering is not readable at phone size (the address goes in the
caption). Not yet shown to anyone with sound on; the waltz is measured, not listened to.

## 60 fps version (1 Dec)

- `src/stage_b.py --half`: frame k is clock time k/2 on the same 225-frame clock; 450 frames, same 7.5 s, same
  sound. Every even frame equals the 30 fps frame at that time (difference 0.000). `src/encode60.sh` encodes.
- Two things stepped through poses by whole frame number (the lean at 8-10, the squash at 195-199): they now
  blend between their values. The downbeat light's ramp overshot to 1.125 at the half frame before each bar line
  (12 % brighter, then back): capped at 1.0. The 30 fps frames are unchanged by both fixes.
- Measured: median step 1.27 (30 fps: 2.4), join 0.24 (0.40). The held pose changes still switch at the same
  moments, so the small man keeps his stop-motion steps while the camera and the machine get twice the frames.
- File: 60/1, 450 frames counted, 24 MB (30 fps: 14 MB); -14.5 LUFS, -2.3 dBFS.
- Gate: PASS. `--validate` 3 of 5: the planted fade walks through L5 (the known hole), and the planted frozen card
  walks through L4: its exemption ("the tail is frame 0's own hold") fires because the seam (1.3) is under twice
  the p80 step (5.3, the camera push). Measured directly: the real tail moves 0.89 per frame, the sound's last
  0.3 s is -4.1 dB against the film, wrap step 0.015.

### 60 fps v2: travel before the small man's drawing swaps

- His three changes of drawing (clock 11, 15, 24) stayed one-frame swaps at 60 fps. Now, in the 60 fps build only,
  the old drawing (arm, bowl, figure) travels toward the new one's place over the frames before the swap (2 frames at
  clock 11, 3 at 15 and 24): a fraction of the affine found by ECC between the two layers' alpha masks (shape on
  shape), the lips kept still (their flesh only: the bowl's brass travels), at clock 15 the figure kept still too
  (it slides on as its own sprite).
- Tried and dropped: DIS flow morph (two figures, two bowls), the same move on whole frames (locked onto the static
  wall: no motion), a 50/50 dissolve of the aligned drawings (one affine cannot line up a two-segment arm: ghost bowls).
- Honest result: the full move only lands the old shape partly on the new one (IoU 0.60 → 0.73 at best); the drawings
  differ in shape, not just place. The swaps stay almost as big (5.4 → 4.7, 4.2 → 4.0, 5.6 → 5.4); the travel adds
  motion before each. A real fix would rig the arm and bowl as one cut-out on its joints (not done).
- Gate PASS; frames 30 and 48 equal the 30 fps frames; the 30 fps build is unchanged (the moves exist only with --half).

## Cover (2 Dec)

- `self_made_man_cover.png` (1080x1920), made by `src/cover.py` from the film's own picture at clock 4: the small man
  steps toward the mouth. Camera 1.28x (centre 450, 670), the film's title layer moved 150 px down and 22 px left.
- Why not a film frame: profile grids crop covers to the centre (3:4 on TikTok, 4:5 on Instagram); the film's title
  sits at y 160-345 and was cut off in both (`board/cover_options_rejected.jpg`, A). Moving only the title put it on
  the small man and the bowl (B, C). Now title, face, figure and machine sit inside both crops
  (`board/cover_grid_check.jpg`); the 4:5 grid trims the top of his hair only.
- The rows above the painting's top edge (outside both crops) are plain wall, blurred so no mirror shows.
