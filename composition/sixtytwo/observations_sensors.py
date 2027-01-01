"""One damaged transcript on a cycle, one genuine post-enable bit."""

from collections import Counter, defaultdict
from itertools import combinations as choose
from itertools import permutations

from ..sixtyone.observations_forest import (
    CYCLE,
    F,
    N,
    can_hide,
    produce,
    relabel,
    survivors,
    tests,
)
from ..sixtyone.observations_live import difference, direct, past
from ._write import emit


def live():
    out = []
    for e in past(55, "contingent")["examples"]:
        d = direct(e)["delta"]
        B = e["bills"]
        rows = []
        for name, key in (
            ("list", e["incoming_type"] * 2),
            ("enable", [0] * 8 + [1] * 8),
            ("price", B),
            ("increment", [v - B[j % 8] for j, v in enumerate(B)]),
            ("joint", list(range(16))),
        ):
            by = Counter()
            for i, x in enumerate(key):
                by[x] += (-1) ** i.bit_count()
            # The sign of this sum suffices, even if the numeric signal had many levels.
            bits = [int(by[x] > 0) for x in key]
            costs = B + [
                v + (max(d) if s else min(d)) for v, s in zip(B, bits, strict=True)
            ]
            coefficient = difference(costs)[31]
            assert coefficient == (max(d) - min(d)) * sum(
                max(0, z) for z in by.values()
            )
            rows.append([name, bits, coefficient])
        out.append([e["slot"], d, rows])
    return out


def candidates(X):
    # Use one representative for the stabilizer of the omitted links.
    G = [
        p
        for p in ([((i + k * j) % 6) for j in N] for k in (1, -1) for i in N)
        if {relabel(p, w) for w in X} == set(X)
    ]
    for k in (4, 5):
        for bad in choose(N, 6 - k):
            if any(relabel(p, bad) < bad for p in G):
                continue
            perm = tuple(x for x in N if x not in bad) + bad
            chart = tuple(map(perm.index, N))
            f = tuple(sorted(relabel(chart, ij) for ij in X))
            for low in (False, True):
                for a, b, v, _ in produce(k, low, f):
                    S, e, _ = tests(k, low, f, a, b, v)
                    if len(S) > 2 or not can_hide(S, e):
                        continue
                    if (
                        not low
                        and k == 5
                        and any(a.count(a[i]) == b.count(b[i]) == 1 for i in range(5))
                    ):
                        continue
                    options = [
                        survivors(f, i)
                        for i in N
                        if a.count(a[i]) == b.count(b[i]) == 1 and v[i] == 0
                    ]
                    Q = []
                    for j in range(len(S), 3):
                        for add in choose([z for z in F if z not in S], j - len(S)):
                            T = S.union(add)
                            if all(T in U for U in options) and all(
                                t in T or u in T for t, u in e
                            ):
                                Q.append(T)
                    if not Q:
                        continue
                    for p in G:
                        rev = tuple(p[t] for t in perm)

                        def trans(P, rev=rev):
                            W = [P[rev.index(i)] for i in N]
                            return tuple(W.index(t) for t in W)

                        labels = tuple(rev[i] for i in range(k, 6))
                        signs = tuple(
                            1 if v[i] > (-2 if low else 0) else -1 for i in range(k, 6)
                        )
                        yield (
                            trans(a),
                            trans(b),
                            labels,
                            signs,
                            [
                                tuple(sorted(F.index(relabel(rev, r)) for r in T))
                                for T in Q
                            ],
                        )


def pairs(x):
    if not x:
        return [(i, i) for i in range(16)]
    if len(x) == 2:
        return [tuple(x), tuple(x[::-1])]
    i = x[0]
    return [(i, i), (i, 15), (15, i)]


def graph():
    choices = defaultdict(set)
    for opt in (-1, 5):
        X = [e for j, e in enumerate(CYCLE) if j != opt]
        for A, B, labels, signs, poss in candidates(X):
            for a, b in (
                permutations(labels)
                if len(labels) == 2
                else [(labels[0], labels[0]), (labels[0], 6), (6, labels[0])]
            ):
                allowed = (
                    [(-signs[labels.index(a)], signs[labels.index(b)])]
                    if len(labels) == 2
                    else [
                        (s, t)
                        for s in (-1, 1)
                        for t in (-1, 1)
                        if (a == 6 or b == 6 or (t - s) * signs[0] >= 0)
                    ]
                )
                changes = {z for X in poss for z in pairs(X)}
                for k in range(6) if opt == 5 else [0]:
                    p = [(i - k) % 6 for i in N]

                    def rev(M, i, p=p):
                        K = [M[p.index(j)] for j in N]
                        return tuple(K.index(v) for v in K), 6 if i == 6 else p[i]

                    u, w = rev(A, a), rev(B, b)
                    if u == w:
                        continue

                    def dx(i, p=p):
                        return F.index(relabel(p, F[i])) if i < 15 else i

                    t = -1 if opt < 0 else CYCLE.index(relabel(p, CYCLE[opt]))
                    for s, r in allowed:
                        if len(labels) == 1:
                            if a == 6 and r != signs[0]:
                                continue
                            if b == 6 and s != -signs[0]:
                                continue
                        J = choices[u, w]
                        K = choices[w, u]
                        for i, j in changes:
                            J.add(
                                (
                                    s if a != 6 else 0,
                                    r if b != 6 else 0,
                                    dx(i),
                                    dx(j),
                                    t,
                                )
                            )
                            K.add(
                                (
                                    r if b != 6 else 0,
                                    s if a != 6 else 0,
                                    dx(j),
                                    dx(i),
                                    t,
                                )
                            )
    return choices


def aligned(V, v0):
    # Compare L and L times received / true singleton. For each chord a
    # disconnected pair gives equality in the determinant bound.
    arcs = []
    equiv = []

    def pair(u, v, e):
        (a, i), _, _ = u
        (b, j), _, _ = v
        z, w = e
        X = (u, i in e)
        Y = (v, j in e)
        if a[z] != a[w] and b[z] != b[w]:
            equiv.append((X, Y))
        elif a[z] != a[w]:
            arcs.append((Y, X))
        elif b[z] != b[w]:
            arcs.append((X, Y))

    for u in V:
        if u[1] > 0:
            arcs.append(((u, True), (u, False)))
        elif u[1] < 0:
            arcs.append(((u, False), (u, True)))
    for u, v in choose(V, 2):
        for e in choose(N, 2):
            if e not in CYCLE:
                pair(u, v, e)

    def feasible():
        values = {x: x for e in arcs + equiv for x in e}
        for u, v in equiv:
            a, b = values[u], values[v]
            values = {x: (a if y == b else y) for x, y in values.items()}
        W = {(values[x], values[y]) for x, y in arcs}
        while W:
            roots = {x for x, y in W} - {y for x, y in W}
            if not roots:
                return False
            W = {(x, y) for x, y in W if x not in roots}
        return True

    if not feasible():
        return False

    def add(k):
        if k == 6:
            return True
        x, y = len(arcs), len(equiv)
        for u, v in choose(V, 2):
            if k not in v0[u, v]:
                continue
            pair(u, v, CYCLE[k])
            if feasible() and add(k + 1):
                return True
            del arcs[x:]
            del equiv[y:]
        return False

    return add(0)


def inspect(G):
    # Project first to partition and singleton damage. Retain all possible four-set errors
    # and both possible signs of the singleton discrepancy in the second pass.
    old = defaultdict(set)
    for (u, v), rows in G.items():
        old[u, v].update(t for *_, t in rows)
    field = defaultdict(set)
    for x, y in old:
        field[x].add(y)
    target = set(range(6))
    candidates0 = []

    def scan(B, U, D):
        if D >= target:
            candidates0.append(B)
        U = U.copy()
        for b in sorted(U):
            U.remove(b)
            scan(B + [b], U & field[b], D.union(*(old[a, b] for a in [*B, b])))

    scan([], set(field), set())
    # Non-maximal cliques may support repeated signatures, including a self-loop.
    keep = set()
    intermediate = set()
    hist = Counter()
    tag = Counter()
    for B in candidates0:
        by = defaultdict(set)
        v0 = defaultdict(set)
        for a in B:
            for b in B:
                for s, r, i, j, t in G.get((a, b), ()):
                    u = a, s, i
                    v = b, r, j
                    by[u].add(v)
                    v0[u, v].add(t)

        def refine(V, Y, D, by=by, v0=v0):
            if D >= target:
                X = tuple(sorted({a for a, _, _ in V}))
                intermediate.add(X)
                if aligned(V, v0):
                    keep.add(X)
                return
            Y = Y.copy()
            for b in sorted(Y):
                Y.remove(b)
                refine(V + [b], Y & by[b], D.union(*(v0[a, b] for a in [*V, b])))

        refine([], set(by), set())
    for X in keep:
        hist[len(X)] += 1
        tags = {int(i < 6 and a.count(a[i]) == 1) for a, i in X}
        tag[tuple(sorted(tags))] += 1
    return {
        "raw": len(candidates0),
        "actual": len(intermediate),
        "unresolved": sorted(keep),
        "sizes": sorted(hist.items()),
        "tag": sorted(tag.items()),
    }


def run():
    return {"forest": inspect(graph()), "physical": live()}


if __name__ == "__main__":
    emit(run)
