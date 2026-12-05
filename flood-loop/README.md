# THE FLOOD (flood loop, working title)

16 generated frames `flood_01..16` (1080x1920) plus two masters (`master_2` 941x1672: the same picture at
0.871 scale; `master_1` 1053x1494: a tighter 4:5-ish crop). A baroque nobleman in a velvet doublet and a lace
ruff: his brain sits in a glass dome with a float lever and brass ball on top; copper pipes run from the dome
ring down to brass eyelid shutters; tears run into a copper basin set in the ruff; a pump with a crank and a
glass tube carries water back up to the dome; a tiny cavalier stands on the ruff with a perforated tin mug.

## Measurements (3 Dec)

- Order: a story, not a cycle of poses. 1-5 a drip; 6-9 the flood (both eyes gush, the basin splashes full,
  the cavalier pours his mug in); 10-16 it subsides to a drip. Join 16->1: 2.7, the smallest of the steps
  (2.5-7.1, the biggest at 6-9): it closes. Not a palindrome (k against 17-k: 2.7 up to 7.1).
- Still areas boil a little: wall 0.8-1.9, velvet 2.2-3.6 (frame 1: 6.0), face 2.6-9.7. Frame 1 is the
  outlier in the static zones.
- The frames drift: up to 5 px vertically (frame 4: -5.1), scale 0.999-1.002. Every frame needs registering
  before anything is taken from it.
- Moving zones (difference to the median): basin 4.5 -> 41.6 (frame 8); tears/cheeks 2.4 -> 18.7; float
  lever and ball 5.5 -> 25.6 (frames 3-8); eyes (the shutters) 3.5 -> 16.3 (4-11); the cavalier 3.1 -> 20.0
  (3-10); tube and pump 3-8.
- Brightness 56.0-59.7, highest at the flood (7-8).

## Build (proposed)

Registered frames, a median plate (static zones only), and the moving parts taken per zone: the water of the
flood (tears, gush, splash) from frames 6-9, where code cannot paint it; the mechanics (float lever, ball,
crank, the level in the tube, ripples, drips) as cut-outs on the clock. Sixteen frames cannot be played at
30 fps (steps up to 7): the water is cut in and held, the rest is drawn.

## Open decisions (for the grill)

1. The joke: what the cavalier is doing with a perforated mug (bailing with a sieve, or topping it up).
2. The loop without undoing: the water goes round (basin -> pump -> tube -> dome -> eyes), so the flood can
   drain upward instead of vanishing.
3. What starts the flood (the float lever in the dome).
4. Title and plate (idiom: WATERWORKS).

## Grill (3 Dec)

| Decision | Pick |
|---|---|
| The joke | A cup in, a flood out: the cavalier tops up the basin with one mugful; pump, tube, float, shutters; the deadpan noble floods. His perforated mug dribbles all the time. |
| Refill | The flood's splash arcs into his mug: the water goes all the way round, nothing is undone |
| Frame 0 | The flood at full gush (the gush starts a few frames before the seam). Bar 1 flood + splash into the mug; 2 subsides; 3 the dribbling wait; 4 the pour; 5 pump, tube, float, the shutters lift |
| His face | One sniff after the flood (Gemini sniff_2, nose, nostrils, upper lip and moustache only) |
| Title | WATERWORKS |

New pictures: only the sniff. sniff_2 picked over 1 and 3 (theirs is a curled moustache, nothing in the nostrils).

## Stills v1 (3 Dec)

Registered against what does not move (wall, velvet, ruff), the frames sit within 1 px; the 5 px "drift"
measured first was the moving parts pulling the fit. The static zones still boil (wall about 1, velvet 2.3),
so the plate is one frame (14, calm), not a median; each moving part comes from the frame that has it, inside
its zone, by its difference to the plate, brightness matched. Frame 0 = frame 14 with frame 8's shutters,
water, basin, float lever and tube. Board: `board/stills_v1.jpg`.

Open: the title's place (the candidate, two lines on the wall left of the dome, touches the dome's glass and is
small on a phone), the maker's plate, the sound.

## Motion v1 (5 Dec)

- `src/timeline.py`: the whole clock (gush, thin stream, splash, shutters, lever, tube, pump, cavalier poses,
  stagger, spray into the mug, tears, dribble, sniff, slosh); its self-check runs in CI (`clocks.yml`).
- `src/frame.py` composes every frame from the clock on plate 14. `src/render.py`, `src/audit.py` as in phone-loop.
- The gush is cut by its look (pale, unsaturated, bright), not by its difference to the plate: the generator redrew
  the face under the water, so a difference took the whole cheek (65 % of the fall zone, white blocks in the first try).
  One shape (frames 7 and 8 together), the two textures alternating every 2.5 frames (90 steps a loop), glints of
  frame 8 running down at a whole number of wraps a loop, a rounded front.
- Basin foam the same way; the basin's surface rings out from the two landing points (30 waves a loop), big under
  the gush, dying through bar 2, a swell after each tear. His mug dribbles from three holes every 5 frames.
- Title: WATER / WORKS, 47 px, x 7-211, y 293-378: inside the 4:5 grid (y 285-1635), at least 18 px of plain wall
  between the letters and the dome on every row. Plate PROMPTANATOMY.APP on the dome's copper ring (411, 542, 611, 565).
  Largest change across all 225 frames in the title box (+12 px) and the plate box: 0.
- Phone travel (270 wide): gush front 117.5, tear drop 95.8, spray 59.9, tube 56.2, float ball 12.7 (matched 50.8 px,
  score 0.91), mug tipping 8.8 (matched at score 0.36 only: the weakest number here).
- Audit: 225 frames, none stale; join 1.01 (largest step 1.22 at 219, the front landing), median 0.066.
  **Near-still 153 of 225; bars 4 / 44 / 43 / 35 / 27.** Bars 2 and 3 (the subsiding and the dribbling wait) are
  almost still at phone size: tears, drips and the slosh are small. Earlier films reached 63-100.
- Boards: `v1_frame0_1080.png`, `v1_frame0_phone.jpg`, `strip_bar1..5_v1.jpg` (every 3rd frame).

## Motion v2 (5 Dec): the bail, after the outside review

- Review triage: taken - the dead middle, water that vanished from the basin, a flood with no build-up, the title
  2 px from the edge on a phone. Left - 8 s (225 frames is fixed), a 15-20 % larger cavalier (his scale is the joke),
  condensation / brain pulse / hair (too small to read), seam speed matching (join was already under the largest step).
- Bar 3, Tomas's pick A: the cavalier bails. Gemini edits from frame 14 / bail_2: `bail_2` (bent, the water running
  back out of his mug) and `scoop_3` (the same pose, the mug pushed into the basin; the only one of five scoops whose
  mug kept its size - the others were 1.8x). Registered with
  `python3 src/reg_edits.py sources/flood_14.png 'sources/bail_edits/*'`. Scoop on the beat (90, 105, 120), the water
  runs out on the half beat, rings where it lands; he straightens for the pour at 130. The standing mug's dribble
  stops while he is bent.
- The basin keeps the flood: frame 11's high water (its two frozen drip splashes cloned out), the water line from
  y 1197 down to 1218 as it drains through the outlet over bar 2 (47-95).
- A drop swells under each shutter 204-212 before the front falls.
- Title 44 px at x 21-213, y 297-376 (5 px from the edge on a phone, 16 px of wall before the dome); no change under
  it or the plate in any frame.
- Audit: join 0.90, largest step 1.21 (219). Near-still 143 of 225 (v1 153), bars 0 / 43 / 38 / 35 / 27; mean step
  per bar 0.72 / 0.12 / 0.15 / 0.15 / 0.30. The whole-frame measure barely sees an 84 px cavalier; the bail reads at
  phone size (`board/v2_bail_phone.jpg`) but the face and machine still rest through bars 2-4.

## Motion v3 (5 Dec): second review ("kas koreliuoja")

- One clear bail instead of three flickering ones: scoop 90-105, lift on 105, the water runs out over the lip and
  through the holes (each hole its own clock), the lip stream dies first (112-122), the holes drip on to 130.
- The noble watches it: Gemini eye edits from frame 14, only the openings under the shutters used (Gemini redrew
  the shutters). eye_5 (down-left) 107-121, eye_3 (closed) 121-124, then ahead. One-frame switches.
- The thinning stream after the stop is cut by its look (frames 9, 10), flows, tapers from the top and breaks into
  drops (44-70); it was a still piece of frame 9 that faded ("plastic tubes").
- The tube rises a gulp per pump stroke with bubbles; the float bounces once off its stop (207).
- The lever states swap a whole wedge (both arms' sweep): the difference alpha left a half-transparent second arm.
  The step at 45 dropped from 1.29 to 1.05; the largest step is the flood landing again (1.21 at 219).
- Calm-water ripples doubled (2 px floor).
- Audit: join 0.90; near-still 129 of 225 (v1 153, v2 143); mean step per bar 0.77 / 0.17 / 0.11 / 0.16 / 0.31.
  Board `v3_bar3_phone.jpg`: the bail and the glance at 270 wide.

## Polish grill + v4 (5 Dec)

| Decision | Pick | What it changed |
|---|---|---|
| Frame count | 60 fps, 450 frames | `src/render.py 0 450 3 --half` -> build/frames60; review stays at 30 fps |
| His stand/bend switches | One inbetween pose | Gemini mid_2 (from bail_2, half bent, feet as bail_2): 87-90 down, 128-131 up |
| The machine | Float arm and crank in code | The plate's hub, arm and ball turned about the pivot (520, 232), 0 -> 13.5 deg (frame 8's arm, measured), a bounce off the stop at 204-216; behind it frame 8's view of the wall, inpainted where frame 8's own arm lies. The pump crank turns about its axle (1032, 1188): three whole turns 158-202, eased, so it stops where it started; its own place inpainted once |
| Bar 2 | A blink after the sniff | eye_3 again at 86-89 |

- Audit (30 fps): join 0.90, largest step 1.21 (219, the flood landing). Near-still 102 of 225 (v3 129), bars
  0 / 29 / 39 / 27 / 7; mean step per bar 0.79 / 0.19 / 0.13 / 0.19 / 0.35. The stand/bend switch is now two steps of
  1.04-1.16 instead of one 1.19 (the feet still move between the edits).
- 60 fps: 450 frames, join 0.63, worst 1.15 (frame 261, half-bent -> pouring).
- Boards: `v4_transitions_phone.jpg`, `v4_crank_60fps.jpg`, `v4_float_60fps.jpg`.

## Render v01 (5 Dec)

- Sound (`src/music.py`): a harpsichord lament in D minor over the descending tetrachord D C Bb A, the dominant
  into the seam; every water and machine sound on a clock event (the burst at 212, the landing at 218, shutter
  clanks, the thinning stream and its drops, the spray into his mug, the basin gurgling away, the sniff, the tears,
  the dribble, the bail's glug and pour-out, a low reed sigh on the noble's look, the pour, piston, tube gulps,
  crank ratchet, the float's creak and bounce). Three cycles, the middle kept, limiter over all three (GAIN 8.0).
- The gush noise is band-limited to 3.8 kHz: at 7 kHz the full-band rush made the wrap's sample step 0.095 after
  AAC (gate limit 0.08); now 0.005.
- `bash src/encode.sh build/frames60 60 waterworks_v01_60` and `build/frames 30 waterworks_v01`.
- Gate (both files): PASS. -15.6 LUFS, peak -3.6 dBFS, 450 / 225 frames, BT.709, 7.5 s = 5 bars.
  60 fps seam 1.29 (worst step 1.31), 30 fps 1.42 (1.31). `--validate`: 5 of 5 planted faults caught, after taking
  the L5 fade check from the phone-loop branch (the planted fade walked through the older gate here too).
- Cover v2 (`src/cover.py`, after an outside review): frame 0 without the film title, lowered 330 px; WATERWORKS in
  one word, 112 px, centred at y 338-422 above the dome (inside both grid crops); the wall above is the plate's top
  wall mirror-tiled - v1 stretched it and left a visible horizontal seam; the cavalier gets light and local contrast
  so he separates from the ruff. `board/cover_grid_check.jpg`.
- Not checked: the sound is measured, not heard; nobody has watched it with sound yet.
