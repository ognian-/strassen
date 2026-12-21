"""Read-only input snapshots."""

import json

from ..campaign30 import ARCHIVE
from ..thirty.common import old as earlier  # noqa: F401


def old(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())
