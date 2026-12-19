"""Zero-level direction ranks on balanced halves and constrained decoding."""

import json
from itertools import combinations, combinations_with_replacement, product
from math import comb

from .. import wire_powers as pilot
from ..campaign14 import ARCHIVE
from ..twelve.digits import modular_rank


def audit(times, inputs):
    result = pilot.run()
    if result != json.loads((ARCHIVE / "wire_powers.json").read_text()):
        raise ArithmeticError("power controls")
    return dict(
        grids=len(result["grids"]),
        through=len(result["middle"]),
        slots=sum(216**n * (2 * n + 1) for n in (1, 2)),
        mixed=len(result["partial"]["mixed"]),
    )


POINTS = tuple(product(range(1, 7), repeat=2))


def ranks(heights):
    return [sum(i + j <= k for i, n in enumerate(heights) for j in range(n)) for k in range(11)]


def staircase(h):
    left = ranks(h)
    right = ranks([6 - n for n in reversed(h)])
    if any(right[t] != ranks([6] * 6)[t] - sum(h) + left[9 - t] for t in range(10)):
        raise ArithmeticError("complement duality")
    zero = left[6] + right[6]
    return (2, zero - 2, 36 - zero), left, right


def exceptions():
    # A cubic vanishing at 18 grid points either cuts out three
    # verticals or is monic in y with three roots in each column.
    subsets = list(combinations(range(1, 7), 3))

    def coeff(t):
        a, b, c = t
        return (-sum(t) % 7, (a * b + a * c + b * c) % 7, -a * b * c % 7)

    values = {t: coeff(t) for t in subsets}

    def extend(path):
        i = len(path)
        if i == 6:
            yield frozenset((j, y) for j, t in enumerate(path, 1) for y in t)
            return
        for t in subsets:
            # The next forward difference of each coefficient must vanish.
            for j in range(min(3, i - 1)):
                order = j + 2
                predicted = sum(
                    (-1) ** (s + 1) * comb(order, s) * values[path[-s]][j]
                    for s in range(1, order + 1)
                )
                if (values[t][j] - predicted) % 7:
                    break
            else:
                yield from extend(path + [t])

    bad = set(extend([]))
    bad.update(frozenset((i, y) for i in ids for y in range(1, 7)) for ids in subsets)
    if not all(frozenset(POINTS) - g in bad for g in bad):
        raise ArithmeticError("closure")
    return sorted(
        sum(1 << j for j, k in enumerate(POINTS) if k in g) for g in bad if POINTS[0] in g
    )


def run(times, inputs):
    # Every Hilbert function occurs on a lower set. Rotating its complement
    # gives a lower set too, by an affine transformation of the grid.
    possibilities = {}
    profiles = {}
    for seq in combinations_with_replacement(range(7), 6):
        h = seq[::-1]
        if not 1 <= sum(h) <= 18:
            continue
        row, a, b = staircase(h)
        possibilities.setdefault(sum(h), {}).setdefault(row, h)
        if sum(h) != 18:
            continue
        if a[7] != 18 or b[7] != 18:
            raise ArithmeticError("layer two")
        first = sum(a[1:7]) + sum(b[1:7])
        packet = (2, first - 2, 216 - first)
        profiles.setdefault((row, packet), []).append(h)
    balanced = []
    for (row, packet), shapes in sorted(profiles.items()):
        h = shapes[0]
        groups = [[k for k in POINTS if (k[1] <= h[k[0] - 1]) == flag] for flag in (True, False)]
        if pilot.partial(groups) != list(row):
            raise ArithmeticError("zero slice")
        from ..label_pilot import filtration, matrix

        raw = list(map(sum, zip(*(filtration(matrix(g))[0] for g in groups))))
        if raw != [*packet, 0]:
            raise ArithmeticError("packet")
        trials = []
        for n in (1, 2, 4, 10, 40):
            d = pilot.power(row, n)
            full = pilot.power(packet, n)
            target = pilot.power([36, 180], n)
            trials.append(
                dict(n=n, values=[pilot.costs(d, full, target, b) for b in range(2 * n + 1)])
            )
        balanced.append(dict(zero=row, packet=packet, shape=h, shapes=len(shapes), trials=trials))
    bad = exceptions()
    checks = 0
    families = {}
    for name, proj in (
        ("a", lambda a, d: a),
        ("d", lambda a, d: d),
        ("ratio", lambda a, d: d * pow(a, -1, 7) % 7),
    ):
        families[name] = sorted(
            sum(1 << j for j, k in enumerate(POINTS) if proj(*k) in triple)
            for triple in combinations(range(1, 7), 3)
            if 1 in triple
        )
    if sorted(sum(families.values(), [])) != bad:
        raise ArithmeticError("exception family")

    def low(g):
        return [
            [a**i * d**j % 7 for a, d in g] for i, j in product(range(6), repeat=2) if i + j <= 6
        ]

    for m in bad:
        groups = [[k for i, k in enumerate(POINTS) if (m >> i & 1) == v] for v in (0, 1)]
        if pilot.partial(groups) != [2, 32, 2]:
            raise ArithmeticError("exceptional half")
        for g in groups:
            for j in range(len(g)):
                if modular_rank(low(g[:j] + g[j + 1 :]), 7) != 17:
                    raise ArithmeticError("exception support")
                checks += 1
    halves = [[k for k in POINTS[1:] if sum(k) % 2 == j] for j in (0, 1)]
    if not all(modular_rank(low(g), 7) == len(g) for g in halves):
        raise ArithmeticError("colour control")
    return dict(
        families=families,
        checks=checks,
        unbalanced=pilot.partial([POINTS[:1], POINTS[1:]]),
        possibilities={
            k: [dict(zero=v, heights=h) for v, h in sorted(g.items())]
            for k, g in possibilities.items()
        },
        balanced=balanced,
        exceptional=bad,
        bipartitions=comb(36, 18) // 2,
    )


def records(times, inputs):
    # Newton rows span the same filtration as ordinary monomials.
    from pathlib import Path
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    from ..nine.matrix import build

    tasks = [(n, v["b"], v["separate"]) for n in (1, 2) for v in pilot.table(n)]
    raw = pilot.transform(6, 2, True) + tasks
    with TemporaryDirectory() as d:
        exe = build(d, "records", Path(__file__).parent)
        data = "".join(" ".join(map(str, row)) + "\n" for row in raw)
        lines = check_output([exe], input=data, text=True).splitlines()
    out = []
    for line, task in zip(lines, tasks, strict=True):
        n, b, s, t, *labels = map(int, line.split())
        if (n, b, s) != task or len(labels) != 36**n or set(labels) != set(range(s)):
            raise ArithmeticError("colouring")
        out.append(
            dict(
                n=n, b=b, s=s, attempt=t, loads=[labels.count(i) for i in range(s)], colours=labels
            )
        )
    return out
