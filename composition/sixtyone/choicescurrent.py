"""Whole-section collisions and sharp preactivation readings after two hits."""

from functools import cache
from itertools import combinations_with_replacement, permutations, product
from math import comb, factorial

from ..fiftyeight.choicesmark import activate
from ..sixty.choicesbase import emit
from ..sixty.choicescurrent import intervals, term, tree


def cat(i):
    return comb(2 * i, i) // (i + 1)


def monomial(d, i, j, t):
    v = [0] * d
    v[i] -= t
    v[j] += t
    return tuple(v)


def measure(w):
    d = len(w)

    @cache
    def read(power, i, j):
        v = list(power)
        v[i] -= 1
        v[j] -= 1
        return term(w, tuple(v))

    powers = [
        monomial(d, i, j, k) for i, j, k in ((0, 1, 2), (0, 2, 1), (0, 2, 2), (1, 2, 2))
    ]

    powers.extend([(-3, 2, 1) + (0,) * (d - 3), (-3, 1, 2) + (0,) * (d - 3)])

    def apply(a, b):
        indices = [range(i, j + 1) for i, j in [a, b]]
        return tuple(sum(read(q, s, t) for s, t in product(*indices)) for q in powers)

    return apply


def audit(d):
    places = list(intervals(d))
    hits = [a for a in places if a[0] <= 1 <= a[1]]
    rows = {}
    for w in permutations(range(d)):
        code = tuple(max(range(i, j + 1), key=w.__getitem__) for i, j in places)
        v = rows.setdefault(code, [w, tree(w), 0])
        assert v[1] == tree(w)
        v[2] += 1
    assert len(rows) == cat(d)
    gate = []
    trials = []
    xy = (0, 1)
    records = {code: measure(w) for code, (w, _, _) in rows.items()}
    for a, b in combinations_with_replacement(hits, 2):
        bad = places.index(a) if a == b else -1
        sections = {}
        for code in rows:
            sections.setdefault(
                tuple(x for j, x in enumerate(code) if j != bad), []
            ).append(code)
        ambiguous = [v for v in sections.values() if len(v) > 1]
        r = a[1] - a[0] + 1
        expected = 0
        count = 0
        if a == b and r > 1:
            expected = cat(r - 2) * cat(d - r)
            outside = (a[0] > 0) + (a[1] < d - 1)
            count = (
                2
                * factorial(d)
                * factorial(r - 2)
                * factorial(outside)
                // factorial(r + outside)
            )
        assert len(ambiguous) == expected and all(len(q) == 2 for q in ambiguous)
        assert sum(rows[c][2] for v in ambiguous for c in v) == count
        obs = {}
        demanded = set()
        m = 0
        for keys in sections.values():
            lossy = len({rows[c][0][0] < rows[c][0][1] for c in keys}) == 2
            assert lossy == (a == b == xy and len(keys) == 2)
            for c in keys:
                w, _, multiplicity = rows[c]
                v = records[c](a, b)
                p, u, t, y, h1, h2 = v
                j = c.count(0)
                hitx = int(a[0] == 0) + int(b[0] == 0)
                assert p == 1 + (1, -1, 0)[hitx] * (j - 1)
                if hitx == 2:
                    nu = (a[1] >= 2) + (b[1] >= 2)
                    beta = int(nu == 2)
                    assert u == nu * j - 2 * max(0, j - 2)
                    assert t == beta * min(2, j) + (beta - 2 * nu + 3) * max(0, j - 2)
                    if j >= 2:
                        assert h1 == nu + (nu - 2) * (j - 2)
                        assert h2 == -2 * (beta + (beta - 2 * nu + 3) * (j - 2))
                if a == b == xy:
                    assert t == 3 * max(0, j - 2)
                    marks = [t % 2]
                    if d > 3:
                        val = monomial(d, 0, 3, 2)
                        alt = sum(
                            term(
                                w,
                                tuple(
                                    k - (i == q) - (i == s) for i, k in enumerate(val)
                                ),
                            )
                            for q, s in product(range(2), repeat=2)
                        )
                        assert alt == 3 * max(0, j - 3)
                        marks.append(alt % 2)
                    assert any(marks) == (j >= 3)
                    assert y == 3 * sum(
                        k == 1 and h >= 2 for k, (_, h) in zip(c, places, strict=True)
                    )
                    assert lossy == (not t and not y)
                if not lossy:
                    truth = w[0] < w[1]
                    decoded = (p, h1, h2) == (1, 0, 0)
                    assert decoded == truth, (w, a, b, v)
                    demanded.add(truth)
                    obs[v] = truth
                else:
                    m += multiplicity
                if d == 3:
                    gate.append([w, a, b, v, lossy, w[0] < w[1], multiplicity])
        trials.append(
            [a, b, len(sections), expected, count, m, len(obs), len(demanded)]
        )
    return {
        "gaps": d,
        "orders": sum(v[-1] for v in rows.values()),
        "trees": len(rows),
        "trial": trials,
        "four": gate,
    }


def run():
    data = [audit(d) for d in range(3, 7)]
    costs = activate()
    # Each restricted survivor pair needs a new nonzero level at z.
    pair_data = []
    for A, B, H in [
        ((0, 1, 2), (1, 0, 2), ((1, 1), (1, 1))),
        ((0, 1, 2), (1, 0, 2), ((0, 1), (0, 2))),
        ((1, 2, 0), (2, 1, 0), ((0, 1), (0, 2))),
    ]:
        pa, pb = [measure(w)(*H) for w in (A, B)]
        pair_data.append([A, B, H, pa, pb])
    g = data[0]["four"]
    price = {}
    for title, match, key in [
        ("hidden", lambda t: not t[4], lambda t: (t[3][0], *t[3][-2:])),
        ("all", lambda t: True, lambda t: tuple(t[3])),
        ("adjacent", lambda t: not t[4] and t[1] == t[2] == (0, 1), lambda t: t[3][2]),
        ("late", lambda t: not t[4], lambda t: 0),
    ]:
        groups = {}
        for t in g:
            if match(t):
                groups.setdefault(key(t), set()).add(t[5])
        informed = all(len(s) == 1 for s in groups.values())
        price[title] = costs["activated" if informed else "fixed"][0]
    assert price == {"hidden": 524, "all": 536, "adjacent": 524, "late": 536}
    return {"sizes": data, "supplier": costs, "compulsory": pair_data, "prices": price}


if __name__ == "__main__":
    emit(run)
