"""Independent SAT enumerations before and after the same live-bit error."""

from copy import deepcopy

from ..fiftythree.editsets import border
from ..fortyseven.common import get


def run(times, inputs):
    panel = get("armchoices", inputs)
    out = []
    for i, where, bills in [
        (8, [4, 90, 8], [1011, 1012, 1013, 1014]),
        (16, [16, 96, 7], [1011, 1013, 1014, 1016]),
    ]:
        e = panel["addresses"].index(where)
        I, R = panel["sources"][i]
        G = deepcopy(I)
        for t, V, Y in G:
            if t == where[0]:
                if where[1:] in Y:
                    Y.remove(where[1:])
                else:
                    Y.append(where[1:])
        for b in bills:
            z = border((G, b))
            names = next(r[2] for r in R if r[0] == e)
            L = panel["families"][panel["ladders"][names][b - 1010]]
            needs = {
                tuple(tuple(panel["addresses"][u]) for u in panel["masks"][k])
                for k in L
            }
            assert needs == {tuple(w) for w, j, K, M in z}
            out.append([i, where, b, len(z), min(len(w) for w, j, K, M in z), z[0]])
    return out
