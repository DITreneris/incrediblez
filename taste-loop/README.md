# taste loop (working title)

16 generated frames `taste_01..16` (1080x1920): a crowned brain on a velvet cushion, a crown on a telescoping rod
under a brass arm, a silver spoon with a sugar crystal on a wall pivot, a tongue on an engraved silver plate,
a red thread over two pulleys from the plate's lever to the arm, a gothic gilt cabinet.

## Measurements (2 Dec)

- **The 16 are 8 pictures played forward and back.** Frame k equals frame 17-k pixel for pixel (9 = 8, 16 = 1).
  So the "seamless" join 16→1 is 0.0 because 16 *is* 1, and the film undoes itself: the crown goes back up and the
  spoon lifts away with the sugar still on it.
- Steps between the 8 pictures: 3.8, 4.3, 4.8, 8.2, 8.1, 8.7, 6.7. Too big to play as frames at 30 fps.
- The still parts boil: the arch changes 2.9-6.5 against the mean picture, the base 2.8-6.0, the tongue 6-10.5
  (redrawn texture each time), the plate 6-10.
- What really moves (change maps against picture 1): the spoon swings down to the tongue's tip (1-3) and rests
  there (4-8); the crown comes down its rod (5), touches the brain (6), fits over it (7) and is pressed down with
  the brain bulging out of it (8). **The thread and the arm do not move** (thread within 1-5 px, arm within 7 px):
  nothing in the pictures causes the crown to fall. The sugar never leaves the spoon; the tongue never reacts.

## Build

**A puppet from one master and its edits** (the "sixteen renders" case, here eight). Picture 1 is the master and
the plate; the spoon is cut once and turned about its wall pivot; the crown is cut once and slid down its rod;
the crown-on-brain layering (front band before the brain, back band behind it) and the bulge come from pictures 7
and 8, used only inside the crown/brain zone. The thread, the arm and the sugar are drawn on the clock.

## Open decisions (for the grill)

1. The reset: how the crown gets back up and a new crystal arrives without rewinding.
2. The cause: what makes the crown fall (the thread is the obvious linkage; it must visibly act).
3. The tongue: does it take the sugar (a curl / lick), drawn by warp or from one new edit.
4. Frame 0 / the thumbnail: the crowning, or the spoon arriving.
5. Title and music.

## Tongue-curl edits (Gemini, asked as an edit of picture 4)

Registered to picture 4 (ECC affine; all three are 1438-1449 x 2576, scale 1.00). All three are full redraws
(correlation 0.91-0.95, the arch and base off by 7-8 against the master), so only the tongue zone may be used.

- **A** (corr 0.926): the curl works, the spoon is empty, but the whole tongue is rebuilt bigger and swollen
  (pedestal zone 11.3). Backup.
- **B** (corr 0.907): **rejected.** A mouth with lips appeared under the pedestal and the spoon was redrawn with a
  second, hanging handle (two spoons).
- **C** (corr 0.954): **the pick.** The tongue's left half keeps the master's shape, the tip curls up at the
  right front with the crystal on it, the spoon is empty and resting where it was (tongue zone 17.6, pedestal 8.1).

Use: the tongue zone of C only, tone-matched to the master, feathered across the plate. Flat → curled cannot be
morphed (two tongues); it is a one-frame swap on a beat, the lick being fast. The crystal on the spoon sprite
vanishes on that frame and C's crystal on the curl carries on. Board: `board/tongue_curl_edits_vs_master.jpg`.

## Grill 1 picks (2 Dec)

The crown lasts as long as the sugar (the crown lifting as the crystal melts is the story, not a rewind); a sugar
bowl to reload the spoon (one edit); the thread goes slack (the tongue curls up, its weight leaves the plate, the
lever rises, the crown falls by its weight; the tongue flattens, the thread goes taut, the crown is lifted - true
to the arm as painted, pivot between the thread and the rod); swell, glow, glisten; frame 0 = the crowning
(landing spread over the last frames); title SWEET TOOTH; music playful from the start (pizzicato and bassoon).

## Sugar-bowl edits (Gemini, asked as an edit of picture 1)

All four registered to picture 1 at scale 1.00, correlation 0.93-0.94; all are full redraws (arch 9.3, crown
9.6-10, the tongue rebuilt wider), so only the bowl zone is used. The spoon (radius 388 px about its hinge at
985,858) reaches every opening (317-335 px from the hinge): its bowl dips 55-70 px below the rim.

- 1: a tall beaker on the plate. 2: a small cup on the plate, the smallest at phone size.
- 3: a two-handled sugar bowl on feet, on the plate. Backup.
- **4: the pick.** The largest and most readable (two handles, a foot, heaped crystals), and it stands on the
  shelf beside the plate, not on it: the plate is the scale pan whose lever works the thread, so the bowl must not
  weigh on it.
Board: `board/sugar_bowl_edits_vs_master.jpg` (yellow: the spoon's reach).

## Stills (2 Dec)

`src/stage_a.py` (the plate and the parts), `src/look.py` (spoon, lever, thread, bowl, title, maker's plate as
functions), `src/stills.py` (frame 0 and the rest pose). Board: `board/stills_parts_board.jpg`,
`board/still_f0_crowning.jpg`, `board/stills_phone_270.png`.
- Plate: picture 1 with the spoon, the crystal, the crown, the rod below its sleeve and the thread removed; rebuilt
  by inpaint plus the wall's own grain. A first grain patch had the spoon handle in it and tiled a ghost handle.
- Frame 0: the crowned brain from picture 8 with a warm glow, the curled tongue from edit C (its own spoon kept
  out of the zone), bowl 4, the lever lifted 7 deg, the thread slack, our spoon turned 7 deg and empty.
- The empty spoon's bowl is edit C's empty bowl (same angle and size, 32 px lower), traced and shifted: inpainting
  the crystal left a white lump, a mirrored front half pulled in the dark underside, a painted fill read flat.
- Title SWEET / TOOTH, Cinzel Black 74, box x 665-979, y 520-659: between the hanging crown (to x 637) and the
  gilt column; at 86 px it ran into both. Maker's plate on the shelf front under the tongue's tip.

## Parts v2, after the review (2 Dec)

The review (ChatGPT, on the stills and the parts board) checked against measurements:
- **Right:** picture 8's rod hangs at x 502, picture 1's at x 566 (64 px apart), so the frame-0 swap hung the crown
  from the wrong place; picture 8 is dropped. The crown is now two layers around picture 1's brain: it hangs
  above eye level, so the ring under the jewelled band is the inside of the band's back and goes behind the brain.
  The band (201 px) is narrower than the brain at its widest (213 px): it settles at y ~680, a drop of ~104 px.
- **Right:** the arm must move. It tips 8 deg about its pivot; its right side is only 69 px, so the rest of the drop
  is the inner rod sliding through the sleeve. The thread now runs from the moving eye.
- **Right:** the crystal is its own sprite (traced: a brightness mask took spoon glints and lost the darker facets;
  the tongue-red reflections in it inpainted).
- **Wrong:** its diagram has the thread pulling the left end down while the rod also goes down (impossible with the
  pivot between them); the spoon does reach the bowl (345 px against 321-333).
- Tongue: Tomas picked A, picture 1's tongue deformed in code (root fixed, tip lifts, sides scoop). Blocked: the
  plate under the tongue does not exist in any picture; rebuilt from the rim it showed streaks, pink and an
  outline. Asked for one edit: picture 1 with the tongue removed.

## Clean plate (Gemini, picture 1 with the tongue removed) and the tongue lick (2 Dec)

Three edits registered at scale 1.00, correlation 0.89-0.90, the plate beside the tongue off by 10-12 in tone.
- **3: the pick.** Its lever is picture 1's lever continued under the tongue to a hinge at ~(395, 1232): the
  lever's pivot is under the tongue's left edge (the tongue rests on it). The lever now turns about that hinge:
  picture 1's pixels where it shows, edit 3's under the tongue.
- 1: the lever ends in a loose curve, no hinge. 2: rejected, a vertical post under the tongue that picture 1 lacks.
- Every frame is built on UNDER_T (the plate with no tongue and no tongue shadow, edit 3 tone-matched in a zone
  that includes the old shadow on the shelf); the tongue, flat or licking, is always drawn on it with its own
  shadow. Swapping only a band round the tongue left the old tip's outline on the shelf.
- The lick: root fixed; beyond 55 % of the length the tongue is foreshortened (the tip lifts toward us), a dark
  crease at the fold, a paler rim at the lifted edge, the sides scoop in, the whole draws back 7 %.

## Motion v1, strips (2 Dec)

`src/timeline.py` (the clock), `src/stage_b.py` (frames; `--half` for 60 fps). 1.2 s a frame at 1080.
Boards: `board/strip_overview_v1.jpg` (every 3rd frame, a row per bar), `board/strip_delivery_v1.jpg` (every frame
188-6). The spoon dips to 49 deg (its bowl at 840,1182, under the sugar heap, the bowl drawn in front of it).
- Measured: median step 0.13, join 0.49 (the landing; largest step 0.71, the spoon leaving the bowl), 118 of 225
  frames near-still (step < 0.15), bars 0.06 / 0.20 / 0.30 / 0.15 / 0.24. Bar 1, the crowning, is the stillest
  bar of the film: the punchline holds, but at feed size it is a still picture for 1.5 s.

## Motion v2, after the second review (2 Dec)

The second review (ChatGPT, on the v1 strips) against our frames: right that the lick squashed the tongue into a
square cushion (both reviews), that the sugar was a static lump 198-224, that bars 1 and 3-4 sat still (we measured
118 of 225 frames near-still), that the spring's left end came off its bracket, and that a signal up the red cord
would show the cause. Wrong on 24 fps (we are 30, 7.5 s) and on "a consistent spoon pivot" (one hinge already);
a rigid spoon on one hinge cannot keep its bowl level and tip it as well.
- The lick: picture 1's tongue bent, not crushed. The root stays; below 28 % of the length the tongue turns up
  to 17 deg toward the sugar, the tip lifted (seen 12 % shorter). Length, width and the groove are kept; the
  strip it uncovers is plate edit 3. (First render swung it away from the sugar: the sign.)
- The sugar: 11 grains (the crystal sprite at 0.30-0.48), in the spoon from the dip, sliding off its lip one by
  one (193-198) as the spoon tips 13 deg and holds, bouncing on landing, slumping, each melting on its own clock
  (smaller and glassier), three stragglers into bar 2, a wet shine spreading under them.
- Bar 1: the tongue savours (0.86-1.0 on each beat), the glow pulses with it, grains melt from the first beat,
  the crown shivers on landing (2.2 px, frames 0-9).
- The cause: a warm bead runs up the cord from the lever's ring to the arm's eye (204-213); the crown is released
  when it arrives and falls 213-224. The spring compresses on a collar that slides along a drawn axle.
- Measured: median step 0.17, join 0.46 (largest 0.91, the lick), near-still 100 of 225, bars 0.13 / 0.18 / 0.30 /
  0.14 / 0.31. Boards: `board/strip_overview_v2.jpg`, `strip_delivery_v2.jpg`, `strip_crown_v2.jpg`.

## Motion v3, after the third review and grill 3 (2 Dec)

Third review (ChatGPT, Lithuanian, on the v2 strips): right that the crown had no weight (the brain swelled
*taller* under it, no dent, no contact shadow, no cushion), that the crown needed contact and press phases, that
the grains read as one white patch from ~210, that the brain should come back later than the crown. Already done
before it: the pulse travels the cord, one spoon hinge. Not taken: a 3-5 deg tongue (invisible at phone size).
Grill 3 picks: A, greedy pleasure (the pressed brain flushes and glows; the joke stays "the crown lasts as long
as the sugar"); squash -14 % height / +9 % width (-10 % is ~3 px on a phone); contact at 219, pressed hardest on
0; 8 grains with two big ones. Measured, not asked: a 25 deg pour puts the spoon's bowl on the tongue's right
bracket at (720, 1102), so 16 deg and a 1.5 deg settling swing.
- The press: the brain is warped about its seat (bottom fixed): height x0.86, width up to x1.09 (most at its
  middle), narrower right under the band (the dent), a contact shadow under the band; the cushion gives 5 px and
  everything on it sinks. The original brain is taken out of the background (wall from 150 px above, toned).
- The crown: free fall 209-219, contact 219, pressed 219 -> 0 (104 -> 118 px, easing out), held through bar 1
  breathing on the beat, lifted 48-84; the tissue comes back 3 frames behind it. Pulse 201-209.
- Sugar: 8 grains (0.45-0.60, two at 0.85 / 0.75), spread over ~95 x 44 px, wet edges from the moment they land,
  sliding toward a dent in the tongue under the heap.
- The spring is a torsion spring on the tongue's axle: its coils bunch and travel as the tongue turns, both ends
  stay (a drawn axle and collar looked pasted on).
- Measured: median step 0.18, the seam 0.07 (it falls to 0.03 into 0 and rises after: the press runs through
  it), near-still 95 of 225, bars 0.14 / 0.21 / 0.30 / 0.14 / 0.34.

## v01 rendered with sound (2 Dec)

- `src/music.py`: pizzicato and bassoon in D major, oom-pah-pah. Bar 1 crowned (D, a note up on each savour
  beat, a twinkle), bar 2 the crown goes (G, the line walks down), bar 3 craving (A), bar 4 the near-miss (a
  nervous tremolo), bar 5 the bassoon walks up into the press; the D chord on 0. Every effect on a timeline event:
  the spoon's ratchet home (10), the arm's creak lifting the crown (48), a glassy tink as each grain melts, a wood
  knock and two sugar crunches at the dip (98-116), the twitch's slurp (152) and the crown's clink (156), the
  spoon's silver tink as it tips (190), a tick as each grain leaves the lip and another as it lands, the lick
  (199), a rising whistle as the pulse runs up the cord (201-209), air as the crown falls, a muffled clang and a
  wet squish at contact (219), the cushion's spring (221).
- After AAC -14.7 LUFS, peak -3.6 dBFS. Sharp-attack ticks pushed the AAC peak to -1.9 with any limiter; giving
  them a 1-3 ms attack brought it to -4.1 at the same setting. GAIN 12.2, LIM 0.55.
- `sweet_tooth_60fps_v01_1080.mp4` (450 frames, `--half`, ~7 s a frame with three workers) and
  `sweet_tooth_v01_1080.mp4` (225), with `_x3`. Gate PASS on both (seam 0.78 / 0.66 on the decoded files,
  sound wrap 0.03, tail +4.2 dB); `--validate` 5 of 5 on 60 fps (the repo gate catches the planted fade).
- Not checked: the sound is measured, not heard; the grains are ~7-9 px at phone width (14 for the big two).

## Cover (2 Dec)

`sweet_tooth_cover.png` from `src/cover.py`: frame 0 (the crown pressed hardest) pushed in x1.10 about (540, 930).
Frame 0 already fits both grid crops (title, crown, tongue, bowl and plate inside y 285-1635), but the carved base
panels took a quarter of the 4:5 thumbnail; pushed in, the machine fills it and the title stays at y 478-631.
Nothing moves under the title in the film (blurred max change in its box 5.1, the brain's glow at its edge).

## Final pass, grill 4 (2 Dec)

Tomas: the sound is good; the sugar a bit larger; finalize. Picks: sugar 1.3x, same 8 grains (scales 0.65-1.1);
the near-miss stronger; the spoon's shadow on the tongue and a deeper cushion (9 px); then render, gate, lessons, PR.
- Measured for the near-miss: at 5.5 deg the spoon's bowl hovers 4 px above the tongue's top edge; at 7 it
  touches. So the full spoon comes to 5.5 deg (140-159), the tongue reaches for it (bend up to 0.45, 148-174) and
  the spoon is snatched back to -3 deg (160-163) before it settles. Sounds: ratchet in (141), slurp (150), ratchet
  out (162).
- Strips before the render: `board/strip_final_nearmiss.jpg` (135-179), `board/strip_final_sugar.jpg` (190-27).

## Final (2 Dec)

`sweet_tooth_60fps_final_1080.mp4` (450 frames) and `sweet_tooth_final_1080.mp4` (225), with `_x3`; the cover
`sweet_tooth_cover.png` redone with the larger sugar. Gate PASS on both (seam 0.79 / 0.67 on the decoded files,
sound wrap 0.04, tail +4.3 dB), `--validate` 5 of 5. -14.6 LUFS, -3.8 dBFS (GAIN 11.6, LIM 0.55). Frames pulled
from the file: `board/final_frames_from_file_270.png`. Lesson 282.
