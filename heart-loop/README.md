# The Heart That Operates Itself

![cover](heart_cover.png)

A clockwork cabinet: an ivory mechanical hand holds a wax heart model; a rope runs from its wrist to
a crank on a paddle wheel in a glass sphere of crimson liquid. The wheel pulls the rope, the rope
closes the hand, the hand presses the heart, the liquid climbs the tubes, and the wheel turns again.
The story is a circle, so the film is a loop. 7.5 s, 9:16, 1080×1920, 30 fps, for TikTok, Reels and
Shorts.

The pictures are **AI-generated stills** made by Tomas; the motion is code.

## A puppet, not a morph

The first set was 16 generated "frames". Measured, they were 16 separate renders: the parts of the
cabinet that must stand still changed by 5.0 a step against 8.3 for the whole frame, the hand
squeezed four times per wheel turn at crank positions unrelated to the rope, and every heart had
different veins. Sequenced or morphed, the set boils and the cause and effect is wrong.

So the film is built from **four stills of one drawing**: a master, and three edits of that master.

| Still | What it is | Used for |
|---|---|---|
| `A_master.png` | open hand, crank up, rope | the plate everything sits on; the crank is cut from it |
| `B_closed.jpg` | edit of A: hand closed | the closed pose |
| `C_nocrank.jpg` | edit of A: rope and crank arm removed | clean wood and wheel behind the rope and crank |
| `D_half.jpg` | edit of A: hand half closed | the in-between pose |

`src/prep.py` checks each edit against the master (structure correlation in the static cabinet:
0.982, 0.980, 0.985; under about 0.95 the wood was redrawn and the still should be made again),
aligns D, which came back 11 px narrower, and tone-matches all three.

## The loop

| | |
|---|---|
| Length | 225 frames = 7.5 s = five wheel turns; one squeeze per turn |
| Clock | `src/timeline.py`: frame -> crank angle. Picture and sound both read it, so they cannot drift |
| Effort | inside each turn the crank slows to 0.65x as it drags the rope through the squeeze and runs free after |
| The jam | on the fourth turn the crank sticks with the hand half closed for 13 frames (4.85-5.3 s), trembling, then breaks free; the fifth beat follows 1.1 s later instead of 1.5 s. The speed at frame 225 equals the speed at frame 0 |
| Plate | one cabinet, never redrawn: nothing in the set can boil |
| Crank, rope | the crank is cut from the master and turned about the hub; the rope is drawn in code and quivers on each thump |
| Wheel | one dry paddle from the still repeated eight times; shaded, darker with depth under the liquid, wet where it rises out, blurred across the shutter |
| Hand | three drawings held in clockwork steps (open, half, closed). Never a cross-fade: with two drawings the fingers showed in two places at once |
| Heart | pressed narrower and longer under the fingers, then springs back past its shape; paler when pressed, flushed after |
| Liquid | each squeeze sends a surge out of the heart along both glass arches into the columns, which rise; the surface in the sphere is dragged up by the paddles and rocks on the thump |
| Light | candle flicker (three rates, each a whole number of cycles per loop), a warm pulse on the heart per thump, glints on brass and glass, dust in the light, darker corners |
| Sound | **B, chosen:** a music-box waltz in D minor written for the film, three notes per wheel turn, placed on the crank's own position, so the tune hangs when the crank jams and hurries after. Under it, at half level: ratchet ticks, a wet press, a double thump, a wood knock, a slosh, a rope creak. **A:** the machine alone |

Everything periodic is a function of the frame clock or of the crank angle, so frame 225 is frame 0
(`docs/rules-loops.md` S3, on the `loop-rules` branch). The first squeeze lands at 0.43 s.

## v05: the heart drives the wheel

v04 showed half the circle: wheel -> rope -> hand -> heart. Measured on the encoded file, the liquid
did not complete it: both columns rose together, the bottom pipes carried no pulse (0.02 against
about 3 in the tubes) and the surface in the sphere moved only with the paddles.

| | |
|---|---|
| Circulation | one surge, one direction: heart -> right arch -> right column -> bottom pipe -> sphere -> bottom pipe -> left column -> left arch -> heart. It travels at one speed (36 frames a lap) after every squeeze; the heart swells and flushes when it is home |
| The kick | in the clock (`timeline.py`): 16 frames after each squeeze the surge reaches the paddles and the crank is kicked from about 9.5 to 17.7 degrees a frame for four frames, then coasts. Sound reads the same clock |
| Sphere | one heavy wave (36 px) breaks in on the right, runs across, rides up the far glass and falls back, with damped ripples behind it; a thin dark meniscus, no glow |
| Fingers | `src/fingers.py`: four jointed chains cut from the master and turned about their own joints (angles to the half-closed pose measured from still D). No pose switch any more: the closed drawing has longer fingers with an extra joint, so it is not used |
| Grip | all four fingertips land on the heart; each presses its own dent (26 px) with a bulge between, a contact shadow under it, and the heart leans away |
| Lever | the brass lever on the wrist swings up to 9 degrees to follow the rope and is drawn down as the hand closes; a brass eyelet where the rope is made fast to the crank |
| Framing | locked: 1.12x, the picture 135 px up, the plate 12 px higher on its beam and its engraving harder. The plate sits on the edge of the apps' caption zone |
| Sound | waltz B regenerated from the new clock, plus a gurgle down the right column, a splash at the paddles and a gurgle up the left |
| Cover | frame 17: the squeeze, surge leaving the heart |

Measured on the encoded file: join 1.93 against a median step of 1.42 (largest 6.7, a squeeze);
-14.9 LUFS, peak -2.6 dBTP after AAC; `tools/loop_gate.py` passes.

60 fps: `python3 src/rig.py --size 1080 --fps 60` draws every half step of the clock (450 pictures
in `build/f60`, not interpolated; every second one matches the 30 fps picture to 0.05), and
`python3 src/encode.py B 60` muxes them with the same soundtrack. Raw join 0.73 between 0.76 and
0.70; the gate passes.

Known: a faint diagonal line remains in the wood behind the fingers at full size. The sound is
measured, not heard.

## The maker's plate

`PROMPTANATOMY.APP` is not a watermark. Prompt Anatomy is the fictional manufacturer of the
machines in this series, so its name is part of the apparatus: an oxidised brass plate with two
rivets and engraved Roman capitals on the beam of the wheel's stand. `credit_plate()` colours it
from the scene's own brass in shade, mottles and grimes it, lights it like the wood beneath it, and
paints it into the cabinet plate once, so the lettering is identical in every frame.

Two limits: the beam is 45 px tall, so the letters are about 15 px high and read full-screen but not
at feed-thumbnail size; and the plate sits at 81 % of the frame height, at the edge of the platforms'
caption zone, so post with a short caption.

## Build

```bash
./build.sh      # prep -> sound -> frames -> encode -> gate, about six minutes
```

| Step | Script | Output |
|---|---|---|
| 1 | `src/prep.py` | `build/{A,B,C,D}_1080.png`, aligned and tone-matched |
| 2 | `src/sound.py` | `build/heart_loop_A.wav`, `_B.wav` and their `_x3`: three cycles written, the middle kept |
| 3 | `src/rig.py --size 1080` | `build/f/`: the 225 frames (`--stills` writes six check stills only; `--credit none\|top\|plate`) |
| 4 | `src/encode.py` | `heart_operates_itself_1080.mp4` with soundtrack B, `_1080_x3.mp4`, `heart_cover.png` (`encode.py A` for the machine alone) |

Sources and renders stay local (`sources/` and `build/` are ignored). The gate is
`tools/loop_gate.py` on the `loop-rules` branch.

## Status

v04, 1 Dec, soundtrack B chosen by Tomas. Loop gate PASS: seam 1.59 against a worst interior step
of 6.24, 225 frames decoded and declared, BT.709, -15.1 LUFS, peak -2.2 dBFS, 7.5 s; `--validate`
catches all five planted faults.

v02 was the plain mechanism (even crank, static heart, top-beam credit). v03 added the beating
heart, the effort, the jam, the surge and the candlelight; v04 the maker's plate, the wheel and
liquid polish, glints, dust and the sharpness match.

Known and deliberate:
- The paddle wheel is a reconstruction, not the generated wheel: the still's eight paddles are
  unevenly spaced and half under liquid, so one dry paddle is repeated. Look there first.
- The rope is always drawn taut, and the crank's knot turns with the arm.
- The plate covers the stand's centre block and its screw: the only place on that beam wide enough.
- The waltz and every sound are synthesized in `sound.py`; levels and timing are measured, the
  sound itself has been judged by ear only by Tomas.

Open: the heart's springback swell (possibly too rubbery) has not been ruled on. Not yet shown to
other people with sound on.
