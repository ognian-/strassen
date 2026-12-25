"""Replay each historical chart and each charged positive bin with the old physical reader."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._angles import KEY, groups, selected, visible


def individual(exe, p, q, a, b, G, t):
    same = [G[0], t, *[h for h in G[1:] if h != t]]
    H = [a + same, b + same, same]
    raw = "".join(" ".join(map(str, [p, q, len(x), *x])) + "\n" for x in H)
    D = check_output([exe], input=raw, text=True).splitlines()
    assert len(D) == 3 * 2450
    Y = Counter()
    for tr in zip(D[:2450], D[2450:4900], D[4900:]):
        (x, i, u), (y, j, v), (z, w, _) = [map(int, t.split()) for t in tr]
        assert (
            x == y == z
            and (i == w) == bool(u >> 3 & 1)
            and (j == w) == bool(v >> 3 & 1)
        )
        if i == j:

            def d(g):
                return min(
                    (h.bit_count() for h in range(1, 16) if not g >> h & 1), default=0
                )

            Y[d(u), d(v), w == i] += 1
    return (
        sum(Y.values()),
        sum(k for (x, y, z), k in Y.items() if z),
        sum((x - y) * k for (x, y, z), k in Y.items()),
    )


def run(times, inputs):
    S = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "old"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                Path(__file__).parents[1] / "thirtyeight" / "angles.cpp",
                "-o",
                exe,
            ]
        )
        for mode in ("controls", "exchange", "ordered"):
            for j in selected(mode):
                for i, p, q, a, b, G, D in groups(j):
                    for t in D:
                        if mode == "controls" or visible(i, p, q, a, b, G, t)[1] == (
                            KEY,
                            3,
                        ):
                            S.append([j, i, t, *individual(exe, p, q, a, b, G, t)])
    return S
