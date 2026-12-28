"""Two overlapping ternary readings drive a periodic complex critical orbit."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product

from sympy import Matrix

from . import calibration
from .transport import E, add, dot, mul, norm, scale

EPS = Q(1, 1024)
HIGH = (24, 23)
SUPPORTS = ("01357", "01246", "01235", "01236")


def triple(a, b, c):
    ab = mul(a, b)
    v = add(mul(ab, c), scale(-1, mul(a, mul(b, c))))
    f = dot(ab, c)
    assert norm(v) % 4 == 0
    return f, norm(v) // 4, v


def gram(v):
    return [[dot(a, b) for b in v] for a in v]


def frame(bits):
    a, b, c, d, e = [2 * i - 1 for i in bits]
    r = add(E[4], scale(-1, E[5]))
    return [
        add(r, scale(a, E[1])),
        add(E[3], scale(b, add(E[6], E[2]))),
        add(E[3], scale(c, add(E[6], scale(-1, E[2])))),
        add(r, scale(d, E[7])),
        add(E[3], scale(e, add(E[4], E[5]))),
    ]


def lookup():
    assert triple(E[1], E[2], E[3]) == (1, 0, (0,) * 8)
    assert triple(E[1], E[2], E[4]) == (0, 1, scale(2, E[7]))
    out = {}
    forms = [{}, {}]
    expected = gram(frame([0] * 5))
    for bits in product(range(2), repeat=5):
        v = frame(bits)
        assert gram(v) == expected
        row = []
        for i, j in enumerate((0, 2)):
            f, h, _ = triple(*v[j : j + 3])
            assert f * f + h == 24 == Matrix(gram(v[j : j + 3])).det()
            key = bits[j : j + 3]
            assert forms[i].setdefault(key, f) == f
            row.append(h)
        out[bits] = tuple(row)
    assert set(out.values()) == set(product((8, 24), (15, 23)))
    return expected, [list(d.values()) for d in forms], out


def dynamics():
    # If a low phase occurs, discs trap all critical phases, including independent errors.
    small, large = Q(11, 25), Q(1, 2)
    assert large**2 + Q(15, 80) + EPS < small
    assert small**2 + Q(24, 80) + EPS < large
    # Outward rounding on the real reference orbit and complex perturbation radius.
    b = 10**12
    proofs = []
    for i in (0, 1):
        lo = hi = err = 0
        for t in range(1, 15):
            h = HIGH[(i + t - 1) % 2] * b // 80
            # t' = t^2 + h and e' <= (2 t + e)e + eps, in units of 1/b
            err = ((2 * hi + err) * err + b - 1) // b + b // 1024
            lo, hi = lo * lo // b + h, (hi * hi + b - 1) // b + h
            if lo - err > 2 * b:
                break
        assert lo - err > 2 * b
        proofs.append({"phase": i, "moves": t, "scaled_lower": lo - err, "scale": b})
    return proofs


def tilt(v):
    x = scale(29, v)
    return (x[0], 20 * v[1] - 21 * v[3], x[2], 21 * v[1] + 20 * v[3], *x[4:])


def verdict(a, b):
    # Strictly invariant alternating discs give one test for every allowed displacement.
    for i in range(1, 101):
        r = Q(i, 100)
        t = Q(1 + int(100 * (r * r + a + EPS)), 100)
        if t * t + b + EPS < r:
            return False, [i, int(t * 100)]
    # Real reference plus a complex error, rounded outwards at every step.
    m = 10**12
    exits = []
    for pair in [(a, b), (b, a)]:
        lo = hi = err = 0
        for k in range(16):
            p = pair[k % 2] * m
            err = ((2 * hi + err) * err + m - 1) // m + m // 1024
            lo, hi = lo * lo // m + int(p), (hi * hi + m - 1) // m + int(p) + 1
            if lo - err > 2 * m:
                exits.append(k + 1)
                break
    assert len(exits) == 2
    return True, exits


def rotated(g):
    decisions = {}
    proof = []
    forms = [{}, {}]
    for bits in product(range(2), repeat=5):
        v = list(map(tilt, frame(bits)))
        assert Matrix(gram(v)) == 841 * Matrix(g)
        pair = []
        for i, j in enumerate((0, 2)):
            f, h, _ = triple(*v[j : j + 3])
            assert h + f * f == 24 * 29**6 and h % 29**4 == 0
            alpha = h // 29**4
            assert forms[i].setdefault(bits[j : j + 3], alpha) == alpha
            pair.append(Q(alpha, 841 * 80))
        decision, witness = verdict(*pair)
        decisions[bits] = int(decision)
        proof.append(witness)
    delta = sum((-1) ** (5 - sum(bits)) * z for bits, z in decisions.items())
    assert delta == 1

    def read(x, sites):
        return decisions[tuple(x >> i & 1 for i in sites)]

    table = calibration.basis()
    for sites in combinations(range(10), 5):
        row = [sum(read(x, sites) * t[i] for x, t in table.items()) for i in range(4)]
        assert row == table.get(sum(1 << j for j in sites), [0] * 4)
    words = calibration.prime_masks()
    answer = [
        sum(read(x, (0, 1, 3, 5, 7)) for w in group for x in calibration.rotations(w))
        for group in (words[:3], words[3:])
    ]
    assert answer == [9, 8]
    return {
        "alpha_times_841": [list(x.values()) for x in forms],
        "disconnected_words": [i for i, h in enumerate(decisions.values()) if h],
        "disc_hundredths_or_escape_steps": proof,
        "prime_disconnected": answer,
        "fifth_difference": delta,
    }


def run():
    g, forms, out = lookup()
    assert (
        sum((-1) ** (5 - sum(bits)) for bits, pair in out.items() if pair == HIGH) == -2
    )
    table = calibration.basis()
    rows = []
    for sites in combinations(range(10), 5):

        def hit(x, sites=sites):
            return out[tuple((x >> i) & 1 for i in sites)] == HIGH

        row = [sum(t[i] for x, t in table.items() if hit(x)) for i in range(4)]
        u = sum(1 << j for j in sites)
        assert row == [-2 * y for y in table.get(u, [0] * 4)]
        if "".join(map(str, sites)) in SUPPORTS:
            rows.append(("".join(map(str, sites)), row))
    panel = [dict(rows)[s] for s in SUPPORTS]
    assert abs(Matrix(panel).det()) == 16
    words = calibration.prime_masks()
    counts = []
    for group in (words[:3], words[3:]):
        p = Counter(
            out[tuple((x >> int(i)) & 1 for i in SUPPORTS[0])]
            for w in group
            for x in calibration.rotations(w)
        )
        counts.append([p[k] for k in (HIGH, (24, 15), (8, 23), (8, 15))])
    assert counts == [[10, 2, 12, 6], [12, 0, 10, 8]]
    return {
        "gram": g,
        "signed_forms": forms,
        "ordered_slots": list(SUPPORTS),
        "prime_counts": counts,
        "rows": panel,
        "escape": dynamics(),
        "rotated": rotated(g),
    }
