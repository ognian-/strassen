"""Separate endpoint distance, length of the boost orbit and frame correction."""

from functools import cache
from .common import get
from .links import word
from .metric import primitive


def run(times, inputs):
    from mpmath import iv

    old = iv.dps
    try:
        iv.dps = 35
        return evaluate(iv, get("links", inputs), get("metric", inputs)[0]["bridges"])
    finally:
        iv.dps = old


def evaluate(iv, graphs, bridges):
    half = iv.mpf(1) / 2
    zero = iv.mpf(0)

    def asinh(x):
        return iv.log(x + iv.sqrt(1 + x * x))

    def distance(m, n):
        if m == n:
            return zero
        # The Lorentz squared chord is 4 sinh^2(distance/2).
        squared = sum(
            (iv.sqrt(x * half) - iv.sqrt(y * half)) ** 2 for x, y in zip(m, n)
        )
        radial = (iv.sqrt(1 + sum(m) * half) - iv.sqrt(1 + sum(n) * half)) ** 2
        return 2 * asinh(iv.sqrt(squared - radial) / 2)

    steps = []

    @cache
    def step(m, i):
        n = tuple(x + 2 * (i == j) for j, x in enumerate(m))
        x, y = iv.sqrt(m[i] * half), iv.sqrt(n[i] * half)
        h = iv.sqrt((sum(m) - m[i]) * half)
        R = iv.sqrt(1 + h * h)
        length = R * (asinh(y / R) - asinh(x / R))
        theta = primitive(iv, h, y) - primitive(iv, h, x)
        panels = 512
        d = (y - x) / panels
        quad = (
            sum(
                (1 if j in (0, panels) else 2 + 2 * (j % 2))
                * h
                / (1 + iv.sqrt(1 + h * h + (x + d * j) ** 2))
                for j in range(panels + 1)
            )
            * d
            / 3
        )
        error = iv.mpf([-1, 1]) * 1152 / (180 * panels**4)
        assert theta in quad + error
        chord = distance(m, n)
        assert zero < chord < length < y - x
        steps.append(
            [m, i, str(theta), str(quad + error), str(chord), str(length), str(y - x)]
        )
        return n, length

    rows = []
    for trials, _ in graphs:
        for mode, group in enumerate(trials):
            for objective, (_, _, path, _) in enumerate(group):
                words = [word((id_, tuple(p), d)) for id_, p, d in path]
                axes = {x: i % 3 for i, x in enumerate(sorted(words[0]))}

                def walk(w, m=(1, 3, 5)):
                    length = zero
                    for x in w:
                        m, L = step(m, axes[x])
                        length += L
                    return m, length

                total = zero
                curve = zero
                count = 0
                changes = []
                for a, b in zip(words, words[1:]):
                    diff = [k for k in range(len(a)) if a[k] != b[k]]
                    j = 1 + max(diff) if diff else len(a)
                    m, _ = walk(a[:j])
                    assert m == walk(b[:j])[0] and a[j:] == b[j:]
                    n, L = walk(a[j:], m)
                    gap = distance(m, n)
                    if a[j:]:
                        assert zero < gap < L
                    count += len(a) - j
                    total += gap
                    curve += L
                    changes.append([len(a) - j, str(gap), str(L)])
                assert count == sum(e[1] for e in bridges[len(rows)][0])
                rows.append([mode, objective, count, str(total), str(curve), changes])
    return dict(steps=steps, routes=rows)
