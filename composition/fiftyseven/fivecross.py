"""Can four pairs meet the zero level in a lone balanced pair test?"""

from ..fortyseven.common import get
from .fourcells import extend, orbit

REQUIRES = ("triples", "tripletests")


def run(times, inputs):
    assert not get("triples", inputs)["extensions"][0]["compatible"]
    group = []
    counts = []
    active = set()
    for r in get("tripletests", inputs):
        v = r["generic"]
        p = r["points"]
        if not (v or p):
            continue
        assert r["kind"] == "zero"

        def zero(x, r=r):
            return ((x & 3) in (0, 3)) == (r["s"] == "0")

        k = sum(zero(a) + zero(b) for a, b in r["A"])
        assert all(not (zero(a) and zero(b)) for a, b in r["A"])
        counts.append([r["A"], k, len(v), len(p)])
        assert k != 1
        if k == 3:
            assert not v
            L = [(Y, None, None) for x, t in p for Y in t]
            group.append({"pairs": r["A"], "next": L})
            active.update((tuple(map(tuple, r["A"])), tuple(Y)) for Y, _, _ in L)
    L = orbit(group)
    T = sorted({(X, Y) for A, Y in active for X in extend(A, Y, L)})
    return {"types": counts, "lifts": len(L), "four": T}
