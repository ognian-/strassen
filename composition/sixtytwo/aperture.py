"""One false answer, common multiplication, and a budgeted angle advance."""

from fractions import Fraction as Q
from functools import cache
from itertools import pairwise, product
from math import lcm

import numpy as np

from ..sixtyone.aperture_angles import BASE, ERR, count
from ..sixtyone.aperture_calendar import ROWS, advance, history, robust
from ..sixtyone.aperture_transport import table
from ._write import emit


@cache
def balls(counts, goal, announce=False):
    offsets = []
    for r, h in zip(ROWS, counts, strict=True):
        offsets.extend([r] * h)
    allowed = {}
    for h in range(8):
        _, w, E, T, u = history(h)
        bits = sum(((r & h).bit_count() % 2) << j for j, r in enumerate(offsets))
        acts = {
            (s, w if goal in ("width", "algebra") else 0, u if goal == "algebra" else 0)
            for s in (E if goal == "early" else T)
        }
        for err in [0, *[1 << i for i in range(len(offsets))]]:
            key = (bits ^ err, u if announce else 0)
            allowed[key] = allowed.get(key, acts) & acts
    return all(allowed.values())


def calendar(e):
    modes = ["early", "stable", "width", "algebra"]
    front = {m: [] for m in modes + ["retained", "parallel", "announced"]}
    cell = {(0, 0, 0, 0): (0, ())}
    promised = {}
    first = 0
    for t in range(1, 18):
        cell = advance(cell, t, 2, e)
        if first:
            promised = advance(promised, t, 2, e)
        elif any(balls(v, "early") for v in cell):
            first = t
            promised = {v: ans for v, ans in cell.items() if balls(v, "stable")}
        for name, L in front.items():
            goal = {
                "retained": "width",
                "parallel": "algebra",
                "announced": "algebra",
            }.get(name, name)
            D = promised if name in ("retained", "parallel", "announced") else cell
            choice = min(
                (
                    (cost, key, path)
                    for key, (cost, path) in D.items()
                    if balls(key, goal, name == "announced")
                ),
                default=None,
            )
            if choice and (not L or choice[0] < L[-1][1]):
                L.append([t, *choice])
    examples = {}
    for goal in modes:
        cases = [
            v
            for v in product(range(4), repeat=4)
            if balls(v, goal) and not robust(v, 2, goal)
        ]
        examples[goal] = [len(cases), cases[:3]]
    return {"taps": front, "extra": examples}


def multiplication():
    # T[:,:,j] has column index on the second operand.
    M = table()
    E = np.eye(8, dtype=int)
    F = np.array([1] * 4 + [-1] * 4)
    W = F.copy()
    W[:] = 1
    W[3] = -1
    W[7] = -1
    P = np.diag((F + 1) // 2)
    N = M * W[:, None, None] * W[None, :, None] * W[None, None, :]
    for T in (M, N):
        assert np.array_equal(
            T, T * F[:, None, None] * F[None, :, None] * F[None, None, :]
        )
        assert np.array_equal(T[1:4] @ P, P @ T[1:4])
        assert np.array_equal(T[1:4, :4, 1:4][:, 0, :], -np.eye(3, dtype=int))
    assert np.array_equal(M[1:4, 1:4, 1:4], -N[1:4, 1:4, 1:4])
    assert np.array_equal(M[1, :, 2], E[3]) and np.array_equal(N[1, :, 2], -E[3])
    phases = []
    for h in range(8):
        theta, width, early, late, u = history(h)
        for w in (1, 2):
            hit = {i for i in range(12) if (i - theta) % 4 < w}
            assert len(hit) == 3 * w and {
                i for i in hit if (i - 1) % 12 not in hit
            } == {(theta + 4 * j) % 12 for j in range(3)}
            ok = {
                j
                for j in range(4)
                if j >= w and all(j + 4 * t not in hit for t in range(3))
            }
            assert ok == (early if w == 1 else late if width == 2 else set())
            phases.append([h, theta, w, len(hit), sorted(ok), u])
    return {
        "nominal": M[1, :, 2].tolist(),
        "other": N[1, :, 2].tolist(),
        "sectors": phases,
    }


def shell():
    def fold(x):
        return min(x % BASE, -x % BASE)

    X = count(1000)
    first = {}
    second = set()
    for i, s in enumerate(X):
        for j, t in enumerate(X):
            z = fold(s - t)
            first.setdefault(z, []).append((i, j))
            second.add(fold(2 * s - t))
    assert len(first) == 3161 and len(second) == 6400
    gaps = []
    for U in [first, second]:
        V = sorted(U)
        g = min(b - a for a, b in pairwise(V))
        assert g > 12 * ERR
        gaps.append(g)
    return {
        "scale": BASE,
        "errors": ERR,
        "stages": [len(first), len(second)],
        "gaps": gaps,
        "last": X[-4:],
        "costs": [
            [
                m,
                m * (m - 1) // 2 + max(0, m - 1),
                max(0, (m - 1) * (m - 2) // 2) if m else 0,
            ]
            for m in [80, 4, 3, 2, 1, 0]
        ],
    }


def arc_check(n, step, pieces, count=13):
    # Integer polygon and exact Haar lengths via sorted crossing points.
    cuts = sorted(
        {
            0,
            n,
            *((e - step * j) % n for j in range(count + 1) for t in pieces for e in t),
        }
    )
    weights = [0] * (count + 1)
    for x, y in pairwise(cuts):
        for j in range(count + 1):
            u = (x + j * step) % n
            if any(a <= u < b for a, b in pieces):
                break
            weights[j] += y - x
    if n < 10000:
        active = {i for a, b in pieces for i in range(a, b)}
        assert weights == [
            sum(
                not any((x + j * step) % n in active for j in range(k + 1))
                for x in range(n)
            )
            for k in range(count + 1)
        ]
    denominators = [n, *weights]
    gaps = [
        denominators[j - 1] - 2 * denominators[j] + denominators[j + 1]
        for j in range(1, count + 1)
    ]
    assert sum(t > 0 for t in gaps[::2]) <= 6
    trace = [n + 2 * weights[j] + 5 * weights[j + 1] for j in range(count)]
    return {
        "n": n,
        "step": step,
        "pieces": pieces,
        "masses": weights,
        "returns": gaps,
        "trace": trace,
    }


def reversal():
    first = arc_check(19, 1, [(0, 2), (4, 5), (9, 10)])
    second = arc_check(21, 2, [(0, 1), (3, 6), (12, 13)])
    for parity, d in enumerate([first, second]):
        X = d["masses"]
        assert (
            min(d["returns"][parity:6:2]) > 0 and (2 * X[7] - X[6]) * (-1) ** parity > 0
        )
    return [first, second]


def contact():
    # Rational parametrization t=2 atan(g z^k), retaining a common gain.
    A = np.array([[1, 0], [1, 1], [0, 2]])
    B = np.array([[2, 1, -1], [0, 1, 2]])
    J = np.array([[0, -1], [1, 0]])
    AB = A @ B
    AJB = A @ J @ B
    out = []
    for k, g in [(1, 1), (3, -2), (7, 4)]:
        group = []
        for s in (-1, 1):
            # z=1/2 is a separate finite probe.
            c = 2 ** (2 * k) - g * g
            d = 2 * g * 2**k
            denom = 2 ** (2 * k) + g * g
            T = c * np.eye(2, dtype=int) + s * d * J
            assert np.array_equal(T.T @ T, denom**2 * np.eye(2, dtype=int))
            assert np.array_equal(A @ T @ B, c * AB + s * d * AJB)
            group.append([s, (s * 2 * g * AJB).tolist(), (A @ T @ B).tolist(), denom])
        out.append([k, g, group])
    return out


# At each pair of adjacent pieces the neighbouring tower levels
# have a known order. Split the longer list into the two shorter ones.
CHARTS = [
    (
        [1, 2, 3, 5, 7, 8, 9, 11, 16],
        [(0, 1), (3, 1), (1, 4), (2, 4), (0, 5), (4, 0), (3, 5), (2, 3), (5, 2)],
        [0, 5],
        [(0, 1), (1, 2), (0, 2), (2, 1), (0, 0), (0, 1), (2, 0), (1, 0), (2, 0)],
    ),
    (
        [2, 4, 6, 8, 10, 12, 15, 5, 17],
        [(0, 2), (3, 1), (3, 2), (2, 1), (4, 3), (1, 5), (0, 4), (4, 5), (5, 0)],
        [2, 4, 5],
        [(0, 0), (1, 2), (2, 0), (2, 0), (1, 0), (1, 0), (0, 0), (0, 1), (0, 0)],
    ),
]


def placement(chart, width):
    times, turns, reverse, components = chart
    edges = list(zip(times, turns, strict=True))
    neighbour = {}
    for u in range(6):
        order = list(range(9))
        if u in reverse:
            order.reverse()
        ways = [
            [(i, h) for i in order if turns[i][j] == u for h in range(times[i])]
            for j in (1, 0)
        ]
        neighbour.update(zip(*ways, strict=True))
    start = (0, 0)
    order = [start]
    while neighbour[order[-1]] != start:
        order.append(neighbour[order[-1]])
    assert len(set(order)) == sum(times) == len(neighbour)
    origin = next(
        i for i, (_, a) in enumerate(order) if a == 0 and order[i - 1][1] != 0
    )
    order = order[origin:] + order[:origin]
    pos = {}
    n = 0
    arcs = []
    for i, (h, d) in enumerate(order):
        pos[h, d] = n
        if d == 0 and order[i - 1][1]:
            arcs.append([n])
        n += width[h]
        if d == 0 and order[(i + 1) % len(order)][1]:
            arcs[-1].append(n)
    assert len(arcs) == 3
    steps = {
        (pos[h, d + 1] - x) % n for (h, d), x in pos.items() if d < edges[h][0] - 1
    }
    (step,) = steps

    def axis(t):
        return next(i for i, (u, v) in enumerate(arcs) if u <= t < v)

    # Relabel the three physical components once, identically at start and finish.
    labels = {}
    for i, t in enumerate(times):
        for physical, abstract in zip(
            (pos[i, 0], (pos[i, t - 1] + step) % n), components[i], strict=True
        ):
            for end in (physical, physical + width[i] - 1):
                assert end < n
                j = axis(end)
                assert labels.setdefault(j, abstract) == abstract
    assert len(set(labels.values())) == 3
    answer = arc_check(n, step, arcs, count=17)
    assert answer["returns"] == [
        sum(x for x, j in zip(width, times, strict=True) if j == t)
        for t in range(1, 18)
    ]
    return answer


def sharp(eta):
    # Four flow equations. Equal mass, then the prescribed L differences.
    M = [[] for _ in range(18)]
    for k, (T, _, _, C) in enumerate(CHARTS):
        for t, (a, b) in zip(T, C, strict=True):
            for j in range(4):
                M[j].append(Q(((a == j % 2) - (b == j % 2)) if j // 2 == k else 0))
            for j in range(14):
                M[4 + j].append(Q((2 * k - 1) * max(0, t - j)))
    x = Q(1)
    for j, row in enumerate(M):
        if j > 5:
            x = (-2 * x + eta * (-1) ** j) / 5
        row.append(x if j >= 5 else Q(0))
    for j in range(18):
        p = next(i for i in range(j, 18) if M[i][j])
        M[j], M[p] = M[p], M[j]
        M[j] = [w / M[j][j] for w in M[j]]
        for i in range(18):
            if i != j:
                M[i] = [x - M[i][j] * y for x, y in zip(M[i], M[j], strict=True)]
    W = [row[-1] for row in M]
    assert min(W) > 0
    N = lcm(*(x.denominator for x in W))
    widths = [int(x * N) for x in W]
    first, second = [
        placement(chart, widths[9 * i : 9 * i + 9]) for i, chart in enumerate(CHARTS)
    ]
    assert first["n"] == second["n"] and second["masses"][0] - first["masses"][0] == N
    diff = [y - x for x, y in zip(first["trace"], second["trace"], strict=True)]
    assert diff[:12] == [N * eta * (-1) ** j for j in range(12)]
    assert diff[12] == N * eta if eta else diff[12] > 0
    return {"gap": N, "difference": diff, "widths": widths, "charts": [first, second]}


def run():
    return {
        "claim": multiplication(),
        "one_change": [calendar(0), calendar(1)],
        "step": shell(),
        "wedge": reversal(),
        "inverse": [sharp(Q(0)), sharp(Q(25088, 406892679))],
        "rotation": contact(),
    }


if __name__ == "__main__":
    emit(run)
