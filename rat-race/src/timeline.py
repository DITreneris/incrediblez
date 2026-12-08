"""RAT RACE clock: 225 frames at 30 fps (7.5 s). No pictures here: every motion is a function of the frame c, so CI can
check that the loop closes.

The story (grill, 7 Dec): the sleeper drives his own nightmare, the devil only hangs on.
  0.0-2.7 s  RUNAWAY   the runner sprints on his own; the crank is torn round and whips the devil's arm, his body is
                       shaken, his face is panic. Frame 0 is the hit.
  2.7-3.7 s  TIRING    the runner slows.
  3.7-6.5 s  CONTROL   the devil cranks at his own pace again, snarling, pleased.
  6.5-7.5 s  SMILE     the sleeper smiles; the gears in his skull spin up first (LEAD frames ahead), then the belt, then
                       the wheel: the speed rises INTO frame 0, so the join is not a jump.
One axle carries the crank, the gear and the belt pulley, so they share one angle. The gear rolls on the wheel's rim:
SLATS_PER_TURN slats pass per crank turn. The gear closes every third of a turn (120 degree symmetry), the crank and
the arm only on whole turns, the wheel on whole slats."""
import sys
import numpy as np

N = 225; FPS = 30
CALM = 1.0 / 36                # crank turns per frame when the devil drives: one turn in 1.2 s
T_FAST, T_TIRE, T_SMILE = 80.0, 110.0, 196.0
SLATS_PER_TURN = 13            # rim 229 px, 34.7 slats a turn; gear pitch radius 86 px
TURNS = 12                     # crank turns per loop (whole)
LEAD = 8                       # frames the skull's gears run ahead of the wheel
def ss(x): u = np.clip(x, 0, 1); return u * u * (3 - 2 * u)
def runaway(c):
    """1 while the runner drives, 0 while the devil does; rises through the join"""
    c = c % N
    if c >= T_SMILE: return float(0.55 * ss((c - T_SMILE) / (N - T_SMILE)))          # the build-up: reaches 0.55 at the join
    return float((0.55 + 0.45 * ss(c / 6.0)) * (1 - ss((c - T_FAST) / (T_TIRE - T_FAST))))   # the hit carries it to 1 in 6 frames
_cs = np.linspace(0, N, 4501); _r = np.array([runaway(c) for c in _cs])
_FAST = (TURNS - CALM * N) / np.trapezoid(_r, _cs)            # extra turns per frame at full runaway, set so the loop closes
def speed(c): return CALM + _FAST * runaway(c)                # crank turns per frame
_ang = np.concatenate([[0], np.cumsum((CALM + _FAST * (_r[1:] + _r[:-1]) / 2) * np.diff(_cs))])
def crank(c):
    k = np.floor(c / N); return float(np.interp(c - k * N, _cs, _ang)) + k * TURNS      # turns since frame 0
def slats(c): return crank(c) * SLATS_PER_TURN
def skull(c): return crank(c + LEAD) - crank(LEAD)            # the skull's gears: the same motion, LEAD frames early
def check():
    bad = []
    if abs(crank(N) - TURNS) > 1e-6: bad.append('crank does not close: %.6f turns' % crank(N))
    if abs(slats(N) - round(slats(N))) > 1e-6: bad.append('wheel does not close on a whole slat')
    if abs(runaway(N - 1e-6) - runaway(0)) > 1e-3: bad.append('the runaway jumps at the join: %.3f -> %.3f' % (runaway(N - 1e-6), runaway(0)))
    step = [speed(c) for c in range(N)]; j = abs(speed(N - 1) - speed(0)); m = max(abs(step[i + 1] - step[i]) for i in range(N - 1))
    if j > m + 1e-9: bad.append('the join is the biggest change of speed: %.4f against %.4f' % (j, m))
    if max(step) * 360 > 170: bad.append('the crank turns %.0f degrees a frame: it would strobe' % (max(step) * 360))
    return bad
if __name__ == '__main__':
    bad = check()
    for b in bad: print('FAIL', b)
    print('crank %d turns a loop: %.2f turn/s calm, %.2f turn/s runaway (%.0f deg/frame); %d slats a loop'
          % (TURNS, CALM * FPS, max(speed(c) for c in range(N)) * FPS, max(speed(c) for c in range(N)) * 360, round(slats(N))))
    sys.exit(1 if bad else 0)
