# Why ALL CLEAR. is frozen (6 Dec 2026)

## The reason: you can't tell it is a nose

The series works because you see at once which part of the body you are in and what the machine does there: an ear with a bell, a tongue conducting a band, sweat beads on a forehead. Here the frames sit so close inside the nostril that nothing in them says "nose": no rim of a nostril, no outline of a face. Pink-red walls with a few hairs could be any cavity.

- On the first day the question was already "I do not see a nose, and that these are bacteria?". We kept the close framing and tried to say "nose" in code: hairs that bend on the inhale, dust drawn in, germs that wriggle. It did not work.
- Two outside reviews of the strips never named the nose. One said "human body" and "immune system", the other "anatomical environment", and it took the gate for a cage.

## The second reason: the frames are separate pictures

The 16 frames are 16 separate redraws. The gate, the lever and the net guard's place change from key to key.

- The gate is now one code rig, and that fixed it.
- The catch (0–1.7 s) is still six different drawings with no in-betweens. It needs Gemini in-betweens, and each new edit brought a new fault: the germ seeming to pass through the bars, two germs, a germ restyled as a spiky cucumber.
- The germ won't sit clearly inside:
  - In `INVASION_01`–`03` it hangs in the air in front of the bars, so you can't tell which side of the gate it is on.
  - In the floor edits it lies at the gate's foot and covers the lower bars. There is only about 50 px of floor between the gate and the basket's frame, so it reads as stuck in the grille.

After three rounds of fixes the catch still did not read, so it was stopped there.

## Worth keeping

- **The gag:** the victory bell and the gate hang from the same lever, so ringing for victory lets the next germ in. It is the best mechanical joke in the series so far.
- **Code that will carry over:**
  - the bell swung on its ring with its rope redrawn each frame (`anim.py`, `bell`, `rope`);
  - the gate, lever and chain rig with a clean background (`gate_build.py`, `gate_rig`);
  - GrabCut from a traced outline for cutting a figure out of a key (`netter_masks.py`);
  - the region clocks that stagger simultaneous actions (`key(c, reg)`).
- **Gemini lessons:**
  - one image at a time, as an edit of a named frame;
  - name the files in the prompt, never "first image" or "second image";
  - check every edit by registering it onto its key and mapping what changed outside the part asked for.

## What would bring it back

1. **A new set framed so the nose reads first.** For example, a face in profile with the nostril cut open like a window, the guard post inside it, the face's outline and the nose's tip in the frame.
2. **Every frame as an edit of one master,** so the gate, lever, bell and floor never change, and only the guards, germs and moving parts do.
3. **The germ lying well in front of the gate,** with clear floor between it and the bars (more floor in the composition).
4. **Decisions from the grill that were not built yet:**
   - the gate rises about 110 px (lever about 30°) and the germ squeezes under it for about 0.8 s;
   - in-betweens for 01→02, 02→03, 03→04 and 05→06;
   - one more captain edit with his eyes toward the gate;
   - the germ's shape at 7.1 s blended into frame 0's germ.

Not done at freeze: sound, the loop gate check, a cold-viewer test, a cover.
