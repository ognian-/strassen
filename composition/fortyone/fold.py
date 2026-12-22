"""Separate the two previously exceptional private end groups."""

from ..forty.fold import simulate, BITS
from .common import get
from itertools import combinations


def run(times, inputs):
    z = get("fold")
    old = z["table"]
    L, R = z["initial"]
    # Host 156 has no incoming edges and no other initial obligation.
    assert not any(156 in row for row in old)
    assert [
        (i, v) for i, seq in enumerate([L, R]) for v, k in enumerate(seq) if k == 156
    ] == [(0, 252), (1, 221)]
    H = [r[:] for r in old] + [old[156][:]]
    a, b = L[:], R[:]
    for v, new in ((221, 156), (252, 232)):
        H[new][BITS.index(2)] = old[L[v]][BITS.index(2)]
        H[new][BITS.index(256)] = old[R[v]][BITS.index(256)]
        a[v] = b[v] = new
    bad, outputs = simulate(H, [a, b], None)
    assert not bad
    diff = [i for i in range(512) if a[i] != b[i]]
    blocks = get("exceptions")[1]
    choices = []
    for d, edges in blocks:
        assert d == 1 and all(len(e[-1]) == 1 for e in edges)
        charges = []
        for j in (0, 1):
            charges.append(len(edges) - len({e[j] for e in edges}))
        assert charges in ([0, 1], [1, 0], [1, 1])
        choices.append(charges)
    pairs = [
        [i, j]
        for i, j in combinations(range(len(choices)), 2)
        if max(map(sum, zip(choices[i], choices[j]))) <= 1
    ]
    assert len(diff) == len(blocks) - 2 and len(pairs) == 1
    return dict(
        charges=choices,
        pairs=pairs,
        table=H,
        initial=[a, b],
        changed=diff,
        outputs=outputs,
    )
