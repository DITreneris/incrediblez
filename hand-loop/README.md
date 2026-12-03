# SNOOZE (hand loop)

7.5 s seamless loop, 1080x1920, 30 fps, 225 frames (15 a beat). An ivory hand rings a bell with its
index; the brain hits snooze: a brass lever pulls the red thread, the thumb drops across the index.
The index fights, slips free, and the alarm starts again.

Status: picture v7 (review at 540). No sound, no 1080 encode, no cover yet.

## Build
One master frame (`sources/hand_01.png`, not in the repo) and nothing else from the generated set:
the 16 frames closed as a cycle but redrew brain, cap and cords; the three later keys disagreed with
each other (palm 0.6, bell 0.25-0.37 structure correlation), so they served as pose guides only.

- `src/prep.py`: clean plate (spine refilled by vertebra period, wall from wall-only pixels) and
  sprites: index, thumb, clapper, brain+cap, tassel. Cord paths traced once: `data/cords.npz`.
- `src/timeline.py`: one clock, frame -> pose. Phalanges are separate springs (overlap); the clapper
  is a pendulum the cord can only pull; strikes are found from contact (dings 12/27/42, muffled
  rattles while snoozed, a tink after the slip). Light, jolt, thread hum, brain all read the same events.
- `src/rig.py`: finger chains with mirrored joint caps, pulley wheel, snooze lever, cords in code,
  bell shiver and rim flash, dim on dark wood only, maker's plate on the plinth.
- `src/render.py STEP DIR`, `build.sh`.

## Measured (v7, 266x266 mean abs diff)
join 0.21 against a median step of 0.75; 6 still frames of 225; clapper periodic to 0.0.
Largest step 7.3 at the third ding (jolt + flash, on purpose).

## Open
Plate sits in the apps' caption zone (fallback: wall, y ~1450). Title. Sound. Not seen at 1080 on a phone.
