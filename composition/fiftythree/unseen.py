"""Independent physical and group-action checks of the held generators."""

from collections import Counter

from ._frames import (
    FRAMES,
    MENU,
    addresses,
    basis,
    direct,
    expand,
    hot,
    key,
    old_queries,
    physical,
    product_vector,
)
from .common import old


def diagonal(span):
    # Reconstruct the three endomorphisms from the response subspace
    # without using the generator's order of the four basis rows.
    W = [0] * 16
    for v in span:
        W[v & 15] = v
    assert len(set(W)) == 16
    T = [[v >> k & 15 for v in W] for k in (4, 8, 12)]
    good = all(t[t[u]] == t[u] for t in T for u in (1, 2, 4, 8))
    abelian = all(
        v[t[u]] == t[v[u]] for j, t in enumerate(T) for v in T[:j] for u in (1, 2, 4, 8)
    )
    return good, abelian


def verify():
    R = [set(), set()]
    n = 0
    for d, _, S in old_queries():
        assert all(u.bit_count() <= 11 for u in S)
        R[int(d == 3)].add(tuple(sorted(S)))
        n += 1
    assert n == 43745
    a, b = R
    assert (
        len(a) == old("meta")["train"]
        and [len(a & b), len(b - a)] == old("meta")["distinct"]
    )
    assert sorted(addresses(1)) == sorted(addresses(2))
    cases = {}
    records = []
    for index in (0, 1):
        keys = Counter()
        forms = set()
        counts = Counter()
        frames = Counter()
        for z, variant in addresses(index):
            j, h = divmod(z // FRAMES, 2)
            X = physical(z, variant)
            # Every full input is new, including alternate presentations.
            S = basis(X)
            assert len(S) == 16 and 65535 in S
            t = key(S)
            assert t < 1 << 36 and set(S) == set(basis(expand(t)))
            assert t not in cases or cases[t] == (j, h)
            cases[t] = j, h
            assert tuple(X) not in forms
            forms.add(tuple(X))
            good, commute = diagonal(S)
            y = direct(S)
            assert (not h) == y == (good and commute) == product_vector(X[2])
            kind = len(set(MENU[j]))
            assert hot(X) == (kind == 1)
            assert sum(product_vector(u) for u in S) == sum(
                (1 << v) - 1
                for v in Counter(
                    [7, MENU[j][0], MENU[j][2]] if h else [7, *MENU[j]]
                ).values()
            )
            if not variant:
                frames[t] += 1
            keys[t] += 1
            counts[kind, h, good, commute] += 1
        H = Counter()
        for k, r in frames.items():
            j, h = cases[k]
            mode = len(set(MENU[j]))
            assert r == {1: [168, 8], 2: [6, 2], 3: [1, 1]}[mode][h]
            H[mode, h, r] += 1
        records.append(
            {
                "queries": len(forms),
                "distinct": len(keys),
                "replays": sum(keys.values()) - len(keys),
                "multiplicities": sorted(Counter(keys.values()).items()),
                "orbits": sorted(H.items()),
                "truth": sorted(counts.items()),
            }
        )
    assert len(cases) == sum(t["distinct"] for t in records)
    return {"training": [n, len(a), len(b), len(a & b)], "families": records}


def run(times, inputs):
    return verify()
