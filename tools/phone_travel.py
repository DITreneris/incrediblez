"""Travel at the width a phone feed actually shows.

Echo Chamber v3 closed its seam and still did not read: at 270 px wide the
bell's rim moved 6 px. Motion under about 8 px at that width is cut or enlarged
before a 1080 render.
"""
import sys

FEED = 270
FLOOR = 8.0


def at_feed(master_px, master_width, feed=FEED):
    return float(master_px) * feed / float(master_width)


def report(parts, master_width, feed=FEED, floor=FLOOR):
    """parts: (name, travel in master pixels). Returns lines and the names under the floor."""
    lines = []
    small = []
    for name, travel in parts:
        px = at_feed(travel, master_width, feed)
        lines.append("%s  %.1f px at %d wide" % (name, px, feed))
        if px < floor:
            small.append(name)
    return lines, small


def main(argv):
    if len(argv) < 3 or (len(argv) - 2) % 2:
        print("usage: phone_travel.py MASTER_WIDTH NAME PX [NAME PX ...]", file=sys.stderr)
        return 2
    width = float(argv[1])
    parts = []
    args = argv[2:]
    for i in range(0, len(args), 2):
        parts.append((args[i], float(args[i + 1])))
    lines, small = report(parts, width)
    for line in lines:
        print(line)
    if small:
        print("under %.0f px: %s" % (FLOOR, ", ".join(small)))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
