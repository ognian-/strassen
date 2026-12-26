"""Every distance-two offer against the registered return. No leg contraction."""

from collections import Counter, defaultdict

import numpy as np

from ._licenses import FIRST, OFFERS, N, classes, panel, roles, update


def scan(R):
    D = R.D
    a = update(D, FIRST)
    solo = D > a
    census = defaultdict(Counter)
    parallel = []
    extra = []
    factors = {}
    for i, j in zip(*np.where(D[:, :N] == 2), strict=True):
        u, v = int(i), int(j)
        if (u, v) == FIRST:
            continue
        b = update(D, (u, v))
        both = update(a, (u, v))
        strict = D > b
        common = np.count_nonzero(solo & strict)
        along = np.count_nonzero(both == D - 2)
        new = np.count_nonzero((both < D) & ~solo & ~strict)
        assert not np.any((both == D - 2) & ~(solo & strict))
        assert not np.any(both < D - 2)
        key = (int(R.kind[u]), int(R.kind[v]))
        tally = census[key]
        tally["arcs"] += 1
        tally["overlap"] += int(common > 0)
        tally["extra"] += int(new > 0)
        tally["negative"] += int(common > along)
        tally["two"] += int(along > 0)
        tally["last"] += int(both[:, -1].sum() < D[:, -1].sum())
        tally["synergy"] += int(new)
        tally["compete"] += int(common - along)
        talla = [u, v, int(np.count_nonzero(strict)), int(common), int(along), int(new)]
        if new:
            extra.append(talla)
        if key == (0, 1):
            assert not new and not along and np.array_equal(D[:, -1], both[:, -1])
            # Coupled variants can also pay on a leg touching the
            # intermediate order. Disjoint supports are the invariant.
            active = (strict | solo)[:, :N]
            start, end = active.any(1), active.any(0)
            assert not np.any(start & end) and not np.all(start | end)
            assert not np.any(active[np.ix_(R.kind[:N] == 0, R.kind[:N] == 0)])
            p, q = np.where(strict)
            kinds = sorted(
                set(zip(R.kind[p].tolist(), R.kind[q].tolist(), strict=True))
            )
            talla.append([list(t) for t in kinds])
            assert np.any(solo & ~strict) and np.any(strict & ~solo)
            parallel.append(talla)
    assert all(R.kind[u] == R.kind[v] and R.kind[u] in (0, 1) for u, v, *_ in extra)
    pick = max(parallel, key=lambda a: a[3])
    serial = max(extra, key=lambda a: a[-1])
    assert tuple(pick[:2]) == OFFERS[R.mode]["parallel"]
    assert tuple(serial[:2]) == OFFERS[R.mode]["series"]
    for name, pair in OFFERS[R.mode].items():
        z = classes(R, pair)
        factors[name] = [pair, roles(z[:, :N]), roles(z[:, -1])]
    return {
        "by_orders": [[list(k), dict(v)] for k, v in sorted(census.items())],
        "parallel": parallel,
        "complement": extra,
        "choice": factors,
    }


def run(times, inputs):
    result = []
    for i in range(2):
        R = panel(i)
        S = panel(i + 2)
        for k in ("kind", "edges", "D"):
            assert np.array_equal(getattr(R, k), getattr(S, k))
        assert R.seed == S.seed and R.prefix == S.prefix
        result.append(scan(R))
    return result
