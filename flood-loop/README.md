# THE FLOOD (flood loop, working title)

16 generated frames `flood_01..16` (1080x1920) plus two masters (`master_2` 941x1672: the same picture at
0.871 scale; `master_1` 1053x1494: a tighter 4:5-ish crop). A baroque nobleman in a velvet doublet and a lace
ruff: his brain sits in a glass dome with a float lever and brass ball on top; copper pipes run from the dome
ring down to brass eyelid shutters; tears run into a copper basin set in the ruff; a pump with a crank and a
glass tube carries water back up to the dome; a tiny cavalier stands on the ruff with a perforated tin mug.

## Measurements (3 Dec)

- Order: a story, not a cycle of poses. 1-5 a drip; 6-9 the flood (both eyes gush, the basin splashes full,
  the cavalier pours his mug in); 10-16 it subsides to a drip. Join 16->1: 2.7, the smallest of the steps
  (2.5-7.1, the biggest at 6-9): it closes. Not a palindrome (k against 17-k: 2.7 up to 7.1).
- Still areas boil a little: wall 0.8-1.9, velvet 2.2-3.6 (frame 1: 6.0), face 2.6-9.7. Frame 1 is the
  outlier in the static zones.
- The frames drift: up to 5 px vertically (frame 4: -5.1), scale 0.999-1.002. Every frame needs registering
  before anything is taken from it.
- Moving zones (difference to the median): basin 4.5 -> 41.6 (frame 8); tears/cheeks 2.4 -> 18.7; float
  lever and ball 5.5 -> 25.6 (frames 3-8); eyes (the shutters) 3.5 -> 16.3 (4-11); the cavalier 3.1 -> 20.0
  (3-10); tube and pump 3-8.
- Brightness 56.0-59.7, highest at the flood (7-8).

## Build (proposed)

Registered frames, a median plate (static zones only), and the moving parts taken per zone: the water of the
flood (tears, gush, splash) from frames 6-9, where code cannot paint it; the mechanics (float lever, ball,
crank, the level in the tube, ripples, drips) as cut-outs on the clock. Sixteen frames cannot be played at
30 fps (steps up to 7): the water is cut in and held, the rest is drawn.

## Open decisions (for the grill)

1. The joke: what the cavalier is doing with a perforated mug (bailing with a sieve, or topping it up).
2. The loop without undoing: the water goes round (basin -> pump -> tube -> dome -> eyes), so the flood can
   drain upward instead of vanishing.
3. What starts the flood (the float lever in the dome).
4. Title and plate (idiom: WATERWORKS).

## Grill (3 Dec)

| Decision | Pick |
|---|---|
| The joke | A cup in, a flood out: the cavalier tops up the basin with one mugful; pump, tube, float, shutters; the deadpan noble floods. His perforated mug dribbles all the time. |
| Refill | The flood's splash arcs into his mug: the water goes all the way round, nothing is undone |
| Frame 0 | The flood at full gush (the gush starts a few frames before the seam). Bar 1 flood + splash into the mug; 2 subsides; 3 the dribbling wait; 4 the pour; 5 pump, tube, float, the shutters lift |
| His face | One sniff after the flood (Gemini sniff_2, nose, nostrils, upper lip and moustache only) |
| Title | WATERWORKS |

New pictures: only the sniff. sniff_2 picked over 1 and 3 (theirs is a curled moustache, nothing in the nostrils).

## Stills v1 (3 Dec)

Registered against what does not move (wall, velvet, ruff), the frames sit within 1 px; the 5 px "drift"
measured first was the moving parts pulling the fit. The static zones still boil (wall about 1, velvet 2.3),
so the plate is one frame (14, calm), not a median; each moving part comes from the frame that has it, inside
its zone, by its difference to the plate, brightness matched. Frame 0 = frame 14 with frame 8's shutters,
water, basin, float lever and tube. Board: `board/stills_v1.jpg`.

Open: the title's place (the candidate, two lines on the wall left of the dome, touches the dome's glass and is
small on a phone), the maker's plate, the sound.
