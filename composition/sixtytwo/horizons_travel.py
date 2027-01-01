"""A fourth crossing with and without a signed mark."""

from itertools import product

import numpy as np

from ..sixtyone import horizons_polygon as P
from ..sixtyone import horizons_sections as C
from ._write import emit


def travel():
    out = []
    for mark in ("blind", False):
        V = P.panels(7, mark)
        A = np.stack([V[0, j] for j in range(32)])
        for half in [True, False] if mark else [True]:
            q = P.tour(7, bool(mark) if half else "blind", A[:, :720] if half else A, 4)
            count = len(q["trials"])
            saves = []
            for w, trials in q.pop("trials"):
                x, y = [z["columns"] if z else 1000 for _, z in trials]
                if x > y:
                    saves.append([w, x, y])
                for cap, (row, z) in enumerate(trials, 2):
                    if (
                        z
                        and z["columns"] == q["best"][cap][0]
                        and w == q["best"][cap][1]
                    ):
                        q[f"orders{cap}"] = z["orders"]
            q.update(routes=count, gains=saves)
            out.append(q)
    return out


def run():
    return {
        "trips": travel(),
        "third": {
            t: [P.midstream(i, j, t) for i, j in product((False, True), repeat=2)]
            for t in ("first", "last")
        },
        "controls": C.run()["paths"],
    }


if __name__ == "__main__":
    emit(run)
