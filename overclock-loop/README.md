# COFFEE FIX. (work in progress)

A 7.5 s seamless loop (1080×1920, 225 frames, 3/4 at 120 BPM, five bars) from the 16 generated OVERCLOCK frames:
a sleeping man in red velvet is fed coffee by a brass machine; inside his cut-open head two smiths wake on it,
hammer faster and faster while the clock races, the bell rings, and they crash asleep until the next cup.

Status: picture in review (540 previews). No sound yet, no 1080 encode, no gate.

## Build

- `src/plate.py`: the plate. Gemini's wide picture (the copper pot on its brass arm, the goblet) with the master
  frame's cut-open head registered into it (scale 0.742); the clock hand, the painted stream and the painted steam
  taken out; the smiths' seven poses (the 6 drawn ones plus Gemini's waking in-between) and three open eyes.
- `src/mech.py`: the machine's moving parts. The pot (tips about its hinge), the goblet and its two links (a two-link
  solve keeps the arm attached while the goblet tips 16° at his lips), the three gears' toothed rings, the tube made
  coffee brown; the wall behind every part rebuilt.
- `src/timeline.py`: every motion as a function of the frame clock.
- `src/rig.py`: draws a frame. `python3 src/rig.py --size 540` writes the review frames.
- `src/look.py`: the title COFFEE / FIX.

`sources/` (the 16 frames and the Gemini keys), `data/` and `build/` stay local.
