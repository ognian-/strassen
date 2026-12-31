"""Exact ranks of root-of-unity response gaps, with interval enclosures."""

import itertools

from mpmath.ctx_iv import MPIntervalContext

from ..lvii_pilot.niven import cyclo, divmod_monic


def table(m, integrate):
    iv = MPIntervalContext()
    iv.dps = 50
    N = 2 * m

    def response(k):
        if not k:
            return iv.mpf(1) / 2
        if k == m:
            return 4 * iv.ln(2) - iv.mpf(5) / 2
        theta = iv.pi * k / m
        c = iv.cos(theta)
        return (
            3 * c / 2
            - iv.cos(2 * theta)
            + (1 - c)
            * (
                iv.ln(2 - 2 * c) * iv.cos(2 * theta)
                + (theta - iv.pi) * iv.sin(2 * theta)
            )
        )

    def coordinate(k):
        P = [0] * N
        P[k] += 1
        P[(-k) % N] += 1
        return divmod_monic(P, cyclo(N))[1]

    C = [iv.cos(iv.pi * j / m) for j in range(m + 1)]
    F = [response(j) for j in range(m + 1)]
    T = [coordinate(j) for j in range(m + 1)]
    keys = {}
    values = {(): iv.mpf(0)}
    names = {(): ["equal", 0, 0]}
    for chord in (False, True):
        for i in range(m + 1):
            keys[chord, i, i] = ()
            for j in range(i + 1, m + 1):
                if integrate and not chord:
                    key = ("i", i, j)
                    gap = F[i] - F[j]
                else:
                    k = 24 if chord else 1
                    key = tuple(k * (u - v) for u, v in zip(T[i], T[j], strict=True))
                    gap = k * (C[i] - C[j]) / 12
                assert gap > 0
                keys[chord, i, j] = keys[chord, j, i] = key
                if key in values:
                    assert values[key].a <= gap.b and gap.a <= values[key].b
                else:
                    values[key] = gap
                    names[key] = ["chord" if chord else "tap", i, j]
    order = sorted(values, key=values.get)
    assert all(values[x] < values[y] for x, y in itertools.pairwise(order))
    rank = {k: i for i, k in enumerate(order)}
    scale = 10**14
    labels = []
    for key in order:
        q = values[key] * scale / 2
        if key and isinstance(key[0], int) and not any(key[1:]):
            z = key[0] * scale // 48
            assert q.a <= z + 1 and q.b >= z
        else:
            z = int(q.a)
            assert q >= z and q < z + 1
        labels.append([*names[key], z])
    indices = [
        [[rank[keys[chord, i, j]] for j in range(m + 1)] for i in range(m + 1)]
        for chord in (False, True)
    ]
    return indices, labels
