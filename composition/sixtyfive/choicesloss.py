"""Worst invoice after late losses on two independently requested subsets."""

from functools import cache
from itertools import combinations, product

import numpy as np

from ..sixtyfour.choicesparents import past, sumset
from ._write import emit


def atoms(M, ids, held):
    groups = {}
    for j in range(64):
        if held >> j & 1:
            continue
        tag = tuple(i for i in ids if M[i] >> j & 1)
        if tag:
            groups[tag] = groups.get(tag, 0) | (1 << j)
    queries = [0]
    for b in groups.values():
        sub = [0]
        while b:
            x = b & -b
            sub.append(sub[-1] | x)
            b ^= x
        queries = [a | v for v in sub for a in queries]
    return np.array(queries, dtype=np.uint64)


def menus(t, U, V, links, M, rights, base):
    held = sumset(rights, M)
    allD = atoms(M, sorted(set(U + V + base)), held)

    @cache
    def clean(names, held=held):
        sets = {M[x] & ~held for x in names}
        return tuple(
            sorted(
                x
                for x in sets
                if x.bit_count() > 1 and not any(x != y and not x & ~y for y in sets)
            )
        )

    def subset(a, b):
        return all(any(not x & ~y for y in b) for x in a)

    @cache
    def price(P, grant):
        q = {grant: 0}
        for p in P:
            for z, c in list(q.items()):
                q[z | p] = min(c + 1, q.get(z | p, 999))
        return np.minimum.reduce(
            [
                np.bitwise_count(allD & np.uint64(~z % (1 << 64))) + c
                for z, c in q.items()
            ]
        ).astype(np.int16)

    @cache
    def data(P):
        return np.stack(
            [price(P, 0), np.minimum.reduce([price(P, M[s]) for s in base])], axis=1
        )

    first = [clean(tuple(x for j, x in enumerate(U) if f != j)) for f in range(len(U))]
    attachments = list(product(*links))

    def second(par):
        q = []
        for f in range(len(U)):
            left = [j for j in range(len(V)) if par[j] != f]
            assert left
            losses = {clean(tuple(V[j] for j in left if j != g)) for g in left}
            smallest = {
                u for u in losses if not any(w != u and subset(w, u) for w in losses)
            }
            assert all(any(subset(w, u) for w in smallest) for u in losses)
            q.extend((f, b) for b in sorted(smallest))
        return tuple(q)

    scenarios = [second(v) for v in attachments]
    idx = sorted({b for sc in scenarios for f, b in sc})

    def compress(names):
        rows = np.stack([data(p) for p in names], axis=1)
        X = rows - rows[:, 0, 0, None, None]
        # Use the first representatives of equal profiles, including the empty demand.
        pos = np.unique(X.reshape(len(X), -1), axis=0, return_index=True)[1]
        pos.sort()
        return pos, rows[pos]

    i, A = compress(first)
    j, B = compress(idx)
    print(t, rights, len(allD), len(i), len(j), len(set(scenarios)), flush=True)
    assert len(i) * len(j) < 12000000

    @cache
    def bills(f, z):
        x, y = A[:, f], B[:, idx.index(z)]
        t1 = x[:, 0, None] + y[:, 0]
        t2 = np.minimum(
            x[:, 1:].min(axis=1)[:, None] + y[:, 0],
            x[:, 0, None] + y[:, 1:].min(axis=1),
        )
        return t1.astype(np.uint8), t2.astype(np.uint8)

    @cache
    def score(sc):
        return tuple(np.maximum.reduce(k) for k in zip(*(bills(f, z) for f, z in sc)))

    def count(k, part):
        sets = {}
        for p, sc in enumerate(scenarios):
            R = score(sc)[k]
            if part == 0:
                R = R[:, 0]
            if part == 1:
                R = R[0, :]
            sets.setdefault(R.tobytes(), []).append(p)
        records = list(sets.values())
        pairs = []
        for x, y in combinations(range(len(records)), 2):
            u, v = (score(scenarios[records[l][0]])[k] for l in (x, y))
            m = u != v
            if part == 0:
                m[:, 1:] = False
            if part == 1:
                m[1:, :] = False
            a, b = divmod(int(np.argmax(m)), len(j))
            assert m[a, b]
            pairs.append(
                [x, y, int(allD[i[a]]), int(allD[j[b]]), int(u[a, b]), int(v[a, b])]
            )
        return records, pairs

    result = [count(k, p) for k in range(2) for p in range(3)]
    print([len(x) for x, _ in result], flush=True)
    return [rights, [len(allD), len(i), len(j)], result]


def run():
    M = [v for v, t in past(61, "choicesexpiry")["paid"]["original"]]
    records = past(63, "choicescalendar")["bookings"]
    base = records[0][1]
    return [
        [
            t,
            [
                menus(t, U, V, links, M, r, base)
                for k in range(4)
                for r in combinations(base, k)
            ],
        ]
        for t, U, V, links, n, p, _ in records
    ]


if __name__ == "__main__":
    emit(run)
