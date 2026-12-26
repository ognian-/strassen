"""Large relative changes to the two positions that vary within the nine."""

from fractions import Fraction as F
from itertools import product

from gmpy2 import mpq as Q

from ..fiftythree._bounds import D, I, band
from ._clockopt import BASE
from ._drift import E0, E1, J, L, R, jobs, old, screen
from ._parametric import Dual

J0 = Q(3889, 100000)
WIDE = Q("0.482226")
LIMIT = Q("0.26325")


def q(x):
    return F(int(x.numerator), int(x.denominator))


def wide():
    s = jobs()
    boxes = [(Q(0), Q(1))]
    cuts = old("clocks")["reject"][:-1] + [[13, str(J0), 0]]
    for i, w, _ in cuts:
        assert Q(w) <= J0
        C = screen(s[i], Q(w))
        boxes = [
            (max(u, x), min(v, y))
            for x, y in boxes
            for u, v in C
            if max(u, x) < min(v, y)
        ]
    assert len(boxes) == 1 and WIDE < boxes[0][0] < L < R and boxes[0][1] < R
    return list(map(str, boxes[0]))


def normalized(j):
    U = jobs()[j]
    return [tuple(I.from_number(F(int(v), int(U[0][0]))) for v in line) for line in U]


def ranks(j, early=False):
    """Corner margins for the order witnesses used in the exceptional windows."""
    U = jobs()[j]
    gaps = {}

    def gap(name, a):
        assert a > 0, (j, name, float(a))
        gaps[name] = min(gaps.get(name, a), a)

    # Any tested linear inequality is multiaffine on this domain.
    for h, u, a, b in product(
        (E0, E1) if early else (J0, J),
        (L if early else WIDE, R),
        (-LIMIT, LIMIT),
        (-LIMIT, LIMIT),
    ):
        M = [
            (x + h * (y + u * z * (1 + (a if i == 20 else b if i == 21 else 0))))
            / U[0][0]
            for i, (x, y, z) in enumerate(U)
        ]
        V = [(x + h * y) / U[0][0] for x, y, z in U]
        # Verify the fixed reference by named winners above absolute values.
        for group, A, T in (("fixed", V, 9), ("actual", M, 8)):
            gap(group + "Top", min(A[T] - abs(v) for i, v in enumerate(A) if i != T))

        def subset(V, ids, keys, indices, label):
            signs = {i: (1 if V[i] > 0 else -1) for i in ids}
            dominant = min(signs[i] * V[i] for i in ids)
            for i, s in keys:
                gap(label + "High", dominant - s * V[i])
                gap(
                    label + "Low",
                    min(
                        s * V[i] - abs(V[t])
                        for t in indices
                        if t not in ids and t not in {k for k, z in keys}
                    ),
                )
            return tuple(signs[i] for i in sorted(ids))

        fixed = {i for i in range(22) if abs(V[i]) > V[1]}
        assert len(fixed) == 4
        S = (tuple(sorted(fixed)), subset(V, fixed, [(1, 1)], range(22), "fixed"))
        if early:
            leaders = {0, 8, 11}
            T = subset(M, leaders, [(9, -1), (10, -1)], range(22), "tie")
        else:
            leaders = {0, 8, 10, 11}
            # Row 20 may enter fifth place only in the four named jobs.
            free = j in (6, 10, 18, 22)
            T = subset(
                M,
                leaders,
                [(12, 1)],
                set(range(22)) - ({20} if free else set()),
                "late",
            )
            if free:
                gap("privateNegative", M[20] + M[12])
                gap("underFour", min(abs(M[t]) for t in leaders) - M[20])
        if not gaps.get("init"):
            first = S, T
            gaps["init"] = Q(1)
        assert first == (S, T)
    return [first, {k: int(v * 10**24) for k, v in gaps.items() if k != "init"}]


def private(j, u, h):
    U = normalized(j)

    def value(i):
        x, y, z = U[i]
        return h * (u * z + y) + x

    def fixed(i):
        x, y, _z = U[i]
        return h * y + x

    assert U[20][-1].h < 0
    return (value(8) * fixed(1) / fixed(9) - value(20)) / (u * h * (-U[20][-1]))


def wide_signs():
    # L, nominal, H bounds for every slope capable of approaching J0.
    u = Dual(band(q(WIDE), q(R)), 1)
    h = Dual(band(q(J0), q(J)), 0, 1)
    output = []
    for j, k in ((6, 10), (18, 22)):
        assert jobs()[j][:21] == jobs()[k][:21]
        c = private(j, u, h)
        assert c.n.l > 0 and c.w.h < 0
        margin = private(j, Dual(q(BASE)), Dual(q(J0))).a
        assert (margin - q(LIMIT)).l > 0
        output.append([c.n.report(), c.w.report(), margin.report()])
    # Use direct signs for nominal late comparison throughout wider slopes.
    A = normalized(18)

    def M(i, fixed=False):
        x, y, z = A[i]
        return (h * y if fixed else h * (u * z + y)) + x

    W = M(12) * M(9, True) - M(8) * M(1, True)
    assert W.n.h < 0 and W.w.l > 0
    return output, [W.n.report(), W.w.report()]


def early_shift(u, j):
    V = normalized(j)
    x, y, z = V[9]
    a, b, c = V[10]
    h = (a - x) / (u * (z - c) + (y - b))

    def row(i):
        x, y, z = V[i]
        return h * (u * z + y) + x

    T = -row(9)
    assert T.l > 0

    # Rank entry at the tie versus the first possible change in its
    # actual numerical ratio. At this tie three rows are strictly higher.
    def threshold(i, upper):
        y = row(i)
        z = V[i][2]
        assert z.l * z.h > 0
        mag = I(0, y.absmax()) if y.l * y.h <= 0 else (y if y.l > 0 else -y)
        return (upper - mag) / (u * h * (z if z.l > 0 else -z))

    small = threshold(20, T)
    top = threshold(20, row(8))
    spare = threshold(21, T)
    assert spare.l > 4 * D and small.l * 10 > 4 * D
    # 20 is negative at every tied address. Increasing its multiplier
    # reaches each threshold while row 21 can be held fixed.
    assert row(20).h < 0 and V[20][2].h < 0
    return small, top, spare
