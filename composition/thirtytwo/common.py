"""Read-only input snapshots."""

import json

from ..campaign31 import ARCHIVE
from ..thirtyone.common import earlier, old  # noqa: F401


def prev(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())
