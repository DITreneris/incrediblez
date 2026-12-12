# Rules: seamless loops

This copy travels with Incrediblez ([DITreneris/incrediblez](https://github.com/DITreneris/incrediblez)). Cross-series lessons stay in [DITreneris/animator](https://github.com/DITreneris/animator) `docs/lessons.md`.

Paths that start with a film folder (`heart-loop/…`, `tools/loop_gate.py`, …) are from **this** repository's root. Paths into animator (`every-night-at-midnight/…`, `uptimez/…`, `hoodyz/…`, `src/bridge.py` there) are **not** vendored here — follow the GitHub links.

What this series has actually solved about loops, gathered from the films that did it: *Every Night at
Midnight* (a one-set 7.5 s loop from generated frames), *The Offer* (a match-cut loop), *Daddy's Home*
(a loop of actions), *Office Noir 2* (a loop through the opening's actor), the Hoodyz shorts (loop
sound, frame 0) and the loop gates in [animator `uptimez/src/of_cut.py`](https://github.com/DITreneris/animator/blob/main/uptimez/src/of_cut.py) and [animator `tools/stage5_pack.py`](https://github.com/DITreneris/animator/blob/main/tools/stage5_pack.py). The picture gate that ships with this repo is [`tools/loop_gate.py`](../tools/loop_gate.py).

## Read this

- Before building or re-timing any looping film, GIF or vertical video.
- Before "fixing a seam": §1 says what to measure, and most seam complaints are §0 or §3, not §1.
- If a lesson in [`lessons.md`](https://github.com/DITreneris/animator/blob/main/docs/lessons.md) is newer than this page, the lesson wins.

Run the gate on every render: `python3 tools/loop_gate.py FILM.mp4 [--subject x0,y0,x1,y1] [--bpm …]`.

## 0. Decide which loop you are making, before any frame

Four kinds work in this repo. They are checked differently, so name the kind in the README first.

1. **Seamless** — the last frame flows into frame 0 as motion. *Every Night at Midnight*: the dancer
   turns one way through the join. Only possible on one set, one continuous action.
2. **Match cut / echo** — the last frame is the same *picture* as frame 0, and frame 0 is the next
   blow. *The Offer* v55: Father's palm on the bonnet → frame 0's fist on the roof. The checked thing
   is the picture, not the pixel difference (`of_cut.py:slap_ok`).
3. **A loop of actions** — the set returns, the people do not. *Daddy's Home*: the second guard slides
   a fresh plan over the burnt one, the lamp goes down, the fist comes up. Checked by masking the
   people and comparing the set (`of_cut.py:loop_diff`).
4. **Narrative** — nothing matches and the repeat is the joke. *I Will Replace You*: Sofía's look, then
   a resigned blink. A narrative loop can beat a seamless one; don't engineer a matched frame when the
   repeat already reads.

**A loop is a state, not a picture.** Every object the film changes must be changed back *on screen*,
as an action. Daddy's Home v12 restored the plan, the lamp and the ash between cuts and 2 of 2 cold
viewers read the join as a jump; v13 showed each reset happening and the join came down to 31 px.

**Better than undoing: bring a new one.** The rule above resets a state on screen. Where the story
allows it, the stronger join changes nothing back: the last frame is frame 0 with a NEW object.
*Secret Santa* v6: a new signed tag, "so nothing has to un-bar itself". *SELF-MADE MAN*: the next
small man is already in the bowl; the one swallowed never returns.

**Know what the film is before fixing it.** *Every Night at Midnight* lost its spin through the front
for three versions while a size drift was being fixed: "I had better three hours ago." Before replacing
a stretch, write down what it does for the story, not only what is wrong with it.

## 1. The seam in the picture

- **Measure the subject, not the frame.** A whole-frame difference of 3.7 passed while the dancer grew
  and shrank. Measure what the eye follows — height, width, the planted point — and look at the seam
  close-up at phone size before rendering anything ([animator `every-night-at-midnight/src/meas.py`](https://github.com/DITreneris/animator/blob/main/every-night-at-midnight/src/meas.py),
  gate L2 with `--subject`).
- **Normalise a drawn figure by two measures.** Height alone left the return frames bigger, because
  they are drawn with a wider tutu. Use the geometric mean of two ratios (height × width), smoothed
  over neighbours, anchored at a point that touches the set (the pointe on the box).
- **Report the seam against the film's own motion.** The seam is fine when its step is no bigger than
  the film's busiest step, not when it is small in absolute terms. *Every Night at Midnight* shipped
  at a seam of 6.4 against a median of 4.6. Gate L1 prints seam, median, p80 and worst.
- **Ramps hide a scale change, jumps show it.** The devil's cloak shrinks to the dancer's size over six
  frames; the spin grows 11 % over 1.2 s. The same amounts at a cut read as "she jumps".
- **A loop that pops is usually one element appearing or vanishing,** not the whole picture. Holding
  the character in his closing pose from frame 0 halved the join's difference with no beat changed.
  Check props one by one: each prop gets a timeline (which shots, at what position), measured.
- **A hold is a pause.** Eight copies of the grin read as a freeze at 0:03. Hold with frames that move
  (in-betweens shown slower), or do not hold.
- **In-betweens between two identical poses add standing, not motion.** The 17 smoke in-betweens all
  had the same pose: as frames they stretched a 0.5 s stand to 2 s; as a layer behind a turning dancer
  they became the spiral.
- **A full turn can be made from half of one.** Back → profile → front, mirrored and reversed, gives
  front → other profile → back in the same direction. Check the repo's existing frames before asking
  for new ones — the return already was a pirouette.
- **One layer, one look.** Two kinds of smoke (patchy, then solid) read as a jump even with the dancer
  still. Cut one shape out once and grow it.
- **Optical-flow morphs work for the same pose in two styles, not across a move.** Reject a morph that
  shows two of anything ([animator `every-night-at-midnight/src/bridge.py`](https://github.com/DITreneris/animator/blob/main/every-night-at-midnight/src/bridge.py); this repo's gate uses the same 266×266 mean-|diff| idea in `tools/loop_gate.py`).
- **New frames need new time.** Five frames added to a stretch without lengthening it gave each 0.07 s
  and read as "everything gets eaten". Lengthen the loop instead (four bars → five).
- **A loop value must not sit at a threshold.** A door drawing its panels below 0.5 open came out at
  0.49998; the join was moved to 0.56 and made exact.
- **For a match cut, the first action must be FINISHED.** v53's phone was still above the roof and
  3 viewers read "it never lands"; v54 lands it with a burst, a thud and the car dipping, so frame 0's
  fist is the second blow.

## 2. The seam in the sound

- **The sound must loop too.** Render the music over three cycles and keep the middle one, so reverb
  tails cross the seam (film `music.py` / `sound.py`: `buf` is 3 × L, the mix is `[L:2L]`, and it prints the sample
  step at the wrap). For cue-based mixes, make `add()` wrap modulo the buffer length
  ([animator `hoodyz/every-failure/audio.py`](https://github.com/DITreneris/animator/blob/main/hoodyz/every-failure/audio.py)).
- **Put the accents on bars and move the picture to them.** Build the loop out of whole bars
  (7.5 s = five bars of 3/4 at 120 BPM) and cut where the next pass would start. A riff that fills
  whole bars has no musical join.
- **The loop's sound must not stop dead.** A 1 s fade before the seam left half a second at −48 dB,
  which reads as the end of the film; 0.3 s lets the first sound cut straight in.
- **Never build a gag on sound.** The joke reads in the picture; sound supports it.

## 3. Cycles: anything periodic must divide the loop exactly

Run every repeating element off the frame clock, with a period that divides the frame count.

- *Every Night at Midnight*: 225 frames, a bar of 45 → the spotlight swell is `c % 45`, exactly five
  passes; the dust motes' phases run on `p = c / 225`.
- Breath must fit a whole number of times into the film; no blinks in the first or last half second.
- A walk cycle runs at the film's own frame rate, with the planted foot fixed.
- **Watch this when the length changes.** The *Every Night at Midnight* README once said the dust
  repeats "every 6 s" from the six-second version while the code was already 225 frames. When the loop grows,
  re-check every `%` in the render and the README line that quotes it.

## 4. Frame 0

- **Frame 0 is the thumbnail: never a flash, never an empty frame.** Put the readable picture there and
  move the lightning to 0.13 s.
- **Frame 0 is drawn by the same code as frame 1.** A loop's last frame built from an older master gave
  Mom her old hat back. Draw it through the same hooks and diff the two.
- **The first joke lands by 0:01, physically.** *Every Night at Midnight* posts the loop started one bar
  in ([animator `every-night-at-midnight/src/social_cut.py`](https://github.com/DITreneris/animator/blob/main/every-night-at-midnight/src/social_cut.py)), so the devil's shadow is already rising at frame 0, the mouth opens at
  1.0 s and the teeth close at 3.0 s — inside the three seconds the platforms measure. Rotate picture
  and music by the *same* bar, so the seam does not move and the music still starts on a downbeat.
- **The loop can hold the cause.** The film ends on a slam, so frame 0 is its effect; the raven sits on
  the lamp at the end and dives at 0:00. 3 of 3 viewers tied those together although the frames differ.
- **Text must be gone before the final frame** — a bubble left on the last shot breaks the match — and
  narration sits in the **top** band: the platforms cover roughly the bottom 400 px and the right edge.
- **Escalate the loop object** where there is one: the tower spits out FINAL, not a blank sheet.

## 5. The file

- **Audit the file, not only the picture.** v24 was 86 MB for 7.5 s (91 Mbit/s), had no colour tags,
  an RGB→YUV conversion left at the BT.601 default, and peaked at −0.9 dBFS. None of it showed in a
  frame check. Run ffprobe and a loudness pass before calling a render final.
- Delivery used by both loops here: H.264 High, `-crf 16 -maxrate 14M`, BT.709 tagged (limited range),
  about −14.5 LUFS with the true peak below −1 dBFS.
- **`-shortest` with AAC drops the last video frames** (four, once) — and the last frame is the join.
  Mux without it, then count the frames in the finished file.
- **Export two cuts.** TikTok, Reels and Shorts loop the file themselves: post the single pass. For
  anywhere that does not loop, ship `_x3` (`-stream_loop 2` with the ×3 WAV).
- **No closing card, no bumper.** A static outro or a hard cut into a low-motion card in the last 2 s
  cost −29 % to −38 % of the retention tail ([animator `tools/stage5_pack.py`](https://github.com/DITreneris/animator/blob/main/tools/stage5_pack.py) gate S5-1).
- **Check the delivered file, not the frames you meant to put in it.** Two rough cuts passed every gate
  while showing an older picture, because the cut read a stale copy of the frames. Pull frames of the
  changed shots out of the encoded file.

## 6. The gate

A rule is a gate, and a gate that cannot fail is not a check.

- `tools/loop_gate.py` runs §1–§5 on a finished file: L1 seam step (266×266 mean |diff|, same idea as animator `bridge.dist`),
  L2 the subject at the join (**hard fail only with `--subject`**; seamless one-set films must pass it),
  L3 frame 0, L4 the tail, L5 the sound wrap and whole bars, L6 the file (frame count, BT.709 tags, peak, LUFS — size/fps are reported, not failed).
  Clock helpers `tools/seam.py` and `tools/phone_travel.py` check frame functions before a picture exists; CI runs those, not the picture gate.
- `--validate` rebuilds the film with five planted faults (a frozen card, a flash at frame 0, a jump at
  the seam, a fade into the seam, untagged colour) and fails if any walks through **or if a plant cannot be built (SKIPPED counts as fail)**.
- **The gate was wrong twice on its third film, and both were its own excuses.** It measured the
  audio join at the end of AAC's padding (448 silent samples on a 7.5 s loop) and reported a click
  that was not there; it now measures where the film ends. And its planted freeze-frame walked
  through, because on a seamless loop the last frame always matches frame 0; a frozen tail is now
  excused only when the film also opens on that hold. Run `--validate` on every new film, not once.
- **A masked element is an unchecked element.** Daddy's Home's loop check masked the plan as "the burn",
  so a burnt plan at the end against a whole one at frame 0 never failed. Mask only what the film
  deliberately changes, and prove each mask with a planted fault inside the checked band.
- **When the loop's picture changes, the gate and its planted faults move with it.** After the ending
  was rebuilt, a fault outside the checked band was "caught by: NOTHING".
- The judgement the gate cannot make: show the seam close-up and one full-size still, then two or three
  cold viewers on mute, before any full render.

- **A fade check against the film average misses a loud ending.** *Cold Call* ends on its loudest stretch (the
  launch into the seam); a planted 1 s fade still left the last 0.3 s at -16 dB against the film, inside the -18
  threshold. L5 now also compares the tail with the second before it and with the 0.3 s after the seam: a fade
  drops against both (-17.5 / -16.0); the film did not (-4.6 / -1.7).
- **L2 on a small figure is the threshold, not the join.** A 20 px figure in glass read x1.30 at the join and
  x1.42 / x0.62 between neighbouring frames. Run the measure on pairs inside the film before believing it.
- **A thumbnail the viewer never sees in motion.** Frame 0 was the painting (him in the window), but at the seam
  he crossed it at 30 px a frame. Slow the subject through the frame-0 pose (a crawl through the wide glass) so
  the loop passes through the thumbnail, not past it.
- **L2 on a film whose join is a hit.** The gate compares the moving figure on the last frame and on
  frame 0; when frame 0 is a strike (flash, shake) it reads a size change. Move the join to another
  strike of the same film and run it again: if that fails as hard or harder, L2 is measuring the strike.
  Report both numbers; do not call it a pass (*ECHO CHAMBER* v01: ×1.17 at the join, ×0.58 at 180).

## 7. A loop from generated stills

Generated "animation frames" are separate pictures of the same subject until measured otherwise.

- **Measure the set before planning anything.** Three numbers decide the build: the step between
  neighbours, the join last→first, and the change in regions that must stand still. *The Heart*:
  16 frames, join 3.94 against a median step of 5.98 (it closes), but the static cabinet changed by
  5.0 a step against 8.3 for the whole frame: sixteen renders, not sixteen frames. *SELF-MADE MAN*
  measured the same way and found one usable cycle; the same test gave opposite builds.
- **Check the cause and effect in the frames, not in the brief.** The heart set squeezed four times
  per wheel turn, at crank positions unrelated to the rope. A loop whose hook is causality has to
  show one cause per effect.
- **A retime built on whole-frame difference measures the boil.** With 60 % of the difference coming
  from redrawn wood, a table of "velocity-even" gaps was a table of noise. Measure motion inside the
  moving parts only.
- **Build a puppet from one master and edits of it.** Four stills made the heart film: the master,
  the hand closed, the hand half closed, and the rope and crank removed. Everything else is code:
  one frozen plate, a crank cut out and turned, a rope drawn, the liquid moved by masks.
- **Ask for edits, never fresh pictures, and check each one before the next.** Structure correlation
  with the master in the static parts was 0.98 for all three edits; under about 0.95 the wood was
  redrawn (`heart-loop/src/prep.py`). Edits come back smaller, warmer and softer, and one came back
  11 px narrower, 5 px off at the edges: resize, align (affine ECC on everything but the changed
  part), tone-match on the static parts, sharpen to the master.
- **When generations are limited, build with what you have before spending the last one.** A test
  from three stills showed the one fault a fourth would fix (ghost fingers in a cross-fade), so the
  last generation went to the half-closed hand and not to a guess.
- **Three held drawings beat a blend of two.** A cross-fade between an open and a closed hand shows
  the fingers in two places. Open, half, closed, each held, reads as clockwork.
- **A generator that refuses the prompt wants the object renamed, not the picture changed.** "A wax
  anatomical model of a heart" and "crimson liquid" drew the same image that "human heart" and
  "blood" would not; "the fingers close around the model" where "squeeze" might not pass.
- **Square a disc before turning it.** The tiger-dragon emblem was 882 × 903 px; rotated as it was,
  it would have wobbled once a turn.
- **Turning a picture is not exchanging its parts.** A yin-yang turned 180° puts each beast where the
  other was, upside down. Say "takes the top in turn", and look at the 90°, 180° and 270° stills
  before describing what a rotation does.
- **Choose between generated variants by a number at feed size.** Thirty emblems: mean redness of the
  upper half against the lower gave 26.3 for the pick and a median of 7; the failures had turned both
  beasts into one hybrid.
- **When the set IS one cycle, keep the frames and kill the boil.** *SELF-MADE MAN*: the join 2.33
  against a median step of 2.41, but the still robe changed 2.5 a step and one frame was 8 % brighter.
  A median of the frames where nothing happens is the plate; each frame gives only its moving parts,
  as an alpha from its difference to the plate, brightness-matched first
  (`shakespeare-loop/src/stage_a.py`). The still areas then change by 0.000.
- **Cut only inside zones, and a zone only in the frames that use it.** Left open, the difference
  to the plate also picks up redrawn ribs, collars and liquid. The glass tube is a zone in the four
  frames with a passenger in it and in no other.
- **What the generator redraws every time goes on the clock.** The crank's angle went back and forth
  and the gear changed its spokes from frame to frame. One cut-out of each, turned by the frame
  count. Then look at what the turn sweeps: a full turn of the crank crossed the boiler and hid the
  passenger going in; it rocks 22° instead.
- **Flow between like poses, a cut between poses.** Crouching to lying and upright to crouching were
  mush as morphs and read as drawn animation as one-frame changes. Lips of two shapes smear too:
  change them inside another movement (the head's dip).
- **A bigger file is not more detail.** The 1438-px edit held 16 % more fine detail than the 1080-px
  plate scaled up. Sharpen in the build, by one static zone map (small figure most, wall least), and
  judge three strengths side by side at 100 % and at phone size.
- **Rotate a cut-out with an empty border.** A reflected border mirrored the crank back into the
  frame and threw a second handle across the wall for a few frames.

- **Ask the generator for an in-between, not a fix.** Give it the two neighbour frames and ask for
  "the single frame exactly halfway"; a masked inpaint came back wrong three times. It enlarges a
  pinched pupil: add "the pupil stays a tiny pinpoint", or paste the iris from a neighbour, relit by
  the low-frequency ratio `x * (blur(t)+4)/(blur(x)+4)` (*blackout*).
- **A part the keys draw in two shapes doubles at the lock.** The tube from brain to eye was an
  S-curve in twelve keys and straight in four; with only the brain locked, two tubes showed for two
  seconds and the straight one snapped back at 2.3 s. Map where the keys differ from the master
  (`max |blur(key) - blur(master)|` over all keys) and lock every connected part, relit per frame.
- **A hinged part is a rig, not a morph.** The shutter morphed showed two paddles; held per key it
  moved at five positions a second. Traced once, turned about its hinge axis (x' = h - (h - x)k,
  the outline sampled through the same map), it snaps shut on the bar. Under it, the area the
  generated paddles covered comes from a clean key, only near the rig's own edge so the seam moves
  with it and sits in its shadow; the shadow is the paddle's own shape, shifted and blurred, never
  a band.
- **Check a linkage can move before drawing it move.** The generated crank pin sat 167 px from the
  hub with a 171 px rod: turned with the wheel, it tears. A pin on a 24 px eccentric circle, a rigid
  rod, a strap that slides with its top hidden behind the bracket: the wheel visibly drives the shutter.
- **Rebuild what the turning part uncovers.** Spokes cut out of the master leave the wall and the
  pedestal behind them unknown; a median or darkest-frame plate leaves brown smears that turn with
  nothing. Tile the clean wall beside it, keep the pedestal from the master where the spokes never
  were, and draw a spoke the master hid (behind the disc) from its neighbour, rotated.
- **Find where a linkage jams, then stay inside it.** The ear's two bones are a two-circle solve; past
  about ±3° of the pan the circles stop meeting and the joint swung 72 px in a frame. Sweep the driver,
  print the joint's travel, cut the range, and let a soft part take up the rest (the eardrum gives half
  the stirrup's travel) (*ECHO CHAMBER*, `ear-loop/src/rig2.py`).
- **A rope has one length.** Solve the driven angle from it (tangents to the pulley plus the arc, the
  bell's angle by bisection); a rope drawn between two animated ends stretches. Spare rope hangs: straight
  down from the pulley and a loop under the knot. A sideways bow sized from the spare length was 150 px.
- **Cut rigid parts by shape, not colour, and inpaint only what moves.** Bone masks from colour tore;
  GrabCut seeded with a band between the joints held. An underlay inpainted under the whole machine left
  ghosts at rest; inpainted only under the moving shapes, the rest pose differs from the master by 0.33.
- **A cross-fade to an edit brings everything in the edit.** The pressed-eardrum edit had its bone in
  another place: faded into the membrane, two bone tips showed for 14 frames a bar. Take from an edit
  only what the rig does not draw, or warp the master instead (the membrane's rays follow the bone's
  tip). Check every moving joint at 100 %, not only at phone size.
- **A set can be one picture with local edits.** Map every pixel any frame changes against frame 1
  (`max |frame - frame01|`); when everything outside a few zones is identical, take one frame as the plate and
  rig each zone (*FULL DISCLOSURE*: four zones, the rest 0.0 in all 16).
- **Rebuild a wall whose grain runs one way by copying it along the grain**, toned by the wall around the hole
  (blur of the wall with the hole masked out, over blur of the source), never by inpainting a large area: an
  inpaint pulls the old cast shadow in as a ghost. Rebuild metal under a moving arm from the metal around it.
- **An edit that reframes is a new picture.** One of two "empty" edits came back shifted, rescaled and
  with an invented pedestal: rejected whole. The other passed in the cabinet (0.984) and failed in the
  brain (0.857), so it was used only in the zones it was asked to change.

## 8. One clock, and what bends it

- **Picture and sound read one function: frame → position.** `heart-loop/src/timeline.py` maps the
  frame to the crank angle; the rig draws from it and the sound takes its event times from its
  crossings. Notes placed on the crank's position hang when the crank jams and hurry after.
- **Even motion has no weight.** The crank slows to 0.65× as it drags the rope through the squeeze
  and runs free after; the speed at the last frame must equal the speed at frame 0.
- **Break the pattern once, where it needs no reset.** Five identical beats give no reason for a
  second loop. On the fourth turn the crank sticks for 13 frames with the hand half closed, then
  breaks free. A stall changes timing only, so the loop stays exact.
- **The hero has to move.** v02 moved the hand and left the heart still. Pressed narrower, springing
  back past its shape, paler then flushed: that is the film.
- **Show the effect travel.** A level rising in a tube is a number changing; a surge running out of
  the heart along the glass and down into the column is a cause.
- **A level change at the bar line pops.** Switching which half glows exactly where the pulse peaks
  jumped at three bar lines and the seam (L1: 6.0 against 1.0). Cross-fade on a cosine. The same
  with a light that comes on with the downbeat: in one frame it is a jump at the join (the gate read
  it as the figure growing ×1.67); rising over the last four frames of the bar, frame 224 and
  frame 0 are lit alike.
- **Loudness from the sustained bed, by a memoryless saturator.** Driving the hits harder made AAC
  overshoot by 3.5 dB instead of 1.7. A compressor or `loudnorm` rides the gain and makes the loop's
  first and last second differ. AAC also pads its last packet: measure the audio join where the film
  ends. A saturator pushed hard has its own limit: at a drive of 3–4 the lows went nearly square and
  AAC decoded them up to +7 dBFS. A look-ahead limiter is safe when it runs over all three cycles and
  the middle one is kept: its gain then repeats with the loop (`shakespeare-loop/src/music.py`,
  wrap step 0.015). Measure loudness and peak after AAC, not on the WAV.
- **A camera that follows moves everything else.** Pushing to 1.9× and following the passenger down
  slid the empty bowl up under the title for two seconds. Push, then hold the height.
- **Design the effect where the frame shows the place.** A lump travelling down the throat was built
  and was invisible: beard and collar cover the neck. The whole head dipping 8 px reads at any size.

- **Drive the effect from its cause.** The brain breathing on its own sine read as out of step with
  the tube's wave. Its beat is now a quick swell when the crest arrives (phase of the wave at the
  brain) and a slow relax; the light is part of the same beat.
- **Steam is two jets torn into wisps, not a blob.** Gaussian puffs at 0.3 opacity read as a pasted
  cloud. Many small particles, a fast jet that slows, then buoyancy, an alpha broken by drifting
  noise, warmer where the lamp reaches. Both puffs end before the seam.
- **Review at 540, never wait on a render.** 225 frames at 1080 with full-resolution flow took
  15 minutes on two cores while the person waited. Half-resolution flow is 4× cheaper and
  indistinguishable after the flow's own blur; re-render only the frames a change touches.
- **Audit motion in phone pixels.** *ECHO CHAMBER* v3 closed perfectly and did not read: at 270 px
  wide the bell's rim moved 6 px, the pan 5, and 98 of 225 frames changed less than an ordinary step.
  Before showing motion, print each part's travel at feed size and the share of near-still frames.
- **When the mechanism caps the motion, free the driven part.** The rope gave the bell 0.57 of the pan's
  travel and the bones jam at ±3°. The rope now only kicks: the bell swings out 12° on a slack rope,
  lands back on it on beats 1.5 and 2.5 (a tug that rocks the pan and the brain), and bounces lower.
  Say what it still cannot do: it swings to one side only.
- **A build needs its reset hidden.** Five strikes at 0.45, 0.60, 0.75, 0.88 and 1.0, the loudest on
  frame 0 (the thumbnail and the first second); the stall sits in the last bar, so the drop back to
  0.45 happens while the bell rings out. Everything that builds takes its level from one table.
- **What must land on the beat is placed, not simulated.** A clapper simulated as a driven pendulum
  struck on the downbeat until anything changed; then it struck three times around 180 and once at 217.
  Written as a function of the bar (thrown back by the kick, on the wall at u = 0, ringing down) it
  strikes once at every loudness.
- **An impact on frame 0 makes the join the biggest step; keep it the size of the other hits.** A 13 %
  dim held to the last frame and released on the flash gave 11.3 against 7 for the other strikes; lifted
  over the last four frames, 7.8 (§8, the light on the bar line).
- **A hit on frame 0 still has to be spread.** The slam (lattice, stream, light) in one frame made the join 1.6×
  the largest step inside; over the last four frames (the lattice gives first, the first spurt comes as the tap
  turns) L1 passes (*FULL DISCLOSURE*).
- **Place sound events by sample, per cycle:** `round(t*SR) + k*n`, not `int((t + k*L)*SR)`, which jitters by
  one sample between cycles. Check cycles 2 and 3 are identical before keeping the middle.
- **The payoff needs a place to land and time to land in.** A release that pours out of sight for under a second
  is a number changing. Give it a visible path (cut the spout short if it ends inside the bowl), a vessel that
  fills, a level that falls in the source, and two bars, not one (*FULL DISCLOSURE* v01 → v02).
- **Show a quantity as a level, not as a size.** A glass that swells 12 px over three seconds reads as nothing; a
  surface line that steps up with each drip, ripples and sloshes reads at phone size.
- **End a pour in spurts.** A taper leaves the bar after the release dead; three shrinking spurts on the beats,
  each with its cause (a wring of the fist), then single drops, keep the eye where the payoff was.
- **Start a whole-frame shake one frame after the hit.** On frame 0 it makes the join the film's biggest step; on
  frame 1 the join is small and the shake is the largest step inside.
- **60 fps finds what the hits hid at 30.** *ECHO CHAMBER* passed L1 at 30 fps with two faults inside the strike
  on frame 0: the cabinet shake at full offset on frame 0 (cos, not sin) and the stall dim released only to 40 %
  by the bar line. At 60 fps every other strike's step halved and the join stood out (7.3 against 5.5). Fixed:
  the shake is zero on frame 0, the dim is gone by the bar line; join 2.6 against 3.8. Also at 60 fps, every
  lookup indexed by a whole frame (a table `X[c%N]`, `u==0`) must become a function or an interpolation.
- **A gate floor in pixels per frame halves at 60 fps.** `loop_gate.py` L4 called a tail frozen below a step
  of 0.3; *FULL DISCLOSURE* at 60 fps moved 0.25 in its last second against 0.28 for the film and failed,
  while the same film at 30 fps passed. The floor is now 0.3 × 30 / fps. Any absolute step threshold must
  scale with the frame rate; ratios to the film's own steps do not need to.
- **Show the sound arrive.** Hairline rings vanished at phone size and faded before they reached the
  ear. 8-16 px with a glow, scaled by the strike; on arrival the canal lights and the eardrum is pushed in.

## 9. The maker's plate

`PROMPTANATOMY.APP` in the machine loops is not a watermark. **Prompt Anatomy is the fictional
manufacturer of every machine in the series**, so the name is part of the apparatus.

- An overlay credit on a cabinet that fills the frame is either under the platform's top tabs or
  under its caption; dim gold at 26 px was unreadable as well.
- A plate reads as stuck on when its metal is brighter and yellower than the scene's. Colour it from
  the scene's own brass in shade, mottle it, grime the rim, light it like the wood beneath, give it
  a tight contact shadow and the picture's own softness (`heart-loop/src/rig.py:credit_plate`).
- Engraved Roman capitals, dark and recessed; two rivets; on a part of the machine, away from what
  moves. Paint it into the plate once, in code, never by generation: the lettering is then identical
  in every frame.
- On iron, not wood (*blackout*): the plate sits on the crossbar between the base's two uprights,
  darker than the brass of the machine, rim grimed; at 185 px of crossbar the letters are about 11 px.
- Say its limits: on a 45 px beam the letters are about 15 px, readable full-screen and not at
  thumbnail size; at 81 % of the height a long caption covers it.

## 10. The title

- **One transparent layer, the same pixels on every frame,** laid over the finished picture with the
  grain on top of it. Never part of the generated frames.
- **Gold on a lit wall disappears.** The atlas title (FIG. I / SELF-MADE / MAN) was first worn gold on
  the brightest patch of the painting, in thin weights, with the wear taking half the paint: "very
  faint". What fixed it without changing the idea: the wall darkened behind it with no visible edge,
  full paint worn only at the edges, a cut edge (dark below right, light above left), the heaviest
  weight for the main word. Dark atlas ink was the alternative.
- **Keep it out from under the apps' top bar,** and measure what passes under it: for every frame,
  the letters' pixels against the alpha of everything that moves
  (`shakespeare-loop/src/title_overlap.py`). The title is the top layer, so nothing covers it; the
  fault is a bowl or a head sliding beneath the letters.
- **A join of exactly 0.0 is a reason to look.** Check frame k against frame N+1-k: a set played forward and back
  closes by undoing itself (*SWEET TOOTH*, lesson 282).
- **Weight needs contact before the seam.** A hit that lands *on* frame 0 is the seam's biggest step; land it a few
  frames before and let the press run through 0 (join 0.46 -> 0.07).
- **An outside review is a list of claims to measure.** Take what the frames confirm, say what they refute.
- **The cover fits the profile grids.** At 1080×1920 the TikTok grid shows y 240-1680 (3:4) and
  Instagram's y 285-1635 (4:5). The film's frame 0, framed for the full 9:16, loses the title and the
  top of the subject there. Make the cover from the film's own code: frame 0 scaled (×0.88 for *ECHO
  CHAMBER*), the subject and the title inside 285-1635, the rows above filled with a part of the set
  (the carved base panel, flipped); mirroring the picture hung an upside-down ear over it.

## Checklist before calling a loop done

1. The kind of loop is written down, and the thing it promises is what gets checked.
2. Every object the film changes is changed back on screen, as an action.
3. The subject's size and position measured at the join, and looked at close-up at phone size.
4. Everything periodic divides the frame count exactly.
5. The music is whole bars, rendered ×3 with the middle kept; no fade longer than 0.3 s into the seam.
6. Frame 0 is the thumbnail, drawn by the film's own code, with no text left over.
7. `loop_gate.py` passes, and `--validate` catches all five planted faults, on this film.
8. ffprobe and loudness on the delivered file; the frame count counted in it.
9. Two or three cold viewers on mute read the join as a continuation, not a jump.
10. From generated stills: the static parts measured against the master, and every claim about the
    motion checked on stills at the quarter points.
11. The title: readable at 270 px wide, clear of the top bar, and nothing moving under its letters in
    any frame.
12. After frames computed in parallel: the count, and that none is older than the last change (a
    killed worker left four stale frames and the gate's verdict flipped). Three workers at 1449 × 2576;
    eight were killed for memory and left 20 of 41 frames.
13. Motion audited at feed size: each part's travel in pixels at 270 wide, and the share of
    near-still frames.
14. The cover: subject and title inside y 285-1635, checked on a 4:5 crop at 216 px wide.

## Where this was learned

[`lessons.md`](https://github.com/DITreneris/animator/blob/main/docs/lessons.md) §252 (*Every Night at Midnight*), §240 (*Office Noir 2*, the raven),
§244 and the v54–v58 entries (*The Offer*, the match cut), lessons 74, 113, 143, 183 and 195
(Hoodyz and *Daddy's Home*), §274 (the tiger-dragon emblem), §275 (*The Heart That Operates
Itself*), §276 (*SELF-MADE MAN*), §277 (*blackout*), §278 (*ECHO CHAMBER*), §279 (*FULL DISCLOSURE*), §280 (*ECHO CHAMBER* at 60 fps), §281 (*FULL DISCLOSURE* final polish), §282 (*SWEET TOOTH*), lesson 271 (*Secret Santa* v6), the "Openings and loops" section at the top, and the gates in [animator `uptimez/src/of_cut.py`](https://github.com/DITreneris/animator/blob/main/uptimez/src/of_cut.py)
and [animator `tools/stage5_pack.py`](https://github.com/DITreneris/animator/blob/main/tools/stage5_pack.py).
