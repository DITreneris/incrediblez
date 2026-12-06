# COFFEE FIX.

A 7.5 s seamless loop (1080×1920, 30 and 60 fps, 3/4 at 120 BPM, five bars) from the 16 generated OVERCLOCK
frames: a sleeping man in red velvet is fed coffee by a brass machine. Inside his cut-open head two smiths wake
on it, hammer faster and faster while the clock races, the bell rings at twelve, and they crash asleep. The
machine never stopped: the next cup is already pouring.

## The story

1. **0–2 s.** The copper pot pours into the goblet at his lips. The stream thins and stops in a drop, and the pot
   tips back. The arm tips the goblet up and he swallows three times without waking. The coffee fills the pale
   glass tube in his head, from his throat to the sun valve. The valve turns a quarter, and the coffee runs out
   along both branches into the smiths' cups.
2. **1.4–2.1 s.** The smiths look up, drink, and his eye opens.
3. **2.1–5.5 s.** They hammer on the beat, then eighths, sixteenths and thirty-seconds. Sparks fly and the forge
   light grows. The workshop shakes, the clock hand races four whole turns, his eye goes wide and the pupil
   pinches. The head smokes, and the camera leans in.
4. **5.5 s.** The striker hits the bell at twelve. The red smith stares up and the eye goes bloodshot.
5. **5.9 s.** Crash. Everything stops in one frame: they drop asleep on the anvil, the eye shuts, the clock stops,
   the tube drains. Two snores. The big gear at the foot of the machine has ticked all along; it lifts the pot,
   and frame 0 is the next pour.

Along the way, a drop of coffee falls from the goblet's foot onto the big gear and dries before the loop comes round.

## Build

- **The plate (`src/plate.py`).** The 16 frames are identical outside the workshop: six poses, plus a clock hand
  redrawn in each frame. Two cold viewers of the close framing could not see the coffee being poured. The plate
  is therefore Gemini's wide repaint, with the pot on its brass arm and the whole goblet. The master frame's
  cut-open head is registered into it (scale 0.742, the seam along the cut's edge), so all 16 poses still fit.
  The clock hand, the painted stream and the painted steam are taken out. The plate also holds:
  - the smiths' seven poses: the six drawn ones plus Gemini's waking in-between;
  - three open eyes (awake, wide, bloodshot) from Gemini edits of the plate.
- **The machine (`src/mech.py`).**
  - The pot is a sprite that tips about the knob it sits on.
  - The goblet and its two links are three sprites. A two-link solve from the base on the big gear keeps the arm
    whole while the goblet tips 16° about his lips. His mouth and chin are fenced off, so nothing of the face ever
    moves.
  - Only the toothed rings of the three gears turn; the links over them stay put. The left gear's teeth off the
    canvas's edge are completed from its own.
  - The wall behind every moving part is rebuilt from the wall alone.
- **The clock (`src/timeline.py`).** Every motion is a function of the frame clock. The hammer strikes, the hand's
  four turns, the eye and the crash are all on it, and so is the sound.
- **The picture (`src/rig.py`).** Draws a frame in plate pixels, then crops for the camera. The steam is code:
  ribbons rising off the goblet, the spout and the lid, each wave a whole number of cycles per loop.
- **Title and plate.** The title COFFEE / FIX. is top left on the dark wall (`src/look.py`). The maker's plate
  PROMPT ANATOMY is brass and riveted to the front of the table under the machine (`src/maker.py`).

## Sound

- **Music:** a clockwork waltz on a celesta.
  - Sleepy while the coffee goes in.
  - From the first hammer stroke, every strike is also a note, climbing a D major arpeggio as the strikes speed up,
    over a waltz bass.
  - The bell at twelve ends it on the chord. The crash cuts it dead.
  - Two notes bring it back into the D of frame 0.
- **Foley:**
  - The coffee: the pour and the last drop, the arm's whirr, three gulps, the gurgle up the glass tube, the valve's
    click, the smiths' slurp.
  - Him: the eye's click and ping.
  - The frenzy: anvil clangs with sparks, the clock ticking once every 30° (so the ticks run away), the striker
    and the bell, the smoking head's hiss.
  - The crash: a thump, two snores, the drop on the gear.
  - Under it all, the big gear ticking.
- **Mix:** written over three cycles with the middle kept, and a look-ahead limiter over all three. After AAC:
  −14.6 LUFS, peak −1.9 dBFS. The sound has been measured but not yet heard on a phone speaker.

## Gate

`build/coffee_fix_1080.mp4` (225 frames) and `build/coffee_fix_1080_60fps.mp4` (450) both pass
`tools/loop_gate.py`:

| Gate | 30 fps | 60 fps |
|---|---|---|
| Seam vs. the 80th-percentile step | 0.30 | 0.52 |
| Sound wrap step | 0.006 | 0.006 |
| Last 0.3 s vs. the film | −2.2 dB | −2.2 dB |

The last 0.3 s are quieter than the film by design: they come after the crash, with the snore fading out.

`--validate` caught 4 of 5 planted faults. The planted fade into the seam walks through L5 (the known hole).

## Cold test

Three silent viewers, frame sheets only (v6).
- **Read by all three:** the machine pouring and him drinking asleep; the coffee waking him and the smiths; the
  frenzy; the crash at twelve; the next pour closing the loop. All three named the joke unprompted ("a coffee
  cycle", "coffee-powered").
- **Missed by all three, and fixed in v7:**
  - The coffee travelling into the head: the tube now visibly fills.
  - The smoking head, which they read as smudges on the lens: it now smokes in ribbons.
  - The drop, unseen against the robe: it now falls past the dark wall.

v7 has not been tested cold.

## Files

- `build.sh`: builds `data/` from `sources/`, renders 1080 at 30 and 60 fps, the sound, the encodes, and the gate.
- `coffee_fix_cover.png`: frame 125. His eye is wide, both smiths are mid-swing, the sparks fly and the clock races.
- `coffee_fix_frame0.png`: frame 0, the pour, with the title.
- `sources/`, `data/`, `build/`: local, not in git.
