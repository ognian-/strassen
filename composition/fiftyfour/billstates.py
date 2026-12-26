"""Closed counts for parallel returns, disjoint supports and two serial returns."""

from collections import Counter
from itertools import product

from ..fortyseven.common import get
from ._billmachine import project, row_count, setup
from ._licenses import OFFERS, classes, panel


def mass(r, s):
    j = min(r, s)
    return (
        (r + 1) * (s + 1) * j
        - (r + s + 2) * j * (j + 1) // 2
        + j * (j + 1) * (2 * j + 1) // 6
    )


def formula(Z, kind):
    K, hub, one = setup(Z, kind)
    n = row_count(Z, one)

    def rows(dr):
        return n(tuple(dr.get(i, i) for i in range(6)))

    if 5 not in K:
        # Count a private increment only, both private increments, or
        # all including the common one. No serial chain in this family.
        assert 4 not in K
        a, b, ab, whole = rows({2: 0, 3: 0}), rows({1: 0, 3: 0}), rows({3: 0}), rows({})

        def counts(r, s, sigma):
            c = mass(r, s) if 3 in K else 0
            return [1 + r * a + s * b + r * s * ab + c * whole, 1 + r + s + r * s + c]

        return counts, [a, b, ab, whole], n(tuple(range(6)), True), hub
    assert 3 not in K
    # In a one-purchase state the other private increment, a double
    # gain, and the gain unique to the pair all have identical effect.
    a, b = rows({2: 0, 4: 1, 5: 1}), rows({1: 0, 4: 2, 5: 2})
    effects = {}
    for i, j, t in product((False, True), repeat=3):
        effects[i, j, t] = rows({1: 5 if i else 1, 2: 5 if j else 2, 4: 5 if t else 4})

    def counts(r, s, sigma):
        def below(x, y):
            k = min(x - 1, y)
            return k * (k + 1) // 2 + (x - 1 - k) * y

        m = mass(r, s)
        pairs = {
            (False, False): m,
            (True, True): min(r, s) - sigma,
            (True, False): below(r, s),
            (False, True): below(s, r),
        }
        assert sum(pairs.values()) == r * s + m - sigma
        size = 1 + r * a + s * b
        for (i, j), freq in pairs.items():
            short = (
                int(sigma or i and j)
                * int(not i or r >= 1 + sigma)
                * int(not j or s >= 1 + sigma)
            )
            assert freq >= short
            size += effects[i, j, True] * short + effects[i, j, False] * (freq - short)
        return [size, 1 + r + s + r * s + m - sigma]

    return counts, [a, b, *effects.values()], n(tuple(range(6)), True), hub


def run(times, inputs):
    S = get("secondreturns", inputs)
    out = []
    for i in range(2):
        R = panel(i)
        list0 = []
        profiles = Counter()
        size = 0
        for u, v, _, common, *_ in S[i]["parallel"]:
            t = (u, v)
            Z = classes(R, t)
            counts, data, extra, hub = formula(Z, R.kind)
            r, s = 2, 3
            val, m = counts(r, s, 0)
            a, b, _c, _ = project(Z, R.kind, (2, 2, 4, 0, 0))
            assert [val, val + extra] == a and m == b[-1]
            list0.append([t, common, data, extra, hub, val])
            profiles[(bool(common), *data, extra)] += 1
            size += int(common > 0)
        example = []
        for name, t in OFFERS[i].items():
            if name == "escape":
                continue
            Z = classes(R, t)
            counts, data, extra, hub = formula(Z, R.kind)
            trials = []
            for r, s in product(range(1, 8), repeat=2):
                for sigma in (0, 1):
                    fees = (4, 4 * r - 1 - 2 * sigma, 4 * s - 1 - 2 * sigma, 0, 0)
                    a, trace, _caps, _ = project(Z, R.kind, fees)
                    val, m = counts(r, s, sigma)
                    assert [val, val + extra] == a and m == trace[-1], (
                        i,
                        name,
                        r,
                        s,
                        sigma,
                        a,
                        trace[-1],
                        val,
                        m,
                    )
                    trials.append([r, s, sigma, val, m])
            example.append(
                [
                    name,
                    data,
                    extra,
                    hub,
                    trials,
                    [counts(n, n, 1) for n in (10, 100, 1000)],
                ]
            )
        out.append(
            {
                "overlap": size,
                "shapes": sorted(profiles.items()),
                "all": list0,
                "checks": example,
            }
        )
    return out
