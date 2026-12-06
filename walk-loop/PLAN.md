# WALK (working title): plan after measuring

16 generated frames walk_01..16 (941x1672, set to 1080x1920): a Renaissance man walking on a wooden treadmill in a
Gothic niche, a brain in a brass tray on his head, a brass hip drum with ivory linkages on his legs, a chain from the
drum to the treadmill's sprocket, a marble block at the right.

## Measured (266x266 mean abs difference)

- Step between neighbours 4.9-7.6 (median 5.7). Join 16 -> 01: 4.2, the smallest of all: the set is one gait cycle.
- Camera, torso, head and hip drum stay within 1-2 px in every frame. Brightness 48.8-50.4 (01 a little brighter).
- Still areas boil (each frame is a redraw): columns 1.9-3.2, carved base 4.0, brain 4.7. The treadmill 15.1: its
  slats are redrawn every frame.
- The frames are poses, not a walk on a belt: the planted front foot stays at x~500 through 01-05, then the planted
  foot is at x~150 in 06 (350 px in one frame). The ivory linkages cross in 06-09 and 12-15 and are parallel in the
  rest. Morphing them would skate the feet and double the linkages.

## Build

One plate from walk_01 (niche, statues, man above the hem, brain, drum). Legs, linkages, belt, rollers, sprocket and
chain rigged in code from walk_01's drawing, driven by one gait clock: the stance foot moves back at exactly the belt
speed, the swing foot arcs forward, the belt's slats scroll at that speed, the chain and rollers turn with it. The 16
frames are the pose reference (knee lift, stride, heel strike), not frames of the film. Everything periodic divides
225 frames (5 bars of 3/4 at 120 BPM).

Open decisions go to /grill-me before any still is made.

## Status, 3 Dec: v02 polish test, moved here from animator

Grill picks: the machine walks him; the bar-4 speed-up; one stride a bar; title AUTOPILOT; edit 4's brain for the whole film.
The v02 test (0.00-1.46 s) adds the arm swing, clearer foot contacts and the crank (see README). Moved from animator's
`walk-loop` branch: the scripts now read `data/` and write `build/`, the clock is in `src/timeline.py`, and frames
rebuild bit-identical to the test render.

Next: the brain's takeoff and landing (the bowl rises into the brain on the first hard jog step, one 55 px accent,
smaller hops elsewhere), then all 225 frames at 540 and the x3 cut.
