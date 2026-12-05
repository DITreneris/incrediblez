# SMELL CHECK.

A 7.5 s seamless 9:16 loop (225 frames at 30 fps, five bars of 3/4 at 120 BPM) from 16 generated frames
"Scent Customs": a customs officer inside a nose checks every smell through a keyhole.

The fish arrives while he is still swooning from the perfume. He pops his eyes, pinches his nose and recoils; the
lamp flashes the verdict and the fish drops into the brass hopper. Wary, he sniffs the rose at a distance and melts;
it passes through the gate. Three ever deeper sniffs at the perfume, he sinks onto the keyhole, it passes through,
and the fish is already there again. Each new item is drawn in from outside by the big nose's inhale.

Cover: `smell_check_cover.png` (frame 24, the recoil).

## Build

`./build.sh` renders the frames, the sound, `build/smell_check_1080.mp4` and its x3, the cover, and runs the loop gate.

- `src/anim.py` is the picture, on one clock. It handles the empty post, the goods on a 9.4° belt, the officer layers with settles, breathing and drift, the big eye and nostril, the scent particles, the air drawn in, the lamp, the gate in front, the title and the maker's plate.
- `src/belt.py` places a cart on the belt: rotation, wheel contact and contact shadow.
- `src/sound.py` holds the sound and the tune. It uses the series mixer from cooling-loop.
- `src/plate_title_lib.py` is the shared title and plate code.
- `assets/`:
  - the three goods cut out of the frames (`prop_*.png`; the perfume is 78 % of `prop_perfume_full.png` so it fits the nostril);
  - the nose-skin mask that hides goods inside the nostril;
  - the gate-plate mask;
  - each pose's head position, used for the settle direction.

## Inputs (not in the repo)

These were made by hand during the build and are not scripted yet:

- **`build/plate.png`, the empty post.** It is the median of the 16 frames, with the goods' path and the wall behind the officer taken from the generated empty-post image. That image was registered and tone-matched to frame 01.
- **`build/layer_<pose>.npy`, one per officer pose.** Each holds the pose registered to frame 01, sharpened to frame 01's level and tone-matched, with an alpha from a person-segmentation model (rembg, `u2net_human_seg`). The counter edge always stays in front.
  - `orig` is frame 01.
  - `g07`, `g09`, `g11` and `g12` are Gemini edits.
  - `pleased` was cut from a pose sheet.
  - `m1`–`m5` are generated in-betweens: eyes popping and the hand rising, half recoil, delight sinking into the swoon.

## Checks

- `tools/loop_gate.py`: PASS. Seam 0.46 against a median step of 0.28; -14.5 LUFS; true peak -3.2 dBFS.
- `--validate` catches 4 of 5 planted faults. As with NO SWEAT, the fade into the seam walks through.
- Nothing moves under the title, and no item shows below the window.

## Cold-viewer mute tests (5 Dec)

**Round 1** (two viewers):
- Both read the officer, the fish disgust, the rose and the loop.
- Both took the perfume for a smug grin.
- Neither could tell what happened to the goods after the check: all three dropped into the hopper and came back.
- The fix: the rose and the perfume now pass through the gate; only the fish drops.

**Round 2:**
- Both read the rose as let in and the fish as rejected.
- Both still felt items came straight back. The fix: each new item now enters on the next inhale, drawn in from outside past the nose tip.

Not re-tested after the entry and perfume-size changes. Nobody has watched it with sound.
