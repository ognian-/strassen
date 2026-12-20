"""Bounds beyond the two saved layers of Steiner trees."""

from ..twentythree.targets import compile_path
from ..twentyfive.rotations import loads, keys
from .common import get, XXIII


def run(times, inputs):
    result = []
    for f, z in zip(get("rotations", XXIII), get("rotations"), strict=True):
        k = z["k"]
        assert sum(c for a, c in z["profiles"][0]["profiles"]) == z["minimum"]
        checked = []
        for w in z["witnesses"]:
            for graph, r in zip(f["graphs"], w, strict=True):
                _, _, v = compile_path(graph, r)
                assert {f["p"], f["q"], f["z"]} <= v.keys()
                assert len(keys(r)[1]) == len(r)
            checked.append(list(map(keys, w)))
        rows = []
        for key, (bill, index, *_) in z["costs"].items():
            mode, cyc, cap, fee = key.split("/")
            wire = int(mode == "wire")
            cyc, cap, fee = map(int, (cyc, cap, fee))
            d = [r[wire] for r in checked[index]]
            u, v = loads(d, k + (cap or 1), cyc)
            assert fee * (u if cap else v) + sum(len(s) - k for s in d) == bill
            if cap == 1:
                lower = None
            elif not cyc:
                lower = fee * (k + 2 + wire) + 2
            elif not cap:
                lower = min(4, 2 * fee + 2)
            else:
                # k+2 uses every slot. A smaller trimmed ancestral demand
                # has a key outside it. One load on each arc is necessary.
                lower = 4 if wire else 2
            assert lower is None or bill <= lower, (key, k, bill, lower)
            rows.append([key, bill, index, lower])
        result.append(
            dict(face=f["z"], layers=[z["minimum"], sum(z["extra"])], rows=rows)
        )
    assert [sum(t["layers"][j] for t in result) for j in range(2)] == [104040, 21141472]
    return result
