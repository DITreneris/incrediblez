# Concept v1 (1 Dec): SELF-MADE MAN

Status: picked by Tomas 1 Dec: title SELF-MADE MAN, the 1.5× reframe with drift, and the eyes-open image for bar 4 (to be generated). Nothing is built.

## The idea in one line

A man who runs on himself: he is fed a small copy of himself, it goes down into the boiler in his
chest, and the next copy is already in the bowl.

## Why it loops

The loop does not undo anything. The passenger is not brought back; a **new** one arrives. That is
the stronger kind of join in this repo (lessons 191 and 271: the last frame is frame 0 with a new
object, so nothing has to un-happen). The mouth is open in all 16 frames: he is never full. The
repeat is the meaning, not a restart.

## What the viewer must read, on mute, at phone size

1. **0.0 s** a small man in a bowl at a big open mouth, and they are the same man. Frame 0 is the thumbnail.
2. **0.5 s** he goes in. The first joke is physical and inside the first second.
3. **1.5–4.5 s** he travels down the glass tube into the brass boiler.
4. **4.5 s** the machine uses him: the boiler lights up.
5. **6.0 s** another one is already in the bowl, coming to the mouth. Again.

## Title: SELF-MADE MAN (picked)

| | Title | Reads as |
|---|---|---|
| **A (recommended)** | **SELF-MADE MAN** | a known phrase turned literal; three words; no explanation needed |
| B | THE CONTENT ENGINE | the creator burning himself to keep posting; fits promptanatomy, but it explains the joke |
| C | FEED THE BARD | names Shakespeare; lighter, less meaning |

Placement as in *Every Night at Midnight*: Cinzel in the top band (y 60–150, inside the painted
border), `PROMPTANATOMY.APP` small under it. No other text, no captions.

## Three weak points of the 16 frames, and what to do

**1. The passenger in the tube is too small. Picked: A, reframe.**
In the bowl he is about 110 px tall at 1080 wide; in the tube about 40 px, which is 10 px on a
phone in the feed. The descent, two bars of five, will not read (lesson 111: what carries the loop
must read at 270 px). The bottom half of the picture is robe and shoes, and the platforms cover it.

- **A (recommended):** frame the film at about 1.5× on head-to-boiler, and let the frame drift down
  about 120 px with the passenger and back up with the new one (one cosine over the loop, so the
  join has no jump). A bright lump on the glass travels with him, so the descent reads as motion
  even where he is small.
- B: keep the full figure, as generated. The chair and robe stay, the descent is a detail.

A needs the frames at more than 1080×1920 or it softens. **Are there larger originals?**

**2. The machine eats him and nothing comes of it. Picked: A, one new image.**
Bar 4 has four frames that are all "empty". The boiler glow is a light effect, not a payoff.

- **A (recommended):** for one bar the big man **wakes**: his eyes open while the boiler burns, and
  the lids drop again as it cools. He is only awake while he digests himself. That gives the fourth
  beat a face, and the reason for the next feeding.
- B: glow, gear and crank only (no new image).

The image to make for A, one picture, from frame 10 as the reference:

> Keep this picture exactly: same man, chair, robe, brass arm with the empty bowl, glass tube,
> brass sphere, gears, background and painted border, same framing and light. Change only two
> things: his eyes are wide open and looking at the empty bowl, and the brass sphere in his chest
> glows warm orange from inside along its riveted seam, with a soft orange light on the nearest
> ribs and under his chin. Antique anatomical model, brass automaton, old oil painting.

(Worded as an antique model and an automaton; no blood, no pain.)

**3. The whole painting flickers, and frame 05 flashes.** Not a decision: the build uses one clean
plate and moves only the arm, bowl and passengers on it; every cut-out is matched to the plate's
brightness. See `README.md`.

## Sound

A mechanical waltz, 3/4 at 120 BPM, five bars: a boiler thump on each downbeat, a gulp on beat 2 of
bar 1, a small descending figure through bars 2–3, a boom and steam on bar 4, and the phrase rising
into the join so the last beat is an upbeat. Rendered over three cycles, the middle kept. Every
joke is in the picture; the sound only supports.

## Route B: image-to-video (fallback)

Five clips, each locked to an existing frame at both ends, 45 frames each:

| Clip | First frame | Last frame | Motion prompt |
|---|---|---|---|
| 1 | 01 | 06 | the small figure slides from the bowl into the open mouth; a shape travels down the glass tube |
| 2 | 06 | 07 | the small figure descends inside the glass tube; the brass arm draws back with the empty bowl |
| 3 | 07 | 08 | the figure goes down the tube to the mouth of the brass sphere |
| 4 | 08 | 12 | the brass sphere glows from inside and settles; the large gear turns a fifth; the crank kicks once |
| 5 | 12 | 01 | a new small figure rises in the bowl; the arm swings forward and lifts the bowl to the mouth, still moving at the last frame |

On every clip: "locked camera, old oil painting; only the brass arm, the bowl and the small figure
move; the man's face, hair, collar, robe, chair, ribs and the background do not change." Negative:
face morphing, flicker, moving background, new characters, text, camera move, cut, zoom.
Clip 5 must not ease out, or the join stalls.

## Decisions waiting (for /grill-me)

1. Whether larger originals of the 16 frames exist (the 1.5× reframe softens at 1080×1920)
2. Build route A (composite, recommended) before any image-to-video

## 1 Dec, later: the "he wakes" image is in

Tomas generated it (1438×2576, kept local as `sources/wake_01.jpg`). It registers on the plate with
no shift, so only the head and the chest are taken from it, feathered onto the clean plate
(`src/wake_still.py`). First stills at the 1.5× reframe with the title:
`board/still_v1_machine_vs_wake_540.png`, and the same pair at phone size.
Known: in the new image the sphere is smoother and the crank hangs lower than on the plate; the
build brings both in over a six-frame ramp, and the lower crank is used as the crank's kick.

## 1 Dec: the look and the cut-outs (stage A)

**Look, picked by Tomas:** sharpen B (medium) is the master; C fails as an animation master. Applied
by zone, with A = 0 % and C = 100 %: small man 75, bowl and mechanism 65, glass 60, big face 40,
clothes 35, wall 10. One static zone map for the whole film, never per frame. Also: the depth of the
mouth a little darker, the glass a little cooler than the brass. The 16 frames cannot be re-exported
above 1080×1920; measured, the 1438×2576 image has only about 16 % more fine detail than the scaled
plate, so the sharpness comes from the build (`board/sharpen_ABC_detail.jpg`).

**Stage A, `src/stage_a.py`** (needs `Cinzel.ttf` beside it for the title): brightness of every frame
matched to the plate (frame 05 gain 0.89), alpha from the difference to the plate inside the action
zones only, 16 stills at the 1.5× framing.

- `board/stills_v1_16.jpg` the 16 stills; `board/cutout_masks_v1.jpg` what was cut (red)
- `board/seam_16_vs_01_v1.png` the join at 100 %; `board/detail_05_07_v1.png` no patch edges
- Still areas between neighbours after compositing: **0.000** (2.5 before). The boil is gone.

Found, to solve in stage B:

1. **The gears and the crank are redrawn differently in every frame** (the crank's angle goes back
   and forth, the big gear changes its spokes). Taken from the frames they would jitter. Plan: one
   gear and one crank cut out once and turned on the frame clock.
2. **The passenger in the glass exists in three frames only** (06, 07, 08). Plan: his cut-out moved
   down the tube on the clock, with a highlight on the glass travelling with him.
3. The arm sits in two positions (frames 02–07 against the rest); its swing is fitted to one
   periodic curve so the join keeps its speed.

## 1 Dec: the motion (stage B, v1), frames computed, nothing encoded

`src/stage_b.py` computes the 225 frames; `src/strips.py` makes the review strips. No MP4 and no
sound yet: that waits for Tomas's word on the strips.

- `board/motion_v1_strip_10fps.jpg` every third frame, one bar a row
- `board/motion_v1_zoom_swallow_every_frame.jpg` frames 6–25, the swallow
- `board/motion_v1_zoom_glass.jpg`, `..._zoom_wake.jpg`, `..._zoom_next_one.jpg`

How each thing moves:

- **Arm, bowl, lips:** the 16 cut-outs, optical flow only between like poses. Where he changes pose
  (crouching → lying at frame 11; upright → crouching at frame 200) the drawing changes in one frame:
  a morph between two poses was mush ("reject a morph that shows two of anything").
- **The swallow, frames 15–23:** frame 04's lying figure slides along the rim into the mouth, cut at the lips.
- **In the glass, frames 30–127:** frame 07's figure comes down from the collar, frame 08's goes
  through the bend into the boiler; the glass's own highlights are laid over him.
- **He wakes, frames 134–177:** eyes from the wake image, the glow up in six frames and down slowly.
- **The next one, frames 180–190:** frame 13's figure rises from behind the rim.
- **Gears:** the big gear turns three times back per loop. **The crank rocks 22° each way once a
  bar**, not full turns: a full turn swept across the boiler and covered the passenger going in.
- **Camera:** 1.5×, 70 px down and back on one cosine.

Measured on the 225 frames (266×266): median step 2.00, largest 2.72, **the join 0.43**.

## 1 Dec: polish round (v02), frames computed, not encoded

Picked by Tomas from the polish list: the dead half second after the swallow, the passenger's size
in the glass, a visible payoff on the boom. And the title treatment (anatomical atlas).

- **The swallow continues:** a lump on the throat was tried and does not show (the beard and the collar
  hide the neck). Instead the whole head dips 8 px and returns (frames 20–30), the lips change to
  frame 06's on the way, and he enters the glass at frame 26 instead of 30.
- **The glass:** the camera pushes from 1.5× to 1.9× on the tube (in over frames 34–80, out over
  96–134) and follows him down.
- **The boom:** steam from the mouth over the empty bowl (frames 136–172), and a swell of light on
  every downbeat (`c % 45`), warmer and stronger in bar 4.
- **Title, one transparent layer for all frames:** FIG. I / SELF-MADE (tracked 25 %) / MAN (35 %
  larger) / an engraved rule with a lozenge / PROMPTANATOMY.APP, Cinzel, aged gold #D2BA89, worn into
  the canvas, the grain over it. Moved down to y 150–385: the old one sat under the apps' top bar.
  `board/title_v2_atlas.png`.
- The join is now 2.01 against a median step of 2.53: the light comes up on the downbeat, at the
  join as at every bar line.

Strips: `board/motion_v02_*.jpg`.

## 1 Dec: title v3 and the maker's plate (frames v03, not encoded)

- **Title, picked: gold.** The v2 title was too faint: gold on the brightest patch of the wall, the
  wear taking half the paint, thin weights. Now: the wall darkened behind it with no visible edge,
  full paint worn only at the edges, an engraved edge (dark below right, light above left), MAN in
  Cinzel Black at 130 px, SELF-MADE bold, FIG. I semibold. Sepia atlas ink was the alternative
  (`board/title_v3_gold_vs_sepia.png`). The block sits 24 px higher so the rule clears the upright passenger.
- **No credit line in the title.** As on the heart loop, the brand is the machine's maker: a brass
  plate **PROMPT ANATOMY** riveted to the boiler under its band (`board/maker_plate_v2.png`). One
  line, no web address: `.APP` on a period plate is what reads as applied, and the plate is not
  readable at phone size anyway; the address goes in the caption. Dark aged brass, oxidation at the
  edges, scratches, worn bevel, slotted screws, letters cut into the metal. One asset drawn into the
  plate and into the wake image; only its light changes with the boiler's glow.
- **Title against the motion, measured on all 225 frames (`src/title_overlap.py`):** the title is the
  top layer, so nothing can cover it; the question is what passes under the letters. With the camera
  following the passenger down at 1.9×, the empty bowl slid up behind MAN in frames 74–130 (about
  5,000 letter pixels over it). The camera now holds its height during the push: **0 pixels of any
  moving thing under the letters in any frame.** Closest: the upright passenger's hair, about 10 px
  below MAN at 6.3–6.5 s. `board/title_vs_motion_v03.png`.

## 1 Dec: softer changes of drawing (v05 frames for review, not rendered)

Tomas: the small man "grows from small to bigger". Measured in the sources: head top 239 in frame 13,
262 in 14, 244 in 15 (height 107, 85, 96). Frame 14 drew him a fifth shorter, so he dropped in one
frame and grew back over the next ten.

1. **Frame 14 normalised** to frame 15's size (×1.13 about the rim) before any alpha is cut.
2. **Upright → crouching (6.57–6.67 s):** the upright figure presses down to the crouch's height over
   three frames, so the change of drawing at frame 200 has no jump in size.
3. **Crouching → lying (0.27–0.37 s):** the upper body leans to the mouth over three frames (a shear
   about the hips; hips, legs, hands and the bowl do not move). Two tries failed first: a rotation
   detached the torso, and a wider hole behind him erased his legs and the bowl's rim. The change to
   the lying drawing at frame 11 is still a change of drawing.
4. **The rise (6.0–6.43 s):** 13 frames instead of 10, slowing at the top.

`board/v05_soft_*.jpg`, before above, now below.
