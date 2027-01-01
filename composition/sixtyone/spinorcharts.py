"""Balanced binary splits, signed Fermat cycles and a four-coordinate switch."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import comb, factorial, gcd, prod

import numpy as np

from ..sixty.choicesbase import emit


def matchings(t):
    if not t:
        yield ()
        return
    for j in range(1, len(t)):
        for more in matchings(t[1:j] + t[j + 1 :]):
            yield ((t[0], t[j]), *more)


def ranks(d):
    m = d // 2
    units = [a for a in range(1, d) if gcd(a, d) == 1]
    first = None
    hodge = paired = 0
    for word in combinations_with_replacement(range(1, d), 8):
        if sum(word) != 4 * d or any(
            sum(a * x % d for x in word) != 4 * d for a in units
        ):
            continue
        f = Counter(word)
        weight = factorial(8) // prod(factorial(n) for n in f.values())
        hodge += weight
        if all(f[k] == f[d - k] for k in range(1, m)):
            assert f[m] % 2 == 0
            paired += weight
        elif first is None:
            first = word
    # Labelled positions of k and d-k, with an even number of fixed copies of m.
    a = [int(j % 2 == 0) for j in range(9)]
    for _ in range(m - 1):
        a = [
            sum(
                comb(n, 2 * k) * comb(2 * k, k) * a[n - 2 * k]
                for k in range(n // 2 + 1)
            )
            for n in range(9)
        ]
    assert a[-1] == paired
    B = comb(d, m) // 2 - 1
    charts = sum(
        comb(8, 2 * j) * factorial(2 * j) // (2**j * factorial(j)) * B**j
        for j in range(5)
    )
    return [d, (d - 1) ** 4, paired, hodge, first, charts]


def inter(r, d):
    return (1 - (1 - d) ** r) // d


def overlaps(d):
    m = d // 2
    cases = Counter()
    for same in product(range(m + 1), repeat=4):
        # Intersection on X by counting all four coincidences independently.
        w = [1]
        for j in same:
            w = [a * (m * m - j) + b * j for a, b in zip(w + [0], [0] + w, strict=True)]
        n = sum(inter(k, d) * v for k, v in enumerate(w))
        assert 2 * n == m**7 - m**3 * prod(m - 2 * j for j in same)
        cases[n] += 1
    # In a sum against one specified linear plane just one slope matches.
    single = []
    for hit in product([0, 1], repeat=4):
        w = [1]
        for j in hit:
            w = [a * (m - j) + b * j for a, b in zip(w + [0], [0] + w, strict=True)]
        n = sum(inter(k, d) * v for k, v in enumerate(w))
        assert 2 * n - m**3 == -(m**3) * prod(2 * j - 1 for j in hit)
        single.append(n)
    return [d, sorted(cases.items()), single]


def cut(d):
    # The positive sector in the first broken path is between rays 1,3
    # in units of pi/d. The two rotated rays in the other coordinate
    # have even indices. The winding difference records interlacing.
    def cut_at(a, b):
        return int((2 * a + 2 * b + 2) % (2 * d) == 2) - int(
            (2 * a + 2 * b + 4) % (2 * d) == 2
        )

    def reciprocal(a, b):
        return int((a + b + 1) % d == 0) - int((a + b + 2) % d == 0)

    rows = Counter()
    for subset in combinations(range(d), d // 2):
        t = [sum(cut_at(a, b) for a in subset) for b in range(d)]
        p = [sum(reciprocal(a, b) for a in subset) for b in range(d)]
        assert t[1:] + t[:1] == p
        assert set(t) <= {-1, 0, 1} and {1, -1} <= set(t)
        rows[t.count(1)] += 1
        for b in range(d):
            assert [a for a in range(d) if cut_at(a, b)] == sorted(
                [(-b) % d, (-b - 1) % d]
            )
    return [d, sorted(rows.items())]


def cycles(a, b):
    # Traverse alternating edges. Each is directed by its smaller index.
    edges = a + b
    unused = set(range(len(edges)))
    out = []
    while unused:
        pos = min(unused)
        start = x = edges[pos][0]
        part = []
        while True:
            i, j = edges[pos]
            part.append((pos, 1 if x == i else -1))
            x = i ^ j ^ x
            unused.remove(pos)
            if x == start:
                break
            pos = next(t for t in unused if x in edges[t])
        out.append(part)
    return out


def contrast(d, parts, sign):
    # Weighted product over closed cycles of half-step ratios.
    values = []
    for part in parts:
        w = Counter({0: 1})
        for i, s in part:
            new = Counter()
            for u, z in w.items():
                for j, q in enumerate(sign[i]):
                    new[(u + s * (2 * j + 1)) % (2 * d)] += q * z
            w = new
        values.append(w[0])
    return -((-d) ** len(parts)) * prod(values) // (64 * d)


def cross():
    d = 4
    m = 2
    all_match = list(matchings(tuple(range(8))))
    assert len(all_match) == 105
    start = all_match[0]
    # Signs representing the three unordered quartic cuts.
    reps = [tuple(1 if j in (0, k) else -1 for j in range(4)) for k in [2, 1, 3]]
    all_keys = Counter()
    for matching in all_match:
        for code in product(range(3), repeat=4):
            all_keys[
                tuple((e, x) for e, x in zip(matching, code, strict=True) if x)
            ] += 1
    assert len(all_keys) == 5937
    # Directly pair each chart against a fixed matching, using the
    # dimension of each actual two-plane intersection. Keep the four
    # positive sets out of each signed cube to reduce the array.
    rows = []
    for t, b in enumerate(all_match):
        parts = cycles(start, b)
        high = contrast(d, parts, [reps[0]] * 8)
        sigma = [reps[(t + 2 * j + j // 4) % 3] for j in range(8)]
        target = contrast(d, parts, sigma)
        assert abs(high) == 2 * m**7
        # The all-alternating result is the permutation sign.
        p = sum(b, ())
        inv = sum(x > y for i, x in enumerate(p) for y in p[i + 1 :])
        assert high == -2 * m**7 * (-1) ** inv

        # Sum the four separate ruling intersections by counting closures
        # at every individual slope tuple instead of signed convolution.
        def intersections(sig, parts=parts):
            ans = []
            for words in product([1, -1], repeat=2):
                allowed = [
                    [u for u in range(d) if s[u] == words[i // 4]]
                    if i in (0, 4)
                    else [u for u in range(d) if s[u] == 1]
                    for i, s in enumerate(sig)
                ]
                r = np.array(list(product(*allowed)))
                dim = np.zeros(len(r), dtype=int)
                for part in parts:
                    v = sum((2 * r[:, i] + 1) * e for i, e in part)
                    dim += v % (2 * d) == 0
                ans.append(int(sum(inter(i, d) * (dim == i).sum() for i in range(5))))
            return ans

        ans = intersections(sigma)
        assert ans[0] == ans[3] and ans[1] == ans[2]
        assert sum(ans) == 2 * m**7 and 2 * (ans[0] - ans[1]) == target
        rows.append([t, len(parts), inv % 2, target, ans[0]])
    return {"mixed": rows, "quartic": sorted(Counter(all_keys.values()).items())}


def surface(d):
    # Compare one switch with its phase on every target line of the
    # four-coordinate surface, storing exponents rather than complex floats.
    records = []
    for a, b in combinations(matchings(tuple(range(4))), 2):
        (part,) = cycles(a, b)
        e = dict(part)
        h = -sum(e.values()) // 2
        for u in range(1, d):
            left = [u * e[i] % d for i in range(2)]
            right = [-u * e[i] % d for i in range(2, 4)]
            for t in product(range(d), repeat=2):
                answers = Counter()
                for r in product(range(d), repeat=2):
                    if (
                        sum(
                            s * x
                            for x, s in zip(
                                r + t, [e[i] for i in range(4)], strict=True
                            )
                        )
                        % d
                        == h % d
                    ):
                        answers[
                            sum(x * y for x, y in zip(r, left, strict=True)) % d
                        ] += 1
                phase = (u * h + sum(x * y for x, y in zip(t, right, strict=True))) % d
                assert answers == {phase: d}
            records.append([left, right, (h * u) % d])
    return [d, records]


def meridians():
    d = 4
    reps = [tuple(1 if j in (0, k) else -1 for j in range(4)) for k in [2, 1, 3]]
    profile = Counter()
    for code in product(range(3), repeat=4):
        ok = 0
        for mask in range(1, 128):
            shifts = [
                (mask >> (2 * i) & 1) - (mask >> (2 * i + 1) & 1) for i in range(4)
            ]
            expected = not sum(abs(v) for v in shifts) % 2 and all(
                not v or not code[i] for i, v in enumerate(shifts)
            )
            gram = prod(
                sum(z[k] * z[(k + s) % d] for k in range(d))
                for z, s in zip((reps[t] for t in code), shifts, strict=True)
            )
            assert (gram == d**4) == expected
            ok += expected
        profile[4 - code.count(0), ok] += 1
    return sorted(profile.items())


def run():
    return {
        "ranks": [ranks(d) for d in range(2, 13, 2)],
        "overlaps": [overlaps(d) for d in range(2, 9, 2)],
        "detectors": [cut(d) for d in range(2, 9, 2)],
        "transfers": [surface(d) for d in range(2, 9, 2)],
        "incidence": cross(),
        "meridians": meridians(),
    }


if __name__ == "__main__":
    emit(run)
