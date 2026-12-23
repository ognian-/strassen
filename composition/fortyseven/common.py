"""Archived inputs and current records."""

import json

from ..campaign46 import ARCHIVE


def get(name, directory=ARCHIVE):
    return json.loads((directory / (name + ".json")).read_text())


def past(n, name):
    return get(name, ARCHIVE.parent / f"campaign{n}")
