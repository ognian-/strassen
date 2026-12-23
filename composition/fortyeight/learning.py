"""Validation quantile versus minimum and held signed overlap sectors."""

from collections import Counter, defaultdict

from ..fortyfive.learning import packing
from .common import past


def admit(train, test, play, cap, tick):
    val = [r for r in test if r[0] < 1000]
    test = [r for r in test if r[0] >= 1000]

    def gains(rows):
        result = []
        for k in sorted({r[0] for r in rows}):
            x, y, *_ = play([r for r in rows if r[0] == k], cap)
            result.append(y - x)
        return sorted(result)

    v = gains(val)
    h = gains(test)
    # Choose rule on validation. A held loss beyond the allowance is a failure.
    return [tick, cap, v[0], v[len(v) // 5], min(h), sum(h), sum(x < -1000 for x in h)]


def angles():
    data = []
    for tag, rows in past(40, "angles"):
        by = defaultdict(int)
        for (pos, i, L, R, p, q, u, v, x, y, a, b), n in rows:
            by[pos, i, tuple(L), tuple(R), p, q] += (a - b) * n
        for (pos, i, left, r, p, q), s in by.items():
            t = left[-1]
            # Sign of the ordered two-by-two overlap determinant.
            cross = (p & left[1]).bit_count() * (q & r[1]).bit_count() - (
                q & left[1]
            ).bit_count() * (p & r[1]).bit_count()
            sector = (cross > 0) - (cross < 0)
            key = tuple(tuple((v & t).bit_count() for v in g[1:3]) for g in (left, r))
            data.append([pos, key, sector, (s > 0) - (s < 0)])
    out = []
    for root in sorted({t[0] for t in data}):
        for price in (1, 2):
            rows = [r for r in data if r[0] == root]

            def score(extra, *, price=price, root=root, rows=rows):
                hist = defaultdict(Counter)
                for pos, k, t, y in data:
                    if pos != root:
                        hist[k, None][y] += 1
                        hist[k, t][y] += 1

                def action(g):
                    if not g or 2 * (g.total() - max(g.values())) >= price * g.total():
                        return None
                    return min(g, key=lambda x: (-g[x], x))

                reads = changes = bill = 0
                for _, k, t, y in rows:
                    a = action(hist[k, None])
                    b = a
                    if extra and len(hist[k, None]) > 1:
                        reads += 1
                        b = action(hist[k, t])
                        changes += int(a != b)
                    bill += price if b is None else 2 * (b != y)
                return [bill + reads, reads, changes]

            out.append([root, price, len(rows), score(False), score(True)])
    return out


def run(times, inputs):
    return {"packing": packing(admit, 700), "angles": angles()}
