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


def check_self():
    """The floor has to be able to fail. 6 px at feed width is the Echo Chamber miss."""
    fails = []
    _, under = report([("bell", 6.0)], 270)
    if under != ["bell"]:
        fails.append("6 px at 270 wide was accepted")
    _, over = report([("bell", 40.0)], 1080)
    if over:
        fails.append("40 px at 1080 wide was rejected")
    _, feed = report([("bell", 20.0)], 1080)
    if feed != ["bell"]:
        fails.append("20 px at 1080 wide (5 px on a phone) was accepted")
    return fails


def main(argv):
    if len(argv) == 2 and argv[1] == "--self-test":
        return check_self()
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
    result = main(sys.argv)
    if isinstance(result, list):
        for line in result:
            print("FAIL", line)
        print("phone floor")
        sys.exit(1 if result else 0)
    sys.exit(result)
