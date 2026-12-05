# SLIP OF THE TONGUE (tongue-loop)

A 7.5 s seamless loop (225 frames at 30 fps, five bars of 3/4 at 120 BPM) from 16 generated frames: a Renaissance
singer in profile, cut open like a cabinet with a hinged door. In the skull an operator at a brass lever by the brain;
in the mouth a viol and a lute player at a music stand, on the teeth; the tongue curls round a baton and conducts;
below, a larynx with strings on a post, and red bellows lungs in a wooden frame.

## Measurements (5 Dec)

`python3 src/measure.py`

- Steps between neighbours (266 px): 0.1 0.4 0.7 0.9 1.0 0.8 0.5 0.2 0.2 0.5 0.8 0.9 0.9 0.8 0.6; **join 16 -> 1: 0.2**,
  the smallest step but one. One cycle that closes.
- Still areas do not boil: wall 0.1, velvet 0.0, face 0.0 against the median. Brightness 73.7-74.1.
- What moves (against the median): baton, tongue curl and lips 3.2-4.4 (one stroke: steep at 1, down to the lips at
  7-9, back up by 16); bellows 3.3-5.9 (two breaths); musicians 0.8-1.6 (heads, bow, lute hand); brain operator's
  lever 0.6-0.9 on frames 2-6 only, else 0.0; larynx 0-1.0.
- master_1 and master_2 are the same picture (difference 0.0): frame 1 at x0.875, cropped. No new information.

## Build

One cycle that closes, still areas stable: **keep the frames.** No median plate needed (the still areas are identical);
the moving zones are taken from the frames and timed by the clock: the baton/tongue pose chosen by the baton's angle
on the clock (flow only between neighbouring poses), the bellows on their own breath, the operator's lever and the
musicians on their own cues. One stroke over 7.5 s is far too slow for a conductor in 3/4 at 120 BPM, so the clock
re-uses the stroke on the beat.

## Grill (5 Dec)

| Decision | Pick | What it changes |
|---|---|---|
| The joke | The tongue drops the beat | The last stroke clips the lip, the baton flies out of the mouth, the band stops and glares, the operator pulls his lever, the baton comes back |
| Frame 0 | The baton in the air | The hit is before the seam; bar 1 flight and silence, bar 2 lever, gasp, catch, bars 3-5 conducting faster and deeper |
| New pictures | 2 Gemini edits of frame 1 | The band glaring; the tongue without the baton. The baton itself is drawn in code |
| The return | The gasp draws it back | It stays in frame in front of the face; lever -> bellows -> baton through the lips -> the tongue catches it |
| Title | SLIP OF THE TONGUE | Three lines on the wall right of the neck; plate PROMPTANATOMY.APP on the bellows' box |
| Sound | The music breaks off | A Renaissance dance in 3/4 (lute, viol) speeding up, cut by a wrong note at the hit; whistle and bellows through the silence; it starts again at the catch |

Left open on purpose: the singer's eye glancing down at his own mouth during the silence (a third edit).

## Stills and motion v1 (5 Dec)

- The sources are one picture with local warps: outside the moving parts the frames are identical. But the "breath"
  warps two ellipses that take in the neck's rim, the collar and the wall (to x 880) and smear the left edge. So the
  bellows are squeezed in code (`look.bellows`: the two pleated sides pushed toward the box by up to 26 px, the rim
  and wall untouched), and the wall right of the neck is free for the title.
- Baton measured on all 16 frames: rigid, 191 px above the grip at (685, 890), 61.3 deg (frame 1) down to 29.8
  (frame 7, the tip at the lip); 13 distinct angles. The mouth zone comes from the frame whose baton is nearest the
  clock's angle; in the air the baton is a drawn stick (one crisp stick: three sub-samples read as three batons).
- Gemini edits, registered with `python3 src/reg_edits.py sources/tongue_01.png 'sources/edits/*.jpg'` (shift at the
  eye under 0.25 px): **glare_3** (bodies closest to the sources; glare_2 grew a leg over the teeth, glare_1 a new
  sleeve) and **limp_3**. Gemini did not just uncurl the tip as asked: in all three the tongue hangs out of the mouth
  over the jaw. Kept: it is a bigger and funnier change (73 px at phone width) and it is frame 0.
- `src/timeline.py` (in CI): the hit at 214, so that frame 0 has the baton outside the lips; band frozen 214-218,
  glaring 218-66; lever 44-52; gasp 48-60 (bellows from squeezed to full); the baton hangs upright at (1004, 945),
  is drawn back from 48 and caught on 60; lows on 75..120 (each beat), 135..172.5 (every 7.5), 180..210 (every 5).
- Title 50 px at x 814-1066, y 1283-1429; largest change in its box (+12 px) over 225 frames: 1 level; plate 0.
- Phone travel (270 wide): beat strokes 9.7, bar-5 strokes 19.0, last stroke 25.9, baton to the hover 80.9, the
  tongue falling out 72.9. The bellows' sides move 6.5 px each: under the floor, a secondary motion.
- Audit: 225 frames, join 0.21, median step 0.24, worst 1.57 (214, the hit) and 1.42 (59, the catch): the two
  one-frame pose changes. Near-still 53 of 225, bars 21 / 15 / 13 / 1 / 3. Mean step per bar 0.13 / 0.26 / 0.22 /
  0.33 / 0.39.
- Boards: `v1_frame0_1080.png`, `v1_frame0_phone.jpg`, `v1_gag_strip.jpg`, `strip_bar1..5_v1.jpg`.

## Motion v2 (5 Dec): the eye and the cheap motion (second grill)

| Decision | Pick |
|---|---|
| The eye | 3 Gemini edits of frame 1: shut in a wince at the hit (214-220), down at his own tongue (220-38), at the viewer (38-48), up again with the gasp |
| Larynx strings | Bowed +-3 px, flipping each frame while the band plays; still in the silence |
| The limp tongue | Swings between limp_2, limp_1, limp_2 and rests on limp_3 (215-224) |
| The operator | Taps his lever on the first beat of bars 3, 4, 5; the big pull stays at 45 |
| Bellows | 36 px a side (9 px at phone width; 40 kinked the boards); the box and pipe lift 5 px |
| Notes | An eighth note leaves the lips on every low and floats up past the nose; the one at the hit breaks and drops; none in the silence |

- The eye edits came back re-cropped (one 2:3): `src/reg_feat.py` registers by SIFT + RANSAC similarity, then ECC.
  The wince takes the brow and the wrinkles (a larger zone); the two glances only the eye.
- Audit: join 0.28; near-still 23 of 225 (v1 53), bars 12 / 8 / 2 / 1 / 0; mean step per bar 0.18 / 0.37 / 0.37 /
  0.50 / 0.67. Largest steps are the gag's own one-frame changes: 2.11 (217, the tongue swinging), 1.96 (214, the
  hit), 1.57 (220, the eye opening downward), 1.42 (59, the catch). Title box: no change above 1 level.
- Boards: `v2_frame0_1080.png`, `v2_gag_strip.jpg`, `v2_phone.jpg`.

## Motion v3 (5 Dec): bar 1 (third grill)

| Decision | Pick |
|---|---|
| The band's second pose | A new Gemini edit of glare_3 (same bodies, only the hands: the lute player's hand thrown up, the bow pointing at the tongue), shown 15-30. glare_1 was drawn with other bodies and a red sleeve. Until it arrives the band holds glare_3 (`build/gesture_reg.npy` is picked up when present) |
| The limp tongue | One painted tongue (limp_3), its hanging part bent in code about the rim (hinge 665, 1010): it drops in raised 14 deg, swings a beat each way, decaying; a drop of spit leaves the tip on 0, 15, 30 and fades above the title |
| The baton | It tumbles once, lands across the tongue's tip (frame 13) and rides its swing like a see-saw; the gasp draws it off and back through the lips |

- The hanging tongue is cut by colour (redder than chin, rim and wall), holes filled (the highlights are not red);
  behind it frame 1's chin, rim and wall. Near the hinge nothing is removed: a dark crease showed there at first.
- Three painted tongues swapped on beats were the largest step in v2 (2.11); the bent tongue's largest is 1.19.
- Audit: join 0.39, worst 1.78 (214, the hit), 1.42 (59, the catch). Near-still 20 of 225, bars 10 / 7 / 2 / 1 / 0
  (v2: 23, 12 / 8 / 2 / 1 / 0); bar 1 mean step 0.23 (v2 0.18). The still frames left in bar 1 are 34-46: the
  swing has died down, the eye turns to the viewer at 38, the lever comes at 44. Title box: no change above 1 level.
- Phone travel: the tongue's first swing 27.4 px, the baton down onto the tongue 67.8 px.
- Boards: `v3_frame0_1080.png`, `v3_bar1_phone.jpg`.

## Motion v4 (5 Dec): the band's gesture

- Three Gemini edits of glare_3 (registered with `src/reg_feat.py`); **gesture_3** taken: heads and hats as glare_3
  (difference 4.7-7.5, repaint noise), the viol still upright, the bow pointing down-right at the tongue, the lute
  player's hand thrown up. gesture_1 tilts the viol; in gesture_2 the bow lies level and points at the stand.
  Copied to `build/gesture_reg.npy`; shown 15-30, one-frame switches on the beats (steps 1.10 and 1.13).
- Audit: join 0.39, worst 1.78 (214). Near-still 20 of 225, bars 10 / 7 / 2 / 1 / 0; bar 1 mean step 0.27
  (v3 0.23, v2 0.18). Title box: no change above 1 level. Board `v4_bar1_phone.jpg`.

## Motion v5 (5 Dec): fourth grill, code only

| Decision | Pick | Result |
|---|---|---|
| The catch (59 -> 60) | The limp tongue whips up and in before the swap | Bent in code to -62 deg over 54-60; the step at the swap 1.42 -> 1.29 (still a change of painted pose) |
| Stroke depth | Every level one pose deeper | Lows 43.9 / 38.3 / 34.7 deg: 14.4, 19.0, 22.0 px at phone width (was 9.7, 19.0 in bar 5), the last 25.9 |
| The operator | Two impatient little taps at 34 and 39 before the pull | Frames 2, 3, 2 of the sources |
| Notes in bar 5 | Every other low, larger (x1.6) | No more than two near the lips at once |
| The baton in the air | As painted | Measured on frame 1: 9 px wide at the grip to 3.5 at the tip, colour 214, 178, 128; the drawn stick had the width but was too white |

Left as it is: the drop of spit; the title's size (50 px, the wall is no wider).

- Audit: join 0.42, worst 1.79 (214, the hit). Near-still 13 of 225 (v4 20), bars 5 / 6 / 1 / 1 / 0; mean step per
  bar 0.28 / 0.42 / 0.43 / 0.53 / 0.62. Title box: no change above 1 level.
- Boards: `v5_catch_phone.jpg` (52-62, every frame), `v5_strokes_phone.jpg`, `v5_frame0_1080.png`.

## Motion v6 (5 Dec): an outside review, what correlated

The reviewer saw two strips only and read 52-62 as the slip; it is the return. Taken, because they hold:
- **No give at the catch** (60-63 were near-still): the tip now dips under the baton and comes back (poses 14, 4, 1).
- **Notes at the nose**: they now leave the lips, go forward to the frame's edge and only then rise, clear of the
  nose; the first one after the catch is smaller.
- **The band reacts as one**: the glare zone is split (the viol player with his bow / the lute player); the viol
  player follows 4 frames later at the glare (222), the gesture (19) and back (34).
- My own, from "the baton levitates": the gasp is drawn: five thin streaks of air pulled in through the lips (48-60).
- For the sound: a wooden tick at the catch, a cross scrape of a string at the gesture.

Already there and not seen by the reviewer: the gestures, the guilty look, the broken note, the baton as a rigid
object, its shadow, the strings. Refused: a 6 s loop (225 frames is fixed); opening on the band playing (frame 0 is a
closed pick); "the tongue must tense before letting go" at 52 (it is not letting go there). Agreed: no more motion in
the pause 34-46.

- Audit: join 0.42, worst 1.80 (214). Near-still 10 of 225 (v5 13), bars 5 / 3 / 1 / 1 / 0; mean step per bar
  0.28 / 0.44 / 0.43 / 0.54 / 0.63. Title box: no change above 1 level. Board `v6_gag_phone.jpg`.

## Render v01 (5 Dec)

- Sound (`src/music.py`): a dance in D dorian for viol (the tune, one note to each low of the baton) and lute (bass
  and a rolled chord), so it speeds up with the strokes: a beat, half a beat, a third. At the hit (214) the top note
  goes sour and slides off, a string snaps, the baton clacks on the lip. Through the silence: the baton leaving and
  tumbling, the tongue's wet flop, a woodblock as the baton lands on it, the lute player's two cross notes (218, 15)
  and the viol player's scrape 4 frames later (222, 19), the operator's ticks (34, 39), the lever (45), the gasp
  (48-60), the wooden tick of the catch (60). The first note after the catch (75) is timid.
  Three cycles, the middle kept, limiter over all three, GAIN 5.5 (8.0 gave -12.1 LUFS, over the gate's range).
- `bash src/encode.sh build/frames60 60 slip_v01_60` (450 frames from `render.py 0 450 3 --half`) and
  `build/frames 30 slip_v01`.
- Gate (both files): PASS. -13.7 LUFS, peak -4.8 dBFS, wrap step 0.009, 450 / 225 frames, BT.709, 7.5 s = 5 bars.
  Seam 1.02 at 60 fps (largest step 1.65), 1.00 at 30 fps (1.80). `--validate`: 5 of 5 planted faults caught
  (the gate with the L5 fade check, taken from the phone-loop branch). L2 is advisory: at 30 fps it notes the
  subject's width x0.95 across the join (the baton in the air).
- Cover: `slip_of_the_tongue_cover.png` = frame 0 (the baton out through the lips, the tongue hanging, the band
  glaring, the eye down, the title). `board/cover_grid_check.jpg`: the title and the gag are inside both grid crops;
  the top of the brain (y 190-285) is cut by them. Not lowered as for WATERWORKS: the top of this picture is hair,
  not plain wall, so there is nothing to extend.
- Not checked: the sound is measured, not heard; nobody has watched it with sound.

## Render v02 (5 Dec): one baton

Tomas saw two batons at 0:01-0:02 in v01. Frames pulled from the encoded file (1.7-1.9 s): the gasp's air streaks,
pale lines of the baton's width and colour moving into the mouth beside the real one, read as a second baton flying
in. They are out (`timeline.air` is kept, not drawn). Same sound. Lesson: an effect drawn as a pale line next to a
pale stick is a second stick; a cause that needs showing wants another shape (or the sound).

- `slip_v02_60_1080.mp4`, `slip_v02_1080.mp4` (+ `_x3`). Gate PASS on both: seam 1.02 / 1.01, -13.7 LUFS, peak
  -4.8 dBFS; `--validate` PASS (5 of 5). Checked on frames pulled from the v02 file: one baton from 1.6 to 2.0 s.
