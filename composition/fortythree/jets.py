"""Lower envelopes as integer normal fans in the closed price octant."""

from functools import cache
from itertools import combinations
from math import gcd
from .common import get, past


@cache
def fan(menu):
    out = []
    for p in menu:
        poly = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
        for q in menu:
            if p == q:
                continue
            u, v, w = (b - a for a, b in zip(p, q))

            def side(x):
                return x[0] * u + x[1] * v + x[2] * w

            half = []
            for x, y in zip(poly, poly[1:] + poly[:1]):
                a, b = side(x), side(y)
                if a >= 0:
                    half.append(x)
                if a * b < 0:
                    t = [abs(b) * j + abs(a) * k for j, k in zip(x, y)]
                    half.append(tuple(s // gcd(*t) for s in t))
            poly = half
            if len(poly) < 3:
                break
        if len(poly) >= 3:
            out.append([p, poly])
    assert out
    return out


def run(times, inputs):
    edges = past(34, "optics")["jets"]
    xs = sorted(set(sum(edges, [])))
    cuts = [sum(1 << j for j, x in enumerate(xs) if x >> i & 1) for i in range(10)]
    pairs = [tuple(1 << xs.index(x) for x in t) for t in edges]
    result = []
    for (code, *_), (base, inactive, _, contexts), (_, _, rows) in zip(
        past(38, "jets"), get("jets"), past(41, "jets"), strict=True
    ):
        ones = sum((sum(x & t == t for t in code) % 2) << j for j, x in enumerate(xs))
        assert all(cuts[b.bit_length() - 1] == 0 for b in inactive)
        for _, terms, *_ in rows:
            assert all(x & t != t for t in terms for x in xs)
        for mask in sorted({m & 127 for m, *_ in rows}):
            nodes = []

            @cache
            def prepare(g):
                if not g & ones or not g & ~ones:
                    return 0
                opts = sorted(
                    {
                        (prepare(g & c), prepare(g & ~c))
                        for i, c in enumerate(cuts)
                        if mask >> i & 1 and 0 < g & c < g
                    }
                )
                cnt = [int(bool(a & g)) + int(bool(b & g)) for a, b in pairs]
                assert opts
                nodes.append((sum(cnt), cnt, opts))
                return len(nodes)

            root = prepare((1 << len(xs)) - 1)
            price = min(next(t[-1] for t in rows if t[0] == mask))
            cells = {}
            for i, j in combinations(range(len(edges)), 2):
                dp = [[(0, 0, 0)]]
                for total, counts, opts in nodes:
                    y, z = counts[i], counts[j]
                    x = total - y - z
                    pts = {
                        (x + a + d, y + b + e, z + c + f)
                        for lft, rgt in opts
                        for a, b, c in dp[lft]
                        for d, e, f in dp[rgt]
                    }
                    keep = []
                    for p in sorted(pts):
                        if all(b > p[1] or c > p[2] for a, b, c in keep):
                            keep.append(p)
                    dp.append(keep)
                assert min(map(sum, dp[root])) == price
                cells.setdefault(tuple(dp[root]), []).append([i, j])
            result.append(
                [
                    base,
                    mask,
                    price,
                    len(contexts),
                    root,
                    [[fan(key), ids] for key, ids in cells.items()],
                ]
            )
    return result
