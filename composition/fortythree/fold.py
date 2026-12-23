"""Run every nested split against a single immutable incoming table."""

from .common import past, get
from ..forty.fold import simulate


def run(times, inputs):
    z = past(41, "fold")
    H = z["table"]
    L, R = z["initial"]
    prefix = []
    old = len(H)
    for j, (v, table, *_) in enumerate(get("fold")):
        H.append(table)
        L[v] = R[v] = len(H) - 1
        assert all(x < old for row in H for x in row)
        bad, g = simulate(H, [L, R], None)
        assert not bad and all(
            g[old + i] == [t] for i, t in enumerate(z["changed"][: j + 1])
        )
        prefix.append(
            [len(H), sum(a != b for a, b in zip(L, R)), g[-1], sum(map(len, g))]
        )
    # For any subset the first transitions are the original transitions
    # on the only two bits that can be used at depth zero.
    from ..forty.fold import BITS, ORDERS

    A, B = past(41, "fold")["initial"]
    for v, row, *_ in get("fold"):
        for initial, order in zip([A, B], ORDERS):
            k = BITS.index(order[0])
            assert row[k] == H[initial[v]][k]
    return prefix
