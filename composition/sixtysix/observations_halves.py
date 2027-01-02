"""The non-simple third exterior form on both ninth-exception readings."""

from functools import reduce
from itertools import combinations as choose
from operator import xor

from ..sixtyfive.observations_halves import (
    inspect,
    past,
    signvec,
    swap,
    transfers,
    vertical,
    walsh,
)
from ._write import emit


def run():
    old = past(64, "observations_halves")[0]
    base = old["audit"]["g"]
    planes = vertical(base)
    H = transfers()["labels"]
    occ = {p[0] // 4 for p in planes}
    stock = []
    for q, r in choose([i for i in range(11) if i not in (0, 6, 9)], 2):
        a, b = planes[q][0], planes[r][0]
        t = reduce(xor, (p[0] // 4 for i, p in enumerate(planes) if i not in (q, r, 9)))
        for c in sorted(set(range(16)) - occ):
            e = c ^ (a // 4)
            d = e ^ (b // 4)
            if d in occ:
                continue
            ones = (a ^ b) // 4
            simple = t in (0, e, ones, e ^ ones)
            if any(x[0] == simple for x in stock):
                continue
            g = swap(swap(base, q, 1, c * 4), r, 1, d * 4)
            R = inspect(g)
            P = R["planes"]
            assert {x ^ P[q][0] for x in P[q]} == {x ^ P[r][0] for x in P[r]}
            records = []
            D = []
            for i, j, z, f, s, u in R["readings"]:
                if (i, j) not in [(1, 21), (3, 39)]:
                    continue
                K = signvec(H[i], j, 64)
                F = [0] * 128
                for x, y in zip(g, K + [-x for x in K], strict=True):
                    F[x] = y
                G, A = (
                    [(x + h * y) // 2 for x, y in zip(F[:64], F[64:], strict=True)]
                    for h in (1, -1)
                )
                D.append(A)
                counts = []
                for C in (G, A):
                    W = walsh(C)
                    counts.append(
                        [
                            sum(x != 0 for x in W),
                            sum(x % 8 == 4 for x in W),
                            sum(x % 16 == 8 for x in W),
                        ]
                    )
                assert s == counts[0][0] and u == counts[1][0]
                if not simple:
                    assert s >= 12
                records.append([i, j, counts])
            changed = [i for i, (x, y) in enumerate(zip(*D, strict=True)) if x != y]
            assert len(changed) == 18 and reduce(xor, changed)
            assert any(z[1][1] and z[1][0] >= 34 for _, _, z in records) or simple
            stock.append([simple, q, r, t, e, ones, changed, records, R])
    return stock


if __name__ == "__main__":
    emit(run)
