"""One maximal delayed class, including the zero-weight destinations."""

from collections import Counter
from itertools import product

from ..fiftyfive.turnboard import bits, board, certificates, mask
from ..fiftysix import stepshift
from ..fiftysix.ahead import CYCLE
from ..fortyseven.common import past


def marked(H):
    return [
        (H[a], H[b])
        for j, F in enumerate(CYCLE)
        for a, b in product(F, CYCLE[(2 * j + 3) % 5])
    ]


def fill(G, V, W):
    """Row bit sets of as yet unblocked second coordinates."""
    T = mask(V)
    free = {x: T for x in V}
    closed = [(1 << j) | v for j, v in enumerate(G)]
    used = []

    def add(a, b):
        assert free[a] >> b & 1
        used.append((a, b))
        for x in bits(closed[a] & T):
            free[x] &= ~closed[b]

    for a, b in W:
        add(a, b)
    for x in V:
        while free[x]:
            add(x, (free[x] & -free[x]).bit_length() - 1)
    assert not any(free.values())
    return used


def check(mark, G, V, W, D):
    assert set(mark) <= set(W)
    U = mask(V)
    possible = {x: 0 for x in V}
    for x, y in W:
        assert U >> x & 1 and U >> y & 1
        assert not possible[x] >> y & 1
        possible[x] |= 1 << y
    # For every first coordinate, check both unique reception and
    # maximality from all rows touching its closed neighbourhood.
    for x in V:
        span = 0
        for i in bits((G[x] | (1 << x)) & U):
            for y in bits(possible[i]):
                assert not G[y] & possible[x]
                if x != i:
                    assert not possible[x] >> y & 1
                span |= G[y] | (1 << y)
        assert not U & ~span
    d = {i: a for i, a in zip(D["joint_sites"], D["dual"], strict=True)}
    return {
        "size": len(W),
        "mass": sum(d.get(x, 0) * d.get(y, 0) for x, y in W),
        "widths": [len({p[j] for p in W}) for j in range(2)],
        "outside": sum(x not in d or y not in d for x, y in W),
    }


def run(times, inputs):
    T, G = board()
    D = certificates()
    V = sorted(set().union(*T))
    assert len(V) == 609
    H = D["joint_sites"]
    Z = marked(H)
    assert len(Z) == 10
    s = D["one"]
    assert {s[x] for x in V} == set(range(42))
    for L in T:
        assert len({s[x] for x in L}) == len(L)
    W = fill(G, V, Z)
    B = set(W)
    tally = Counter(
        -1 if (x, y) in B else 42 * s[x] + s[y] for x, y in product(V, repeat=2)
    )
    assert sum(tally.values()) == 609**2 and tally[-1] == len(W)
    # First answer genuinely uses preview.
    late = next(
        [x, y] for x, y in product(Z, repeat=2) if x[0] != y[0] and G[x[0]] >> y[0] & 1
    )
    old = stepshift.run({}, inputs)
    assert normalize(old) == past(56, "stepshift") and old["price"] == 704
    return {
        "front": Z,
        "late": late,
        "restricted": check(Z, G, H, fill(G, H, Z), D),
        "full": check(Z, G, V, W, D),
        "backwards": check(Z, G, V, fill(G, V[::-1], Z), D),
        "pairs": sum(tally.values()),
        "product": 42**2,
        "marked": len(tally),
        "ordinary_sizes": [
            min(tally[j] for j in range(42**2)),
            max(tally[j] for j in range(42**2)),
        ],
        "moving": sum(len(T[x]) for x in T[0]),
    }


def normalize(old):
    import json

    return json.loads(json.dumps(old))
