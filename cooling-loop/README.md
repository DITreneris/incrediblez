# NO SWEAT.

A 7.5 s seamless loop (1080×1920, 30 fps, 225 frames, five bars of 3/4 at 120 BPM) from the "Cooling" set of 16
generated stills: a giant bald head, a window cut into the forehead, three workmen running a cooling machine inside
(a red lever, a bank of valves, a glowing cylinder), brass sweat outlets all over the scalp.

**The joke:** a whole crew works hard so that the man stays calm. One small push on the lever, one obedient bead…
then every outlet on the scalp, and one drop runs all the way down into his eye. NO SWEAT.

| time | |
|---|---|
| 0–1.5 s | the sun warms the scalp; the red cylinder pumps faster and glows brighter on each stroke (the alarm) |
| 0.27–1.5 s | the foreman's hand comes down on the knob (source 02, 3 frames), he braces (05), then leans on a lever that fights back for 0.7 s, shaking (a Gemini in-between) |
| 1.53 s | the lever lands: the piston jumps, one valve stem lifts, one bead swells right above it |
| 2.2–2.9 s | he lets go, the lever springs back (two Gemini in-betweens), and he dusts off his hands: one Gemini drawing for his whole body, his top hand brushing along his palm three times with a puff of dust, grinning until the flood is plainly out at 3.4 s; then the grin goes |
| 2.67–3.2 s | the valve bank opens in four groups, left to right; beads appear above each group, each in its own time |
| 3.5–4.2 s | every bead fills and sags; two merge into one drop |
| 3.9–5.2 s | it runs down past the window, catches under the brow (the hairs lie over it), slides along the brow leaving droplets, touches the lashes with the eye still open |
| 5.27–5.8 s | half shut, shut, squeezed (the lower lid rises); the machine stops dead; three beads drip off the window's lip into the works |
| 5.8–7.5 s | the eye opens through half shut, the beads dry where they sit, the skin cools, the sun swells back |

## How it is built

- **Measured first:** steps between the 16 frames 1.4–3.0, the join 16→01 1.4 (the smallest), still areas boil 1–2.
  One cycle that closes, so the frames are kept for the crew and everything else is rigged in code over one plate.
- **Plate:** cool_01 with the lookout's porthole painted out (`dome.py`, skin copied along the window's lip). Four
  reviewers read the porthole as a drop of sweat.
- **Crew:** whole drawings swapped on single frames, never blended: 01, 05 (grip), Gemini halfway 05→09 (the push),
  09 (thrown), two Gemini frames 09→01 (the recoil), 01. The towel man keeps wiping until the flood.
- **Machine:** the cylinder's glow and piston, the valve stems (four groups, sliding up behind the window's lip),
  all on the clock in `timeline.py`.
- **Sweat** (grill and three audits): painted drops, not lenses: see-through, a light crescent at the lower rim, one
  soft highlight, a faint dark edge on the shadow side only, 1.08× magnification. Each grows out of its outlet with
  its own delay and duration, then fills and sags. The runner shrinks as it goes and leaves droplets; the brow's hairs
  are laid back over it. Drips hang from the lip on a neck, fall, and leave a little recoil behind.
- **Eye:** Gemini edit B of cool_01, only the eye area, its painted bead removed; a half-shut frame in code; a squeeze
  that raises the lower lid.
- **Breathing:** each man rises from his waist (below the valve nozzles, so the machinery stays still), on his own
  rhythm with whole breaths per loop: calm one a bar, the foreman panting after the push (2.5 %), the towel man a
  little faster; all three hold their breath while the eye is shut and let it go when it opens.
- **The cap and the pipe:** in the foreman's upright poses his cap touches the pipe behind him, as in the painting. A
  dark halo round the cap was tried and read as an aureole, so it was taken out. The towel comes down over two frames.
- The maker's plate (PROMPTANATOMY.APP) is on the platform's riveted beam under the window.

## Sound

`src/sound.py`, on the picture's clock, written over three cycles with the middle kept: the lever creaks, the piston
thumps, one valve clicks, the lever twangs back, the bank clicks in four groups, pressure hisses, beads plip, a wet tick
at the brow, a comic sting on the lashes, the machine stops dead during the squeeze, drips plink on the works. A hum
with whole cycles per 7.5 s.

Under it, about 6 dB down, a spring tune for flute and pizzicato in 3/4: calm in F for two bars ("no sweat"), a
semitone higher in each of bars 3 and 4 while the sweat rises, broken off on the lashes mid-note, silent while the
eye is squeezed, and a three-note pickup in bar 5 that leads back into frame 0. −15.0 LUFS, true peak −3.1 dBFS
after AAC.

## Cold-viewer mute tests (5 Dec)

Fresh viewers on frame sheets, no script. Round 1 (two viewers): both read the crew, the lever, the flood, the drop
into the eye, the wince and the loop; both missed the single obedient bead, felt the flood came a second after the
lever, and read the "job done" pose as "let go and wait". Round 2 (two new viewers) after the fixes: both saw the
first bead, both called the push a hard whole-body effort, both read the hands as dusting or clapping and the man as
pleased until the flood. Both still said all the sweat vanished in one step, and one saw the towel man go ghostly on
the two-frame fade, so the beads now dry one by one over a second and a half and the towel swap is a hard cut again.
Still open: after the dusting his hand goes back over the knob (pose 01), which one viewer read as gripping it again.

## Deep audit (5 Dec)

- **0–1 s was static:** mean step 0.41, only shimmer and glow. Now 0.66: the piston slides in its glass (a vertical
  remap, glow above and rod below stretch; 11 px, eight strokes a loop, faster as the heat builds, dead after the lever
  and while the eye is shut), and the reach, brace and strained push start at 0.27 s.
- **2.0–3.0 s had five drawings in a second** and the side workers flickered with every one of them (audit 6/10:
  "glued", half the body moving). Now the crew is layered: the left worker is always cool_01, the towel man is cool_01
  until the lever lands and cool_09 (his own wipe) after it, and only the foreman changes. He has five drawings, each
  held at least 7 frames and each change on an action: wait (01), grip (05), push (mid_4), lever down (09), dust
  (dust_apart / dust_2, swapped whole on the two claps at 2.43 s and 2.93 s), back to 01. The lever changes only with his
  hands. The Gemini drawings were 3-4x softer than the originals (Laplacian variance 112-120 against 478); every
  drawing is now sharpened to the same 420. The painted dust cloud is removed; each clap throws a burst of 90
  particles drawn in code (fine grains rise and spread, coarse ones fall, gone in half a second).
- The first bead glints as it pops; the panting no longer squeezes his neck (0.6 % extra, was 1.3 %).

## Checks

`tools/loop_gate.py build/no_sweat_1080.mp4 --bpm 120 --beats 3 --bars 5`: PASS. `--validate` catches 4 of 5 planted
faults: the planted fade into the seam walks through, because the tune's pickup makes the last 0.3 s 2.4 dB louder than
the film, so a 1 s fade still ends above the gate's −18 dB floor. The real wrap is continuous (sample step 0.01). Frames and sound rebuild from these scripts identically (one frame differs by at most 1 level).
Not checked: nobody has watched it with sound but the maker.

## Files

| | |
|---|---|
| `sources/cool_01.png … cool_16.png` | the 16 generated frames (local) |
| `edits/eye_b.jpg`, `mid_4.jpg`, `rec_2.jpg`, `rec_4.jpg` | the four Gemini edits (local); `src/keys.py` registers them |
| `src/holes.npy` | the outlets on the scalp (tracked; `src/holes.py` made it) |
| `build/` | everything made (local) |
