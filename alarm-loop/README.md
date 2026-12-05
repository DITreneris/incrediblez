# alarm-loop (working title: HOLD THE FORT)

7.5 s seamless loop, 225 frames at 30 fps, five bars of 3/4 at 120 BPM, 15 frames a beat.
Sources: 16 generated frames `alarm_01..16.png` (1080x1920) and 3 masters (closer crops of the same picture), kept out of git.

## Measurements (5 Dec, `src/measure.py`)

- Step between neighbours 2.4 to 4.5 (266x266 mean abs difference); join 16 to 1 is 2.4, no worse than any step. The set is one cycle that closes.
- Registration is good: phase correlation on lap, face and castle is under 0.6 px against frame 1.
- Still areas boil: wall 2.0 to 4.2, lap 1.5 to 3.4, face 2.4 to 4.9 against the median. The face is the same expression in all 16 (its difference equals the wall's boil).
- What moves: bell and hammer (5 to 15), flags (6 to 20), bellows (8 to 17), guards (7 to 13), heart (6 to 12), spider. Every one is redrawn each frame (guards' faces, heart veins, bell shape).
- Spider (read off the contact sheet, not measured): about 75 px wide with legs, walks about 80 px in from the fingertip (frames 1 to 7) and back (10 to 16). At 270 wide that is about 19 px and 20 px.
- Jar level: looks lower in 5 to 9; not confirmed by measurement.

## Build

Plate plus parts. The median of the 16 frames is the plate (kills the boil). Bell, flags, bellows and heart are cut once and moved on the frame clock. Guards are two painted poses (stand, lunge) switched in one frame. The spider is a cut-out moved along the finger, legs taken from the 16 painted poses.

## Plan (before the grill)

The sources walk the spider in and back out, which undoes the action. Proposed instead: the bellows blow it off through the horns and a new spider lowers itself onto the fingertip before frame 0.

| Frames | Beat |
|---|---|
| 0-44 | Spider on the fingertip steps in. Monocle rod jerks at 8, hammer hits the bell at 12. |
| 45-89 | Guards snap to lunge at 45. Bell swings on the beat, flags stream, bellows pump, heart doubles. |
| 90-134 | Spider keeps coming. Peak: jar drains. |
| 135-179 | Bellows slam at 150, horns blast, spider blown off to the right, gone by 165. |
| 180-224 | Stand-down at 180. New spider lowers on a thread from 195, lands by 218. Frame 0 = calm with a new spider. |

Open: title, whether the spider is blown off or walks back, face edits (all 16 faces are the same terror), whether a 19 px spider carries the first second.
