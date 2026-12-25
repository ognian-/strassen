"""Whole-square classifications on exact subdivisions of selected portrait pixels."""

import itertools
from collections import Counter
from math import isqrt

from ..collatz_portraits import MAPS, WINDOWS, point, trace
from ._balls import Disk, U, first, iterate

WIDTH = 240
STEPS = 160


def targets(name):
    if name != "Fc":
        yield "zero", 0, 1000
        yield "cycle", U, 4000
        yield "cycle", 2 * U, 2500
    if name == "G0":
        yield "half", U // 2, 1000


def certify(x, y, r, name):
    a = x * U
    b = y * U
    # sqrt(2)<99/70 and each center coordinate rounds down by at most one unit.
    z = Disk(a.__floor__(), b.__floor__(), 2 + (99 * r * U / 70).__ceil__())
    for i in range(STEPS + 1):
        if z.mag - 1 - z.r > 16 * U:
            return "cutoff", i
        if z.mag + z.r > 16 * U:
            return "unresolved", i
        for label, c, d in targets(name):
            if d * (isqrt((z.x - c) ** 2 + z.y**2) + 1 + z.r) < U:
                return label, i
        if i != STEPS:
            z = iterate(z, name)
    return "unresolved", STEPS


def pilots(window, name):
    # Sort horizontal edges by row then column. Take evenly spaced disagreements,
    # including both endpoints. Add the window center and integer controls.
    edges = []
    for j in range(WIDTH // 2 + 1):
        last = None
        for i in range(WIDTH + 1):
            t = trace(complex(*point(window, WIDTH, i, j)), name)[-1]
            if last is not None and last != t:
                edges.append((i - 1, j, last, t))
            last = t
    subset = [edges[(len(edges) - 1) * i // 5] for i in range(6)] if edges else []
    selected = {(i + d, j) for i, j, _, _ in subset for d in (0, 1)}
    selected.update(((WIDTH // 2, WIDTH // 4), (0, 0), (WIDTH, WIDTH // 2)))
    if window == "cycle":
        selected.update([(40, 60), (200, 60)])
    return len(edges), subset, sorted(selected)


def panel(window, name):
    count, sample, pts = pilots(window, name)
    r = WINDOWS[window][1] / WIDTH
    outcomes = []
    focus = [Counter(), Counter()]
    total = [Counter() for _ in range(4)]
    for i, j in pts:
        x, y = point(window, WIDTH, i, j)
        results = []
        resolved = {}
        for d in range(4):
            scores = Counter()
            cert = Counter()
            ids = []
            for a in range(2**d):
                for b in range(2**d):
                    dx = r / 2**d
                    cx = x - r + dx * (2 * a + 1)
                    cy = y - r + dx * (2 * b + 1)
                    parent = resolved.get((d - 1, a // 2, b // 2))
                    label, t = certify(cx, cy, dx, name)
                    cert[label] = max(cert[label], t)
                    if parent and parent != "unresolved":
                        # Independent proof can only certify a compatible basin.
                        assert label in (parent, "unresolved")
                        label = parent
                    resolved[d, a, b] = label
                    scores[label] += 1
                    ids.append(label[0] if label != "cutoff" else "X")
            assert sum(scores.values()) == 4**d
            results.append([scores, cert, "".join(ids)])
            total[d].update(scores)
        small = []
        for scale, tally in zip((16, 32), focus, strict=True):
            label, t = certify(x, y, r / 2**scale, name)
            if small and small[-1][0] != "unresolved":
                assert label in (small[-1][0], "unresolved")
                label = small[-1][0]
            tally[label] += 1
            small.append([label, t])
        outcomes.append([i, j, trace(complex(x, y), name), results, small])
    for a, b in itertools.pairwise(total):
        assert all(b[t] >= 4 * v for t, v in a.items() if t != "unresolved")
    return [window, name, count, sample, total, outcomes, focus]


def run(times, inputs):
    # Every analytic interpolation agrees with the exact integer values, and
    # the known derivatives at these points check both signs of the selector.
    for name in MAPS:
        for i in range(-10, 11):
            a, d = first(i * U, 0, name)
            x = (3 * i + 1 if i % 2 else i) // 2
            y = (3 if i % 2 else 1) * U // 2
            if name == "Fc":
                y += (-2 if i % 2 else 2) * U
            assert abs(a.x - x * U) <= a.r < 10000 and abs(d.x - y) <= d.r < 10000
    return {
        "width": WIDTH,
        "deadline": STEPS,
        "dyadicBits": U.bit_length() - 1,
        "records": [panel(w, n) for w in WINDOWS for n in MAPS],
    }
