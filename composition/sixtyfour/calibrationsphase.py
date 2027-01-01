"""LXIV. Both physical loans on the first job. Keep actual roots before projecting to books."""

from collections import Counter
from functools import cache, lru_cache
from itertools import product

from ..sixtyone.calibrationsphase import INF, bm, codes, edit, old
from ..sixtytwo.calibrationsphase import chain, combine
from ._write import emit


def profiles(stop):
    g = bm.Profiles()
    cases = old(53, "overlaps")["cases"]

    def key(w):
        i, u, v, _, d, pad, *_ = w
        H, r, c, _, E, *_ = cases[i]
        H |= 32
        P = edit(r, c)

        @cache
        def node(x, y, k, bank):
            legal = all((x | y) & e != e for e in E)
            N = x.bit_count() * (2 * (k + pad) + 1) + y.bit_count()
            if not k or not N:
                return g.add(N, False, ()) if legal else -1
            ch = []
            for j, p in enumerate(P):
                if k == d or (bank >> j) & 1:
                    b = tuple(
                        node(x & m, (y & m) | (x & ~m), k - 1, bank) for m in (~p, p, 0)
                    )
                    if -1 not in b:
                        ch.append((j, b))
            if not ch and not (stop and legal):
                return -1
            return g.add(N, stop and legal, tuple(ch))

        ans = (node(H, 0, d, u), node(H, 0, d, v), u, v)
        node.cache_clear()
        return ans

    keys = {
        i: key(w)
        for i, w in enumerate(old(55, "latebank")["fronts"])
        if w[3] == stop and (w[1] ^ w[2]).bit_count() == 2
    }
    records = {i: [] for i in keys}
    for b, (A, B) in enumerate(product(codes(3 + stop), codes(3))):
        fees = g.fees(A, B)
        for i, (l, r, u, v) in keys.items():
            sides = []
            for root, mask in ((l, u), (r, v)):
                E = tuple(bm.front((x, c) for j, x, c in fees[root] if mask >> j & 1))
                F = tuple(
                    tuple((x, c) for j, x, c in fees[root] if j == k) for k in range(3)
                )
                D = F[(u & v).bit_length() - 1]
                assert E and D and len(F) == 3
                sides.append((E, D, F))
            for z in range(3):
                if all(W[2][z] for W in sides):
                    records[i].append((b, z, tuple((E, D, F[z]) for E, D, F in sides)))
    return records


@lru_cache(12000)
def prices(E, D, F, h):
    return [
        bm.front(
            (x + y + a, c + d + b)
            for x, c in chain(D, t)
            for y, d in chain(E, h - 1 - t)
            for a, b in F
        )
        for t in range(h)
    ]


def study(W, h, keep=False):
    events = {}
    for b, k, Z in W:
        for t, (X, Y) in enumerate(zip(*(prices(*z, h) for z in Z), strict=True)):
            for p, c in combine(X, Y):
                events.setdefault(p, []).append((t, 1 << (3 * b + k), c))
    low = [INF] * h
    words = [0] * h
    out = {}
    counts = Counter()
    for p, X in sorted(events.items()):
        for t, m, c in X:
            if c < low[t]:
                low[t] = c
                words[t] = m
            elif c == low[t]:
                words[t] |= m
        w = low.index(INF) if INF in low else h
        assert w > 0
        if w < 2:
            continue
        pairs = words[:w]
        books = [(x | (x >> 1) | (x >> 2)) & (((1 << 117) - 1) // 7) for x in pairs]
        root = not pairs[0] & pairs[-1]
        book = not books[0] & books[-1]
        counts[root, book] += 1

        def save(key, i=0, j=w - 1, p=p, w=w, pairs=pairs, books=books):
            if key not in out:
                out[key] = [p, i + 1, j + 1, low[:w], pairs, books]

        if root and not book:
            save("root")
        if keep and (p in (19 * h + 12, 20 * h - 1) or p == max(events)):
            save(str(p))
        if p == max(events) and low[0] != low[-1]:
            save("total")
        for tag, V in (("booking", pairs), ("book", books)):
            cut = [i for i in range(w) if not i or V[i] != V[i - 1]]
            for i, a in enumerate(cut):
                z = V[a]
                for b in cut[i + 1 :]:
                    z &= V[b]
                    if V[a] & V[b] & ~z:
                        save(tag + "_gap", a, b)
                        if not z:
                            save(tag + "_interior", a, b)
    return [len(W), sorted(counts.items()), out]


def run():
    data = []
    for stop in (0, 1):
        for i, W in profiles(stop).items():
            for h in [13, 61, 62] if i in (15, 79, 349, 726, 924) else [13]:
                data.append([i, h, *study(W, h, i in (15, 79, 349, 726, 924))])
    assert sum(h == 13 for _, h, *_ in data) == 312
    print(Counter(k for *_, r in data for k in r), flush=True)
    return data


if __name__ == "__main__":
    emit(run)
