"""Simultaneous changes on measured bins and moving-window recorders."""

from math import comb
from struct import pack
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np

from ..fiftysix import readback
from ..fiftysix._twominor import MASK, residues
from ..fortyseven.common import past
from .closing import compile_solver


def check(exe, Y, d, rows=0, cols=0):
    """Pin initial entrants and final positions of the removed columns."""
    n, m = Y.shape
    header = pack("=iiiiQ", n, m, rows, cols, d & MASK)
    answer = check_output([exe], input=header + Y.astype("=u8").tobytes()).splitlines()
    a, b, c = map(int, answer[-1].split())
    assert a == comb(n - rows, 3 - rows)
    return {
        "size": [n, m],
        "rows": rows,
        "columns": cols,
        "exchanges": a * comb(m - cols, 3 - cols),
        "passed_pairs": b,
        "pass16": c,
        "pass60": [list(map(int, t.split())) for t in answer[:-1]],
    }


def panels():
    records = past(56, "readback")
    for name, d, A, w, V, labels, base, _ in readback.instruments():
        if name in ("open", "frozen"):
            r = past(56, name + "pairs")
            first = min(r["extra"], 65535 - r["extra"])
            used = {min(k, 65535 - k) for k in base}
        else:
            r = past(56, "binpairs")[name]["physical"]
            first = r["append_bin"]
            used = set(base)
        assert r["determinant"] == d and len(used) == len(base)
        second = records[name]["extensions"]["population0"]["address"]
        adds = [int(first), int(second)]
        assert len(set(adds) - used) == 2
        labels = list(map(int, labels))
        entrants = [labels.index(v) for v in adds]
        entrants.extend(i for i, v in enumerate(labels) if v not in used | set(adds))
        assert np.array_equal(V[entrants[0]], w)
        assert len(entrants) == len(V) - len(A)
        index = r["coprime_min"][0]
        drops = [j for j in range(len(A)) if j != index] + [index]
        data = {
            "entrants": adds,
            "drop": [index, int(base[index])],
            "shape": [len(A), len(entrants)],
        }
        yield name, d, A, V[entrants], drops, data


def run(times, inputs):
    result = {}
    with TemporaryDirectory() as loc:
        exe = compile_solver(loc, "_threeexchange")
        for name, d, A, V, drops, record in panels():
            s = perf_counter()
            large = len(A) == 1430
            Y = residues(A, V, d)[:, drops]
            result[name] = {
                "anchors": record,
                "three": check(
                    exe, Y, d, 2 * int(large), int(name in ("open", "frozen"))
                ),
            }
            times[name] = perf_counter() - s
    return result
