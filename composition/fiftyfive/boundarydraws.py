"""New labeled binary boundaries and their complete physical optimum sets."""

import csv
from pathlib import Path
from random import Random
from subprocess import check_call
from tempfile import TemporaryDirectory

from ..fiftyfour import _larch as u
from ..fiftyfour import _trees as tr
from ..fiftyfour import centroid
from ..fortyseven.common import past


def new():
    for width in (6, 8, 10):
        for j in range(4):
            seed = 5500000 + 100 * width + j
            rng = Random(seed)
            words = [
                "".join("12"[rng.randrange(2)] for _ in range(width)) for _ in range(11)
            ]
            yield [f"new-{width}-{j}", words, tr.name(tr.draw(10, seed))]


def run(times, inputs):
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "draw"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                Path(centroid.__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ]
        )
        rows = [centroid.process(exe, z, times) for z in new()]
    historical = past(54, "centroid")
    control = u.heldout(historical + rows)
    assert control == past(54, "filtering")["check"]
    seeds = {str(5500000 + 100 * w + i) for w in (6, 8, 10) for i in range(4)}
    for k in control["records"]:
        with (u.roots()[1] / k).open() as stream:
            assert not seeds & {
                r["source"] for r in csv.DictReader(stream, delimiter="\t")
            }
    return rows
