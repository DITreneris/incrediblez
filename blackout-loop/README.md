# BLACKOUT

A 7.5 s seamless loop (1080×1920, 30 fps, 225 frames, five bars of 3/4 at 120 BPM) from the
"blackout" set of 16 generated stills: a brain and an eye on an iron-and-brass machine, a lamp, a
shutter paddle, a flywheel and its arm, in the anatomical-machine series.

**What it does:** the wheel turns once; its arm swings a brass cap over the eye; something behind the eye pushes
against it; the cap lifts and the light comes back. The file starts at 1.6 s of the picture clock (below), so the
cap closes 0.8 s in and the push lands at 2.4 s.

| time | |
|---|---|
| every bar | a wave runs up the tube from the eye; the brain beats when it arrives |
| 1.9–2.4 s | the arm rises, the cap swings out from behind its leaf and snaps shut on the bar; steam; it bounces; the flame ducks; 2 px shake |
| 2.4–5.2 s | the eye is covered but for a thin crescent of white; the lamp still burns beside it |
| 4.0 s | the push: the eye hits the cap from behind, the cap rattles, the crescent bulges and flashes wet, the brain flinches 3 frames late, 4 px shake; the drone stops dead |
| 5.2–5.9 s | the arm lets go, the cap lifts fast, a warm wave runs out from the lamp |

## How it is built

- The 16 stills plus 7 in-betweens made in Gemini from neighbour pairs (22 keys), each registered
  to IMG_01 (affine ECC, mask off the moving parts). The keys are morphed by DIS flow; the shutter
  zone is never morphed.
- **Rigged in code, not generated:** the shutter (`shutter.py`: a domed brass cap fitted inside the eye's ring, on an
  arm to the hinge, turned about the hinge axis with the old schedule: ease-in snap, bounce, ease-out lift; the paddle
  IMG_01 draws stays edge-on as the fixed leaf it swings from), the spokes (one turn per loop over a
  rebuilt wall and pedestal), the arm (pin on a 24 px circle, rigid rod, sliding strap, knuckle),
  steam, flame flicker. The generated keys drew the tube in two shapes; brain and tube are locked
  to IMG_01 and relit per frame.
- Every periodic thing divides 225: 5 tube waves and brain beats, the flame's 13/29/47 cycles, one
  wheel turn. Steam and the relight end before the seam.
- The maker's plate (PROMPTANATOMY.APP) is painted on the iron crossbar right of the wheel.

## Sound

`src/sound.py`, on the picture's clock, written over three cycles with the middle kept.
**A** machine: ratchet on every beat, brain thud on each wave, the cap's clank and bounce (quieter since v05), the push
(a low body thud, a clank, four fading rattles in the hinge, the brain's late thud, the drone cut dead for 0.45 s), two
hisses, the relight's whoomp, a drone (55.2/82.8/110.4 Hz, whole cycles per 7.5 s) that sinks in
the dark. **B** (posted): A plus a synthesised cello, A → C → F (tremolo in the dark, stopping before the push) →
E → A with the light, tied across the seam. Events are made once and reused in every cycle, or the cycles differ. Look-ahead limiter, about −14 LUFS, true peak −1.3 dBFS after AAC.

## Frame rates

`src/frames.py` runs every stage in memory at any moment of the clock, so the 60 fps cut is 450 rendered frames,
not interpolated ones. At integer moments it matches the 30 fps stages (mean difference 0.5 levels, a few hundred
scattered pixels at most). The shakes step on the 30 fps beat: each offset is held for two frames at 60. The 60 fps files are encoded at
crf 14 with no rate cap: with the 30 fps settings the encoded seam (the last frame against the first, an I-frame)
was 2x the typical step and the gate failed, although the rendered frames join at 0.29 against a median of 0.30.

## Outputs (build/, not in the repo)

`blackout_1080_cello.mp4` (post this on TikTok, Reels, Shorts), `_x3` (22.5 s) for elsewhere,
`blackout_1080.mp4` / `_x3` without the cello, and the same four at 60 fps (`_60fps`). `blackout_cover.png` is the
push (4.03 s on the picture clock), with the film's grain.

## Lessons

- **A generated part that changes shape between keys must be locked to one drawing.** The tube
  straightened in keys 04–07 and doubled under the locked brain; at 2.3 s it snapped back.
- **Rig what the generator cannot keep rigid.** Morphing the paddle ghosted it; stepping it read as
  5 positions a second; the hinge rig is smooth and lands on the beat.
- **A linkage must be kinematically possible before it is drawn.** The generated crank pin could not
  drive a rod that short; a 24 px eccentric circle could.
- **Render review cuts at 540 and never block on a render.** 1080 with full-resolution flow took
  15 min; half-resolution flow and only the changed frames took 1–5.
- **Saturation for loudness clips after AAC** (+1.7 dBFS true peak from a −1.5 dBFS WAV). A
  look-ahead limiter held −1.3 dBFS.
- **Gate:** `tools/loop_gate.py --bpm 120 --beats 3 --bars 5 --subject 250,520,900,1100` PASS on the
  cello cut; `--validate` caught 5 of 5 planted faults.
- **Limits:** the small disc sways rather than spins about its centre; faint streaks remain behind
  the spokes; the plate's letters (about 11 px) read full screen, not at thumbnail size.
- **v05 review (2 Dec): the shutter did not do the loop's one job.** While "shut" the old paddle left the pupil in
  plain view. It hinges on its right edge, so stretching it only covered the right side of the eye. Fixed by a new
  part (a cap on an arm) and by keeping the original paddle as the fixed leaf. Check the story beat on a still before
  polishing anything else.
- **A held stretch needs a counter-beat.** The 2.8 s dark was the calmest part of the loop (0.60 against 0.77). The
  push at 4.0 s is now the biggest event (8.0 against a median of 0.58); the snap is 5.9, the relight 3.0.
- **Start at a still moment near the hook.** The file starts at 1.6 s, with the arm at rest just before it rises.
