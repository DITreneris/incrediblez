# ALL CLEAR. (frozen)

**Status: frozen on 6 Dec 2026, not finished.** Why it was frozen and what would bring it back are in [FROZEN.md](FROZEN.md).

A 7.5 s loop (225 frames at 30 fps, five bars of 3/4 at 120 BPM) built from 16 generated frames, `INVASION_01`–`INVASION_16`. Guards keep watch in a nose:

- a net guard catches a germ and tips it into a basket that sinks through a hatch;
- the captain toasts and the ringer pulls the victory bell;
- the bell's rope tips the same lever that lifts the gate, so a new germ crawls in during the celebration;
- the captain freezes, the gate slams, and the net guard sighs.

The loop ends on frame 0 with the new germ.

![still](all_clear_frozen_still.jpg)

## Build

1. Put the frames in `sources/` (they are not in the repo): `INVASION_01.png` … `INVASION_16.png` saved as `inv_01.png` … `inv_16.png`, at 1080×1920. The two masters ("Bendra vartų ir varpo virvė", "Pergalės varpas nosies sargyboje") are not used.
2. Run `./build.sh`. It writes `build/all_clear_review_540.mp4`, the silent review the work was frozen at. A full-size frame takes about a second, and only two workers fit in memory.

| Step | Script | What it makes |
|---|---|---|
| 1 | `src/prep.py` | The locked plate (brightness-evened median of keys 01–15) and the move zone (`assets/move_zone.png`). The bell is cut from key 01 and its tilt measured in every key. The two pose edits are registered onto their keys. |
| 2 | `src/gate_build.py` | The gate is built from the plate, with bars rebuilt from clean pieces. The chain and lever are cut out, and the net guard of key 06 is cut with GrabCut from a traced outline. The germ sprite comes from key 12. The background is key 06 with the gate, lever, chain and rope removed (the lever's place filled from key 07 and the wall above it). |
| 3 | `src/netter_masks.py` | Net-guard cut-outs for the sigh edit and keys 12–15. |
| 4 | `src/anim.py` | The frames. |

## What `anim.py` does

- **Keys:** the plate holds still, and only the move zone comes from the keys. Each key is one action, held 10–16 frames. The basket and the captain run on their own clocks so the actions at 1.7–2.4 s don't all happen at once.
- **Bell:** one bell from key 01, swung on its ring at ±20°, one swing a second, so it reaches an extreme on every beat. It dies away in two swings. Its rope is redrawn each frame from the bell's lip to the ring of the key on screen.
- **Gate (1.7–7.1 s):** one gate, one lever and one chain. The lever turns on its bolt (−1.5° to −21°), so the gate rises 75 px slowly, holds, then drops with a bounce. The chain hangs from the lever's tip and the lever rope runs from its knot to the ring. The net guard stays in one pose (key 06) during the toast, then sighs (edit) and goes back to net-ready (keys 13–15).
- **Germ:** it comes out of the dark tunnel, waits behind the bars, squeezes under the raised gate and stops where frame 0's germ is.
- **Captain:** a Gemini edit of key 10 (shocked mid-toast) from 3.3 to 5.0 s.
- **Nose:** it breathes three times a loop. The hairs bend on the inhale and dust specks are drawn into the tunnel.
- **Title and plate:** one title layer, ALL CLEAR., in the hair-free top left, plus the maker's plate from `plate_title_lib.py`.

## Gemini edits in `edits/`

| File | Made from | Used |
|---|---|---|
| `captain_shock.jpg` | `INVASION_10` | yes, 3.3–5.0 s |
| `netter_sigh.jpg` | `INVASION_12` | yes, 5.1–5.6 s |
| `inv01_floor.jpg` | `INVASION_01` (germ on the floor) | no, made after the last render |
| `inv02_floor.jpg` | `INVASION_02` (scoop from the floor) | no |
| `inv01_02_mid.jpg` | halfway between the two above | no |
