# NO SWEAT.

A 7.5 s seamless loop (1080×1920, 30 fps, 225 frames, five bars of 3/4 at 120 BPM) from the "Cooling" set of 16
generated stills: a giant bald head, a window cut into the forehead, three workmen running a cooling machine inside
(a red lever, a bank of valves, a glowing cylinder), brass sweat outlets all over the scalp.

**The joke:** a whole crew works hard so that the man stays calm. One small push on the lever, one obedient bead…
then every outlet on the scalp, and one drop runs all the way down into his eye. NO SWEAT.

| time | |
|---|---|
| 0–1.5 s | the sun warms the scalp; the red cylinder's glow builds (the alarm) |
| 1.1–1.5 s | the foreman takes the knob and pushes against the lever (a Gemini in-between) |
| 1.53 s | the lever lands: the piston jumps, one valve stem lifts, one bead swells right above it |
| 2.2–2.9 s | he lets go, the lever springs back (two Gemini in-betweens), and he dusts off his hands: job done (a Gemini edit) |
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

## Cold-viewer mute test (5 Dec)

Two fresh viewers on frame sheets, no script: both read the forehead crew, the lever, the flood, the drop into the
eye and the wince, and that it loops. Both missed the single obedient bead and felt the flood came a second after the
lever, so the first bead is now larger and bolder and the first rows of beads read sooner. Both read the dusting as
"let go and wait" rather than "job done"; left as is.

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
