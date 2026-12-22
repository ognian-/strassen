"""Finite ternary projections for the rival component assessment.

Run python -B -m composition.rival_pilot from the repository root.
"""

import json
from fractions import Fraction
from math import ceil, log
from pathlib import Path
from random import Random

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts"
OUTPUT = ARCHIVE / "campaign33/rival_pilot.json"


def horizon(t):
    return ceil(10.46 * log(3**t)) + 7


def visits(t, sign, clocks):
    """Bit masks on the natural leaf index. Each odd or halving step costs one."""
    assert sign in (1, -1)
    rows = {h: bytearray() for h in clocks}
    stop = max(clocks)
    for j in range(3**t):
        n = 6 * j + 3
        one = five = stop + 1
        for d in range(stop + 1):
            if n == 1:
                one = d
                # Both 1-cycles avoid 5.
                break
            if n == 5 and five > stop:
                five = d
                # The minus cycle 5,14,7,20,10 avoids 1. On plus, continue.
                if sign < 0:
                    break
            n = 3 * n + sign if n & 1 else n // 2
        for h, row in rows.items():
            row.append(int(one <= h) + 2 * int(five <= h))
    return rows


def affine(j, sign=1):
    return 64 * j + (35 if sign == 1 else 28)


def orbit(q, sign=1):
    """Order modulo q only. Inclusions between actual leaves never wrap."""
    j = 0
    order = []
    for _ in range(q):
        order.append(j)
        j = affine(j, sign) % q
    assert j == 0 and len(set(order)) == q
    return order


def geometric_color(j):
    z = 63 * j + 35
    power = 1 << (6 * ((z.bit_length() - 1) // 6))
    return 1 if z < 8 * power else 2


def delayed_colors(t, cut, r):
    """One finite change of the coloring of new affine orbits at 3**cut."""
    m = 3**r
    first = {j: 1 if i < m // 2 else 2 for i, j in enumerate(orbit(m))}
    row = bytearray()
    for j in range(3**t):
        if j % 64 == 35:
            row.append(row[j // 64])
        else:
            row.append(geometric_color(j) if j < 3**cut else first[j % m])
    return row


def profile(row, t):
    """Summation up the ternary tree. Keep exact ratios for the charged layers."""
    q = 3**t
    assert len(row) == q
    a = [v & 1 for v in row]
    b = [v >> 1 for v in row]
    na, nb, overlap = sum(a), sum(b), row.count(3)
    matches = []
    pairs = []
    for r in range(t, -1, -1):
        matches.append(sum(map(min, a, b)))
        pairs.append(sum(x * y for x, y in zip(a, b, strict=True)))
        if r:
            m = 3 ** (r - 1)
            a = [a[j] + a[j + m] + a[j + 2 * m] for j in range(m)]
            b = [b[j] + b[j + m] + b[j + 2 * m] for j in range(m)]
    matches.reverse()
    pairs.reverse()
    assert matches[0] == min(na, nb) and pairs[0] == na * nb
    assert matches[-1] == pairs[-1] == overlap
    assert all(x >= y for x, y in zip(matches, matches[1:]))
    layers = []
    minima = []
    weakest = None
    for r in range(t):
        n = pairs[r] - pairs[r + 1]
        d = q * 2 * 3 ** (t - r - 1)
        assert 0 <= n <= d
        layers.append([n, d])
        # Every pair with opposite labels in a common class has at least
        # one misclassified endpoint. Each endpoint has d/q possible partners.
        assert n * q <= matches[r] * d
        gap = Fraction(n, d)
        if weakest is None or gap < weakest:
            weakest = gap
            first = r
        minima.append([first, weakest.numerator, weakest.denominator])
    assert sum(n for n, _ in layers) == na * nb - overlap
    return dict(
        sizes=[na, nb, overlap],
        neither=row.count(0),
        M=matches,
        P=pairs,
        delta=layers,
        minimum_by_k=minima,
    )


def path(n, steps):
    """Keep actual odd vertices and the exact exponent at each transition."""
    vertices = [n]
    word = []
    for _ in range(steps):
        x = 3 * n + 1
        a = (x & -x).bit_length() - 1
        n = x >> a
        vertices.append(n)
        word.append(a)
    return dict(vertices=vertices, word=word, ordinary=steps + sum(word))


def two_step_conflict(row, start=0):
    """Find a common second odd vertex above both experimental targets."""
    seen = {}
    for j in range(start, len(row)):
        p = path(6 * j + 3, 2)
        v = p["vertices"][-1]
        if v <= 5:
            continue
        p.update(index=j, color=row[j])
        if (v, 3 - row[j]) in seen:
            return [seen[v, 3 - row[j]], p]
        seen.setdefault((v, row[j]), p)
    raise AssertionError("no second-step conflict in this control")


def deeper_conflict(d):
    """A split by T^d modulo four fails one level later, for every d >= 1."""
    assert d >= 1
    pair = []
    for target in (7, 29):
        n = target
        for i in range(d):
            eligible = []
            for a in range(1, 7):
                q, rem = divmod((n << a) - 1, 3)
                if rem == 0 and (q % 3 == 0) == (i == d - 1):
                    eligible.append(q)
            assert len(eligible) == (1 if i == d - 1 else 2)
            n = eligible[0]
        p = path(n, d + 1)
        assert n % 6 == 3 and p["vertices"][-2:] == [target, 11]
        pair.append(p)
    return dict(depth=d, paths=pair)


def run():
    old = json.loads((ARCHIVE / "campaign30/attachments.json").read_text())["cyclic"]
    previous = {(v["t"], v["sign"], v["h"]): v for v in old}
    results = []
    controls = []
    for t in (4, 7, 9, 11):
        q = 3**t
        order = orbit(q)
        clocks = (horizon(t), 128) if t == 4 else (32, horizon(t), 512)
        for sign in (1, -1):
            for h, row in visits(t, sign, clocks).items():
                actual = profile(row, t)
                result = dict(t=t, sign=sign, h=h, actual=actual)
                if t > 4:
                    # Reuse XXX's *plus* cyclic order for both signs before
                    # the seeded permutation, so shuffled controls align too.
                    shuffle = bytearray(row[j] for j in order)
                    Random(30000 + t).shuffle(shuffle)
                    control = profile(shuffle, t)
                    base = previous.pop((t, sign, h))
                    assert actual["sizes"] == control["sizes"] == base["sizes"]
                    assert actual["delta"][-3:] == base["layers"]
                    assert control["delta"][-3:] == base["permuted"]
                    result["shuffled"] = control
                results.append(result)
        split = bytearray(geometric_color(j) for j in range(q))
        assert all(geometric_color(affine(j)) == v for j, v in enumerate(split))
        separate = profile(bytearray((1, 2, 0)[j % 3] for j in range(q)), t)
        assert all(n == 0 for n, d in separate["delta"][1:])
        controls.append(dict(t=t, geometric=profile(split, t), separate=separate))
    assert not previous
    # Keep one low-precision assignment fixed across these three horizons.
    delayed = [dict(t=t, **profile(delayed_colors(t, 4, 4), t)) for t in (7, 9, 11)]
    conflicts = dict(
        geometric=two_step_conflict([geometric_color(j) for j in range(3**7)]),
        delayed=two_step_conflict(delayed_colors(7, 4, 4), start=3**4),
        depths=[deeper_conflict(d) for d in (1, 2, 3, 6, 12, 24)],
    )
    return dict(
        rows=results,
        controls=controls,
        delayed=dict(cut=4, r=4, rows=delayed),
        conflicts=conflicts,
    )


if __name__ == "__main__":
    from .campaign6 import report_json

    print(report_json(run()))
