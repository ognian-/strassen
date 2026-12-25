"""Complete two-price comparison, including the choice of the initial promise."""

from fractions import Fraction as F
from itertools import combinations

from ..fortyseven.common import get
from .resale import evaluate, events, paths, pieces

PANEL = [(2, 1), (2, 5), (5, 4)]


def simple(w, t, s):
    A, B, C = (s * w[y] for x, y in PANEL)
    return [
        [A + 10, B + 6, C + 9],
        [A + min(10, 6 + 13 * t), B + 6, C + min(9, 8 + 9 * t)],
        [A + min(10, 13 * t), B + min(6, 13 * t), C + min(9, 9 * t)],
    ]


def vertex(lines):
    (a, b, f), (d, e, g) = lines
    D = a * e - b * d
    if D:
        return (f * e - g * b) / D, (g * a - f * d) / D


def check(H, w):
    # First verify the three reduced competitors against ALL intermediate names.
    anchors = {}
    E = {F(0), F(1)}
    for x in (2, 5):
        for y in range(15):
            if x == y:
                continue
            L = paths(H, x, y)
            G = [
                pieces([(k, max(u, v), j) for k, u, v, j in L]),
                pieces([(k, u, j) for k, u, v, j in L]),
                pieces([(k, v, j) for k, u, v, j in L]),
            ]
            anchors[x, y] = G
            E.update(z for z in events(*G) if z < 1)
    E.update([F(4, 13), F(1, 9), F(10, 13), F(6, 13)])
    grid = sorted(E)
    vertices = set()
    # Find all the vertices of the three reduced envelopes over each strip.
    for i, r in enumerate(grid[1:]):
        l = grid[i]
        A = simple(w, l, F(0))
        B = simple(w, r, F(0))
        lines = [
            (F(1), F(0), l),
            (F(1), F(0), r),
            (F(0), F(1), F(0)),
            (F(0), F(1), F(20)),
        ]
        for f, g in zip(A, B):
            for u, v in combinations(range(len(PANEL)), 2):
                k = F(g[u] - g[v] - f[u] + f[v], r - l)
                d = w[PANEL[u][1]] - w[PANEL[v][1]]
                lines.append((k, F(d), k * l - f[u] + f[v]))
        for R in combinations(lines, 2):
            q = vertex(R)
            if q and l <= q[0] <= r and 0 <= q[1] <= 20:
                vertices.add(q)
    examples = []
    for t, s in sorted(vertices):
        candidates = simple(w, t, s)
        fees = list(map(min, candidates))
        for (x, y), (g, a, b) in anchors.items():
            total = [
                s * w[y] + z
                for z in [
                    evaluate(g, F(1)),
                    evaluate(g, t),
                    max(evaluate(a, t), evaluate(b, t)),
                ]
            ]
            if (x, y) in PANEL:
                assert total == [C[PANEL.index((x, y))] for C in candidates], (
                    t,
                    s,
                    x,
                    y,
                )
            assert all(p >= q for p, q in zip(total, fees)), (t, s, x, y, total, fees)
        examples.append((t, s, fees))
    winners = []
    for j in range(3):
        wins = []
        for i, k in enumerate(PANEL):
            z = next(
                (
                    (str(t), str(s))
                    for t, s, _f in examples
                    if (R := simple(w, t, s)[j])[i] == min(R) and R.count(min(R)) == 1
                ),
                None,
            )
            if z:
                wins.append([k, z])
        winners.append(wins)
    gaps = []
    for j, k in ((0, 1), (1, 2), (0, 2)):
        gain, t, s = max((f[j] - f[k], -t, -s) for t, s, f in examples)
        gaps.append([str(gain), str(-t), str(-s)])
    return [list(map(str, grid)), len(vertices), winners, gaps]


def run(times, inputs):
    H = get("offers", inputs)
    w2 = get("resale", inputs)["two_registers"]
    D = H["early"]
    # Normalize at the intersection of full early and full late payment.
    exceptions = []
    for i, d in enumerate(H["late"]):
        for x, y in combinations(range(15), 2):
            for j, r in [(x, y), (y, x)]:
                for z in range(15):
                    p = d[j][r] * D[j][r]
                    q = d[j][r] * D[j][z] + d[z][r] * D[j][r]
                    if p > q:
                        exceptions.append([i, j, z, r, p, q])
    assert exceptions == [[0, 11, 13, 6, 272, 266]]
    R = H["late"][0]
    for x in (2, 5):
        j = 7 - x
        assert D[x][4] <= D[x][j] or R[x][4] <= R[j][4]
    return {"exception": exceptions, "max": check(H, H["w"]), "both": check(H, w2)}
