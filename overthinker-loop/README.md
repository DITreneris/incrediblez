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
