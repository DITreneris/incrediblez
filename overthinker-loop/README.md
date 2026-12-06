# overthinker-loop (working title: OVERTHINKER)

7.5 s seamless loop, 225 frames at 30 fps, five bars of 3/4 at 120 BPM, 15 frames a beat.
Sources (kept out of git): 16 frames `over_01..16.png` (1080x1920), a master, an empty plate (the head with the cavity empty), and two pose sheets of the tiny man on magenta (`push4.png`: 4 push poses, crouch to upright; `poses8.png`: stand-point, point-lean, recoil, two walk, three push).

## Measurements (6 Dec, `src/measure.py`)

- The 16 frames are already a composite: face, ear, hair, shirt and background are identical in all 16 (difference 0.0, drift 0.0). Only the tiny man and the ball change.
- Steps 0.3 to 2.4; join 16 -> 1 is 0.1. The cycle closes.
- Story in the frames: the man at the top points at the ball (1-2), recoils (3), the ball rolls off the top ring along the rail (4-8) while he walks down the stairs, it lands in the bottom ring (8-9), he pushes it back up the stairs (9-15) and points again (16).
- Read off the contact sheet, not measured: the ball is about 210 px across; the man in the push frames (9-14) is drawn about 1.3x larger than in the standing frames; in frame 5 the ball runs off the cavity over the skull's cut rim.
- The median of the 16 is a clean empty plate except a faint ghost of the man top left (about x 330, y 330).

## Build

Puppet on a clean plate: the median plate (ghost patched from the empty plate), the man from the two pose sheets (keyed off magenta, one scale for all poses), the ball cut once and rolled in code (turn = distance / radius) along two paths: down the rail, up the stairs. Everything on the frame clock; poses switch in one frame. The ball is clipped by the cavity's rim where the rail runs behind it.

## Plan (before the grill)

The ball goes round (down the rail, up the stairs), so nothing is undone: Sisyphus in a skull.

| Frames | Beat |
|---|---|
| 0-14 | Frame 0: he stands at the top pointing at the thought. At 12 he pokes it. |
| 15-75 | It rolls off along the rail, faster and faster; he recoils, then walks down the stairs. Lands in the bottom ring at 75. |
| 75-100 | He reaches it. |
| 100-200 | He pushes it up the stairs, step by step. |
| 200-224 | It drops into the top ring; he straightens and points again. Frame 225 = frame 0. |

Open: title and where it sits; whether the big face does anything (it never moves now); sound; how far the man's scale may vary.

## Grill (6 Dec), all closed

| Decision | Pick | What it changes |
|---|---|---|
| The joke | One more poke | He gets it back up, relaxes, then pokes it "just to check"; the touch is at frame 12 |
| Big face | Eyes and brow | Eye rolled up, brow pinched while it rumbles down (16-78); eye squeezed shut for the climb (96-198); calm at the top |
| The climb | Heave, slip, heave | Heaves at 105, 120, 135; it slips back a step at 150 and drives him a tread down; two fast heaves (165, 178); across the top 190-200 |
| Title | OVERTHINKER | Two lines (OVER / THINKER) on the green wall at lower left, box (40,1416)-(344,1539), inside both grid crops |
| Sound | Effects and a tired voice | Pulse in 3/4, stone on the rail, clank, grunts, a yelp; "There." at the top, "But what if..." before the poke |

## Edits (Gemini, of frame 1), registered by features

- `up_1` picked: head within 0.2 px, rim and bottom ring intact. `up_2` painted a forehead over the skull's rim and erased the ring. The edit's iris came back grey-green: tinted back to amber in its zone.
- `shut_1` picked (least change in the cheek, 6.0 against 8.5); both shut edits also changed the mouth, which is outside the zone used.
- Only a tight eye-and-brow zone is used, kept below the skull's cut.

## Stills and motion v1 (strips only: `src/look.py`, `src/timeline.py`, `src/frame.py`, `src/strips.py`)

- Plate: per pixel, the value most frames agree on (largest cluster within 8 levels). A median kept ghosts where the man or the ball stands in nearly half the frames.
- The man: 12 sprites keyed off the magenta sheets; one scale per sheet (poses8 0.707, push4 0.50) so the standing man is 290 px as in frame 1. The sources drew him about 1.3x larger while pushing; here he is one size.
- The ball: cut from frame 4 (radius 105), shading kept still, marble turned by travel in x over the radius (rolls without slipping; back to 0.00 degrees at 225). It runs the rail on a Catmull-Rom curve by arc length, gathering speed, and is clipped by the cavity's rim.
- The climb: his hands stay on the ball. His stance (120 px) is longer than a tread (68 px), so a first try with his feet pinned to the treads put him inside the ball, and a second with a fixed tip floated him 60-90 px over the stairs. The tip and the grip per step were then searched so that both feet land on treads (within 2 to 27 px).
- At the bottom ring there is no room to its left inside the skull (the sources clip him there too): he goes behind the ball and the first heave starts from behind it.
- Maker plate (proposal): a small brass plate on the face of the stair block.

## Review (outside audit of motion v1), measured

Held: fall 2.0 s against a 3.2 s climb (too even); no celebration at the top (12 frames, no pose); the man invisible 94-106 (0 pixels); his rear foot moving in 67 of 95 climb frames (largest jump 63 px); hands up to 51 px off the ball in the slip; each heave a straight line with a bump, not up the riser and over; no impact reaction; no wince or relief on the big face.
Already there: the marble turns with its travel; the poke and "But what if..." (grill).
Rejected: a six-second loop (house format 225); WHAT IF? on the stone (the marble turns); counter and second plaque (one extra only: the bell).

## Motion v2 (strips)

- Fall 1.1 s (13-45), climb 3.7 s, victory 0.6 s.
- Impact at 45: the skull's inside jolts 3 px (the camera does not), a dust puff, the big man winces (the shut-eye edit, 45-53).
- New poses (Gemini, on magenta, from `ref_stand` / `ref_push`): `victory_1` (same slim side-on man; 2 and 3 are a stockier three-quarter figure) and `behind_1` (arms round the ball; 2 and 3 spread low). Scaled by the head so he stays one size.
- The bottom ring: he hugs the ball from behind, seen from the back, in front of it, and hauls it out (72-92). He is visible throughout (at least 10,900 changed pixels from 60 to 100; v1 had 0 from 94 to 106).
- Heaves: 42 % strain with nothing moving but a tremble (he is planted, low), then it gives: up the riser first, then over the edge, and he steps up with it. Feet moving while the ball is still: 2 frames of 86 (v1: 67 of 95). The step up itself is one change of up to 64 px.
- Slip 133-139 with his hands on the ball; he holds it shaking to 148.
- Top: clank at 190, hands off, fists up 196-213 with the big face calm, finger up again from 214. Frame 0 = frame 225 (max difference 0.0).

## Grill 3 and motion v3

| Decision | Pick | What it changed |
|---|---|---|
| The victory was 0.6 s | Drop one heave | Six heaves instead of seven; the ball is in the top ring at 178, fists up 184-214 (1.0 s) |
| The step up was one 64 px change | Spread it in code | After each change of footing the feet are carried over 4 frames with a 4 px lift; largest move in one frame is now 43 px (5 frames over 30 px) |
| Sweat | A bead on the big face | One bead from 86 to 186, runs about 190 px down the temple, fades once the ball is home; reads at phone size |

Clock (`src/timeline.py`, checked in CI): poke 9-13, fall 13-45 (1.1 s), he hurries down 22-72, lifts from behind 72-92, heaves to 178 with the slip at 133-139 (climb 3.3 s), victory 184-214, shuffles back and the finger hovers 214-225. Frame 0 = frame 225.

## Sound (`src/vox.py`, `src/music.py`)

No music. A soft tick on every beat; a click at the poke; the stone's rumble down the rail; one enormous impact at 45; hurried steps; a grunt at each strain and stone grinding when it gives; a scrape back at the slip; a clank into the top ring; a small reception bell at 181. The man's voice (kokoro `bm_lewis`, 4 semitones up): "No no no!" at 14, "Whoa, whoa!" at 133, "Oof." at 140, "Finally." at 186, "But what if..." at 209, ending on the seam so the poke answers it. Effects duck 6 dB under the words; in 0.5-4 kHz the words stand 14 to 19 dB over the effects, "Finally." 6.7 dB (the bell is under it).

## Render v01

- `build/over_v01_1080.mp4` (30 fps) and `build/over_v01_60_1080.mp4` (60 fps), each with an `_x3` file. -14.4 LUFS, peak -3.6 dBFS after AAC.
- The first render failed the gate's tail check at both rates (0.19 against a floor of 0.30 at 30 fps): after "Finally." he stood still for a second. Fixed in the picture, not in the gate: the ball rocks and settles in its ring (still by 222), the victory is three real jumps of 36 px that carry him 34 px back from the ball, and from 214 he shuffles back to it. Tail now 0.33 (30 fps) and 0.20 against 0.15 (60 fps).
- Gate: PASS at both rates. `--validate`: 4 of 5 planted faults caught; the planted fade into the seam walks through (the known weakness: the last beat is louder than the second before it). Measured directly instead: wrap step in the WAV 0.029, last second +2.6 dB against the second before.
- Cover `over_cover.png` is frame 0 pulled from the encoded 60 fps file.
- Not checked: nobody has heard it. The grunts are synthetic speech ("Hup!", "Ugh!") and may sound like words, not effort.

## Motion v4: the man's own movement sheets

The walk looked wrong for two reasons: only two drawings walked him down, and they faced right while he went left (he walked backwards). Three new sheets of 16 poses each (Gemini, on magenta, from `build/character_sheet.png`; prompts in the chat of 6 Dec), measured and picked:

| Sheet | Pick | Why |
|---|---|---|
| walk (2 made) | `walk16_b` for the stairs, mirrored | the only one whose foot really goes down a tread; its head is about 20 % smaller than the rest, so it is scaled by height |
| push (2 made) | `push16_b` | every pose side-on (`push16_a` pose 15 turned to the front); hands at the palms |
| top (2 made) | `top16_a` | `top16_b` has a darker shirt and another face |

- Walk down (22-72): four drawings a tread (reach, contact, down, passing), alternating legs; the foot that bears him sits on its tread and does not move while that drawing holds (0 of 83 half-frames). Behind the ball on the treads, in front of it on the floor.
- Climb (92-178), his pick of 6 Dec: he leans 45 degrees from a tread or two below the ball (floor for rests 1-2, tread 1 for rest 3 and after the slip, tread 2 for rest 4, tread 3 across the top). Each frame he is turned so that his palms lie on the ball (`look.lean_to`); a pose is kept if that needs 15 degrees or less, else the one needing least. Largest tilt 21 degrees (the first rest, where the skull cuts the floor left of x 170). He steps up a tread at 126, 160 and 172; the slip skids him back along tread 1.
- Top (178-225): lets go, two jumps that carry him back, a fist pump, a breath, two steps back, and from 220 the old standing pose with the finger, so frame 0 is still frame 225.

### v4b: a fourth sheet (`more16_b`, picked over `more16_a`, whose running pose faced the wrong way and whose hands carried magenta)

- 13-22: startled, he turns round through three-quarter and front views and sets off running left (no more one-frame flip).
- Pushing up from below on the floor and tread 1 (the ball above his head): the first rests now need 0-10 degrees of tilt instead of 18-22. Climb: largest tilt 17.8, mean 4.1. At rest 3 he wipes his brow; caught after the slip he gets a shoulder under it.
- 66-72: out of breath, hands on knees, then crouched with arms open before the lift.
- Still smaller-headed than the first sprites (height/hair 14 against 11), scaled by height.

### v4c: one head (grill 4, 6 Dec)

| Decision | Pick | What it changed |
|---|---|---|
| Head jumped 20-26 px between drawing sets | Swap the edges | 0-13 and 220-225 drawn from `top16_a` (15: finger raised, hovering; 16: almost touching, he leans in 26 px so the fingertip meets the ball at 12); `push16_b` scaled to the same head (about 21 px). Frame 0 = frame 225 (max difference 0.0). |
| Spare poses (sigh, sleeves, rubbing palms) | Dropped | nothing |

Where no lean fits within 15 degrees (the ball still above him mid-step) he pushes it up from below instead. Climb: largest tilt 17 degrees (the slip, where it is meant), mean 3.8.

### v4d: the outside audit of 6 Dec, measured (what held)

Held and done: palms flush on the ball (median 0.9 px, max 1.5; were 4.5 and 5.0); soft warm shadows under his shoes that fade as a foot lifts; he steps up to tread 1 at 108 for rest 2 (was still on the floor); the ball turns while it goes straight up or down a riser (given back, unseen, during the fall so frame 225 still matches frame 0); a crouched push between the lift and the first rest (92-95); once (118-122) the ball sags 5 px back before it gives, with a stone creak; the sound is nearly silent 130-133, a held breath before the slip. Footsteps now land on the frames a foot comes down; two thumps for the landings of the jumps.
Refuted by measurement: the ball already goes up each riser and over the edge (not diagonally); the bearing foot moves only at the three step-ups and in the slip; the false victory with the ball leaving by itself would undo the film's joke (he pokes it himself); frames 0-8 are the thumbnail hold, the first joke is at 0.4 s.

## Render v02 (motion v4d)

- `build/over_v02_1080.mp4` (30 fps) and `build/over_v02_60_1080.mp4` (60 fps), each with an `_x3` file. -14.2 LUFS, peak -3.7 dBFS after AAC.
- Gate PASS at 30 fps (seam 0.61 against p80 0.88; tail 0.37 against the film's 0.57) and at 60 fps; `--validate` 5 of 5 planted faults caught (v01 let the fade through).
- Cover `over_cover.png`: frame 0 from the encoded 60 fps file (the new finger pose).
- Not checked: nobody has seen it move or heard it.

## Render v03: the v02 audit, polished

| v02 measured | v03 |
|---|---|
| "But what if" started at 209 during the fist pump; the breath out was 3 frames; the sigh fell on the second jump | one jump; fist pump 197-201; a 10-frame breath out 201-211 with the sigh, the big face shuts its eyes with him; hand on chin 211, "But what if" at 212 as the big eyes open and roll up |
| step-ups: his head jumped 165 px (108) and 100 px (160) in one frame | the trailing foot is carried up over the frames between the treads (largest jump now 103 px, a change of drawing) |
| lift drawing twice as crisp (2085) as the rest; shirts 165-190 | lift softened (about 800); every sheet brought to one exposure (shirts 173-175) |
| hidden behind the ball on the lowest treads (40 %) | tried him in front from tread 2: he looked as if he stood on the ball; kept behind |

Gate PASS 30 fps (tail 0.31 against the floor 0.30: thin) and 60 fps; `--validate` 5 of 5. -14.4 LUFS, peak -3.9 dBFS.
