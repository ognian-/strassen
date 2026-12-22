"""Re-pivot signed exceptions in every pair of kernel coordinates."""

from itertools import combinations
from ..thirtytwo.rays import kernel, extra, f, project
from .common import get


def run(times, inputs):
    panel = get("net", inputs)
    seeds = get("net")["supports"]
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    out = []
    for i, signs, n, t, open_ in panel["records"]:
        if not open_:
            continue
        bank = f.bank() + extra([(a, b, s) for (a, b, _), s in zip(seeds[i], signs)])
        resolved = []
        for cut, v in open_:
            rows = [r for j, r in enumerate(bank) if j not in cut]
            for a, b in combinations(range(21), 2):
                k, q = kernel(rows + [[int(t == j) for t in range(21)] for j in (a, b)])
                if not q:
                    continue
                d = sum(bool(x) for x in q)
                if (
                    d in (1, 2)
                    and all(
                        z > 0 and x == y for (x, y), z in zip(f.x.f.MONOMIALS, q) if z
                    )
                    and v == [21 - (3 - d) ** 2] * 3
                ):
                    resolved.append([cut, q, project(q, planes)])
                    break
            else:
                resolved.append([cut, None])
        out.append([i, signs, resolved])
    return out
