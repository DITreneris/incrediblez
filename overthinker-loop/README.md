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
