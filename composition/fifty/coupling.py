"""Simultaneous decomposability on an index and its dual."""

from itertools import combinations

from ..fortynine.shapes import HOSTS, check, restrict
from ..fortynine.stacking import prices
from .common import old


def components(sh, T, d):
    n, w = sh[d], sh[(d + 1) % 3]
    rows = [
        {sum(1 << i for i in range(n) if t[d] >> (i * w + j) & 1) for j in range(w)}
        - {0}
        for t in T
    ]
    cols = [
        {(t[d - 1] >> (n * j)) & ((1 << n) - 1) for j in range(sh[d - 1])} - {0}
        for t in T
    ]
    out = []
    remaining = set(range(len(T)))
    while remaining:
        block = [min(remaining)]
        remaining.remove(block[0])
        for i in block:
            for j in sorted(remaining):
                if any(
                    (u & v).bit_count() % 2
                    for x, y in ((i, j), (j, i))
                    for u in rows[x]
                    for v in cols[y]
                ):
                    block.append(j)
                    remaining.remove(j)
        out.append(sorted(block))
    return out


def profile(sh, T):
    return [sorted(map(len, components(sh, T, d))) for d in range(3)]


def exchanges(T, d=1):
    for (i, u), (j, v) in combinations(enumerate(T), 2):
        if u[d] != v[d]:
            continue
        for a, b in [(d - 1, d - 2), (d - 2, d - 1)]:
            x, y = list(u), list(v)
            x[a] ^= y[a]
            y[b] ^= x[b]
            if not all(x) or not all(y):
                continue
            yield (
                [i, j, a % 3],
                tuple(
                    sorted(
                        [z for k, z in enumerate(T) if k not in (i, j)]
                        + [tuple(x), tuple(y)]
                    )
                ),
            )


def run(times, inputs):
    result = []
    for sh, T in HOSTS.items():
        P = profile(sh, T)
        for d in range(3):
            _, S = restrict(sh, T, d, (3, 1), True)
            assert profile(sh, S) == P
        result.append([sh, P])
    sh = (4, 3, 4)
    examples = []
    for _, T, _, _ in old("stacking"):
        T = tuple(map(tuple, T))
        _, scrambled = restrict(sh, T, 0, (15, 7), True)
        blocks = components(sh, T, 0)
        assert (
            profile(sh, scrambled) == profile(sh, T)
            and prices(sh, T)[0] == prices(sh, scrambled)[0]
        )
        rows = []
        for (i, j, k), X in exchanges(T):
            if any(i in b and j in b for b in blocks):
                continue
            check(sh, X)
            c, U = restrict(sh, X, 1, (4, 4))
            r, Z = restrict(c, U, 2, (8, 8))
            cost, end, _ = prices(sh, X)
            rows.append(
                [
                    [i, j, k],
                    profile(sh, X),
                    profile(r, Z),
                    profile(r, end),
                    cost,
                    X,
                    end,
                ]
            )
        examples.append([profile(sh, T), blocks, rows])
    return {"hosts": result, "stacks": examples}
