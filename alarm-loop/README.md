# HOLD THE FORT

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

Historical open notes (mostly closed by the grill / cover): title, whether the spider is blown off or walks back, face edits (all 16 faces are the same terror), whether a 19 px spider carries the first second.

## Grill (5 Dec), all closed

| Decision | Pick | What it changes |
|---|---|---|
| How the spider leaves | Blown off through the horns | Bellows slam at 150, spider flies off right; a new one lowers on a thread and lands by 218 |
| Spider visibility | Bell first | Spider grown 1.3x and darkened; bell at 12 and the eyes lead to it |
| Face | Two edits | Eyes follow the spider off; relief with closed eyes at the stand-down; terror back by frame 0 |
| Middle | Courage runs out | Jar drains to empty at 148 (triggers the slam), heart swells, guards duck one at a time |
| Title | HOLD THE FORT | |

## Edits (Gemini, of frame 1), registered by `src/reg_feat.py` method; head moved under 0.3 px in all

- `eyes_right_2` picked (lowest change outside the eyes, same thin monocle). `eyes_right_1` backup. `eyes_right_3` rejected: drew a round lens.
- `eyes_up_1` (added after the grill: he looks up at the new spider on its thread, so its arrival is seen).
- `relief_1`.

## Stills v1 (`src/look.py`, `src/stills.py`)

- Plate: median of the 16 outside the chest, frame 14's chest (closest calm frame to the median). The median kept a ghost of the spider where it stands in most frames; that patch comes from the 85th percentile in brightness instead.
- Title on the dark velvet of the lap (102,1488)-(571,1616), inside both grids. The upper wall was rejected: the new spider's thread and the horns' blast would pass under it. Nothing in the film moves on the lap.
- Maker plate (proposal): brass plate on the beam under the left bellows, (198,1006)-(340,1033).
- Guards: one zone per guard, lunge from frame 7, so the heart is never swapped.
- Jar: the amber is squeezed under a falling surface, clear glass above. About 9x24 px on a phone.

## Spider (5 Dec, evening)

- Hanging spider edits `hang_1..3` (of frame 1): `hang_2` picked (body 40 px, matches); `hang_1` has a glow on the wall, `hang_3` long legs on the finger.
- The finger spider grown to 1.4x and toned to hang_2's colour: leg span 112 = hang_2's. Still a different animal (thin legs, small soft body), so asked for the same spider on the finger.
- Finger edits `finger_1..6` (of hang_2): the striped spider in 6, 4, 5, 3 stands farther along the finger each time, legs different: a four-pose walk toward the hand, scaled 0.7 (leg span about 110). `finger_1` is a spotted spider, `finger_2` sits on the knuckle and changed the hand.
- Historical: hang_2 is smooth and spotted, the walking set hairy and striped, and its body is half their size. Asked for the striped spider hanging (an edit of finger_6); fallback is hang_2 at 1.5x, toned.

## Motion v1 (strips only, `src/timeline.py`, `src/frame.py`, `src/strips.py`)

- Spider: `hangS_2` picked (dark, hairy, striped like the walker); `hangS_1` too light. Walk on three poses (finger_6, 4, 5), switched every 3 frames, 905 to 800 px along the finger by 150; `finger_3` crosses the robe's edge and cannot be cut. Blown off spinning to the right 150-165; hanging spider lowered 182-213 on drawn silk, lands at 214 (one-frame switch to the walking pose), silk thins by 222.
- Bell kicked on every beat 12-147, swings harder as the alarm grows, dead by frame 0. Bellows pump on the beats, slam at 150. Heart beats (twice a beat in the alarm) and swells 13 % inside the arch (its own red cut). Jar drains in six steps 60-148, refills 180-212. Flags stream from frames 5 and 7. Puffs from both horns 150-168.
- Faces: terror, right 150-171, relief 172-201, up 202-215.
- Guards: lunge 45-49, stand at 180. Ducking is OFF: a cut and inpaint behind each guard showed a smear. Needs a painted 'hiding' pose.
- Fixed on the way: the swollen heart dragged the pipes (now cut by its red); a second spear tip stuck up into the heart (the lunge zone now covers the standing spear); the walkers carried the edits' finger edge and a streak of robe (cut above the finger, capped above the body); hanging spider stopped 20 px above the finger.

## Review 2 (outside audit of motion v1), measured

Held: frames 0-148 too quiet (phone-size motion 0.16 / 0.29 per 3 frames against 1.32 in the blast); the 213 -> 214 swap of a top-view hanging spider for a side-view standing one; descent with no sway or turn; round glow for the horns; heart beat 3.5 %; the one-eye gag; three escalating surges; contact shadow.
Already done: the viewer sees the spider before he does; silk gone and frame 0 = frame 225 (max difference 0.0).
Rejected: spider +15-25 % (already +47 % on the painted one); a 5-6 s cut (house format 225); the spider retreating upward (closed in the grill: blown off).

## Motion v2

- Three surges (steps at 4, 45, 90), each answered bigger: step 1 two dings, the guards snap to arms 14-18, one gasp of the bellows, flags, heart twice a beat; step 2 bell every beat, bellows; step 3 guards hide one by one (`hide_2`, painted; `hide_1`/`hide_3` drew the guards twice as big), heart three times a beat and swelling, jar empties by 133.
- Slam and blast at 135 (was 150); puffs stretched along each horn's axis.
- Relief 157-188, one eye open 189-197 (`oneeye_1`; `oneeye_2` turned the eye blue), both eyes up 198-209, terror from 210.
- Descent 160-206 with a damped pendulum (13 px, 6 degrees), silk fixed to the spider's top; touch-down 207-211 in `land_1` (same size as the hanging spider; `land_2` 1.4x, `land_3` 1.2x and lighter); standing at 212; contact shadow.
- Heart beat 6 %.
- Still quiet by the numbers: whole-frame motion 0-45 is 0.05 a frame, because the guards' snap and the bell are small areas; v1 scored higher there only because the spider's legs cycled all the time.

## Grill 2 (5 Dec, evening), all closed

| Decision | Pick | What it changes |
|---|---|---|
| Opening | Both | First step a 50 px dash (2-11); at 13 the first ding, the heart leaps to 125 %, the hammer swings twice as far; the guards snap to arms 17-21 |
| Touch-down | Hide it in a bounce | The silk gives: the last 10 px fast (203-206); the switch falls on that drop; the touch-down pose sinks and springs (squashed toward its feet) |
| Sound | Military alarm | Snare building over the surges, alarm bell on the hits, heartbeat drum, bellows wheeze, armour, brass fanfare on the blast; silence, an exhale, a tiny tap on landing |
| Cover | Designed | Frame 0 with HOLD THE FORT in one large centred line low on the lap |

## Motion v3 and render v01

- Touch-down pose placed 27 px left of the walker's feet, so the body's centre jumps 7 and 8 px at the two switches, not 19 and 35 (centroids measured).
- The bellows are his lungs: a slow breath every bar whenever they are not pumping, the deepest at the relief. The waiting spider twitches a leg.
- The bell swings free, up to about 11 degrees (loop rules: don't cap the bell). Its swing exposed a fault: the hammer ball was drawn twice (the shifted ball over the original, and a copy inside the bell's own cut). The ball is now lifted off the plate (inpainted) and the bell is cut from a plate without it.
- Terror comes back across the fort at 210 and runs over the seam: the heart races and pounds (10 %), the flags stream again, the guards flinch to the lunge 211-214. This also lifted the 30 fps tail over the gate's floor (L4 failed at 0.28, then 0.29; 0.32 after the flinch).
- Sound: -15.9 LUFS, peak -5.0 dBFS after AAC; the blast is the loudest section (it was quieter than the snare roll until the fanfare was raised and the roll softened); the relief and descent sit about 8 dB under the film.
- Audit (30 fps): 225 frames, none stale (frames outside the last changes re-rendered and compared: identical), near-still 153 of 225 (bars 38/42/27/21/25). High: the picture moves in small parts on events.
- Gate: PASS at 30 fps (seam 0.68, tail 0.32) and 60 fps (seam 0.80, tail 0.17); `--validate` caught all five planted faults.
- Frames pulled from the encoded 60 fps file: one spider, one ball, guards in place: `render_v01_pulled.jpg`.
- Cover: `hold_the_fort_cover.png`, title box (86,1557)-(994,1622), inside both crops: `cover_grid_check.jpg`.
- Not checked: the sound is measured, not heard; nobody has watched it with sound.

## Grill 3 (6 Dec): the garrison shouts, all closed

| Decision | Pick | What it changes |
|---|---|---|
| Voice | A: natural, high | British male voices (kokoro-onnx), pitched up 5 semitones, tin filter |
| Lines | 7 shouts | ATTACK! (snap to arms, 0.6 s), HOLD FAST! (step 2, 1.6 s), TAKE COVER! / IT'S HUGE! / SAVE ME! (each guard as he hides), KILL IT! (before the blast, 4.2 s), RUN! (the flinch, 7.0 s, over the seam); the relief stays silent |
| Who | Three voices | bm_george left, bm_lewis centre, bm_daniel right, each from its own side; ATTACK! and RUN! all three |
| Captions | None | The joke reads from the picture on mute; the shouts are for those listening |

## Render v02: the shouts

- The three hides were 5 frames apart and each shout runs 0.3-0.7 s, so they would have covered each other: hides moved to 98 (centre), 108 (left), 118 (right). Frames 96-119 re-rendered; others compared and unchanged.
- `src/vox.py` makes the shouts into build/vox (needs kokoro-onnx and its model files from GitHub). The music ducks 5 dB under each shout, 11 dB under KILL IT! (it sat on the end of the snare roll at +0.3 dB). Every shout now sits at least 6 dB over the music in 0.5-4 kHz (6.0 to 24.7).
- Sound -14.1 LUFS, peak -5.0 dBFS. Gate PASS at 30 and 60 fps (seams 0.68 / 0.80, tails 0.32 / 0.17).
- `--validate`: 4 of 5. The planted fade walked through. The film has no fade (last 0.3 s: -1.6 dB against the film, -0.1 dB against the first 0.3 s after the seam). The gate compares the tail with the stretch 1.0-0.7 s before the end; here that is the quiet descent, so even a faded RUN! is louder than it. A gate weakness for films that go quiet before a loud last beat; not changed here (shared tool).
- Hides pulled from the encoded file: `render_v02_pulled_hides.jpg`.
- Not checked: nobody has heard the shouts in the film.
