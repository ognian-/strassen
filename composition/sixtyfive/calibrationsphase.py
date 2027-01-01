"""LXV. Two actual job loans on four earlier peak calendars."""

from collections import Counter
from functools import lru_cache

from ..sixtyfour.calibrationsphase import INF, bm, chain, combine, old
from ..sixtytwo.calibrationsphase import axes
from ._write import emit


def shape(V):
    z, X, Y = axes(list(map(tuple, V)))
    return ((tuple((x, c + z) for x, c in X)), Y)


@lru_cache(1024)
def two(A, B):
    return tuple(bm.front((a + b, c + d) for a, c in A for b, d in B))


@lru_cache(2048)
def steps(A, B, E, D, h):
    return tuple(
        two(two(A, B), two(chain(D, t), chain(E, h - 2 - t))) for t in range(h - 1)
    )


def terms(rows):
    for first in range(0, len(rows), 3):
        F = []
        for i, (b, u, v, e, d, *_) in enumerate(rows[first : first + 3]):
            assert u == i and b == first // 3
            F.append(shape(v))
        G = tuple(tuple(bm.front(q for L in F for q in L[i])) for i in range(2))
        yield b, F, G, shape(e), shape(d)


def study(W, h):
    events = {}
    for b, F, G, E, D in terms(W):
        for i in range(3):
            for j in range(4):
                if j == 3:
                    T = [two(two(F[i][k], G[k]), chain(E[k], h - 2)) for k in range(2)]
                    seq = [(0, T)]
                else:
                    if j < i:
                        continue
                    seq = enumerate(
                        zip(
                            *(steps(F[i][k], F[j][k], E[k], D[k], h) for k in range(2)),
                            strict=True,
                        ),
                        1,
                    )
                for t, (X, Y) in seq:
                    m = (
                        (1 << (9 * b + 3 * i + j)) | (1 << (9 * b + 3 * j + i))
                        if j < 3
                        else 7 << (9 * b + 3 * i)
                    )
                    for p, c in combine(X, Y):
                        events.setdefault(p, []).append((t, m, c))
    masks = [0] * h
    bill = [INF] * h
    every = ((1 << 351) - 1) // 7
    winner = ((1 << 351) - 1) // 511
    notes = {}
    counts = Counter()
    for p, X in sorted(events.items()):
        for t, m, c in X:
            if c < bill[t]:
                masks[t] = m
                bill[t] = c
            elif c == bill[t]:
                masks[t] |= m
        w = bill.index(INF) if INF in bill else h
        assert w > 0
        if w < 2:
            continue
        pairs = masks[:w]
        roots = [(v | v >> 1 | v >> 2) & every for v in pairs]
        books = [(v | v >> 3 | v >> 6) & winner for v in roots]

        def save(key, i=0, j=w - 1, p=p, w=w, pairs=pairs, roots=roots, books=books):
            if key not in notes:
                notes[key] = [p, i + 1, j + 1, bill[:w], pairs, roots, books]

        if p == 20 * h - 1:
            save("target")
        if p == max(events):
            save("total")
        if w < 3:
            continue
        conflict = []
        for k, V in enumerate((pairs, roots, books)):
            # An early release makes the unbought second choice a
            # wildcard. Compare it only as a root, not as a pair.
            lo = int(k == 0)
            conflict.append(int(not V[lo] & V[-1]))
            a = [j for j in range(lo, w) if j == lo or V[j] != V[j - 1]]
            for q, i in enumerate(a):
                U = V[i]
                for j in a[q + 1 :]:
                    U &= V[j]
                    if V[i] & V[j] & ~U:
                        save("gap" + str(k), i, j)
                        if not U:
                            save("empty" + str(k), i, j)
        counts[tuple(conflict)] += 1
        if conflict[0] and not conflict[1]:
            save("pair")
        if conflict[1] and not conflict[2]:
            save("root")
    return [sorted(counts.items()), notes]


def run():
    data = []
    for i, *_, rows in old(64, "calibrationscontracts")["ceilings"]:
        for h in (4, 13, 61):
            ans = study(rows, h)
            print(i, h, ans[0], list(ans[1]), flush=True)
            data.append([i, h, *ans])
    return data


if __name__ == "__main__":
    emit(run)
