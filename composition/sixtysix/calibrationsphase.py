"""LXVI. Three physical first-job loans and shared reservation windows."""

from functools import lru_cache, reduce
from itertools import product
from operator import and_

from ..sixtyfive.calibrationsphase import INF, chain, old, terms, two
from ._write import emit


@lru_cache(1024)
def bounded(F, G, H, E, D, h, delay):
    P = two(two(F, G), H)
    T = two(chain(E, h - 3 - delay), chain(D, delay))
    return tuple(
        min((c + d for x, c in P for y, d in T if x + y <= p), default=INF)
        for p in (20 * h - 2, 20 * h - 1, INF)
    )


def study(rows, h):
    days = [1, 2, 3, h - 1, h]
    best = [[[2 * INF, set()] for _ in days] for p in range(3)]
    for b, F, G, E, D in terms(rows):
        for j, r in enumerate(days):
            for word in product(range(3), repeat=min(r, 3)):
                X = [F[i] for i in sorted(word)] + [G] * (3 - len(word))
                U, V = [
                    bounded(*[v[k] for v in X], E[k], D[k], h, max(0, r - 3))
                    for k in range(2)
                ]
                for k, (x, y) in enumerate(zip(U, V, strict=True)):
                    rec = best[k][j]
                    if x + y < rec[0]:
                        rec[0] = x + y
                        rec[1].clear()
                    if x + y == rec[0]:
                        rec[1].add((b, *word))
    data = []
    for O in best:
        assert all(w < INF for w, _ in O)
        keep = []
        for l in range(4):
            keep.append(
                sorted(
                    reduce(
                        and_,
                        (
                            {t[: l + 1] for t in V}
                            for _, V in O
                            if len(next(iter(V))) > l
                        ),
                    )
                )
            )
        data.append([[w for w, _ in O], keep, [sorted(V) for _, V in O]])
        print([w for w, _ in O], [v[:1] for v in keep], flush=True)
    return data


def run():
    return [
        [bank, h, study(rows, h)]
        for bank, *_, rows in old(64, "calibrationscontracts")["ceilings"]
        for h in (13, 61)
    ]


if __name__ == "__main__":
    emit(run)
