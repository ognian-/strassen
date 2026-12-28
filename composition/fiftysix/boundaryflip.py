"""Reissue LV boundaries with one changed bit, checking the entire named support."""

from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

from ..fiftyfour import centroid
from ..fortyseven.common import past


def run(times, inputs):
    old = past(55, "boundarydraws")
    seen = {tuple(z["words"]) for z in old}
    results = []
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
        for z in old:
            w = z["words"][:]
            w[0] = str(3 - int(w[0][0])) + w[0][1:]
            assert tuple(w) not in seen
            seen.add(tuple(w))
            t = centroid.process(exe, ["flip" + z["key"], w, z["start"]], times)
            assert abs(t["stats"]["price"] - z["stats"]["price"]) <= 1
            results.append(t)
    return results
