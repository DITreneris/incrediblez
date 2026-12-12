# FULL DISCLOSURE — 7.5 s loop from 16 generated frames

A wall cabinet: a brain behind an iron grille at the top, a brass pointing hand under it, two kidneys
feeding a translucent bladder through tubes, an ivory fist on a crank at the bladder's side, a brass tap
into a stone bowl, a candle on the left, a half-open door on the right.

## Measurements (`src/measure.py`, 266x266 mean |diff|)

| | value |
|---|---|
| step between neighbours | median 0.96 (0.00 to 1.99) |
| join 16 → 01 | 0.60 |
| still areas (candle, kidneys, bowl, cabinet, walls) | **0.0 in every frame**, pixel-identical |
| frames 05 and 06 | identical (step 0.00) |
| brightness | 47.8–48.6 |

**Build:** not sixteen renders and not one cycle to keep. One master with sixteen local edits: only four
zones ever change (map: `board/changed_map.jpg`). So: one plate (frame 05), and every moving part a rig
on the frame clock, posed from the frames.

## What the frames show, zone by zone

| zone | frames | what happens | usable as is? |
|---|---|---|---|
| grille over the brain | 07–14 | the grille slides right into a pocket in the wall; the window opens | no: frames 07 and 13 show **two brains**; the slide has 4 positions |
| brain | 08–12 | bigger, leaning to the opening | pose reference only |
| brass pointer + slot | 08–13 | the hand drops, a slot opens above it | two drawings, rig as a hinge |
| fist on crank | 01–03, 10–15 | the crank arm turns a little | one cut-out, turned about its pivot |
| bladder | 09–16 | squeezed and shifted; the wood behind it is redrawn | warp in code; wood from the plate |
| tap handle + stream | 08–13 | handle turns; a thin stream into the bowl (10–11) | handle rigged, stream drawn |
| door | 02–03, 10–15 | edge moves 1–2 px | hinge rig, small |
| candle | none | flame never moves | flicker in code |

## Story the frames imply (cause and effect)

The fist wrings the crank → the bladder is squeezed → the pointer drops (accuses) → the grille slides
open → the brain leans to the opening (confesses) → the tap opens and the bowl receives → the grille shuts.
Confession as relief. The kidneys refill the bladder through the tubes, so the loop restarts by itself.

## Plan (to be grilled)

- Clock: 225 frames = five bars of 3/4 at 120 BPM.
- One image needed before stills: frame 01 with the grille removed, brain fully visible (to uncover the
  brain as the grille slides). Everything else comes from the frames and code.
- Open decisions: frame 0 (rest or release), the build across the bars, title wording and place,
  layout (the bowl and stream sit at y 1500–1780, inside the apps' caption zone), maker's plate place.

## Grill (1 Dec): picks

| decision | pick |
|---|---|
| material | the 16 frames + edit E3 (third of four), E3 only inside the window: the edits are full redraws (static parts correlate 0.80-0.95), E3 keeps the slot, its brain sits whole in the window |
| driver | pressure chain: kidneys fill the bladder → it pushes the brass rod → the pointer tips → the lattice slides open → the brain confesses → the fist wrings → the tap opens → relief → refill |
| frame 0 | the release |
| bars 2-5 | refill, two false starts (bars 3, 4: rattle, the lattice holds), bar 5 gives |
| layout | 0.80, lifted: the bowl ends at y 1524; the painting's edge sinks into the dark |
| title | FULL / DISCLOSURE, one gold layer on the dark wall right of the tap |

## Stage A (stills)

- `src/stage_a.py`: plate = frame 05. E3 registered (affine ECC, 0.7 px), tone-matched in the cell (brain and darkness
  separately), sharpened to the master. Masks: lattice (geometry), brain (E3, L>32), pointer (L>44 in a polygon),
  rod, crank+fist (GrabCut), tap arms. Underlay: the wall behind the fist and its shadow rebuilt from the same
  columns 190 px higher (the grain runs vertically), toned by the wall around it; the base plate under the arm from
  brass; the recess behind the hand one smooth back; the tap's knob kept.
- `src/rig.py`: `pose(lat, brain, hand, rod, crank, tap, blad, glow, flow)`. The lattice slides right behind the
  iron ring (the ring stays, as frames 09-11 show). The bladder is a smooth warp (brackets, collar, neck fixed),
  -0.12..+0.09 tested without tearing (`board/bladder_range.jpg`). Rest pose = plate except the cell.
- `src/look.py`: layout, title, the maker's plate on the ledge under the brain box, candle flicker (whole cycles
  per loop), finish.
- Boards: `still_f0_release_1080.png`, `still_phone_270.png` (release | rest), `parts_strip.jpg`.

## Motion v1 (strips only, no video yet)

- `src/timeline.py`: 225 frames, five bars. Bar 1 the release (lattice open, brain lunged, tap running, fist wrung;
  the bladder collapses +0.10 → -0.14, the bowl lights like a lantern, the brain sinks in relief, the lattice slides
  shut and clacks on 45). Bar 2 the refill: a drip down each tube on every beat (kidneys squeeze 3 %), the bladder
  steps up to +0.12, its glow throbs on the beat when full. Bars 3, 4: false starts on 90 and 135 (lattice jerks
  45 / 80 px open and the latch snaps it back, finger +10 / +16°, fist -18 / -26°, brain presses 6 / 9 %).
  Bar 5 builds into the slam on frame 0.
- First pass was too quiet (ECHO CHAMBER lesson): 208 of 225 frames near-still at phone width, a 7 px rattle =
  1.4 px on a phone. Motion is now sized in phone pixels: lattice 48, fist 25, finger 12, bladder 12, brain 7.
- Join: 1.42 = the largest step in the film (the slam), the steps before it rise into it (0.31 → 0.88).
- Title rule: the tap's right arm ended under the "D" at rest and left it as the tap turned; DISCLOSURE tightened,
  overlap with every moving part on every frame now 0.
- Boards: `v1_frame0_1080.png`, `v1_bar1_10fps.jpg`, `v1_falsestart_bar4.jpg`, `v1_join.jpg`, `v1_overview_phone.jpg`.

## Render v01 (1 Dec)

- Sound (`src/music.py`), at Tomas's word ("turi būti kaip upelis čiurlena", it must babble like a brook): no waltz.
  A brook: ~95 bubbles a second (rising sine chirps, 380-2400 Hz) over band noise around 900 Hz, one cycle of
  events placed in all three cycles and the noise tiled, so it closes. Over it a harp rippling six notes a beat,
  Dm | Dm | Gm | A | A7, a low string on each downbeat, a high celesta line. On the clock: the slam and the pour on 0,
  a sigh, the clack on 45, a plink on every drip, ratchet + scrape + snap on the false starts, the build in bar 5.
- Events were placed at `int((t+k*L)*SR)`: cycles 2 and 3 differed by one-sample offsets. Now `round(t*SR)+k*n`;
  cycles identical (max diff 0.0).
- After AAC: -14.0 LUFS, peak -3.0 dBFS. 225 / 675 frames counted in the files.
- Gate: first run failed L1: the join (1.78) was bigger than any step inside (1.13): the last 99 px of the lattice,
  the stream starting and the bowl lighting in one frame. The slam now spreads over 221-224 (the lattice gives to
  194 px, the first spurt comes as the tap turns): join 0.83 by our measure, L1 passes (1.26 vs 1.29).
  L2 fails at the join (height x0.98, width x1.06). Join moved to 135 / 90 / 45: x0.88 / x0.91 / x0.85 and
  width x0.66 at 45, so L2 measures the hits, not a seam. `--validate`: 5 of 5 planted faults caught.
- Frames rebuilt after the last change: 208-224 and 0-2 (the change touches 214-224 only).
- Not checked: nobody has heard it; the brook is synthesised.

## Motion v2 (after the second grill, 1 Dec; strips only, no video yet)

Audit of v01: the stream 1.3 px on a phone, the bowl changing on 13 frames, 146 of 225 frames near-still, no liquid
in the glass, the brain only scaling, the release over in under a second. Picks: the bowl fills and drains; a liquid
level with slosh; the brain flushes then pales; the release runs two bars; the slam shakes the room.

- Clock: bars 1-2 the pour (level in the glass 1.0 → 0.06, bowl fills, brain red → pale, slumps, a breath of mist,
  the fist keeps wringing; tap shuts 60-74, lattice 70-90). Bar 3 fast refill (16 drips, twice a beat), the bowl
  seeps away by 205. Bar 4 one false start on 135 (the level sloshes). Bar 5 the build and the slam.
- Room: the cabinet's jolt starts on frame 1, not 0, so the join stays small (0.55; largest step inside 5.86, the
  jolt); door swings further open and settles (it only ever covers wall), candle ducks and flares, dust falls,
  kidneys squeeze 5 % per drip.
- Measured: median step 0.23 (was 0.15), near-still frames 76 (was 146); bar 2 is still the quietest (0.18).
- Limits: the bowl is seen almost edge-on, so its level is a thin glowing sliver; the stream is still short
  (the spout ends inside the bowl).
- Sound: moved with v02–v04 timing (see music / music_v3 notes above).

## Motion v3 (third grill, 1 Dec; strips only)

Picks: shorten the spout; the last drops; halve the jolt.
- Spout cut at y 1518 (was ending inside the bowl); the bowl's back and the wall behind rebuilt from 66 px to the
  left, a dark mouth drawn. Stream from the mouth to the liquid's surface (45 px in master space when the bowl is
  empty, shorter as it fills), 6-15 px wide, with a ballistic splash crown.
- Bar 2: the main pour tapers by frame 48, then three spurts on 52 / 64 / 76 (0.75, 0.52, 0.32), each with a last
  wring of the fist (-17, -13, -9 deg) and a step down of the level; single drops fall on 86, 97, 112. Tap shuts 82-90.
- Jolt 3 px (was 6).
- Measured: median step 0.26, near-still 63 of 225 (v01: 146), bars 0.53 / 0.29 / 0.24 / 0.39 / 0.26, join 0.54,
  largest step inside 4.08 (the jolt). Title clear of the stream (stream x 438, letters from x 517).
- Limit, said plainly: the stream is still the smallest actor (about 9 px tall on a phone); the bowl's level and
  glow carry the pour.

## Render v02 (1 Dec)

- Motion v3 with the sound cues moved to its clock: the pour to frame 48, three spurts (52, 64, 76) each with a
  ratchet, single drops (92, 103, 118), lattice clack on 90, sixteen refill plinks, the false start on 132-144.
- After AAC: -13.7 LUFS, peak -3.1 dBFS; 225 / 675 frames; cycles of the sound identical.
- Gate: PASS on all six (L1 join 1.01 vs largest step 3.36; L2 x0.98 / x0.99, 0.2 px).
  `--validate`: 4 of 5; the planted fade into the seam walked through L5 (the known hole, lesson 276). Measured
  directly: wrap step 0.029, last 0.3 s is -0.9 dB against the film: no fade.
- Not checked: nobody has heard it.

## v03 (2 Dec): final polish, 60 fps, grid-safe cover

- Title: DISCLOSURE 46 px (was 38), the block between the tap column and the ajar door; nothing moves under it.
- `full_disclosure_60fps_v03_1080.mp4` (450 frames, `--half`, same brook sound) and `full_disclosure_v03_1080.mp4`.
  Encode: `bash src/encode.sh build/out60 60 full_disclosure_60fps_v03`.
- The jolt is interpolated at half frames. Join 0.29 at 60 fps on the PNGs.
- Gate: PASS on both. The 60 fps file first failed L4 on a 0.3 floor that assumed 30 fps; fixed in
  `tools/loop_gate.py` (floor x 30 / fps). `--validate` 4 of 5 (the planted fade, the known L5 hole).
- Cover: `full_disclosure_cover.png` from `src/cover.py`, inside the TikTok 3:4 and Instagram 4:5 crops.
- Not checked: nobody has heard it.

## v04 (2 Dec): playful music, final 60 fps

Tomas: the brook's harp was "very dramatic"; grill 4 picks: keep the brook, a new tune on top; pizzicato and a
staccato bassoon; a spring instead of the boom on the slam; the tune follows the picture.
- `src/music_v3.py`: D major, oom-pah-pah D | D | G | A | A7. A pizzicato run down while it pours, one note per
  spurt, one step up per refill drip (A3 to B5: the fuller, the higher), the false start's held bassoon note cut
  by the clack on 144, the bassoon walking up bar 5; on 0 a spring "boing", a wood block and a D. Boom removed.
- `full_disclosure_60fps_v04_1080.mp4` and `_x3`: `SND=build/snd3 bash src/encode.sh build/out60 60 full_disclosure_60fps_v04`.
- After AAC -14.3 LUFS, peak -3.2 dBFS; cycles identical; wrap step 0.004, last 0.3 s +2.6 dB (no fade).
- Gate PASS; `--validate` 4 of 5 (the planted fade, the known L5 hole).
- Not checked: the sound is measured, not heard by me; the synthesized bassoon is the risk.
