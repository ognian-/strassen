"""Adversarial edge failures on spare families. Two ordered saturation offsets."""

from itertools import combinations, product

from ..fiftyfour._renewal import step
from ..fiftyseven.choicesbase import normalized


def edges(kind, n):
    if kind == "star":
        return [(0, j) for j in range(1, n)]
    return [tuple(sorted((j, (j + 1) % n))) for j in range(n)]


def capacities(n, kind, q):
    # At budget j lost optional keys, maximize total kept.
    E = edges(kind, n)
    out = [(0, ())] * (2 * q + 1)
    for x in product(range(q + 1), repeat=n):
        d = max(x[i] + x[j] for i, j in E)
        out[d] = max(out[d], (sum(x), x))
    expect = [
        n * j // 2 if kind == "cycle" else (n - 1) * min(j, q) + max(0, j - q)
        for j in range(2 * q + 1)
    ]
    assert [z for z, x in out] == expect
    return out


def update(X, cap, Q, a):
    return (
        0,
        *[
            min((cap[-1] - v) * a + max(x, y + (11 + j) * Q) for j, v in enumerate(cap))
            for x, y in zip(X[1:], X)
        ],
    )


def advance(L, H, Q, a, cap):
    # One unit per family, cap[1] the largest independent set.
    A = min(Q, (cap[2] - cap[1]) * a)
    B = min(2 * Q, Q + A, cap[2] * a) - A
    assert 0 <= B <= Q
    x, y = sorted((L + A, H + B))
    if x // Q == y // Q:
        z = (1 + x // Q) * Q
        y = min(z, x + y - (z - Q))
        x = L + H + A + B - y
    assert (x + Q - 1) // Q * Q <= y
    return x, y


def history(n, kind, Q, fees, budgets):
    cap = [0, n // 2 if kind == "cycle" else n - 1, n]
    L = H = 0
    Y = (0,) + (11 * Q,) * budgets
    trace = []
    for h, a in enumerate(fees, 2):
        Y = update(Y, cap, Q, a)
        L, H = advance(L, H, Q, a, cap)
        D = [(11 * min(i, h) + 2 * i) * Q - x for i, x in enumerate(Y)]
        assert D == [max(0, i * Q - L) + max(0, i * Q - H) for i in range(len(Y))]
        if kind == "cycle":
            assert H - L <= Q
        trace.append((L, H))
    return trace


def boards():
    # Keep the fixed tree and test all imposed two-key losses literally in
    # a full valid optional state, using the old physical transition.
    from ..fiftyfour._seams import Physical
    from ..fiftyfour._seams import boards as catalogue

    out = []
    graphs = []

    def save(sets, tags, p, *args):
        graphs.append((tags[:2], p))
        return [0, 0, 0]

    assert len(catalogue({}, None, solver=save)) == 144
    for index in range(0, len(graphs), 18):
        A = Physical(*graphs[index], {})
        if len(A.options) != 3:
            continue
        keys = sorted(A.options)
        options = tuple(keys)
        ready = tuple((k, A.T[1][k]) for k in keys)
        row = []
        for i, j in combinations(keys, 2):
            (w, alive), price, missing = A.advance(
                0, 0, (options, ready), options, (i, j)
            )
            assert w == options and price == 0
            row.append([i, j, missing, 3 - len(alive)])
        out.append([index, keys, row])
    return out


def run(times=None, inputs=None):
    points = [
        [k, n, q, capacities(n, k, q)]
        for k in ("star", "cycle")
        for n in (3, 4, 5, 6)
        for q in (1, 2)
    ]
    trials = []
    for kind in ("star", "cycle"):
        for n in (3, 4, 5, 6):
            for fees in product(range(5), repeat=3):
                history(n, kind, 4, fees, 4)
            daily = history(n, kind, 12, [1] * 145, 12)
            tests = [history(n, kind, 12, a, 4) for a in ((2, 4, 1), (4, 2, 1))]
            trials.append(
                [
                    kind,
                    n,
                    [
                        next(i for i, (l, h) in enumerate(daily, 1) if l >= b * 12)
                        if daily[-1][0] >= b * 12
                        else None
                        for b in range(1, 11)
                    ],
                    tests,
                ]
            )
    even = [z for z, x in capacities(4, "cycle", 2)]
    for a in range(8):
        X = (0, 11 * 7, 11 * 7, 11 * 7)
        for t in range(5):
            Y = update(X, even, 7, a)
            assert Y == step(X, min(7, 2 * a), 7, 4)
            X = Y
    return normalized({"capacities": points, "contacts": trials, "physical": boards()})
