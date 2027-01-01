"""Projection certificates against every minimal online obstruction at four jobs."""

from itertools import product

from ._write import emit
from .choicesonline import bits, fork, past, simulate


def test(F, bills):
    P, good, W, A, maps = F

    def preserves(v):
        return all(
            not (bill >> i & 1) or bill >> q & 1
            for i, q in enumerate(v)
            for bill in bills
        )

    J = next((k for k, m in enumerate(maps) if preserves(m)), None)
    stop = W.index((0, 1, 1))
    assert all(S >> i & 1 for i, S in enumerate(A[stop]))
    assert all(A[stop][i] & good == 1 << i for i in bits(good))
    ok, levels = simulate(F, bills, True)
    R = levels[-1]
    result = [bills, J, len(levels), sum(v.bit_count() for v in R)]
    assert ok == (J is not None)
    if not ok:
        return result
    assert all(R[i] >> v & 1 for i, v in enumerate(maps[J]))
    # Extract the priority by moving each next rejected job to its fixed slot.
    m = len(P[0]) - 1
    x = P.index((m, *range(m)))
    y = next(bits(R[x]))
    order = []
    for q in range(m, 0, -1):
        a = P[y].index(q)
        order.append(a)
        pos = list(P[x])
        k = pos.index(q - 1)
        pos[a], pos[k] = pos[k], pos[a]
        x = P.index(tuple(pos))
        choices = A[W.index((0, q - 1, q - 1))][y] if q > 1 else (1 << y)
        y = next(bits(choices & R[x]))
    assert P[x] == (m, *[m - i - 1 for i in map(order.index, range(1, m + 1))])
    s = [P.index(tuple(sort(p, order))) for p in P]
    assert s[y] == y and s[x] == y and preserves(s)
    assert all(R[i] >> v & 1 for i, v in enumerate(s))
    return [*result, order]


def sort(p, order):
    z = list(p)
    for i in order:
        if z[i] < z[0]:
            z[i], z[0] = z[0], z[i]
    return z


def run():
    T = fork(3)
    F = fork(4)
    B = past(61, "choicesboxes")["forks"][1]["masks"]
    return {
        "small": [test(T, [i]) for i in range(64)],
        "order": [
            test(F, [b for b, u in zip(B, mask) if u])
            for mask in product((False, True), repeat=6)
        ],
        "extra": [test(F, v) for v in ([77862], [4097], [77862, 4097])],
    }


if __name__ == "__main__":
    emit(run)
