"""Frozen campaign input."""

import json

from ..campaign28 import ARCHIVE


def old(panel):
    return json.loads((ARCHIVE / (panel + ".json")).read_text())
