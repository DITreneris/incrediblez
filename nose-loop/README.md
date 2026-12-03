# BREATHE

A 7.5 s seamless loop (1080×1920, 30 fps, 225 frames) from the "nose" set of generated stills: a
brass brain-shaped fan on a nose, an amber drum with a rotor, a rod, leather bellows lungs, in the
anatomical-machine series.

**What it says:** a sneeze shuts the mind.

| | |
|---|---|
| 0.0–0.6 s | held breath at the top: fan open, lungs swollen, nose hairs trembling (the thumbnail) |
| 0.57–0.67 s | everything freezes |
| 0.67–0.77 s | **the sneeze**: the fan snaps shut, the lungs empty, the machine jolts, mist and hairs blow out |
| 0.77–2.1 s | recoil (the rotor bounces back twice) and a breath in |
| 2.1–5.8 s | a calm breath, then a breath out |
| 5.8–6.9 s | the caught breath: three hitches in |
| 6.9–7.5 s | held, into frame 0 |

## v2: the ghost, the nose, the plate

| | |
|---|---|
| Ghost | when the fan folded, a light fan-shaped patch with a dark rim stayed on the wall: the repaired plate stopped 30 px from the fan while its painted shadow reached about 70. It now reaches 80 px with a softer edge; behind the closed fan the patch measured 63 and 48 against a wall of about 30, now 35 and 29 |
| Nose | in the held breath the nostril wing flares about 6 % and the tip lifts (the "ah..."), held through the freeze; on the snap it pinches back past rest and settles (`timeline.flare`, a warp of the drawing) |
| Spray | the sneeze leaves as a fine spray of streaks and 140 droplets that a phone can see (420 particles, was 260); kept as spray, not a cloud |
| Plate | harder engraving, as on the heart and pain loops |

Framing kept as it was (the fan's top edge sits under the apps' top bar, by choice). Sneeze timing
unchanged, so soundtrack A is reused.

60 fps: `python3 src/rig.py --size 1080 --fps 60 --part k/n` draws every half step of the same clock
(450 pictures in `build/f60`, not interpolated; every second one equals the 30 fps picture) and
`python3 src/encode.py A 60` muxes them.

Measured on the encoded files: 30 fps join 0.61 against a median step of 1.52; 60 fps raw join 0.06
between 0.07 and 0.07; -15.4 LUFS, peak -2.9 dBTP after AAC; `tools/loop_gate.py` passes on both.

Known: a faint horizontal wisp of the closed fan's own shadow at its lower left. The sound is
measured, not heard.

## The 16 frames

They are not 16 assets: 9 poses played forward and back (frames 10–16 repeat 08–02, difference
0.10–0.16). Only nose_01 (open) and nose_09 (folded) are drawings; the in-betweens are generated
warps with a ghost rod, a red ghost between the lungs and a rod that changes length. So the loop is a
puppet built from nose_01, with nose_09 used only for the folded angle.

## How it is built

- `sources/A_master.png` = nose_01, `B_folded.png` = nose_09, `P_clean.jpg` = an edit of nose_01 with
  the fan, pivot, rod and crank arm removed, `S_sneeze.jpg` = an edit with the hair blown out (not
  used any more). `src/prep.py` aligns the edits (affine ECC) and relights the plate's wall under
  the fan with a smooth surface fitted to the master's wall. Sources are not in the repo.
- **One clock** (`src/timeline.py`): frame → rotor turns → a crank-rocker linkage (crank 77 px, rod a
  constant 439 px, the fan's driven leaf as the rocker). One rotor turn is one breath. The lungs
  follow the fan through a damped spring (3.4 Hz), so they lag and overshoot.
- **Fan**: 16 rigid leaves cut along its own drawn seams, each turning about the pivot and sliding
  under the leaf inside it, with contact shadows. The knobs are cut out and drawn round.
- **Crank**: a spoked brass disc on the rotor carries the pin, so the drive reads at phone size.
- **Lungs**: up to 21 % narrower at the belly, emptying from the bottom fold up, the deep folds
  darkening; collars and the T-base stay fixed.
- **Hairs**: four tapered hairs drawn in code (the generated tuft read as textile).
- **Sneeze**: freeze, snap in 3 frames, an 8 px jolt of the machine inside its frame, mist and
  droplets, leaf rattle.
- **Maker's plate** PROMPTANATOMY.APP on the wall under the nose.

Sound (`src/sound.py`), on the same clock: breath shaped by the lungs' flow, three hitches, a
whistle in the held breath, three frames of silence, the CHOO (burst, thump, brass clang, rattle),
rotor ticks, leather creak and a drone at 48/72 Hz that closes on itself. Look-ahead limiter over
three cycles, the middle kept. **A** (posted) is the machine alone; **B** adds a quiet synthetic
oboe in G minor (`python3 src/encode.py B`).

    ./build.sh        # needs the files in sources/

Loop gate: seam 0.6 against a median step of 1.5; −15.4 LUFS, peak −2.9 dBFS after AAC.

Not checked: the sound was measured, not heard by anyone but its maker; no cold mute test on the
final cut.
