# COLD CALL (phone loop)

16 generated frames `phone_01..16` (1080x1920): a grumpy porcelain head whose open brain holds a cosy parlour
(a man in an armchair reading the paper, lamp, fire, a small door in the brain wall), a candlestick telephone on a
mahogany table, its horn mouthpiece pointed at the head, a little gentleman on red steps shouting into the horn,
a red braided cord up to the brain's door with a glass capsule halfway (a man with a briefcase riding inside).

## Measurements (2 Dec)

- **One master picture with local edits, not 16 renders.** The wall and the base change by 0.0 against the median
  picture; brightness is 53.5-53.6 on every frame. Nothing boils.
- Join 16→1: 0.02 (16 is 1 to within noise). Steps 0.11-0.46: small, so the frames are tweens.
- **Everything that moves goes out and back** (palindromes inside the cycle):
  - the gentleman on the steps leans into the horn and back, frames 2-9 (k matches 11-k), change up to 13.4;
  - the handset twitches on alternate frames 2-8 (9.4 / 1.1 / 9.4): a ring;
  - the capsule rider is redrawn 5-16 and back (6.5→11.5→6.5). At the peak (frames 7-12) his nose grows into a
    long red beak and the wheels under him turn into a brass collar: a morph artefact, unusable;
  - the reader turns his head slightly, 8-15 and back; the face's eyes shift by a few pixels.
- **The capsule never travels.** It sits at the same place on the cord in all 16. The door in the brain never opens.

## Build

The still-plate case: frame 1 is the plate, and it does not boil, so no median is needed. The moving parts are
cut once from frame 1 (the gentleman's two poses from 1 and 5, the handset, the capsule and rider, the reader)
and moved on the clock. The tweened frames are not played: they undo themselves and the capsule rider morphs.

## Grill picks (2 Dec)

| Decision | Pick |
|---|---|
| Joke | Satire: callers intrude on your home. One caller makes a round trip every loop; nothing rewinds. |
| Traveller | The bowler salesman with the briefcase on his trolley. Top-hat on the steps shouts him in. |
| Eject | A revolving door in the brain wall; the host never looks up from his paper. |
| Title | COLD CALL, gilt on the table front |
| Plate | PROMPTANATOMY.APP on the steps' bottom box |
| Sound | Parlour calm (fire, music box) vs. racket (bell, whoosh, whirr) only while he is inside |

The glass capsule is a fixed window in a pneumatic tube (the cord runs into its brass caps), not a car on the cord:
the salesman travels inside the cord as a lump and flashes past the window. Frame 0 = the painting (him in the
window, rising).


## Comedy grill (2 Dec)

| Decision | Pick |
|---|---|
| The pitch (bar 2) | Brochure burst: the briefcase snaps open, pamphlets over the rug and the paper; the reader turns a page; the door's spin sucks him and every pamphlet back out |
| The face | Eye-roll: the irises follow the lump, roll up and across at the burst, come back tired |
| The fall | Upside down past the window; clunk, the handset jumps, the earpiece coughs out one pamphlet that leaves the frame before the seam |
| The shout | The horn gulps: top-hat leans in on tiptoe, the horn swells, the phone shudders, the lump shoots out of the base |
| Polish | Lump at 2x; the salesman lit in the room (floor shadow, lamp, fire); a door leaf with thickness; title about 92 px |

## The loop (rules-loops §0)

Kind 1 and 3: a seamless loop of actions. The salesman makes one round trip; every state he changes is
changed back on screen (the door spins shut, the brochures go out with him, the pamphlet leaves the frame,
top-hat stands up). Frame 0 is the painting: him in the window, rising; the launch is at 205, so the seam is
mid-flight, not a hit. The clock is `src/timeline.py` (bars there); its self-check runs in CI (`clocks.yml`).

## Gates (3 Dec, moved here from animator's `phone-loop` branch)

`python3 phone-loop/src/timeline.py` checks, on the planned clock:

- every channel closes at the seam against its own steps (`tools/seam.py`; the door on a 360-degree circle);
- frame 0 is the painting (him at the painted spot on the cord, everything else at rest, the door shut);
- nothing is left behind by frame 224; the launch is before the seam;
- the first joke by 0:01: the door at least 60 degrees open by frame 30;
- nothing moves under the title: the pamphlet stays above the table front and leaves the frame by 172;
- the phone floor (`tools/phone_travel.py`, 8 px at 270 wide) for every moving part.

It must be able to fail: top-hat leaning on frame 0, the pamphlet routed over the title and the door ten
frames late were each caught. It caught one real fault: the handset jump decayed before its first bounce
peaked (5 px on a phone); the first bounce now goes to the full 40 px (10 px).

Measured for the floor (3 Dec): top-hat's lean from frame 1 to frame 5 is 17 px at 1080, 4 px on a phone,
so it is pushed to 40 px plus a 12 px tiptoe hop; a straight roll up of the irises is about 28 px (7 px),
so the roll goes up and across (about 60 px). Still thin, though above the floor: the door is 53 px wide
(13 px on a phone) and the salesman's roll into the parlour is 32 px on a phone.

Not checked yet (needs the render): `tools/loop_gate.py` with `--subject 0,640,160,920` (the window) and
`--validate`; the share of near-still frames; the title overlap per frame; the cover in 285-1635 (the title
on the table front is below Instagram's 4:5 crop, so the cover moves it).

## Outside review (3 Dec) against the frames

| Claim | Verdict | Measured |
|---|---|---|
| 63 and 68 look alike; the roll reads as a squint | confirmed | the roll started at 58 with the burst (irises 38/26 px off by 63); the lid shadow raised the dark pixels in one eye 1059 -> 1222 |
| the eyes should wait for the interruption | confirmed | no gap at all; now 4+ frames after the leaflet lands (self-check) |
| the upside-down fall flies past | confirmed | 4.8 frames in the window on the way down; now a jam of 12 (self-check: at least 10) |
| the wheels draw the eye, the face sits on the collar | confirmed | turned 180, the wheels are on top; he now sticks higher (S_JAM 792) |
| the gulp reads as a voluntary lean | confirmed | the painting already leans; now the horn takes his hat |
| the leaflets have no origin | partly | they fan out of the briefcase in motion, but none had a target; now one lands over his column |
| two men are a continuity problem | refuted | it is the story: top-hat dials the salesman in |
| the page turn at the end | taken | moved from 67 (lost in the burst) to 206-218, after the gulp |

The hat gag (grill pick A): Gemini bare_2, registered to picture 1; it repainted the whole frame (zone
differences 5-10) and re-posed him (chin level, head 15-20 px lower), so only his figure is used, always:
the bareheaded figure with the hat drawn on it while he has it. The hat goes into the bell at 194-205 and
comes back out of the earpiece at 136-156, arcing over the giant's lit face (over the dark wall it vanished).
Frame 0 has him bareheaded.

## The fall pose (3 Dec, Gemini fall_2)

Four edits of picture 1 for him falling upside down. fall_1, fall_3 and fall_4 put him outside the glass, in
front of an intact capsule (3 and 4 also about twice the capsule's size): rejected. fall_2 keeps him inside:
legs up, arms flung out, the trolley flipped above him. Only what is inside the glass is used, trimmed against
the edit's own glass tone; its briefcase and bowler, which float outside the glass in the edit, fall in after
him a beat late (the review's "luggage settles"): the case lands on his face, then the bowler. Strip:
`board/strip_jam_v3.jpg`.

## Motion strips v1 (3 Dec)

All 225 frames rendered once (`src/render.py`, three workers; `src/audit.py` checks the count and that no
frame is older than the code). Board: `strip_overview_v1.jpg` (every third frame, one bar a row),
`strip_parlour_v1.jpg`, `strip_tophat_v1.jpg`, `strip_eyes_v1.jpg`, `strip_jam_v3.jpg`.

Audit on the frames at 266 px: join 0.291 against median 0.127, p80 0.259, worst 0.746 (at 199, the swallow):
the join is inside the film's own steps. Near-still frames (step < 0.15): 146 of 225 before this pass, 133
after (bars 36 / 37 / 20 / 29 / 11). Fixed in this pass: the receiver now swings on its hook at the landing
(it was in the clock and not drawn); [CORRECTION 3 Dec: the gaze-follow change written here did not apply
(the text replacement missed and was not checked), so v01 strips and v02 have only the roll and the glance at
the fall; superseded by the painted eye poses, below]; top-hat
dips under the landing hat. What keeps the share high: the action is small in the frame (the parlour is about
130 px wide on a phone); the whole-frame step does not move much when a 30 px figure does.

## Sound and v02 preview (3 Dec)

`src/music.py` (instruments from Sweet Tooth): the parlour's music box in D and the fire, ducked to a quarter
while the salesman is inside (22-100); the racket then: the telephone bell on beats 30-90, doorbell ding-dong
at 22, the door's whirr, leaflets, the "pap" on the newspaper, a bassoon sigh under the eye-roll; the fall
whistle, the jam, the case (woodblock) and bowler (tink), the clunk and the receiver's rattle, the cough, the
hat's whistle up and down and its "pomp", the ring and the muted "wah" of the shout, the gulp, a page. Three
cycles, the middle kept, limiter over all three; GAIN 6.0, LIM 0.55: -13.7 LUFS, -4.8 dBFS after AAC; wrap
step 0.0043 in the WAV.

The seam made a crawl: at frame 0 he crossed the window at 30 px a frame, so the thumbnail was never seen in
motion. He now slows in the wide glass (13-16 px a frame, 14 frames in the window) and shoots on to the door;
still arrives at 20. Clock self-check: inside the glass at 219, 224, 0 and 6; under 20 px a frame at the seam.

Gate on `cold_call_v02_1080.mp4` (225 frames, bt709, 30 fps):

- L1 join 0.88 against worst step 0.96 (p80 0.50); L3, L4, L5, L6 pass; `--validate` 5 of 5 caught.
- L2 with `--subject 0,640,160,920` (the window) FAILS at x1.30 height, and is not called a pass. The same
  measure between neighbouring frames inside the flight reads x1.42 (1->2) and x0.62 (5->6): the figure is
  about 20 px in the gate's 266 px frame, inside glass, and the threshold takes a different piece of him
  each frame. Without `--subject` the film passes.
- The gate was changed (`tools/loop_gate.py` L5): the planted fade walked through on this film, because its
  last 0.3 s is its loudest (the launch whoosh into the seam) and a faded tail still sat -16 dB under the
  film average (threshold -18). L5 now also fails a tail more than 10 dB under both the second before it
  and the 0.3 s after the seam (the film: -4.6 / -1.7; the planted fade: -17.5 / -16.0). Not re-run on the
  other films: their renders are local.
- Frames pulled from the encoded file match their PNGs in the changed areas (2.3-3.0 against 9.6-24 for
  another frame).

Not checked: nobody has heard the sound (measured only), or seen the film with sound; cold viewers on mute.

## v03: the eyes and the hat (3 Dec, grill)

| Decision | Pick | What changed |
|---|---|---|
| Eye-roll | painted (Gemini roll_2) | the cut-iris roll left a rebuilt white: flat, and one eye blank at 72-84 |
| More eyes | one more: down-right (Gemini down_2) | where he watches the hat and top-hat, the cut irises left the same flat white |
| Hat on (156-194) | the painting's own figure | bare_2 with a drawn hat sat high, mouth always open |

The eyes are now three painted poses switched in one frame (a saccade), only the eye zones used, toned to the
skin around them: left (the painting) 0-69 and 86-141 and 208-224, up (roll) 70-85, down-right 142-207. The
roll comes 6 frames after the leaflet lands. No cut-out irises remain.

The hat: its cut carried a sliver of forehead (a ghost face flew with it at 200-202): trimmed to the hat's
own dark pixels. Going down the bell it is drawn inside the mouth's rim only (it was drawn over the horn's
outside at 202-203). It tips about the front of its brim, the back lifting, his face clear. On landing (156) he
is the painting's figure in his own hat; the figure did not draw at all on frames with no lean or dip (156):
the drawing returned early, fixed. The wall behind him was rebuilt with texture borrowed 260 px higher, which
put the stairs' edges and the cravat's folds into the horn when he leans: now each row runs evenly from the
colour left of the hole to the colour right of it, with fine grain.

Gate on `cold_call_v03_1080.mp4`: PASS without `--subject` (L1 0.87 against worst 1.03), `--validate` 5/5;
-13.7 LUFS, -4.8 dBFS. Frames pulled from the file match their PNGs in the changed areas. Near-still 126 of 225.
Boards: `strip_eyes_v3.jpg`, `strip_hat_v3.jpg`.

## v04 (7 Dec): his own face without the hat

The bareheaded top-hat (0-155 and 205-225, about 70 % of the loop) was Gemini bare_2: another man (no moustache), half as
sharp (face 265-276 against the painting's 565-646), his forehead and nose cut by the horn's dark shadow where the brim
had been. Now he is the painting's own figure with only the hat taken off: Gemini nohat_2 (an edit of a 3.75x crop,
`src/nohat.py`; 508 SIFT inliers), of which only the hat zone is used, toned to its ring (gain 1.01/1.01/0.96); his
hair cut from it by grabCut; where the hat was and he is not, the edit's own brass, swelling with the horn. Picked of
three for its hair, closest to the painting's own softness. Board: `board/v04_head.jpg`.

Still open: in the gulp (192-210) the horn's swell carries the patch filled in behind him, so a flat man-shaped ghost
shows in the brass beside him (as in v03). Needs a clean plate of the horn without him (asked for, 7 Dec).

The plate behind him (7 Dec): Gemini empty_1, an edit of a 2x crop with him removed (644 SIFT inliers; ring diff 3.2
after tone), used inside his outline (dilated 15). It replaces the row-gradient fill, which the horn's swell carried
out from under him as a flat man-shaped ghost in the brass (192-210, v03 too). The swollen horn behind the bareheaded
figure now comes whole from that plate, so no outline of him is left in the brass. Board: `board/strip_v04.jpg`.

Gate on `cold_call_v04_1080.mp4`: PASS without `--subject` (L1 0.89 against worst 1.06), as v02 and v03 (with
`--subject` on the window L2 reads x1.30, the 20 px salesman in glass, see v02). Cover `cold_call_cover.png`: frame 0.

Cover (7 Dec, designed, `src/cover.py`): frame 0 was a poor cover: its painting's own dark bands (y 0-191 and
1688-1920, 20 % of the height) read as empty, the brain cut flat by the top edge, the title small and below the
Instagram crop. Now the edges are a thin gilt fillet with deep dark outside (the cut becomes a framed picture,
nothing invented), the two small men lifted a little, COLD CALL at 124 px on the table front (letters y 1531-1622,
inside both grid crops), the maker's plate centred under it. Grid check: `board/cover_grid_check.jpg`.

## v05 (7 Dec): the salesman's size in the parlour

He was drawn at 0.55 everywhere (to fit the back-wall door, 150 px), so on the rug his head was about 22 px against
the reader's 50: a child beside the armchair. Pick (grill): grow with depth. 0.6 at the door, 1.0 on the rug (his
head about the reader's), his feet from the door's sill (511) to the rug (540); the rug spot moved left of the
armchair (RUG_X 470 -> 410) so his head is beside the reader's, not over it. Board: `board/parlour_v05.jpg`.
Gate on `cold_call_v05_1080.mp4`: PASS without `--subject`, `--validate` 5/5.

## v06 (7 Dec): final polish (grill)

| Decision | Pick | What it changed |
|---|---|---|
| Zoom | push into the gulp | 1.0 to 1.04 over 165-196 (the dead stretch: motion 0.29 before), held through the swallow, back to 1.0 by 220; about (700, 1580), the title's height: at 1.04 the left edge shows from x 27 (the window salesman starts at 30), the table under the letters moves 1-4 px; the title is drawn after the zoom, static. Frame 0 at 1.0. No zoom-out: the painting fills the width. |
| Top-hat 0-152 | he eavesdrops | leans halfway in during the pitch (36-100), nodding on every beat; at the eject (100) a start (7 px hop) and back upright by 104. |
| The hat into the bell | fix | drawn after him (behind him it looked bitten), the rim taking it only as it goes in. |

Board `board/v06_board.jpg`. Gate on `cold_call_v06_1080.mp4`: PASS (without `--subject`), `--validate` 5/5.
