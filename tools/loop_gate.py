#!/usr/bin/env python3
"""Loop gate: the seam checks from docs/rules-loops.md, run on a finished file.

A rule is a gate (docs/rules-hands-and-phones.md "A rule is a gate"): every check here
fails on a planted fault, and `--validate` proves it on the film you point it at.

    python3 tools/loop_gate.py FILM.mp4 --bpm 120 --beats 3 --bars 5
    python3 tools/loop_gate.py FILM.mp4 --subject 180,470,900,1500    # the box the eye follows
    python3 tools/loop_gate.py FILM.mp4 --validate                    # plant faults, prove the gate bites

Checks
  L1 seam step      dist(last, frame 0) against the worst step inside the film.
                    The metric is 266x266 mean |diff| (same idea as animator's bridge.dist).
  L2 subject        inside --subject (or the auto box of everything that moves): the moving
                    figure's height, width and centroid at the seam. Hard fail only with
                    --subject (seamless one-set films must pass it). Missing figure with
                    --subject fails closed. Whole-frame difference hides what the eye follows.
  L3 frame 0        not a flash, not blank: frame 0 is the thumbnail (lessons.md, First Search v38).
  L4 tail           the last second still moves, or is frame 0's own hold. Catches an appended
                    card or bumper.
  L5 sound          sample continuity at the wrap, the last 0.3 s not faded (against the film, and against
                    both the second before it and the start)
                    (lessons.md 113), and the length a whole number of bars when --bpm is given.
  L6 file           reports size and fps; fails on exact frame count, BT.709 tags,
                    true peak <= -1 dBTP, and loudness about -14 to -16 LUFS
                    (allowed -16.5 to -13.5). Audit the file, not only the picture.

Exit 0 if every gate passes, 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

import cv2
import numpy as np


def frame_rate(rate) -> float:
    """ffprobe prints r_frame_rate as a fraction. Split it; do not eval it."""
    text = str(rate)
    if "/" in text:
        num, den = text.split("/", 1)
        return float(num) / float(den)
    return float(text)

SMALL = 266  # the repo's seam metric works on 266x266


# --------------------------------------------------------------------------- io

def probe(path: str) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
         "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames,"
                          "color_space,color_primaries,color_transfer",
         "-show_entries", "format=duration", "-of", "json", path],
        capture_output=True, text=True, check=True).stdout
    info = json.loads(out)
    st = info["streams"][0]
    st["duration"] = float(info["format"]["duration"])
    return st


def frames(path: str, small: bool = True):
    """Every frame, as float32 RGB. small=True -> 266x266 for the seam metric."""
    cap = cv2.VideoCapture(path)
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
        if small:
            f = cv2.resize(f, (SMALL, SMALL), interpolation=cv2.INTER_AREA)
        out.append(f.astype(np.float32))
    cap.release()
    return out


def audio(path: str, sr: int = 48000):
    """The sound as float32 (n, ch) in -1..1, or None if the file has no audio."""
    try:
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", path, "-map", "a:0", "-f", "s16le",
             "-ac", "2", "-ar", str(sr), "-"],
            capture_output=True, check=True).stdout
    except subprocess.CalledProcessError:
        return None
    if not raw:
        return None
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768.0


def loudness(path: str):
    """(LUFS, true peak dBTP) from ffmpeg's ebur128, or (None, None)."""
    r = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    tail = r[-2500:]
    lufs = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", tail)
    peak = re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS", tail)
    return (float(lufs[-1]) if lufs else None, float(peak[-1]) if peak else None)


# ---------------------------------------------------------------------- metrics

def dist(a, b) -> float:
    """Seam metric on frames already at 266x266 (mean absolute difference)."""
    return float(np.abs(a - b).mean())


def subject_box(fs, box=None):
    """The box the eye follows. Given -> use it (full-frame coords, scaled to 266).
    Not given -> the bounding box of everything that moves across the film."""
    h, w = fs[0].shape[:2]
    if box is not None:
        x0, y0, x1, y1, fw, fh = box
        sx, sy = w / float(fw), h / float(fh)
        return (max(0, int(x0 * sx)), max(0, int(y0 * sy)),
                min(w, int(x1 * sx)), min(h, int(y1 * sy)))
    mx = np.zeros((h, w), np.float32)
    for i in range(0, len(fs) - 1, max(1, len(fs) // 40)):
        mx = np.maximum(mx, np.abs(fs[i + 1] - fs[i]).max(axis=2))
    m = mx > 18
    if m.sum() < 50:
        return (0, 0, w, h)
    ys, xs = np.where(m)
    pad = 6
    return (max(0, xs.min() - pad), max(0, ys.min() - pad),
            min(w, xs.max() + pad), min(h, ys.max() + pad))


def figure(f, plate, bx):
    """Inside the box: the moving figure's height, width and centroid, against a
    median plate of the film. S252: normalise by two measures, not by height alone."""
    x0, y0, x1, y1 = bx
    d = np.abs(f[y0:y1, x0:x1] - plate[y0:y1, x0:x1]).max(axis=2)
    m = d > 22
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    if m.sum() < 25:
        return None
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    k = 1 + int(np.argmax(stats[1:, 4]))
    x, y, w, h, _ = stats[k]
    return dict(h=float(h), w=float(w), cx=float(cent[k][0]) + x0, cy=float(cent[k][1]) + y0)


# ------------------------------------------------------------------------ gates

def run(path: str, bpm=None, beats=3, bars=None, box=None, quiet=False) -> dict:
    res: dict = {"file": os.path.basename(path)}
    fails: list[str] = []
    p = probe(path)
    fps = frame_rate(p["r_frame_rate"])
    fs = frames(path)
    n = len(fs)
    if n < 4:
        return {"file": path, "fails": ["the file has fewer than 4 frames"]}

    # L1 seam step -----------------------------------------------------------
    steps = [dist(fs[i], fs[i + 1]) for i in range(n - 1)]
    seam = dist(fs[-1], fs[0])
    med, mx = float(np.median(steps)), float(np.max(steps))
    # the reference is the film's own busy motion, not its median: a film with held frames
    # has a median of 0 and every join would look like a jump against it.
    ref = max(float(np.percentile(steps, 80)), med, 1e-6)
    res["L1_seam"] = dict(seam=round(seam, 2), median_step=round(med, 2),
                          p80_step=round(ref, 2), max_step=round(mx, 2),
                          ratio_to_p80=round(seam / ref, 2))
    # Grain on a held film makes the worst step a fraction of a level. A join has to clear
    # that, and then it fails as soon as it is larger than every interior cut. Twice the
    # busy step was a second hurdle, and on a smooth film it hid a join that was already
    # the biggest cut.
    tol = max(0.15, 0.02 * ref)
    if seam > mx + tol:
        fails.append("L1 seam: the join (%.1f) is a bigger step than any cut in the film "
                     "(p80 %.1f, worst %.1f)" % (seam, ref, mx))

    # L2 the subject at the seam --------------------------------------------
    bx = subject_box(fs, box if box is None else (*box, *(_full(path))))
    plate = np.median(np.stack(fs[:: max(1, n // 13)]), 0)
    a, b = figure(fs[0], plate, bx), figure(fs[-1], plate, bx)
    res["L2_subject"] = dict(box=bx, frame0=a, last=b)
    # Only a box you gave can fail size/jump: on a film with cuts the auto box is the whole
    # frame and "the figure" is a different thing in every shot. Pass --subject for a one-set
    # seamless loop. With --subject, a missing figure fails closed (no silent pass).
    hard = box is not None
    res["L2_subject"]["mode"] = "gate (--subject given)" if hard else "advisory (auto box)"
    if hard and (a is None or b is None):
        fails.append("L2 subject: no moving figure found in --subject at %s"
                     % ("frame 0" if a is None else "the last frame"))
    elif a and b:
        rh, rw = b["h"] / max(a["h"], 1), b["w"] / max(a["w"], 1)
        shift = float(np.hypot(b["cx"] - a["cx"], b["cy"] - a["cy"]))
        res["L2_subject"].update(h_ratio=round(rh, 3), w_ratio=round(rw, 3),
                                 centroid_px=round(shift, 1))
        msgs = []
        if not (0.96 <= rh <= 1.04 and 0.96 <= rw <= 1.04):
            msgs.append("L2 subject: it changes size across the join (height x%.2f, width x%.2f) "
                        "- the eye follows the figure, not the frame" % (rh, rw))
        if shift > 0.06 * (bx[2] - bx[0]):
            msgs.append("L2 subject: it jumps %.0f px (of a %d px box) across the join"
                        % (shift, bx[2] - bx[0]))
        (fails if hard else res["L2_subject"].setdefault("notes", [])).extend(msgs)

    # L3 frame 0 -------------------------------------------------------------
    lum = [float(f.mean()) for f in fs]
    std = [float(f.std()) for f in fs]
    smed = float(np.median(std))
    step01 = dist(fs[0], fs[1])
    res["L3_frame0"] = dict(mean=round(lum[0], 1), film_median=round(float(np.median(lum)), 1),
                            detail=round(std[0], 1), film_detail=round(smed, 1),
                            step_to_frame1=round(step01, 2))
    if std[0] < 0.4 * smed:
        fails.append("L3 frame 0: it is flat - a flash or a near-empty frame (detail %.0f against "
                     "the film's %.0f). Frame 0 is the thumbnail" % (std[0], smed))
    elif step01 > mx + max(0.15, 0.02 * ref):
        fails.append("L3 frame 0: it is nothing like frame 1 (step %.1f, worst cut %.1f) - a card "
                     "or a flash sits in front of the film" % (step01, mx))

    # L4 the tail ------------------------------------------------------------
    k = max(2, int(round(fps)))
    tail = float(np.mean(steps[-k:]))
    mot = float(np.mean(steps))
    res["L4_tail"] = dict(last_second_motion=round(tail, 2), film_mean_motion=round(mot, 2),
                          tail_is_frame0=round(seam, 2))
    # frozen = the last second barely changes at all, or far less than the film's own motion;
    # a tail that IS frame 0's hold (a small seam) is a loop, not a card.
    head = float(np.mean(steps[:k]))
    # A frozen tail is excused only as a hold-loop: the film also OPENS on that hold. A moving
    # film with a freeze stuck on its end is a card even when the frozen frame matches frame 0
    # (a seamless loop's last frame always does - that excuse let a planted freeze through).
    # 0.3 is a step at 30 fps: at 60 fps every step is half as big, so the floor scales with the
    # frame rate (FULL DISCLOSURE at 60 fps: a moving tail, 0.25 against the film's 0.28, failed).
    floor = 0.3 * 30.0 / max(fps, 1.0)
    hold_loop = seam <= 2.0 * ref and (head < floor or head < 0.15 * mot)
    if (tail < floor or tail < 0.15 * mot) and not hold_loop:
        fails.append("L4 tail: the last second is frozen (%.2f against the film's %.2f) and is not "
                     "frame 0's own hold - a closing card costs the retention tail" % (tail, mot))

    # L5 the sound -----------------------------------------------------------
    au = audio(path)
    if au is None:
        res["L5_sound"] = "no audio stream"
    else:
        sr = 48000
        # AAC pads its last packet (448 samples of silence on a 7.5 s loop). A player stops with
        # the picture, so measure the wrap where the film ends, not where the padding ends.
        au = au[:max(2, min(len(au), int(round(n / fps * sr))))]
        wrap = float(np.abs(au[0] - au[-1]).max())
        t = int(0.3 * sr)
        rms_tail = float(np.sqrt((au[-t:] ** 2).mean()) + 1e-12)
        rms_all = float(np.sqrt((au ** 2).mean()) + 1e-12)
        db = 20 * np.log10(rms_tail / rms_all)
        # A fade is a drop against both neighbours: the second before it and the sound right after the
        # seam. Against the whole film alone it walked through on Cold Call, whose loudest stretch is
        # the launch into the seam (a faded tail still sat -16 dB under the film average).
        rms_before = float(np.sqrt((au[-int(1.0 * sr):-int(0.7 * sr)] ** 2).mean()) + 1e-12)
        rms_head = float(np.sqrt((au[:t] ** 2).mean()) + 1e-12)
        db_b, db_h = 20 * np.log10(rms_tail / rms_before), 20 * np.log10(rms_tail / rms_head)
        res["L5_sound"] = dict(wrap_step=round(wrap, 4), tail_vs_film_db=round(db, 1),
                               tail_vs_before_db=round(db_b, 1), tail_vs_head_db=round(db_h, 1))
        if wrap > 0.08:
            fails.append("L5 sound: a click at the wrap (sample step %.3f)" % wrap)
        if db < -18:
            fails.append("L5 sound: the last 0.3 s is %.0f dB under the film - a fade into the seam "
                         "reads as the end of the film" % db)
        elif db_b < -10 and db_h < -10:
            fails.append("L5 sound: the last 0.3 s drops %.0f dB against the second before it and %.0f dB "
                         "against the start - a fade into the seam" % (db_b, db_h))
        if bpm:
            bar = 60.0 / bpm * beats
            got = n / fps
            want = (bars or round(got / bar)) * bar
            res["L5_sound"]["bars"] = dict(bar_s=round(bar, 3), length_s=round(got, 3),
                                           whole_bars_s=round(want, 3))
            if abs(got - want) > 1.5 / fps:
                fails.append("L5 sound: %.3f s is not a whole number of bars (%.3f s would be)"
                             % (got, want))

    # L6 the file ------------------------------------------------------------
    lufs, peak = loudness(path)
    res["L6_file"] = dict(size="%sx%s" % (p["width"], p["height"]), fps=p["r_frame_rate"],
                          frames=n, declared=int(p.get("nb_read_frames") or n),
                          colour=[p.get("color_space"), p.get("color_primaries"),
                                  p.get("color_transfer")],
                          lufs=lufs, peak_dbfs=peak)
    if abs(n - float(p.get("nb_read_frames") or n)) > 1:
        fails.append("L6 file: %d frames decoded, %s declared - the last frames are the join"
                     % (n, p.get("nb_read_frames")))
    if [p.get("color_space"), p.get("color_primaries"), p.get("color_transfer")] != ["bt709"] * 3:
        fails.append("L6 file: the colour tags are not BT.709 (%s)"
                     % [p.get("color_space"), p.get("color_primaries"), p.get("color_transfer")])
    if au is not None and peak is not None and peak > -1.0:
        fails.append("L6 file: true peak %.1f dBFS is above -1" % peak)
    if au is not None and lufs is not None and not (-16.5 <= lufs <= -13.5):
        fails.append("L6 file: %.1f LUFS is outside -16.5 to -13.5 (target -14 to -16)" % lufs)

    res["fails"] = fails
    if not quiet:
        for g in ("L1_seam", "L2_subject", "L3_frame0", "L4_tail", "L5_sound", "L6_file"):
            print("%-11s %s" % (g, res[g]))
        for f in fails:
            print("FAIL", f)
        print("LOOP GATE:", "PASS" if not fails else "FAIL")
    return res


def _full(path):
    p = probe(path)
    return int(p["width"]), int(p["height"])


# --------------------------------------------------------------------- validate

FAULTS = {
    "frozen card appended": (
        ["-vf", "tpad=stop_mode=clone:stop_duration=1.5", "-af", "apad=pad_dur=1.5"], "L4"),
    "flash at frame 0": (
        ["-vf", "drawbox=x=0:y=0:w=iw:h=ih:color=white:t=fill:enable='eq(n,0)'", "-c:a", "copy"], "L3"),
    "a jump at the seam": (
        ["-vf", "drawbox=x=iw/4:y=ih/3:w=iw/2:h=ih/3:color=black:t=fill:"
                "enable='gte(n,{last})'", "-c:a", "copy"], "L1"),
    "a fade into the seam": (
        ["-af", "afade=t=out:st={fo}:d=1.0", "-c:v", "copy"], "L5"),
    "untagged colour": (
        ["-c", "copy", "-bsf:v", "h264_metadata=colour_primaries=2:transfer_characteristics=2:"
                                 "matrix_coefficients=2"], "L6"),
}


def validate(path: str, bpm=None, beats=3, bars=None, box=None) -> int:
    base = run(path, bpm, beats, bars, box, quiet=True)
    print("the film itself: %s" % ("PASS" if not base["fails"] else "FAIL %s" % base["fails"]))
    p = probe(path)
    fps = frame_rate(p["r_frame_rate"])
    # Prefer decoded length: nb_read_frames is sometimes missing and 0 breaks plant timing.
    n = len(frames(path))
    if n < 4:
        n = int(p.get("nb_read_frames") or 0)
    bad = 0
    with tempfile.TemporaryDirectory() as td:
        for name, (args, want) in FAULTS.items():
            out = os.path.join(td, re.sub(r"\W+", "_", name) + ".mp4")
            a = [x.format(last=max(0, n - 2), fo=max(0.0, n / fps - 1.0)) for x in args]
            cmd = ["ffmpeg", "-y", "-v", "error", "-i", path] + a
            # The untagged-colour fault is a bitstream filter. Restamping BT.709 here
            # puts the tags back on the file the fault was built to strip.
            if want != "L6":
                cmd += ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
            if "-c:v" not in a and "-c" not in a:
                cmd += ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p"]
            cmd += [out]
            if subprocess.run(cmd, capture_output=True).returncode or not os.path.exists(out):
                # A plant that never builds cannot prove the gate bites — count as failure.
                print("%-22s SKIPPED (ffmpeg could not build it) - counts as FAIL" % name)
                bad += 1
                continue
            r = run(out, bpm, beats, bars, box, quiet=True)
            caught = [f for f in r["fails"] if f.startswith(want)]
            print("%-22s %s" % (name, "caught by %s" % want if caught
                                else "CAUGHT BY NOTHING (%s expected)" % want))
            if not caught:
                bad += 1
    print("VALIDATE:", "PASS" if not bad else "FAIL (%d faults walked through or skipped)" % bad)
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("--bpm", type=float, help="check the length against whole bars")
    ap.add_argument("--beats", type=int, default=3, help="beats per bar (default 3, a waltz)")
    ap.add_argument("--bars", type=int, help="how many bars the loop should be")
    ap.add_argument("--subject", help="x0,y0,x1,y1 in full-frame pixels: the box the eye follows")
    ap.add_argument("--json", help="write the report here")
    ap.add_argument("--validate", action="store_true", help="plant faults and prove each is caught")
    a = ap.parse_args()
    box = tuple(int(v) for v in a.subject.split(",")) if a.subject else None
    if a.validate:
        return validate(a.film, a.bpm, a.beats, a.bars, box)
    r = run(a.film, a.bpm, a.beats, a.bars, box)
    if a.json:
        with open(a.json, "w") as out:
            json.dump(r, out, indent=1)
    return 1 if r["fails"] else 0


if __name__ == "__main__":
    sys.exit(main())
