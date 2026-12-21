"""Read-only input snapshots."""

import json

from ..campaign29 import ARCHIVE
from ..twentynine.common import old as earlier  # noqa: F401


def old(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())
