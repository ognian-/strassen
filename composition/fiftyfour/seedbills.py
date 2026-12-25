"""Separate remembered histories from a register required to be a mask function."""

from collections import Counter, defaultdict

from ._lights import Lights


def names(g):
    return {
        x: "".join(g.name[j] for j in g.axes if (g.base ^ x) >> j & 1)
        for B in g.dates
        for x in B
    }


def last(D, F, states, width):
    # No continuation obligation here except those imposed by the same
    # state and input having been used before the last date.
    costs = {s: 0 for s in states[0]}
    T = {}
    for B in states[1:3]:
        for s in B:
            costs[s] = max(costs[p] + (D[p] ^ D[s]).bit_count() for p, a in F[s])
            for p, a in F[s]:
                assert T.setdefault((D[p], a), D[s]) == D[s]
    old = set(D.values())
    A = {}
    for s in sorted(states[3]):
        V = set(range(1 << width))
        for p, a in F[s]:
            v = D[p]
            if (v, a) in T:
                V &= {T[v, a]}
            V = {i for i in V if costs[p] + (i ^ v).bit_count() <= 3}
        A[s] = sorted(V, key=lambda t: (t in old, t))
    M = {}

    def add(s, seen):
        for i in A[s]:
            if i in seen:
                continue
            seen.add(i)
            if i not in M or add(M[i], seen):
                M[i] = s
                return True
        return False

    assert all(add(s, set()) for s in sorted(A, key=lambda s: len(A[s])))
    assert len(M) == len(states[3])
    return {**D, **{s: y for y, s in M.items()}}


def close(g, C, width):
    # Least deterministic closure of equal colors in a partial diagram.
    rep = {x: x for x in g.nodes}
    group = {x: [x] for x in g.nodes}
    col = C.copy()
    nxt = {x: T.copy() for x, T in g.next.items()}
    roots = {}
    pending = []
    for x, c in C.items():
        pending.append((roots.setdefault(c, x), x))
    while pending:
        u, v = pending.pop()
        a, b = rep[u], rep[v]
        if a == b:
            continue
        assert a not in col or b not in col or col[a] == col[b]
        if len(group[a]) < len(group[b]):
            a, b = b, a
        if b in col:
            col[a] = col.pop(b)
        for y in group[b]:
            rep[y] = a
        group[a].extend(group.pop(b))
        for j, z in nxt.pop(b).items():
            if j in nxt[a]:
                pending.append((nxt[a][j], z))
            else:
                nxt[a][j] = z
    # Keep one auxiliary code for each remaining component with a route
    # back to a named component. The complement is forward closed.
    active = set(col)
    while Z := {
        x
        for x, U in nxt.items()
        if x not in active and any(rep[y] in active for y in U.values())
    }:
        active.update(Z)
    assert len(active) < 1 << width
    codes = iter(sorted(set(range(1 << width)) - set(col.values())))
    for a in sorted(active - col.keys(), key=lambda x: min(group[x])):
        col[a] = next(codes)
    sink = next(codes)
    allcolors = {x: col.get(rep[x], sink) for x in g.nodes}
    T = {}
    for x, i, y in g.edges:
        assert T.setdefault((allcolors[x], i), allcolors[y]) == allcolors[y]
    assert all(allcolors[x] == c for x, c in C.items())
    return T, [len(group), len(roots), len(active), sink]


def single(g, N, width, d):
    bits = dict(zip("bdfhk", [4, 8, 16, 32, 64], strict=True), e=0, a=0, c=0)
    S = [{N[x] for x in B} for B in g.dates]
    D = {}
    for s in sorted(set.union(*S[:3])):
        if set(s) <= bits.keys():
            D[s] = sum(bits[i] for i in s) ^ (
                1 if "a" in s and "c" in s else 3 * int("c" in s)
            )
    if d == 2:
        D.update(chk=3, ael=2, ahm=0, ako=66, cei=6, chm=34, cko=99)
    else:
        D.update(ael=0, ahm=34, ako=192, cei=2, chm=163, cko=195)
        F = defaultdict(list)
        for x, i, y in g.edges:
            if y in N:
                F[N[y]].append((N[x], i))
        D = last(D, F, S, width)
    assert all(len({D[s] for s in B}) == len(B) for B in S[: d + 1])
    C = {x: D[s] for x, s in N.items() if len(s) <= d + 1}
    T, sizes = close(g, C, width)
    Q = g.buy([C[x] for x in g.seed], width, lambda r, i: T[r, i], d)
    assert Q["graph"][-1] == [(1, len(g.nodes))]
    assert Q["price"] == width + 8 + d and all(z[4][1] == 0 for z in Q["dates"])
    return {
        "codes": D,
        "sizes": sizes,
        "table": sorted([*p, v] for p, v in T.items()),
        "certificate": Q,
    }


def opposite(g, N):
    # Work in the branch missing label a. Its partner exchanges a,c
    # and i,l. Give the partner the antipodal region of the seven-cube.
    M = [{N[x] for s, w, x in H if N[g.seed[s]] == "a"} for H in g.H]
    F = defaultdict(list)
    for x, i, y in g.edges:
        if y in N and N[x].startswith("a"):
            F[N[y]].append((N[x], i))
    A = dict(zip("bdefhk", [1, 2, 4, 8, 16, 32], strict=True), a=0, c=0)
    D = {
        s: sum(A[j] for j in s) for s in sorted(set.union(*M[:3])) if set(s) <= A.keys()
    }
    D.update(ael=68, ahm=80, ako=96)
    D = last(D, F, M, 7)
    assert max(map(int.bit_count, D.values())) == 3
    T = {}
    cross = str.maketrans("acil", "cali")

    def index(s, x):
        if N[g.seed[s]] == "a":
            return D[N[x]]
        return D["".join(sorted(N[x].translate(cross)))] ^ 127

    cuts = []
    for d, H in enumerate(g.H):
        masks = defaultdict(set)
        arrival = {}
        flips = []
        for s, w, x in H:
            t = g.seed[s]
            bill = 0
            c = index(s, t)
            for i in w:
                t = g.next[t][i]
                v = index(s, t)
                assert T.setdefault((c, i), v) == v
                bill += (c ^ v).bit_count()
                c = v
            assert arrival.setdefault(c, x) == x and t == x
            masks[x].add(c)
            flips.append(bill)
            g.trace(x, ("run", g.resume(x)))
        assert max(flips) <= d
        cuts.append(
            [
                len(H),
                len(arrival),
                sorted(Counter(map(len, masks.values())).items()),
                max(flips),
                sum(flips),
                sorted(arrival.items()),
            ]
        )
    seen = defaultdict(set)
    origin = [index(s, x) for s, x in enumerate(g.seed)]
    for s, x in enumerate(g.seed):
        seen[x].add(origin[s])
    steps = 0
    for x in sorted(g.nodes, key=int.bit_count, reverse=True):
        assert seen[x]
        for j, y in g.next[x].items():
            for c in seen[x]:
                seen[y].add(T.get((c, j), c))
                steps += 1
    assert cuts[3][1] == 114
    return {
        "initial": origin,
        "words": D,
        "cuts": cuts,
        "table": sorted([*p, v] for p, v in T.items()),
        "steps": steps,
    }


def run(times, inputs):
    g = Lights()
    N = names(g)
    return {
        "two": single(g, N, 7, 2),
        "three": single(g, N, 8, 3),
        "antipodal": opposite(g, N),
    }
