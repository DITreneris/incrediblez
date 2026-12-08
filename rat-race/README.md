# RAT RACE.

A 7.5 s seamless loop (1080×1920, 30 fps, 225 frames). A bearded man sleeps, the top of his skull open on a brass
workshop. On the shelf above him a devil automaton stands at the crank of a brass hamster wheel; inside it runs a
tiny copy of the sleeper.

**The joke: who drives whom.** The sleeper drives his own nightmare; the devil only hangs on. On frame 0 the runner
sprints on his own and the crank is torn round, whipping the devil's arm and shaking his whole body; his face is
panic. The runner tires, the devil gets his crank back and turns it at his own pace, snarling and pleased. Then the
sleeper smiles in his sleep, the gears in his skull spin up, the belt, then the wheel, and it tears again.

**Status:** stills, 8 Dec. Nothing is animated or rendered yet. `src/stills.py` writes the review stills to `build/`.

| time | |
|---|---|
| 0-2.7 s | RUNAWAY: the runner sprints (2.5 crank turns a second), the devil's arm is whipped round, his body shaken, panic face. Frame 0 is the hit and the cover |
| 2.7-3.7 s | the runner tires |
| 3.7-6.5 s | CONTROL: the devil cranks at 0.83 turn a second, his own snarl back |
| 6.5-7.5 s | the sleeper smiles; skull gears first, then the belt, then the wheel: the speed rises into frame 0 |

## Picks (grill, 7 Dec)

| decision | pick |
|---|---|
| concept | A, "who drives whom" (over the devil's break and the runner falling asleep) |
| first second | the crank is torn away on frame 0; the smile comes at the end of the cycle as the cause |
| the devil | arm whipped round, body shaken; all from the master, in code, no new devil poses |
| the cycle | the devil regains control mid-cycle |
| faces | two edits of the master: the sleeper's smile, the devil's panic |
| belt | behind the wheel; the skull drives it (drawn in code) |
| title | RAT RACE. (over SELF-DRIVEN. and INNER DEMON.) |

Open: the crank lever's length (about 140 px in the master, a 280 px circle for the fist; about half is proposed);
the sound; the title's size (58 px is what fits between the pots and the devil's head).

## How it came to this build

Three Gemini videos were measured and dropped (7 Dec): no event, nothing driving anything, the devil's feet sliding
2 px a frame on a still table, the runner floating over the slats, parts morphing, a join 2-9x the ordinary step,
one take in landscape. Gemini's four crank sheets for the devil put the handle on his own hip or changed him; none
fits a crank on the stand. So: **one picture with local edits**, and every motion in code on one clock.

- `sources/` (local, not in git): `master.jpg` (the picked still), `nobelt.jpg` (belt removed), `plate.jpg` (wheel
  empty), `smile.jpg` and `devil_panic.jpg` (one face changed each), `runner_cycle.png` (the run sheet),
  `runner_model.jpg`, `devil_model.jpg` (references), `noarm.jpg`, `arm_down.jpg`. Measured against `nobelt`: outside the edited zone each edit
  differs by JPEG noise only (1.8-2.8).
- `src/prep.py`: the stills to 1080×1920.
- `src/timeline.py`: the clock, no pictures, checked in CI. One axle carries crank, gear and belt pulley: 12 turns a
  loop, 13 slats a turn, 156 slats a loop. The speed rises through the join.
- `src/wheel.py`: the slats, unwrapped about the rim's centre and shifted along the angle (34.7 slats a turn).
- `src/gear.py`: the gear is drawn (51 teeth, 6 spokes, measured), lit by the still's own brass; a colour key left
  flakes. It closes every third of a turn.
- `src/runner.py`: four poses of the stride keyed from the sheet, at the master's size (398 px), behind the gear.
  The sheet's second row repeats the first, so the other half of the stride is not there: the legs are to be rigged
  as in AUTOPILOT (`walk-loop/src/rig.py`).
- `src/arm.py`: the devil's right arm. Two more edits (8 Dec): `noarm.jpg` (arm, lever and handle out) and
  `arm_down.jpg` (fist low, arm nearly straight). The master's arm is 175 px and the shoulder 268 px from the axle,
  so it cannot follow a crank; the 380 px arm of `arm_down` can, with a lever up to 112 px. Upper arm and forearm
  are cut at the elbow and posed by two-bone IK; the lever is drawn. Both edits are soft (5.4 against 35): used
  only inside their zones, sharpened.
- `src/look.py`: the title and the maker's plate (shelf front, under the devil), one layer for every frame.

## Next

1. The arm's faults: a pale notch at the bent elbow, the forearm thinner than the upper arm, the lever's length
   (75 or 105 px) to be picked; then the body's shake.
2. The runner's legs: thigh, shin and foot from the four poses, the planted foot riding the slats (no slip), the far
   leg half a cycle on.
3. The belt (behind the wheel) and the skull's gears.
4. Strips at 10 fps, then a 540 review cut. No render before the stills are approved.
