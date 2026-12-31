"""Price locally and globally fitted scripts against the already archived B receipt."""

import argparse
import json
import subprocess
from pathlib import Path

from ..fiftyseven._displaygame import bands, prices
from ..fiftyseven.calibrate import MS, fit, gain
from ..fiftyseven.rightsets import read


def models():
    calibration = read("calibrate", 57)
    runs = read("validation", 57)
    A, B = [runs[q]["old"]["runs"] for q in ("a", "b")]
    assert calibration["envelopes"] == fit(A)
    receipt = prices([(gain(r[1], False),) for r in B])
    old = read("movement_prices", 58)["display"]
    controls = read("paidguards", 59)["display"]
    reference = read("movement", 57)["display"]
    for row, q in zip(
        (z for z in old["prepaid"] if z[0] != "both"), controls, strict=True
    ):
        group, kind, cap, _missed, bar, *_ = row
        assert q[:3] == [group, kind, cap]
        fees = reference["measured_ms"] if cap == 600 else old["ceilings"]
        V = prices(bands(calibration, False, group, kind))
        board = [cap, *bar]
        for j in range(9):
            board.extend((*fees[j], *[2 * d for d in B[j][-2:]]))
            for z in [V, receipt]:
                board.extend(v for masks in z[j] for v in masks)
        yield q, " ".join(str(x) for x in board) + "\n"


def panel(exe, index):
    source, wire = list(models())[index]
    names = [
        "intact",
        "before",
        "prepaid",
        "name0",
        "name1",
        "name2",
        "commit",
        *[f"date{i}" for i in range(9)],
    ]
    raw = subprocess.check_output([exe], input=wire, text=True).splitlines()
    control = source[3]
    policies = {}
    for i, (name, line) in enumerate(zip(names, raw[:-3], strict=True)):
        fit, *v = map(int, line.split())
        model = {
            "fit": fit,
            "local": v[:4],
            "all": v[4:8],
            "solvent": v[8:12],
            "meets": fit <= 5201 * MS,
        }
        if i in (0, 1, 2, 6):
            a, c, t = v[12], v[13], v[14]
            assert c <= a <= t and a >= fit
            best, paid, loss = control[min(i, 3)]
            assert fit == best and v[0] <= paid <= v[1] and v[2] <= loss <= v[3]
            model["common"] = [a, c, t]
            assert (v[4] > source[2] * MS) == (v[15] > fit)
            model["no_reserve"] = v[15]
        elif i >= 7:
            assert fit == source[4][i - 7]
        else:
            assert fit == source[5][0][1][i - 3]
        assert v[9] <= 600 * MS
        for k in (0, 8):
            assert v[4] <= v[k] <= v[k + 1] <= v[5]
            assert v[6] <= v[k + 2] <= v[k + 3] <= v[7]
        policies[name] = model
    assert policies["commit"]["fit"] == policies["prepaid"]["fit"]
    return {
        "fit": source[:3],
        "roots": policies,
        "last": [list(map(int, q.split())) for q in raw[-3:]],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--bin", required=True)
    p.add_argument("--index", required=True, type=int, choices=range(3))
    a = p.parse_args()
    Path(a.out).write_text(
        json.dumps(panel(a.bin, a.index), sort_keys=True, indent=2) + "\n"
    )
