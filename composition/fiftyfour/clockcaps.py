"""The strict neighbor under independent slope errors and every affected pair."""


from gmpy2 import mpq as Q

from ..fortyseven.common import get
from ._clockopt import (
    BASE,
    CAPS,
    EPS,
    L,
    R,
    critical,
    event,
    finite,
    groups,
    pair,
    price,
    report,
    strict_left,
    val,
)
from .common import old


def bounds(inputs):
    anchor = get("independent", inputs)
    early, late = [u["rates"] for u in anchor["sides"]]
    # The worst two early rows are 9 and 8. Their signed contributions
    # are strictly ordered even at different points of the whole box.
    assert early["9"][0] > -early["8"][0] and early["8"][1] < early["10"][0] < 0
    assert late["12"][1] < late["8"][0] < 0
    A = (8, 9)
    B = (8, 12)
    out = []
    for f in (-EPS, Q(0), EPS):
        E, W = critical((8, 9, 10), (8, 12), f)
        out.append(event(E, W))
        a, b = strict_left(E, 4978)
        assert a < L < R < b and a == Q(1551, 3215) and b == Q(851, 1764)
        assert strict_left(E, 4979)[0] == BASE
    prior = old("perturb")
    assert prior["den"] == EPS.denominator
    oldleg = []
    for f, row in zip((EPS, Q(0), -EPS), prior["intervals"], strict=True):
        e, w = critical((8,), (8,), f)
        early_q = Q(row[0]), Q(row[1])
        height = Q(row[2]), Q(row[3])
        assert val(e, early_q[0]) < 0 < val(e, early_q[1])
        assert event(e, w) == (report(early_q), report(height))
        oldleg.append(event(e, w))
    configs = []
    for g, v in groups().items():
        e, w = pair(g)
        configs.append([list(g), len(v), event(e, w), [finite(e, w, n) for n in CAPS]])
    E, W = pair(A)[0], pair(B)[1]
    return {
        "ends": out,
        "common": oldleg,
        "pairs": configs,
        "N": CAPS,
        "robust": event(E, W),
        "fixed": [finite(E, W, n) for n in CAPS],
    }


def step(q):
    def sign(y):
        return val(critical((8, 9), (8, 12), y)[0], q)

    a, b = Q(0), EPS
    assert sign(a) < 0 < sign(b)
    for _ in range(120):
        u = (a + b) / 2
        if sign(u) < 0:
            a = u
        else:
            b = u
    return a, b


def previous(q, N):
    x, y = map(int, (q.numerator, q.denominator))
    d = pow(x, -1, y)
    d += (N - d) // y * y
    a = (x * d - 1) // y
    assert a * y + 1 == x * d and max(d, y) <= N < d + y
    return Q(a, d)


def switches(N):
    l = strict_left(pair(())[0], N)[0]
    z = strict_left(pair((8, 9))[0], N)[0]
    changes = []
    oldeps = Q(0)
    while l > z:
        a, b = step(l)
        assert a > oldeps
        v = previous(l, N)
        # On the low side only the slope used to price the crossing
        # differs. The late price falls as the common radius widens.
        costs = []
        for slope in (l, v):
            lower = price(critical((8, 9), (8, 12), b)[1], slope)[0]
            upper = price(critical((8, 9), (8, 12), a)[1], slope)[1]
            costs.append(report((lower, upper), 32))
        assert costs[0][0] > costs[1][1]
        changes.append([str(l), str(v), report((a, b), 38), costs])
        l = v
        oldeps = b
    assert l == z
    return changes


def run(times, inputs):
    result = bounds(inputs)
    result["changes"] = [switches(n) for n in CAPS[1:3]]
    return result
