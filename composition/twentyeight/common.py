"""Inputs and compiler for the continuation of XXVII."""

import json
from pathlib import Path

from ..campaign23 import ARCHIVE as XXIII
from ..campaign24 import ARCHIVE as XXIV  # noqa: F401
from ..campaign25 import ARCHIVE as XXV  # noqa: F401
from ..campaign26 import ARCHIVE as XXVI  # noqa: F401
from ..campaign27 import ARCHIVE
from ..thirteen.matrix import survey

HERE = Path(__file__).parent


def get(name, folder=ARCHIVE):
    return json.loads((folder / (name + ".json")).read_text())


def batch(name, jobs, times, n=5, path=HERE):
    raw = survey(name, jobs, times, n, path)
    return {
        k: [list(map(int, line.split())) for line in lines] for k, lines in raw.items()
    }


def group(label):
    reps = get("representatives", XXIII)
    return [reps[i] for i in get("ledger")["representatives8"][label]]
