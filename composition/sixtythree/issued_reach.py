"""Literal full complements after thirteen purchases in the fixed 392 problem."""

from itertools import combinations, pairwise

from ..sixty.glue import rank
from ..sixtytwo.issued_hints import choices, priced
from ..sixtytwo.issued_pairs import complete, read, signature, xors
from ._write import emit
from .issued_four import Four


def run():
    s = Four()
    G, D, z = s.env
    old = read("issued_twelve", 61)["prefix"]
    proposals = read("issued_four", 63)["survivors"]
    near = {
        (i, j): choices(G, D, z, i, j, 10)
        for i, j in combinations(range(15), 2)
        if i in G[j]
    }
    checks = []
    good = []
    for h, w in proposals:
        U = s.R + [signature(w, D)]
        R = {p: [v & (z[p[0]] | z[p[1]]) for v in U] for p in near}
        S = []
        for p in sorted(near, key=lambda p, R=R: (rank(R[p]), p)):
            W = priced(R[p], 14, near[p], 28)
            if not W:
                checks.append([h, *p, rank(R[p])])
                break
            S.append([*p, W])
        else:
            good.append([h, w, S])
    if not good:
        return {"failed": checks}
    h, w, A = good[0]
    U = s.R + [signature(w, D)]
    for i, j in s.pairs:
        a, b = (s.labels[k][xors(U) & z[k]] for k in (i, j))
        v = s.pure(i, j, a, b, 4) or s.mixed(i, j, a, b)
        A.append([i, j, s.witness(i, j, v)])
    bills = []
    for i, j, L in A:
        n = 14 if i in G[j] else 16
        slots = old + [w] + L
        for x in slots:
            assert not set(x) & {i, j}
            assert all(b in G[a] for a, b in pairwise(x + x[:1]))
        bill = sum(map(len, slots))
        assert len(slots) <= 17 and bill <= 392
        J = [signature(x, D) & (z[i] | z[j]) for x in slots]
        assert complete(J, n)
        assert all(rank(J[:q] + J[q + 1 :]) == n for q in range(len(slots)))
        bills.append(bill)
    return {
        "failed": checks,
        "found": [x for x, w, S in good],
        "chosen": h,
        "prefix": old + [w],
        "tails": sorted(A),
        "bill": max(bills),
    }


if __name__ == "__main__":
    emit(run)
