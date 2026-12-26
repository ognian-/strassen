"""Rank minors and the actual parameter derivatives of all sixteen ordered blocks."""

from itertools import product

import numpy as np

from ._paired import canonical, pack


def bits(x):
    return sum(1 << int(i) for i in np.flatnonzero(x.ravel() % 2))


def minor(columns):
    rows = {}
    for i, x in enumerate(columns):
        while x:
            k = x.bit_length() - 1
            if k not in rows:
                rows[k] = (x, i)
                break
            x ^= rows[k][0]
    return [
        hex(sum(1 << k for k in keys)) for keys in (rows, [i for x, i in rows.values()])
    ]


def block(v, u):
    V, U = [{pack(s): (s, b, w) for s, b, w in canonical((a,))} for a in (v, u)]
    shared = sorted(V.keys() & U.keys())
    # Order dot B by output labels, dot W by input labels, then dot D by shared labels.
    E = np.eye(4, dtype=int)

    def cell(a, w, b):
        return bits(np.einsum("i,j,k->ijk", a, w, b))

    columns = [cell(s, w, e) for s, b, w in V.values() for e in E]
    columns += [cell(s, e, b) for s, b, w in U.values() for e in E]
    columns += [cell(e, V[s][2], U[s][1]) for s in shared for e in E]

    def variable(t, s, x):
        start = (0, 24, 48)[t] + 4 * list((V, U, shared)[t]).index(s)
        return pack(x) << start

    def common(slots):
        return sum(variable(0, s, b * slots) for s, (_, b, _) in V.items()) + sum(
            variable(1, s, w * slots) for s, (_, _, w) in U.items()
        )

    # Common X on K. Each shared label has independent input and output gauges.
    generators = [common([0, 1, 0, 1])]
    for s in shared:
        middle = variable(2, s, V[s][0])
        generators.extend(
            [middle ^ variable(0, s, U[s][1]), middle ^ variable(1, s, V[s][2])]
        )
    if u == v:
        for leg, short in [(1, [0, 0, 1, 1]), (0, [0, 1, 0, 1])]:
            # On the long side P acts on bit 1 of w, Q on bit 1 of b.
            generators.append(
                sum(
                    variable(leg, s, V[s][2 if leg else 1] * [0, 0, 1, 1])
                    ^ variable(2, s, V[s][0] * short)
                    for s in shared
                )
            )
    for z in generators:
        r = 0
        for j, c in enumerate(columns):
            if z >> j & 1:
                r ^= c
        assert not r
    cert = minor(columns)
    frozen = minor(columns[:48])
    ranks = [int(k, 16).bit_count() for k in [cert[0], frozen[0], minor(generators)[0]]]
    p = len(shared)
    assert ranks == [47 + 2 * p - 2 * int(v == u), 47 - p, 1 + 2 * p + 2 * int(v == u)]
    return {
        "corners": [v, u],
        "shared": shared,
        "ranks": ranks,
        "minor": cert,
        "fixed": frozen,
        "generators": [hex(x) for x in generators],
    }


def run(times, inputs):
    return {"blocks": [block(v, u) for v, u in product(range(4), repeat=2)]}
