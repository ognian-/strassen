"""Independent binary projections on the LIII port construction."""

from functools import cache
from itertools import chain, permutations

from ..fiftyone.persistent import children, orbit, restrict
from ..fiftythree.lineage import (
    check,
    connected,
    distribute,
    indices,
    join,
    locals_at,
    segment,
    shear,
)
from ..fiftytwo.seams import winners


# I, C, D. C deletes the last column direction in the current chart.
def restrict_once(sh, t, d):
    last = 1 << (sh[2] - 1)
    return restrict(sh, t, *[(1, (4, 4)), (2, (last, last)), (2, (3, 6))][d])


def cut(n, t, order):
    sh = (4 * n, 3, 4)
    for d in order:
        sh, t = restrict_once(sh, t, d)
    return sh, tuple(sorted(t))


def stages():
    for mask in range(8):
        yield tuple(j for j in range(3) if mask >> j & 1)


def policies():
    # The thirteen ordered partitions of the three cuts.
    for pi in permutations(range(3)):
        for mask in range(4):
            q = [[]]
            for i, v in enumerate(pi):
                if i and mask >> (i - 1) & 1:
                    q.append([])
                q[-1].append(v)
            if all(a == sorted(a) for a in q):
                yield tuple(map(tuple, q))


@cache
def shortest(n, T, policy):
    S = (4 * n, 3, 4)
    W = (T,)
    ledger = []
    for group in policy:
        for d in group:
            Q = [restrict_once(S, t, d) for t in W]
            W = tuple(sorted({t for _, t in Q}))
            S = Q[0][0]
        F = {a for t in W for a in winners(t)}
        m = min(map(len, F))
        W = tuple(sorted(a for a in F if len(a) == m))
        ledger.append((m, len(W)))
    return W, tuple(ledger)


def parts(E):
    G, owners = distribute(E)
    n = len(owners)
    edge = [tuple(sorted(segment(n, i, i + 1))) for i in range(0, n, 2)]
    local = [locals_at(n, i, side) for i, (side, _) in enumerate(owners)]
    pivots = [join(n, q, v[0]) for v, q in G.items()]
    return G, owners, edge + local + pivots


def terms(E, policy, choice=0):
    G, O, U = parts(E)
    n = len(O)
    sh = cut(n, (), tuple(chain.from_iterable(policy)))[0]
    T = []
    for g in U:
        W = shortest(n, g, policy)[0]
        T.extend(W[choice % len(W)])
    return sh, shear(n, G, sh, T)


def physical(E, policy, choice=0):
    G, O, _ = parts(E)
    sh, T = terms(E, policy, choice)
    check(sh, T)
    assert connected(sh, T) and not list(children(T))

    def vertices(z):
        return {O[j % sh[0] // 4] for j in indices(z)}

    marks = {}
    for e in range(len(E)):
        (z,) = [z for _, _, z in T[2 * e : 2 * e + 2] if len(vertices(z)) == 2]
        assert vertices(z) == set(O[2 * e : 2 * e + 2])
        marks[e] = z
    assert all(len(vertices(z)) == 1 for _, _, z in T[2 * len(E) :])
    shared = []
    for v, I in G.items():
        w = marks[I[0] // 2]
        for j in I[1:]:
            w &= marks[j // 2]
        w = sum(1 << j for j in indices(w) if O[j % sh[0] // 4] == v)
        assert w and any(z & w for _, _, z in T[2 * len(E) :])
        shared.append([v, w])
    return T, list(marks.values()), shared


def family(n, t, J):
    # A prior merge projects to an allowed merge, cancellation, or identity.
    U = orbit(cut(n, t, J)[1])[0]
    core = tuple(sorted(set.intersection(*map(set, U))))
    return set(chain.from_iterable(U)), core, U
