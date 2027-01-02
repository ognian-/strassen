"""LXVI. Two phase budget books and a fully adaptive upper relaxation."""

from functools import cache, reduce
from itertools import product
from operator import and_, or_

from ..sixtyfour.calibrationsmotion import bits, budgets, old, plans, prev, project
from ._write import emit

codes = [P for P in plans()[0] if len(P[0]) == 2]


@cache
def table(n, a, m, H):
    V = tuple(tuple(prev(n, a, m & ~(1 << p) & a, n, G) for p in bits(m)) for G in H)

    def val(B):
        return reduce(
            or_, (reduce(and_, row) for row in zip(*(V[i] for i in B), strict=True))
        )

    return tuple(tuple(reduce(and_, (val(B) for B in t)) for t in P) for P in codes)


@cache
def study(n, a, m, G, A, B):
    R = G, G
    while True:
        T = []
        starts = []
        for j, c in enumerate((A, B)):
            L = table(n, a, m, R[1 - j])
            s = L[c] if c >= 0 else tuple(reduce(or_, v) for v in zip(*L, strict=True))
            starts.append(s[0])
            T.append(tuple(g & v for g, v in zip(G, s[1:], strict=True)))
        if tuple(T) == R:
            return starts[0]
        R = tuple(T)


def run():
    data = []
    for (_, n, G), (_, rows, T, *_) in zip(
        budgets()[1][:2], old(64, "calibrationsmotion")["jets"], strict=True
    ):
        facts = []
        charts = {tuple(p): project(p, G) for p, _ in rows}
        for A, B in [*product(range(7), repeat=2), (-1, -1)]:
            tiers = [[], []]
            for prefix, m in rows:
                Z = [
                    (
                        int(bool(a & m & (m & -m))),
                        study(n, a, m, H, A, B),
                        study(n, a, m, H, B, A),
                    )
                    for a, H in charts[tuple(prefix)]
                ]
                tiers[0].append(reduce(and_, (x for k, x, y in Z)))
                tiers[1].append(reduce(and_, (x if k else y for k, x, y in Z)))
            facts.append([A, B, *tiers])
        for mode in (2, 3):
            print(
                n,
                mode,
                max(
                    (sum(map(bool, t[mode])), sum(map(int.bit_count, t[mode])), t[:2])
                    for t in facts[:-1]
                ),
                sum(map(bool, facts[-1][mode])),
                sum(map(int.bit_count, facts[-1][mode])),
                flush=True,
            )
        for i, k in enumerate(codes):
            assert facts[i * 8][2] == next(
                y for P, y in T if P[0] == list(map(list, k[0]))
            )
        data.append([n, T[0][1], facts])
    return [[P[0] for P in codes], data]


if __name__ == "__main__":
    emit(run)
