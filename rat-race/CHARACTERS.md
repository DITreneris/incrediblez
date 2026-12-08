# Character sheet: the runner and the devil

Source of truth: `master.jpg` (1438×2576), with the wheel and the belt as in `nobelt.jpg`.
Reference crops: `ref_runner.png` and `ref_devil.png` (cut from `nobelt.jpg`, no belt in front).

## Scene light (both characters)
- Warm candlelight from the LEFT (the candle stands at the left edge, at the height of the wheel's centre).
- Dark umber room, soft shadows falling to the right, no hard rim light.
- Look: oil painting, 17th-century Dutch genre interior, visible brushwork, warm varnish.

## The runner
| | |
|---|---|
| Who | The sleeping man's own dream self: the same face, a man of about 40 |
| Hair | Dark brown, wavy, collar length, swept back by the run |
| Beard | Full, dark, a little untidy, as long as the sleeper's |
| Face | Alarmed: eyebrows up, eyes wide, mouth open |
| Shirt | Loose cream linen, open at the neck, full sleeves gathered at the wrist |
| Breeches | Dark brown, knee length, fastened below the knee |
| Stockings | Cream wool, up to the knee |
| Shoes | Black leather, low, flat heel |
| Hands | Fists clenched, the near arm swinging forward |
| Direction | Runs towards screen LEFT, body three-quarters towards the viewer. The near leg is his LEFT leg |
| Size in the film | About 475 px tall at 1438 px wide (about 360 px in the 1080 film) |

## The devil
| | |
|---|---|
| Body | Tall, gaunt, bony, hunched forward from the hips, knees bent |
| Skin | Dark umber to bronze, wrinkled, with a dull sheen on the muscles |
| Head | Hooked nose, pointed ears, amber-orange glowing eyes, mouth wide open in a snarl, sharp yellowed teeth |
| Horns | Two dark ridged horns curving up and back |
| Spine | A row of black thorn-like spikes from the nape to the lower back |
| Automaton | A brass disc hinge on the hip; joints read as a puppet's |
| Hands | Long thin fingers ending in claws. Left hand rests on the wheel's brass rim, right fist grips the crank handle |
| Feet | Bird-like clawed feet, planted flat on the shelf boards |
| Body detail | No clothing, smooth groin (no anatomy), no tail visible |
| Direction | Faces screen LEFT, leaning over the wheel |

## What each sheet is for
- **Runner run cycle (8 poses)**: the film's run, cut out pose by pose and set into the empty wheel (`plate.png`).
- **Devil crank arm (8 positions)**: his right forearm and hand following the handle round its circle. The rest of his body stays the master's.
- **Devil faces (optional)**: only if the first-second joke needs his face to change.

Every sheet: plain flat mid-grey background, no floor, no cast shadow, no text or numbers, same scale for every pose,
16:9 image. The mid-grey makes the figures cut out cleanly; the light still comes from the left.

## Prompts (Gemini, 16:9)

### R1. Runner model sheet: attach `ref_runner.png`, save as `runner_model.png`
```
Character model sheet of the tiny bearded running man in this painting, painted in the same oil-painting style, same warm candlelight from the left. Plain flat mid-grey background, no floor, no shadows, no text, no numbers. Three full-length views of him standing still, side by side at the same scale and the same height: facing left in profile, three-quarters facing left, and front. Keep exactly: dark wavy collar-length hair, full dark untidy beard, man about 40, loose cream linen shirt open at the neck with full sleeves gathered at the wrist, dark brown knee breeches, cream wool knee stockings, low black leather shoes.
```

### R2. Runner run cycle: attach `runner_model.png`, save as `runner_cycle.png`
```
Run-cycle sheet of this exact man, painted in the same oil-painting style, same warm candlelight from the left. Plain flat mid-grey background, no floor, no shadows, no text, no numbers. Eight full-length figures of him in two rows of four, every figure the same size, running towards the left with his body turned three-quarters to the viewer, alarmed face with eyebrows up and mouth open, fists clenched. Read left to right, top row then bottom row, one evenly spaced running stride:
1. near leg forward, its heel just touching the ground line, far leg stretched behind; far arm forward, near arm back.
2. weight on the near leg, knee bent under his body, far foot lifting off behind.
3. near leg straight under him, far knee swinging forward past it.
4. both feet off the ground, pushed off the near foot, far knee high in front.
5. far leg forward, its heel just touching the ground line, near leg stretched behind; near arm forward, far arm back.
6. weight on the far leg, knee bent under his body, near foot lifting off behind.
7. far leg straight under him, near knee swinging forward past it.
8. both feet off the ground, pushed off the far foot, near knee high in front.
The near leg is the one nearer to the viewer. Every foot that touches the ground touches one shared straight ground line. Same head height in all eight, apart from a small bob.
```

### D1. Devil model sheet: attach `ref_devil.png`, save as `devil_model.png`
```
Character model sheet of the horned devil automaton in this painting, painted in the same oil-painting style, same warm candlelight from the left. Plain flat mid-grey background, no floor, no shadows, no text, no numbers. Three full-length views at the same scale side by side: facing left in profile in his hunched pose, three-quarters facing left, and front. Keep exactly: tall gaunt bony body, dark umber-bronze wrinkled skin, hooked nose, pointed ears, glowing amber eyes, wide snarling mouth with sharp teeth, two dark ridged horns curving up and back, a row of black thorn spikes down the spine, a brass disc hinge on the hip, long thin clawed fingers, bird-like clawed feet, no clothing, smooth body with no anatomy, no tail.
```

### D2. Devil crank arm: attach `devil_model.png`, save as `devil_crank.png`
```
Pose sheet of this exact devil, painted in the same oil-painting style, same warm candlelight from the left. Plain flat mid-grey background, no floor, no shadows, no text, no numbers. Eight identical copies of him in two rows of four, all the same size, in the same hunched pose facing left, both feet planted flat, left hand held out in front at chest height as if resting on a rim. Only his right arm changes: his right fist grips a short brass handle, and from figure to figure the fist travels once round a circle about the size of his head, in front of his hip, turning anticlockwise as we look at it. Read left to right, top row then bottom row; the fist is at: 1. top, 2. upper left, 3. left, 4. lower left, 5. bottom, 6. lower right, 7. right, 8. upper right. Shoulder, torso, head, legs and left arm identical in all eight.
```

### D3 (optional). Devil faces: attach `devil_model.png`, save as `devil_faces.png`
```
Head-and-shoulders expression sheet of this exact devil, painted in the same oil-painting style, same warm candlelight from the left. Plain flat mid-grey background, no text. Four heads in a row, same size, all facing left in three-quarter view: 1. his usual snarl, 2. cackling with head thrown back, 3. glaring straight at the viewer, 4. startled, eyes wide, mouth shut.
```

## Checks before using a sheet
- Every figure the same scale; head height steady across the cycle (measured, not judged by eye).
- Runner cycle: poses 1–4 and 5–8 mirror the legs; exactly one figure per cell, nothing doubled.
- Devil crank: only the right arm differs (checked by difference against figure 1).
- Light from the left in every figure; no floor, no shadow, nothing in the background.
