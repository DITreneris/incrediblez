# Ear loop (working title: ECHO CHAMBER)

An ear, a linkage of ivory ossicles, a brain on a balance pan, a rope over a pulley to a lever, a bronze
bell, in a gothic oak niche. 7.5 s seamless loop, 9:16, 1080×1920, 30 fps.
**Stage: measurements and plan (1 Dec). Nothing built.** Sources: 16 generated PNGs, kept local in
`sources/` as `ear_01.png` … `ear_16.png` (git-ignored). Built by `docs/rules-loops.md` §7–§10.

![the 16 frames](board/contact_sheet_16.jpg)

## Measured (`src/measure.py`, `src/reg.py`)

| | |
|---|---|
| Step between neighbours (266×266 mean abs diff) | median 8.42 |
| The join 16→01 | **14.04: larger than the median step. The set does not close** |
| Still areas between neighbours | cabinet top 12.2, left pillar 8.4, base 8.7, back wall 5.9 |
| The cabinet itself | shifts up to 35 px between frames; its right pillar stands anywhere from x 912 to x 1039 |
| Cause and effect | the brain's pan does not move (rope knot y 1061–1086, noise); the lever's knot sits at y ≈1343 in 11 of 16; the bell leans both ways (centre x 492–563) with nothing pulling it |

**Sixteen renders, not sixteen frames**: the heart loop's case (lesson 275), not SELF-MADE MAN's. The
build is a puppet from one master: `ear_01` (bell hanging straight, the narrow cabinet group, the
reference for the shifts). Every motion is code on the frame clock; the other 15 are reference only.

## The machine, as built

It hears its own bell. The bell strikes → rings of sound rise up the niche → the eardrum flutters →
the ossicles press the stirrup into the brain → the pan tips → its right end lifts the rope → the lever
swings the bell → it strikes. One cause per effect, shown travelling.

## Clock

225 frames = five bars of 3/4 at 120 BPM, 45 frames a bar, 15 a beat; one strike per bar.

## Needed from Tomas

One edit of `ear_01`: the bell, its yoke-lever and the rope removed, the niche's back wall continued
behind them (prompt in the reply of 1 Dec). The bell, lever and rope are then cut once from `ear_01`
and moved, and the rope is drawn in code.

## 1 Dec: the stills from Tomas, checked (`src/check_edits.py`)

Four pictures, all 1449×2576 except empty B. Structure correlation with the master after alignment
(affine ECC with the moving parts masked out; heart-loop threshold about 0.95):

| | shift | cabinet top | left pillar | ear | brain | verdict |
|---|---|---|---|---|---|---|
| **master** (new, larger; not ear_01: mean diff 6.6 at 1080) | | | | | | **the master** |
| empty A | 0.1, −0.3 px | 0.984 | 0.952 | 0.991 | 0.857 | **used, in the bell and rope zones only**: its brain was redrawn and its post cut short |
| empty B | −5.1 px, ×1.007 | 0.981 | 0.939 | 0.991 | 0.843 | rejected: shifted, rescaled, and it invented a carved pedestal to the floor |
| pressed | 0.2, 0.1 px | 0.984 | 0.951 | 0.951 (eardrum, meant) | 0.962 | **used, inside the linkage zone**: the linkage straight, the stirrup sunk deeper |

## Stage A (`src/stage_a.py`, `src/rig.py`)

- **Plate**: the master, with empty A taken only where the bell, lever and rope were; the edit was
  darker there, so the master's low-frequency tone is carried into the hole. The pan's post and the
  bell's iron yoke stay from the master as a fixed layer; the pulley's wheel stays from the master.
- **Bell**: the convex hull of the bell plus its rim, cut once from the master; it turns about its
  axle (690, 1842). The clapper is its own sprite and lags. The lever turns about its hub with the bell.
- **Rope**: drawn in code from the pan's knot over the pulley to the lever's knot.
- **Linkage**: two held drawings, rest (master) and pressed.

`board/puppet_v1_four_poses.jpg`: bell −12°, 0°, +12°, and the pressed linkage.

## 1 Dec: rig v2, after the mechanical audit (Tomas picked option A for the bell)

`src/rig2.py`, `src/timeline.py`. What changed against the audit's points:

- **One axle (A):** bell and lever are one rigid body turning about C (680, 1837). The yoke, the post and
  the pan's bracket are a fixed layer from the master.
- **Force goes the right way:** the eardrum presses the stirrup, the pan tips stirrup-side down, its
  rope end rises, the rope lets the lever down and the bell swings back (wind-up). The stirrup
  releases, the pan rebounds, its rope end comes down and yanks the lever; the bell flies out past what
  the rope holds (the rope goes visibly slack) and strikes. My first plan had it backwards.
- **Constant rope length:** for every pan angle the bell's angle is solved so the rope neither
  stretches nor slacks; slack only when the bell swings past it, drawn as a sag of the spare length.
  The pulley turns by the left strand's travel.
- **Rigid bones:** malleus, incus and stirrup cut by GrabCut, split at the joints; the stirrup rides
  the pan, the eardrum gives half the stirrup's travel, the incus and malleus are solved exactly
  (no stretch, no gap). At rest the frame equals the master (0.33 in the linkage area).
- **Clapper:** its own piece hung from the crown, a damped pendulum driven by the bell; gain 5 against
  a 10° wall gives exactly one hit per bar, on the downbeat, and a rebound.
- **Angles, measured on the rig:** pan +2.6° / −2.0°, bell −1.4° to +6.4° (the rope's ratio in the
  painting is 0.57, so the audit's ±15–20° lever is not reachable; the strike reads by the slack
  swing and the clapper), eardrum up to 13 px, incus joint up to 39 px.

Boards: `board/v2_*.jpg`.

## Stage B (motion v3, strips only, no video yet)

- 225 frames built from the rig: `python3 src/stage_b.py OUT --from A --to B` (three workers, ~1.5 s a frame).
- Clapper strikes: exactly one per bar, on 0, 45, 90, 135, 180 (checked in the simulation, sub-frame contact).
  Bar 4 is the stall: the pan holds, the ear flushes, then the rope is yanked. The yank threw the clapper
  into the back wall (extra hits 177/181/186); fixed by moving the yank 1.5 frames earlier and lowering the
  clapper's gain to 1.5 over frames 170-176 (the hand on the rope damps it). Gain elsewhere 4.5.
- Built frames: median step 0.81, join 0.92 (one ordinary step), largest step 3.11 at 176 (the yank).
- Defaults taken on "proceed": title ECHO / CHAMBER right of the ear (Cinzel, #D2BA89); layout 0.70,
  up 30 px, sides and base mirrored; plate PROMPTANATOMY.APP on the back wall left of the bell
  (readable full-screen only); bar-4 stall with the ear flushing.
- Boards: `board/v3_overview.jpg` (every 9th frame), `v3_strike_bar1.jpg` (every frame 38-49),
  `v3_stall_bar4.jpg` (every frame 168-185), `v3_linkage.jpg`, `v3_phone.png` (270 px wide).

## Motion v4 (after the grill of 1 Dec; strips only, no video yet)

Picks: the bell swings free; the echo builds bar by bar; the brain jolts and swells; thick rings plus a hit;
the loudest strike is frame 0, released by a stall now in the last bar.

- The rope only kicks the bell. It swings out to 12 deg x level on a slack rope (the spare rope hangs as a loop
  below the knot), lands back on the taut rope on beats 1.5 and 2.5 (a tug on the pan), bouncing lower.
  It cannot swing the other way past about -1.7 deg: the rope and the bone linkage stop it. One-sided, honest.
- Levels of the five strikes: frame 0 = 1.0, then 0.45, 0.60, 0.75, 0.88. Stall in bar 5, release on frame 0.
- Clapper is now kinematic (thrown back by the kick, on the wall exactly on the downbeat, rings down).
- Brain: swell up to 3% from its seat (remap, weight zero at the stirrup and the knot), tug rock from the rope.
- Rings 8-16 px with glow, scaled by level; rim flash 2 frames; cabinet shake up to 7 px, title does not shake.
- Measured: median step 1.43 (was 0.81), near-still frames 41 (was 98), bell 14 deg of travel (was 6.6).
  The join step is 7.34: that is the hit itself (strike steps on the other bars: 3.9, 5.0, 6.0, 6.7).
- Boards: `v4_five_strikes_phone.png`, `v4_frame0_strike.jpg`, `v4_bar1_10fps.jpg`, `v4_stall_bar5.jpg`.

## Render v01 (1 Dec)

- `echo_chamber_1080.mp4` (225 frames, 7.5 s) and `_x3` (three cycles). Sound: `src/music.py`, a waltz with a bell
  on every downbeat at the picture's levels, thuds where the bell lands on the rope, a held breath in bar 5.
- After AAC: -14.1 LUFS, peak -3.0 dBFS. Wrap step in the sound 0.003.
- Loop gate: L1, L3, L4, L5, L6 pass; `--validate` catches 5 of 5 planted faults.
  L2 (subject across the join) FAILS: height x1.17. The join is the strike itself (flash, shake, bell flung out).
  With the join moved to the ordinary strike at 180 the same check fails harder (x0.58, 52 px), so L2 is measuring
  the strike, not a seam. Join step 6.35 against 3.9-6.7 on the other strikes.
- Not checked: the sound is measured, not heard; nobody has watched it with sound.
- Bug caught on the way: a loudness variable named L overwrote the loop length in music.py, so two of the three
  cycles were silent and the gate's L5 caught the dead tail.

## Render v02 (polish 1-3, 1 Dec)

- Stall: the ear's red 1.7x, the eardrum and bones tremble, the niche dims 10% and starts to lift during the kick.
- Light: a warm glow from the bell on the brain's underside and the back wall, scaled with each strike.
- Arrival: the rings push the eardrum in and light the canal (u 21-31), scaled with the strike.
- Loop gate: PASS on all six, `--validate` 5 of 5. Join step 7.82 (largest step in the film 7.96, frame 0 to 1).
  A first try with a 13% dim held to the last frame gave a join of 11.3; the dim now lifts over the last 4 frames.
- Sound unchanged from v01: -14.1 LUFS, peak -3.0 dBFS. Still measured, not heard.

## Render v03 (1 Dec): one bone inside the ear

Tomas saw it on a monitor, not on a phone: inside the ear the animation was "not full". Two faults, both mine:
- The pressed-eardrum drawing was cross-faded into the membrane, and that drawing has its own bone in another
  place: two bone tips for frames 22-36 of every bar. Now one membrane, warped: its rays follow the rig's bone
  tip and gather toward it when pressed, shaded deeper. The pressed drawing is no longer used.
- Red hairs beside the moving bone: the bone's edge and shadow left in the underlay (dilate 9), plus wood grain
  added onto skin. Inside the ear the fill is now 23 px wide and has no wood grain.
- Loop gate: PASS, `--validate` 5 of 5. Board: `board/v6_ear_inside_from_file.jpg` (frames pulled from the file).

## v04 (2 Dec): bigger title, 60 fps, grid-safe cover

- Title ECHO 92 px / CHAMBER 56 px (was 78/44), box x 690-1013, y 196-328; nothing moves under it.
- `echo_chamber_60fps_v04_1080.mp4` (450 frames, `--half`, same sound) and `echo_chamber_v04_1080.mp4` (225).
  Encode: `bash src/encode.sh build/out60 60 echo_chamber_60fps_v04`.
- Join fixes found by the 60 fps gate: the strike's shake is zero on frame 0; the stall dim is gone by the bar line.
  Join 2.55 at 60 fps (worst inside 3.77), 3.64 at 30 fps (4.75). L1, L3-L6 pass; L2 fails on every strike
  alike (it measures the flash). `--validate` 4 of 5 (frozen card: the known hole when the seam is small).
- Cover: `echo_chamber_cover.png`, from `src/cover.py`: frame 0 at ×0.88, ear, brain, bell and title inside
  the TikTok 3:4 and Instagram 4:5 grid crops.
- Not checked: the sound is measured, not heard.
