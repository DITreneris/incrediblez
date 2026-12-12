# AUTOPILOT (Walk)

A 7.5 s seamless loop (1080×1920, 30 fps, 225 frames, five bars of 3/4 at 120 BPM) from the "walk" set of 16
generated stills: a Renaissance man on a wooden treadmill in a Gothic niche, a brain on a brass tray on his head,
a brass hip drum with ivory leg bars, a chain to the treadmill's sprocket.

**The joke:** the machine walks him, and the brain is only a passenger. At 0.4 s it pops off its tray (100 px up and
forward, its shadow left on the empty tray); with nobody at the controls the legs run off at 3x with longer strides
and the knees up to the hip, face calm. Gas is the engine: puffs from under the tunic spin a propeller on the drum's
axle. The brain drops back with a klonk at 1.5 s, the legs calm, the propeller runs down. From 5.5 s it fidgets on
the tray, a last little puff twitches the propeller, and on frame 0 it goes again.

**Status:** Source (picture + sound delivered 7 Dec). Cover: `autopilot_cover.png` (frame 24).
`src/sound.py` writes the mix; the 1080 cut and its x3 are built from the frames and `build/autopilot.wav`
(-14.3 LUFS, true peak -2.0 dBFS after AAC). Note: the checked-in `build.sh` still defaults to a 540 review
cut for fast iteration — use the 1080 encode path in this README for the delivered file.
Loop gate: L1, L3-L6 pass; L2 (figure size at the join, x1.06) fails, but 50 of 75 ordinary walking steps fail it the
same way: on this film it measures the leg pose, not a jump (keep L2 advisory / pass `--subject` knowing that).

| time | |
|---|---|
| 0-0.4 s | bass and kick hit on frame 0; the brain squats (8) and pops (12-20), the music box stops dead |
| 0.5-1.5 s | puffs start the propeller; the legs run at 3x, stride +15 % (the leg is 420 px: more straightens it), motion blur from 7 sub-frames; the box plays a broken double-speed scramble |
| 1.5-2 s | the brain lands (46) with a klonk, two bounces; the tune is back on its own clock |
| 2-5.5 s | the walk; bass, then a kick in bar 4 |
| 5.5-7.5 s | the brain fidgets twice (176, 198), a last puff (214); bass eighths climb D-E-F#, hats, a snare roll into the join |

## How it is built

The 16 frames are poses, not a walk on a belt (the planted foot jumps 350 px between 05 and 06), so they are the
reference, not frames of the film. One plate from walk_01, and everything that moves rigged in code on one clock
(`src/timeline.py`, no pictures, checked in CI):

- **Legs** (`rig.py`): walk_01's near leg cut into thigh, shin and foot, posed by two-bone IK on the ankle path. The far
  leg is the same drawing half a cycle on, darkened. Stance rides the belt exactly (heel slip 0.0 px, checked);
  heel strike with the toes up 18°; the trailing heel up from 40 % of the stride.
- **Belt, rollers, chain** (`anim.py`): the top run scrolls its texture at the foot's speed (416.7 px a stride, 2500 a
  loop), the return run the other way, the rollers four turns a loop, the chain unrolled along its curve.
- **Crank**: a brass arm at the end of the ivory link turns once a stride; the ivory rod runs from its pin to the thigh.
  A rigid rod cannot follow both (its length would change ~10 %), so it is two pieces that slide in each other.
- **Arms** (`arms.py`): the near sleeve bends about the shoulder (a warp, nothing uncovered); the hands are cut out
  over the wall rebuilt along its grain and pass each other; ±2.9° (half a palm-width at the hand); each hand trails
  its forearm by one frame.
- **Brain** (`brain.py`): the side-view brain from a Gemini edit of walk_01 (edit 4) set into walk_01's tray; a
  ballistic hop on each heel strike, simulated over three loops and the third kept.
- **Plate** (`plate.py`): walk_01 with legs, bars and chain removed, the wall rebuilt along its grain.

## Files

| | |
|---|---|
| `sources/walk_01.png … walk_16.png` | the 16 generated frames, 941×1672 (local, not in git) |
| `data/brainlift.npz` | the four Gemini brain edits registered to walk_01 (local, not in git) |
| `data/brain_mask.png`, `data/chain_poly.npy`, `data/chain_unroll.npz` | hand-made inputs: the brain's mask (GrabCut plus a drawn cerebellum and stem), the chain's curve, the chain strip unrolled along it (tracked) |
| `build/` | everything made (local) |

```bash
./build.sh                         # all 225 frames, 540 review cut, x3 cut, picture gate
FRAMES="$(seq 0 44)" ./build.sh    # the 0.00-1.46 s test
python3 src/anim.py build/f30 30 0 73 150   # single frames
```
