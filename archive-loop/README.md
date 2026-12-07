# MEMORY ARCHIVE

A 7.5 s seamless loop (1080×1920, 30 and 60 fps, 3/4 at 120 BPM, five bars) from the 16
generated "The Archive" frames: a library inside a cut-open skull. An old scholar pushes a row of
books along a shelf with a ram; the oldest book falls down a brass chute into a furnace, and a new
one comes in at the top.

## The story

1. The oldest, white book tips off the end of the shelf (0–0.2 s), turns over into the brass chute
   and slides down it, faster and faster (0.4–1.5 s). It drops into the furnace: the fire flares,
   sparks and burning scraps of page go up, and the stokers lean back from the heat (1.6 s).
2. A new red book falls in from above, tumbling, through the skull's crown (1.0–1.6 s). A lump runs
   down the brass pipe, the books in the funnel jump, a lump runs down the funnel's neck, and the
   spout lets the book down into the empty first slot (1.6–3.7 s). The scribe at the top right looks
   up as it goes down the pipe behind him.
3. The ram has run home on the flywheel. The scholar shoves: the row moves most of a book, and the
   white book hangs over the edge, but does not fall (4.0–4.7 s).
4. He jerks the ram back, rears up and stares at it while it teeters three times on the edge
   (5.0–6.1 s).
5. He crouches, draws the ram right back and drives it in hard. The hit runs down the row, book by
   book (7.1 s), and the white book starts to tip again, which is frame 0.

Every book ages as it moves along the shelf, red at the spout to white at the end, so the loop
closes exactly: the row is one offset R(c) with R(c + 225) = R(c) + 1.

## Build

- **Plate:** the 16 frames are identical outside the machine, so they are only a timing reference.
  `plate_empty.png` is registered to the master and colour-matched; the wall behind the books, the
  wheel and the scholar is filled with tiles of the master's own clean wall (`src/cut.py`).
- **The crank:** the wheel is a true crank, one full turn per loop. Its radius is solved so the
  stroke between the dead centres is exactly one book; the ram, the row and the overhanging book
  all follow from the crank angle. The flywheel carries the ram home at the speed the push ended.
- **The books:** one sprite, its colour aged by shelf position (Lab transfer between the master's
  red, brown and white books). Each follows the row a fraction of a frame later than the one before;
  tilt comes from the row's acceleration, and the hard shove sends a jump and a rock down the row.
  The white book turns about the shelf's corner and follows the chute's centre line.
- **The scholar:** a remap of his cut-out. His weight follows the ram, the hem lags, the hand stays
  on the lever; he rears up and turns his head for the hesitation, crouches for the run, and breathes.
- **The people:** the ten painted librarians, scribes and stokers breathe, each on its own phase
  (an in-place stretch from the feet, a soft mask, kept off the title). The stokers lean away from
  the flare; the top right scribe lifts his head as the new book goes down the pipe.
- **The fire:** the flames are pushed by noise that scrolls a whole number of cycles per loop; the
  flare lights the bone, the jaw and the wheel's rim. Ash, scraps of page and sparks rise after it.
- **The top:** the falling book shows only against the dark above the crown and is hidden by the
  bone; bone dust puffs where it goes in. The lumps are local warps of the brass.
- **Title and plate:** the title "MEMORY / ARCHIVE" sits top left on a darkened wall. Nothing
  moving passes under the letters (checked on every frame). The maker's plate PROMPT ANATOMY is
  brass, riveted to the front rail of the scholar's bench (`src/plate.py`).

Every motion is a function of one clock (`src/timeline.py`). The rig (`src/rig.py`) draws the frame
from it, and the sound (`src/sound.py`) takes its event times from it.

## Sound

- **Music:** a harpsichord minuet in D minor, one bar per story beat:
  - bar 1: a falling line with the white book;
  - bar 2: a rest on the flare, two notes as the new book comes down the pipe;
  - bar 3: the new book lands, the first shove;
  - bar 4: the stall: one held A, then nothing while he stares;
  - bar 5: the run and the hit, up to A and C♯ so the loop pulls into the D on frame 0.
- **Foley:**
  - the white book: a knock onto the brass, a scrape that brightens as it speeds up, the
    whoomph of the fire and sparks;
  - the new book: a fall, a knock through the crown, a rattle down the pipe, the funnel's
    books, two gulps down the neck, the spout's clack, the landing and two bounces;
  - the wheel and the rod's creak, the stall's dead stop, the teetering book's three knocks,
    the ratchet as he jerks back, his grunt, the hit and the clatter down the row;
  - a fire bed that roars up on the flare.

Accents are placed on the picture's frame, not on the grid. The sound is written over three
cycles and the middle one is kept, with a look-ahead limiter over all three. After AAC it
measures −15.0 LUFS, peak −1.5 dBFS. The sound is measured, not heard: nobody has listened
to it on a phone speaker yet.

## Gate

`build/memory_archive_1080.mp4` (225 frames) and `build/memory_archive_1080_60fps.mp4` (450)
both pass `tools/loop_gate.py`:

| Gate | 30 fps | 60 fps |
|---|---|---|
| Seam vs. the 80th-percentile step | 1.16 | 1.51 |
| Sound wrap step | 0.023 | 0.023 |
| Last 0.3 s vs. the film | 0.0 dB | 0.0 dB |

On the PNG frames the join is no larger than any other step (60 fps: 1.47 against 1.46 on either
side); the rest is the encoder's key frame at frame 0. The x3 files hold 675 and 1350 frames.

`--validate` caught 4 of 5 planted faults. The planted fade into the seam walks through L5
(the known hole); measured directly, the sound's tail is not faded.

Two seam faults were found and fixed in finishing: the hard shove's ripple was cut off at the
wrap (it now wraps), and frames 0–5 drew a phantom book over the ram in the empty first slot
(it was in every earlier version).

## Cold tests

Three rounds, nine silent viewers, frame sheets only. All of them read the shelf feeding the
fire, the chute and the loop closing. Round 3 (v7): three of three saw the scholar stop and rear
up, but none tied it to the stuck book; the new book's fall read as "a red speck at the top" and
the lump in the pipe was not seen. Round 4 fixes (v8, not yet tested): the falling book is larger
and tumbles for 17 frames, the pipe's lump is stronger and its mouth jumps, the stuck book teeters
three times by up to 12° while he stares, and the new book slides out of the spout over 22 frames.
Who drives the wheel (he, or the wheel him) stays unclear to cold viewers.

## Files

- `build.sh`: renders 1080 at 30 and 60 fps, the sound, the encodes, and the gate.
- `memory_archive_cover.png`: frame 40: the white book halfway down the chute, the new red book
  falling in at the top.
- `data/cut.npz`, `sources/`, `build/`: local, not in git.
