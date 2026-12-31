"""Exact binary minimization at sizes nine and ten on the 429-state instrument."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._binprices import Instrument
from .pairfloor import costs, prepare, search

REQUIRES = ("pairfloor",)


def run(times, inputs):
    B = Instrument(7)
    sp, start, bits = prepare(B)
    assert start == 7 and len(sp) == 61
    with TemporaryDirectory() as d:
        exe = Path(d) / "ten"
        cpp = Path(__file__).with_name("_fastten.cpp")
        check_output(["g++", "-std=c++20", "-O3", "-o", str(exe), str(cpp)])
        small, runs = search(exe, len(sp), bits, 9)
        assert not runs
        big, runs = search(exe, len(sp), bits, 10)
        values = costs(B, runs, sp)
        assert any(not row[-1] for row in values)
        return {"sizes": [9, 10], "visits": [small, big], "solutions": values}
