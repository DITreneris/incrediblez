"""Thin re-export of tools/plate_title_lib.py (canonical shared plate).

Existing `import plate_title_lib` call sites keep working without path changes.
"""
import os
import sys

_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from tools.plate_title_lib import *  # noqa: F401,F403
from tools.plate_title_lib import FONT, font, maker_plate, tracked  # noqa: F401
