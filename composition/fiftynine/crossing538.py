"""Exhaust both sides of the physical word through the last cheaper length."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .tariff538 import setup

REQUIRES = ("serial", "tariff538")


def run(times, inputs):
    old = json.loads((inputs / "tariff538.json").read_text())
    with TemporaryDirectory() as td:
        folder = Path(td)
        receipt, tmp, check = setup(folder)
        assert receipt == json.loads((inputs / "serial.json").read_text())
        arcs = folder / "timed"
        assert check("datedcut", 64, tmp, arcs) == old["timed64"]
        reports = {}
        for depth, theta in ((60, 43), (64, 35)):
            log = check("crossing538", depth, arcs, theta, 3, 120000000)
            sides = [v for v in log if v[0] == "side"]
            assert len(sides) == 2
            assert all(row[1:4] == [i, 0, 0] for i, row in enumerate(sides))
            reports[str(depth)] = [theta, log]
        return reports
