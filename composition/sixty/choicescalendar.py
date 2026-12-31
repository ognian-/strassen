"""Sharp information prices at six calendar writes."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import comb

from ..fortyseven.common import past
from .choicesbase import emit


def spectrum(n):
    """Count attainable OR images by the allowable Hamming weight interval."""
    # Min and max weight conditioned on final vertex bit.
    states = Counter({(0, 0, 1, 1): 1})
    for _ in range(1, n):
        following = Counter()
        for vals, count in states.items():
            for y in range(2):
                out = []
                for b in range(2):
                    choices = [
                        vals[2 * a : 2 * a + 2]
                        for a in range(2)
                        if (a | b) == y and vals[2 * a + 1] >= 0
                    ]
                    if choices:
                        out.extend(
                            (
                                min(k for k, l in choices) + b,
                                max(l for k, l in choices) + b,
                            )
                        )
                    else:
                        out.extend((n + 1, -1))
                if max(out[1::2]) >= 0:
                    following[tuple(out)] += count
        states = following
    return [
        sum(c for (a, b, d, e), c in states.items() if min(a, d) <= k <= max(b, e))
        for k in range(n + 1)
    ]


def run():
    prices = {tuple(l): v for l, v in past(56, "firstfour")["prices"]}
    prices[1, 1, 1, 0] = past(59, "ballotfive")["calendar"]["three"]

    @cache
    def totals(sizes, a, b):
        enabled = [
            (g, i)
            for g, h in enumerate(sizes)
            for i in range(h - 1)
            if (g, i) not in [a, b]
        ]
        best = [0] * 4
        for n in range(4):
            for f in combinations(enabled, n):
                rows = [[0] * s for s in sizes]
                for (g, i), v in zip([a, b, *f], [2, 1, *([1] * n)], strict=True):
                    rows[g][i] = v
                best[n] = max(best[n], sum(prices[tuple(r)] for r in rows if any(r)))
        return best[-1]

    # Exhaust every ordered pair of date types, including pairs on the same name.
    census = []
    for triples in range(4):
        for pairs in range(4):
            sizes = (4, 4) + triples * (3,) + pairs * (2,)
            slots = [(g, j) for g, s in enumerate(sizes) for j in range(s - 1)]

            def basic(t, sizes=sizes):
                g, j = t
                return (
                    t if g < 2 else "triple" if sizes[g] == 3 and j == 0 else "ordinary"
                )

            def tag(t, basic=basic):
                _g, j = t
                return basic(t) == "ordinary" and j == 1

            base = {}
            oriented = {}
            witnessed = set()
            for a in slots:
                for b in slots:
                    if a[0] == b[0] and a[1] + 1 != b[1]:
                        continue
                    p, q = totals(sizes, a, b), totals(sizes, b, a)
                    fixed = basic(a), basic(b), a[0] == b[0]
                    both = fixed[:2] == ("ordinary", "ordinary")
                    premium = both and (tag(a) or tag(b))
                    assert oriented.setdefault((fixed, tag(a), tag(b)), (p, q)) == (
                        p,
                        q,
                    )
                    assert base.setdefault((fixed, premium), max(p, q)) == max(p, q)
                    if both:
                        assert (p, q) == (2200 + 199 * tag(a), 2200 + 199 * tag(b))
                        witnessed.add((p, q))
            census.append([triples, pairs, len(base), len(oriented), sorted(witnessed)])
    first = []
    for n in range(2, 17):
        opt = spectrum(n)
        first.append([n, opt, max(opt), comb(n, n // 2)])
    assert all(v >= 1 for _, r, _, _ in first for v in r)
    return {"local": census, "prices": first, "large": spectrum(60)}


if __name__ == "__main__":
    emit(run)
