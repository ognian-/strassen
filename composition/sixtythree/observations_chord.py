"""One damaged transcript with four possible outsiders and one earlier choice."""

from collections import Counter
from itertools import combinations as choose

from ..sixty.observations_lifts import match, prices, verify
from ..sixtyone.observations_live import difference, direct, past
from ._write import emit


def det(M):
    if not M:
        return 1
    return sum(
        (-1) ** k * v * det([row[:k] + row[k + 1 :] for row in M[1:]])
        for k, v in enumerate(M[0])
        if v
    )


def forest():
    sensors = range(6)
    out = []
    for j in range(2, 6):

        def cov(u, v, j=j):
            if u == v:
                return 1 if u == 1 else 5 if u in (0, j) else 7
            if u in (0, j) or v in (0, j):
                return 2 if {u, v} == {0, j} else 0
            return 2 if 1 in (u, v) else 4

        C = [[cov(u, v) for v in sensors] for u in sensors]

        def T(F, C=C):
            return det([[C[u][v] + (u == v) for v in F] for u in F])

        cuts = []
        for k in (1, 2, 4):
            cuts.append([T(S) for S in choose(sensors, k)])
        assert all(det([r[:i] for r in C[:i]]) > 0 for i in range(1, 7))
        out.append([j, C, *cuts])
    for k, i in [(1, 2), (2, 3), (4, 4)]:
        modal = [
            Counter(v).most_common()[0][0]
            for v in zip(*(r[i] for r in out), strict=True)
        ]
        for row in out:
            diff = [
                x for t, x in enumerate(choose(sensors, k)) if row[i][t] != modal[t]
            ]
            j = row[0]
            assert diff == [
                {1: (j,), 2: (0, j), 4: tuple(t for t in range(1, 6) if t != j)}[k]
            ]
    return out


def live():
    report = []
    for example in past(55, "contingent")["examples"]:
        B = example["bills"]
        r = max(direct(example)["delta"])
        tests = []
        names = [range(8), B[:8]]
        for x in names:
            keys = sorted(set(x))

            def coeff(h, rule, x=x, keys=keys, B=B, r=r):
                flag = [(h >> keys.index(x[i % 8])) & 1 for i in range(16)]
                decisions = [
                    v if rule == 0 else v * (i // 8) if rule == 1 else v ^ (i // 8)
                    for i, v in enumerate(flag)
                ]
                return difference(
                    B + [u + r * v for u, v in zip(B, decisions, strict=True)]
                )[31]

            tests.append(
                [max((coeff(h, j), h) for h in range(1 << len(keys))) for j in range(3)]
            )
        report.append([example["slot"], tests])
    return report


def anchor(n, h):
    d = 2 * n - 3
    G = range(3)
    lows = range(9, n - 3)
    A = [
        [
            2 if j // 3 == i else -2 if j in lows or j in (0, 3, 6) else -4
            for j in range(n)
        ]
        for i in G
    ]

    def val(i, T):
        return sum(A[i][k] for k in T)

    avail = [
        T
        for T in choose(range(n), 2)
        if all(val(i, T) <= 0 for i in G) and sum(val(i, T) == 0 for i in G) < 2
    ]
    assigned = {}
    for i in G:
        Z = [t for t in avail if val(i, t) == 0]
        omit = {(3 * i + 2, n - 4 - j) for j in range(n - 27)}
        assert omit <= set(Z)
        for t in Z:
            if t not in omit:
                assigned[t] = i
    assert len(assigned) == 3 * (d - 2)
    shared = [tuple((3 * i + 1, 9 + j) for i in G) for j in range(h)]
    groups = shared + [(e,) for e in assigned if not any(e in S for S in shared)]
    pins = {((3 * i, 9 + i),): (3 * i, n - 3 + i) for i in G}
    U = set(avail) - set(assigned)
    choices = {
        g: [
            u
            for u in sorted(U)
            if (u == pins[g] if g in pins else u[1] < n - 3)
            and len(set(u).intersection(*map(set, g))) == 1
            and all(val(assigned[e], u) < 0 for e in g)
        ]
        for g in groups
    }
    tops = match(choices)
    assert tops
    sites = [(a, 0) for a in A]
    links = list(choose(G, 2))
    for g in groups:
        for e in g:
            links.append((assigned[e], len(sites)))
        sites.append(prices(n, tops[g], g))
    V = verify(n, sites, links)
    assert (
        V["degrees"][:3] == [d] * 3
        and V["extra"] == 6
        and len(V["cells"]) + 6 == 6 * d - 2 * h
    )
    assert all(sum(n - 3 + i in e for z in V["cells"] for e in z) == 1 for i in G)
    return {
        "n": n,
        "h": h,
        "groups": [[*g, tops[g]] for g in groups],
        "empty": V["empty"],
    }


def run():
    return {
        "forest": forest(),
        "live": live(),
        "triple": [anchor(n, h) for n, h in [(27, 14), (28, 8), (29, 1), (30, 0)]],
    }


if __name__ == "__main__":
    emit(run)
