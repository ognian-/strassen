"""Fresh proof permissions and a held mixed pilot between two anonymous losses."""

from fractions import Fraction as Q
from itertools import combinations, product
from math import gcd

from ..sixtyfive.renewal import SCALES, old
from ._write import emit


def proof():
    _, names = old.inventory(old.read("campaign60/clients"), False)
    clients = old.read("campaign63/renewal_clients")
    out = []
    for n, panel in enumerate(clients):
        opened = {s for s, _ in panel["opening"]}
        for y, X, _, arms in panel["cells"]:
            price = min(len(p) for k, s, p in arms)
            masks = [(k, s) for k, s, p in arms if len(p) == price]
            unseen = opened | {s for k, s in masks}
            # Require all old optimum masks still usable and independently renewable.
            pairs = list(combinations(X, 2))
            options = {}
            for k, ls in sorted(names.items()):
                z = tuple(old.sep(k, i, j) for (i, _), (j, _) in pairs)
                if any(z):
                    options.setdefault(z, []).extend(
                        (k, s) for s in ls if s not in unseen
                    )

            def opt(keep, loss, pairs=pairs, options=options):
                req = [
                    r + t + 1 + int(loss)
                    if keep is None
                    or any(
                        old.sep(k, i, 7) == old.sep(k2, j, 7)
                        for k in keep
                        for k2 in keep
                    )
                    else 0
                    for (i, r), (j, t) in pairs
                ]

                def go(left, cost, i):
                    if not any(left):
                        return []
                    if max(left) > cost:
                        return None
                    for a, (z, Q0) in enumerate(options.items()):
                        if a < i or not Q0:
                            continue
                        for reps in range(1, min(cost, len(Q0)) + 1):
                            v = [
                                max(0, x - reps * w)
                                for x, w in zip(left, z, strict=True)
                            ]
                            if v == left:
                                continue
                            sub = go(v, cost - reps, a + 1)
                            if sub is not None:
                                return Q0[:reps] + sub
                    return None

                for d in range(10):
                    sol = go(req, d, 0)
                    if sol is not None:
                        assert len(sol) == d
                        return sol
                raise AssertionError

            # A private late truth is encoded relative to client 7.
            results = []
            for b in (0, 1):
                keys = [k for k, s in masks if int(k in old.A) == b]
                if not keys:
                    continue
                suffix = opt(keys, False)
                protected = opt(keys, True)
                assert len(suffix) == price
                for (i, r), (j, t) in pairs:
                    if any(
                        old.sep(k, i, 7) == old.sep(k2, j, 7)
                        for k in keys
                        for k2 in keys
                    ):
                        for L, e in [(suffix, 0), (protected, 1)]:
                            assert sum(old.sep(k, i, j) for k, s in L) >= 1 + e + r + t
                results.append([b, keys, suffix, protected])
            out.append([n, y, X, price, results, opt(None, False), opt(None, True)])
    return out


def ranges(a, b):
    def f(i, c, r):
        return [1, r, c * (1 - r)][i] / (a + b * r)

    return [
        [i, c, *sorted(f(i, c, r) for r in (Q(1, 8), Q(1, 3)))]
        for i, c in [(0, Q(1)), (1, Q(1)), *((2, c) for c in SCALES)]
    ]


def physical(a=14, b=1):
    rows = ranges(a, b)
    assert all(v < y or z < x for (_, _, x, v), (_, _, y, z) in combinations(rows, 2))
    ans = []
    for *_, v, t, m in old.read("campaign61/renewal_references")["green"]["bins"]:
        v, t, m = map(Q, (v, t, m))
        n = 0
        for g, r, c in product(
            (Q(1, 2), Q(5, 8), Q(19, 24), Q(1)), (Q(1, 8), Q(2, 9), Q(1, 3)), SCALES
        ):
            Y = g * t + g * r * (m - t)
            A, B = g * v, g * r * v
            D = a * A + b * B
            for i, L in enumerate((A, B, c * (A - B))):
                ((j, e),) = [(j, e) for j, e, lo, hi in rows if lo <= L / D <= hi]
                U = [L, (D - b * L) / a, (D + b * L / e) / (a + b)][j]
                W = (D - a * U) / b
                assert (j, U, W) == (i, A, B) and (i < 2 or e == c)
                assert t + (v * Y - U * t) / W == m
                n += 1
        ans.append(n)
    return [[i, *map(str, t)] for i, *t in rows], ans


def overlaps(a, b):
    out = []
    for p, d, i in product((2, 3, 5, 7, 11), (1, 2), range(5)):
        m = p**d
        u, w = [(1, 0), (0, 1), (1, -1), (3, -3), (5, -5)][i]
        V = [
            (x, y)
            for x, y in product(range(m), repeat=2)
            if not (a * x + b * y) % m and not (u * x + w * y) % m
        ]
        k = gcd(m, a * w - b * u)
        assert k == len(V)
        assert all((u * b - w * a) * j % m == 0 for x, y in V for j in [x, y])
        out.append([p, d, i, k, V[:2]])
    return out


def run():
    data = proof()
    print(
        [
            [n, y, t, [(r, len(p)) for r, k, s, p in A], len(B), len(C)]
            for n, y, X, t, A, B, C in data
        ],
        flush=True,
    )
    return {
        "proof": data,
        "green": physical(),
        "rings": [overlaps(a, b) for a, b in [(14, 1), (16, 1)]],
        "controls": old.pilots(),
    }


if __name__ == "__main__":
    emit(run)
