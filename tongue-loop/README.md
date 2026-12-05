# tongue-loop (working title)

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

Open decisions: for the grill.
