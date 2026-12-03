# AUTOPILOT (Walk)

A 7.5 s seamless loop (1080×1920, 30 fps, 225 frames, five bars of 3/4 at 120 BPM) from the "walk" set of 16
generated stills: a Renaissance man on a wooden treadmill in a Gothic niche, a brain on a brass tray on his head,
a brass hip drum with ivory leg bars, a chain to the treadmill's sprocket.

**The joke:** the machine walks him. Belt → chain → drum → legs; his face stays calm, the brain wobbles on its tray.
In bar 4 the machine speeds up: two strides in one bar, a jog, and the brain is thrown up and lands with a squash.

**Status:** v02 polish test (arm swing, clearer foot contacts, crank). Not yet: the brain's jolt on the first jog
step, the full render at 540, sound, title, maker's plate, finals. The measurements and decisions are in
[`PLAN.md`](PLAN.md).

| time | |
|---|---|
| bars 1–3, 5 | one stride a bar: the belt carries the planted foot back, the bars swing the other forward; the arms swing against the legs; the crank pin turns once |
| 4.4–5.9 s (bar 4) | the machine speeds up (8-frame ramps): two strides in the bar, a higher swing, the brain thrown up to 56 px |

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
