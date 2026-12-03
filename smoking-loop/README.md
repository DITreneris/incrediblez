# LAST ONE.

A 7.5 s seamless loop (1080×1920, 30 and 60 fps, 3/4 at 120 BPM, five bars) from the
16 generated "smoking" frames: a moustached man with a cigarette, his brain on a beam,
a rod down to bellows lungs in a chest cabinet. The man thinks this is his last one; the
machine has already decided otherwise.

## Build

One master (`smoking_01`), every motion a function of one clock (`src/timeline.py`).
`smoking_09` gives the ember's colour; Gemini video 4 (the same picture at 1.5×) gives
the cigarette tip's thin wisp only. Everything else is drawn in code.

The chain, in order:
1. The crank on the beam snaps over (the relapse).
2. The beam tips, the brain rises, and the rod slides up through a bearing at the collar.
   Two clamped collars and a glint ride along with it.
3. The fork lifts and the bellows open (68 px). The opening travels down the folds, and
   the middle folds swell.
4. The ember flares and the cheek draws in. The eyes half close: the reward.
5. The brain squeezes twice; each squeeze sends a ball of smoke out of the cavity. The
   second comes with a mechanical cough.
6. The eyes snap to the viewer, the lid lifts a frame later, and he holds.
7. A fast exhale (0.8 s): the bellows squeeze 24 px past rest, and a jet from the lips
   brakes, clouds and rises away.
8. Withdrawal: three shallow breaths. The eye drifts down to the ember, the brow tenses,
   and the crank winds itself back until it snaps again.

The camera breathes with the bellows, scaled about the brain: 100 % squeezed, 105 % full,
so the head and the gap under the title hold still. The title "LAST ONE." sits at the top. The picture is moved down 60 px and the wall is
continued above it. The maker's plate PROMPTANATOMY.APP sits on the cabinet's crown rail.

## Sound

Close sound plus an upright-bass jazz waltz (Fm | Fm | B♭m | C7 | C7). The bass chokes on
the cough and stays silent through the caught glance, then comes back with the exhale.
The mix measures −14.9 LUFS and −2.9 dBTP after AAC.

## Gate

`loop_gate.py` flags L2/L4/L5 on the 30 fps cut. I checked each directly:
- L5: the wrap step equals the continuous signal's own step (ember crackle).
- L2: the join falls mid-drag, so the moving area differs.
- L4: the last second is the crank and the breathing, not a still card.

At 60 fps the frames join at 0.377 against 0.365–0.381 for their neighbours. The gate's L1
fail is in the encoded file only.

`./build.sh` rebuilds everything. The cover is `last_one_cover.png` (frame 57: caught,
smoke over the head).
