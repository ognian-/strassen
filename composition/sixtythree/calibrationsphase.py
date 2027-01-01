"""LXIII. Lending just one extra answerable first question on the first job."""

from collections import Counter
from functools import cache
from itertools import product

from ..sixtyone.calibrationsphase import INF, bm, codes, edit, frontier, old, three
from ._write import emit


def books(case, w, opened):
    H, r, c, _, E, *_ = case
    _, u, v, stop, d, pad, *_ = w
    H |= 32
    P = edit(r, c)
    g = bm.Profiles()

    @cache
    def node(x, y, k, bank, extra):
        legal = all((x | y) & e != e for e in E)
        N = x.bit_count() * (2 * (k + pad) + 1) + y.bit_count()
        if not k or not N:
            return g.add(N, False, ()) if legal else -1
        children = []
        for j, p in enumerate(P):
            if (bank | extra) >> j & 1:
                b = tuple(
                    node(x & m, (y & m) | (x & ~m), k - 1, bank, 0) for m in (~p, p, 0)
                )
                if -1 not in b:
                    children.append((j, b))
        if not children and not (stop and legal):
            return -1
        return g.add(N, stop and legal, tuple(children))

    a, b, p, q = [node(H, 0, d, z, s) for s in (0, 1 << opened) for z in (u, v)]
    assert a == g.identify(H, P, E, u, stop, d, pad)
    assert b == g.identify(H, P, E, v, stop, d, pad)
    W = []
    for j, (A, B) in enumerate(product(codes(3 + stop), codes(3))):
        fees = g.fees(A, B)

        def pairs(l, r, fees=fees):
            return [
                (x, y, c + e, i if i == k else -1)
                for (i, x, c), (k, y, e) in product(fees[l], fees[r])
            ]

        actions = pairs(a, b)
        early = tuple(three((x, y, c) for x, y, c, _ in actions))
        late = tuple(three((x, y, c) for x, y, c, i in actions if i >= 0))
        first = pairs(p, q)
        for k in sorted({i for *_, i in first if i >= 0}):
            root = tuple(three((x, y, c) for x, y, c, i in first if i == k))
            W.append((j, k, root, early, late))
    return W


def census(W, h):
    changes = {}
    for i, (_, _, first, E, D) in enumerate(W):
        for j in range(h):
            for p, c in bm.front(
                (max(x + a, y + b), r + s)
                for x, y, r in first
                for a, b, s in frontier(E, D, j, h - j - 1)
            ):
                changes.setdefault(p, []).append((j, i, c))
    table = [[INF] * len(W) for _ in range(h)]
    ans = {}
    count = Counter()
    for p, Z in sorted(changes.items()):
        for j, i, c in Z:
            table[j][i] = c
        best = [min(row) for row in table]
        assert best == sorted(best)
        w = best.index(INF) if INF in best else h
        assert w > 0
        T = [
            sum(1 << j for j, x in enumerate(row) if x == v)
            for row, v in zip(table[:w], best, strict=False)
        ]
        B = [
            sum(1 << k for k in {t[0] for j, t in enumerate(W) if m >> j & 1})
            for m in T
        ]
        if p in (259, 39) or p == max(changes):
            ans[str(p)] = [best[:w], T, B]
        for mode, sets in (("booking", T), ("book", B)):
            for a in range(w):
                common = sets[a]
                for b in range(a + 1, w):
                    common &= sets[b]
                    if (sets[a] & sets[b]) and not common:
                        ans.setdefault(mode + "_interior", [p, a, b, best[:w], T, B])
            if not (sets[0] & sets[-1]):
                ans.setdefault(mode + "_split", [p, best[:w], T, B])
        if (B[0] & B[-1]) and not (T[0] & T[-1]):
            ans.setdefault("root_needed", [p, best[:w], T, B])
        count[bool(T[0] & T[-1]), bool(B[0] & B[-1])] += 1
    return [sorted(count.items()), ans]


def run():
    work = old(55, "latebank")["fronts"]
    cases = old(53, "overlaps")["cases"]
    data = []
    for i in [15, 79, 349, 726, 924]:
        w = work[i]
        for k in range(3):
            if (w[1] ^ w[2]) >> k & 1:
                W = books(cases[w[0]], w, k)
                assert len(W) in (39, 78)
                data.append(
                    [
                        i,
                        k,
                        [w[:2] for w in W],
                        [census(W, h) for h in (2, 5, 8, 12, 13)],
                    ]
                )
        frontier.cache_clear()
    return data


if __name__ == "__main__":
    emit(run)
