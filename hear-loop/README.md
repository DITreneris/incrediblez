# DID YOU HEAR?

A 7.5 s seamless loop (1080×1920, 30 and 60 fps, 3/4 at 120 BPM, five bars) from the 16
generated `DID_YOU_HEAR` frames: a tiny gossip in a red tracksuit lives on a giant hoop
earring and whispers into the ear above it.

## The story

1. She whispers into the ear (0–0.7 s), glances at us, and gets to the good part: "!".
2. A hop of pure joy at her own news. She lands on her heel, the heel skids off the edge
   of the band, and she goes over backwards (1.0–1.2 s).
3. Her hand catches the top of the band. She swings down in front of it, hangs by one
   arm, and lets go (1.2–1.6 s).
4. She hits the bottom of the hoop, sits, gets her breath, and stands (1.8–2.8 s).
5. She runs the hoop like a hamster wheel (2.8–3.7 s) and up its wall, then leaps across
   to a lock of the wearer's own hair (3.8–4.1 s).
6. She climbs the hair hand over hand. Halfway her hands slip, she drops, the hair jerks,
   and she climbs on (4.6–6.3 s).
7. She swings onto the top of the hoop and lands at the ear, out of breath. The hair she
   let go buzzes like a plucked string (6.5–7.0 s).
8. She remembers, and is whispering again when the loop closes.

Her fall is her own fault. The ear never moves (the wearer's ear is a human ear); it only
blushes as the secret goes in.

## Build

- **Plate:** `hoop_empty.png`. The wearer's neck and shoulder come from a Gemini edit of the
  plate (`sources/neck/n2.jpg`). Only the new skin is taken, registered to the plate on the
  ear (under 1 px off). The skin hidden under the band is filled from the skin around it,
  and Gemini's own hoop shadow is removed (`src/neck.py`).
- **The hoop:** cut from the plate and hung from the piercing. It is a pendulum with a
  15-frame period (one beat), peak 4°, pushed by each of her contacts, and it leans her
  way while she runs. It casts a tight shadow on the neck and a soft one on the wall, and
  spins only while she drives it.
- **Her:** sprites cut from the 16 frames and from five generated pose sheets: run,
  whisper, fall, rope climb, leap. They are matched in scale by similar poses. She is
  placed by her contact point: soles on the band, fist on the hair. Rotation and squash
  turn about that point.
- **The lock of hair:**
  - five hairs fanning out of the hair mass, thinning to one tip;
  - when free, the tip lags the root by 9 frames, with a gentle S;
  - taut and straight to her fist while she climbs, humming after each pull;
  - a plucked-string buzz when she lets go.
- **The crossing:** while she swings around the band, her shadow falls on the metal and she
  is 5 % larger, so she reads as in front of it.
- **Title and plate:** the title "DID YOU / HEAR?" sits top left. Nothing moving passes
  under the letters on any frame (checked on all 225). The maker's mark PROMPT ANATOMY is
  engraved up the clasp.

Every motion is a function of one clock (`src/timeline.py`). The rig (`src/rig.py`) draws
the frame from it, and the sound (`src/sound.py`) takes its event times from it.

## Sound

- **Music:** a pizzicato waltz in D, one bar per story beat:
  - bar 1: a sly tiptoe with a rest where her heel goes;
  - bar 2: one low "bom" on the thump;
  - bar 3: running eighths in the wheel;
  - bar 4: a rising scale, one note per pull up the hair (the slip drops out of it);
  - bar 5: the tiptoe again, ending on A and C♯ so the loop pulls into the D on frame 0.
- **Her:** "psst-psst" consonants on her mouth shapes, a squeak for "!", a "whoa" on the
  slip, an "ai!" when her hands slip on the hair, and panting.
- **Foley:**
  - the heel's rubber "brup" on the skid;
  - a "ting" as her hand grabs the band;
  - a falling whistle and the thump;
  - sneakers in the wheel, the wheel's whirr and a rivet ticking past;
  - the hair's "dzing" when she catches it and "brrng" when she lets go;
  - the piercing creaking at the turn of every swing above 1.5°.

Accents are placed on the picture's frame, not on the grid. The sound is written over three
cycles and the middle one is kept, with a look-ahead limiter over all three. After AAC it
measures −13.8 LUFS, peak −1.6 dBFS. The sound is measured, not heard: nobody has listened
to it on a phone speaker yet.

## Gate

`build/did_you_hear_1080.mp4` (225 frames) and `build/did_you_hear_1080_60fps.mp4` (450)
both pass `tools/loop_gate.py`:

| Gate | 30 fps | 60 fps |
|---|---|---|
| Seam vs. the 80th-percentile step | 0.49 | 0.61 |
| Sound wrap step | 0.014 | 0.014 |
| Last 0.3 s vs. the film | −0.3 dB | −0.3 dB |

The x3 files hold 675 and 1350 frames.

`--validate` caught 4 of 5 planted faults. The planted fade into the seam walks through L5
(the known hole); measured directly, the sound's tail is not faded.

## Cold tests

Over seven rounds, 21 silent viewers saw frame sheets only. They read:
- the whisper;
- the hang and drop;
- the hamster wheel;
- the climb up a hair;
- the neck and shoulder as natural;
- the loop as closed.

They did not read why she falls (0 of 9 in the last three rounds), and they saw her pass
through the band at the grab. The slip and the swing take 5–6 frames each, which a frame
sheet cannot show. Tomas kept the fall as is and lets the sound (the heel "brup", the
"ting") carry it. Nobody has seen it in motion with sound yet. The fallback, if it still
does not read, is to cut the hang.

## Files

- `build.sh`: renders 1080 at 30 and 60 fps, the sound, the encodes, and the gate.
- `did_you_hear_cover.png`: frame 21, the "!": mouth open at the ear with the news.
- `data/cut.npz`, `sources/`, `build/`: local, not in git.
