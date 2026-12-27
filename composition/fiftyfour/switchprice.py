"""Common and hidden data on the four-step switch family."""

from collections import Counter, defaultdict
from itertools import combinations, pairwise

from ..liv_pilot.flows import (
    cyclic,
    cyclic_signs,
    lags,
    punctures,
    switches,
    velocities,
    winding,
)
from ._switchreads import early, fixed, late_summary


def skip(n, x):
    if n % 2 == 0:
        return 0
    if n < 5:
        return None
    if (x & 1) == (x >> 1 & 1):
        u, v = 0, 1
    elif (x & 1) == (x >> 3 & 1):
        u, v = 0, 3
    else:
        u, v = 1, 3
    j = ((u + v) * ((n + 1) // 2)) % n
    assert j != 0 and j != 1 and (v == 1 or j != 3)
    return j


def physical(n):
    A = defaultdict(list)
    B = defaultdict(list)
    periodic = {}
    pairs = {}
    linear = set()
    edge = set()
    for x in range(1 << n):
        w = tuple(2 * (x >> j & 1) - 1 for j in range(n))
        ids, parents, z = switches(w)
        line = [0]
        for j, h in enumerate(parents, 1):
            line.append(line[h] + ids[j] - ids[h])
        linear.add(tuple(line))
        T = velocities(z)
        F = lags(T)
        G = cyclic(F)
        edges = tuple(sorted(pairwise(z)))
        edge.add(edges)
        C = cyclic_signs(w)
        # One marked first displacement of the chosen pair, or its ordered
        # edge type, supplies exactly the sign at the requested site.
        for j, p in enumerate(punctures(n)):
            t = z[4 * j + 2][0] - 4 * j - 2
            assert t == w[j] == 2 * winding(z, p) + 1
            assert int((T[4 * j], T[4 * j + 1]) == ((1, 0), (2, 2))) == int(w[j] > 0)
        assert periodic.setdefault(C, G) == G
        key = min(w, tuple(-u for u in w[::-1]))
        assert pairs.setdefault(key, F) == F
        B[F].append(x)
        A[G].append(x)
    assert len(edge) == 1 << n and len(linear) == 1
    assert len(pairs) == len(B) and len(periodic) == len(A)
    return list(A.values()), list(B.values())


def differences(groups):
    return {x ^ y for S in groups for x, y in combinations(S, 2)}


def smallest(n, U):
    return min(d.bit_count() for d in range(1 << n) if all(d & z for z in U))


def support(n, A, B):
    full = (1 << n) - 1
    pairs = {1 << i | 1 << (n - 1 - i) for i in range(n // 2)}
    C = differences(A)
    D = differences(B)
    assert C == {i for i in range(1, 1 << n) if n % 2 or i.bit_count() % 2 == 0}
    if n % 2:
        assert (1 << (n // 2)) in D and all(x >> (n // 2) & 1 for x in D)
    else:
        assert pairs <= D and all(any(x & p == p for p in pairs) for x in D)
    # Exhaust early masks before optimizing requests.
    costs = [smallest(n, C), smallest(n, D)]
    assert costs == [n - int(n % 2 == 0), 1 if n % 2 else n // 2]
    witnesses = {}
    for S in A:
        for x in S:
            j = skip(n, x)
            visible = full if j is None else full ^ (1 << j)
            assert witnesses.setdefault((S[0], visible, x & visible), x) == x
    # A signed time reference, including its integer range.
    weights = [1 << min(j, n - 1 - j) for j in range(n)]
    if n % 2:
        weights = [int(j == n // 2) for j in range(n)]
    for S in B:
        J = [sum((2 * (x >> j & 1) - 1) * w for j, w in enumerate(weights)) for x in S]
        assert (J == [0]) if len(S) == 1 else (J[0] and J[0] == -J[1])
    return {
        "masks": costs,
        "differences": [len(C), len(D)],
        "phase_max": sum(weights),
        "one_lost": [n if n % 2 == 0 else 2 * n, 2 * costs[1]],
    }


def panel(n):
    A, B = physical(n)
    out = support(n, A, B)
    for k, F in (("periodic", A), ("full", B)):
        E = early(n, F)
        L = late_summary(n, F)
        M = Counter(fixed(n, S) for S in F)
        if k == "full":
            m = n // 2
            if n % 2:
                assert E[:3] == [1, 1 << n, 1 << n]
            else:
                h = max(m - 3, 0)
                assert E[:3] == [m, 4 * (1 << n) + (m - h - 4) * (1 << (n - h)), m << n]
            assert L["by_class"][:2] == [1, (1 << n) - (0 if n % 2 else 1 << m)]
        else:
            assert E[0] == L["by_class"][0] == (n if n in (1, 3) else n - 1)
        out[k] = {
            "classes": len(F),
            "largest": max(map(len, F)),
            "early": E,
            "late": L,
            "fixed_after": sorted(M.items()),
        }
    if n % 2 == 0:
        # All rotations are present. Losing any one is the same experiment.
        E = early(n, A, 0)
        L = late_summary(n, A, 0)
        assert E[0] == L["by_class"][0] == n - 1
        out["periodic_damaged"] = {"early": E, "late": L}
    return out


def run(times, inputs):
    return [panel(n) for n in range(1, 13)]
