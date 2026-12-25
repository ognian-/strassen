"""Parity of occupied cells modulo the span of realizable interval exchanges."""

from itertools import combinations

from ._swaps import successors


def reduce_row(basis, v):
    # The leading bits of rows are unique and strictly decrease on reduction.
    y = 0
    while v:
        t = 1 << (v.bit_length() - 1)
        if t in basis:
            v ^= basis[t]
        else:
            y |= t
            v ^= t
    return y


def rectangles(G):
    D = successors(G)
    active = {}
    edits = set()
    for i, row in enumerate(G):
        U = {}
        for x, y in combinations(sorted(row), 2):
            h = x ^ y
            if h.bit_count() != 2:
                continue
            R = 0
            for u in row[x]:
                for v in row[y]:
                    if u == v:
                        R |= 1 << i
                    elif u ^ v == h:
                        R |= active.get((u, v), 0)
            if R:
                U[x, y] = R
                if i + 1 == len(G) or set(D[i + 1][x]) & set(D[i + 1][y]):
                    while R:
                        edits.add(((R & -R).bit_length() - 1, i, h))
                        R -= R & -R
        active = U
    return sorted(edits)


def parity(G):
    width = max(x.bit_length() for row in G for x in row)
    basis = {}
    changes = rectangles(G)
    for a, b, h in changes:
        x = reduce_row(basis, sum(h << (width * i) for i in range(a, b + 1)))
        if x:
            basis[1 << (x.bit_length() - 1)] = x
    rows = [
        {x: reduce_row(basis, x << (i * width)) for x in row} for i, row in enumerate(G)
    ]
    return len(changes), len(basis), rows


def classify(G, M):
    D = {0: {0: (1, ())}}
    for row, U in zip(G, M):
        V = {}
        for y, Q in row.items():
            R = {}
            for x in Q:
                for r, (n, p) in D[x].items():
                    s = r ^ U[y]
                    if s in R:
                        R[s] = (R[s][0] + n, R[s][1])
                    else:
                        R[s] = (n, (*p, y))
            V[y] = R
        D = V
    return D[0]


def edgeparity(G):
    D = successors(G)
    # A two-track path enters when the masks first differ and exits on
    # their first agreement. Keep all incoming arcs to reachable pairs.
    charge = []
    mask = 1
    for row in G:
        C = {}
        for y, Q in row.items():
            for x in Q:
                C[x, y] = mask
                mask <<= 1
        charge.append(C)
    pot = {None: 0}
    incoming = []
    relations = []
    for i, row in enumerate(G):
        U = {}
        for x, y in combinations(sorted(row), 2):
            h = x ^ y
            if h.bit_count() != 2:
                continue
            R = []
            for u in row[x]:
                for v in row[y]:
                    if u == v:
                        q = None
                    elif u ^ v == h and (i - 1, u, v) in pot:
                        q = (i - 1, u, v)
                    else:
                        continue
                    R.append((q, charge[i][u, x] ^ charge[i][v, y]))
            if not R:
                continue
            a = (i, x, y)
            U[a] = R
            pot[a] = pot[R[0][0]] ^ R[0][1]
            for z in set(D[i + 1][x]) & set(D[i + 1][y]):
                relations.append((a, charge[i + 1][x, z] ^ charge[i + 1][y, z]))
        incoming.append(U)
    basis = {}

    def add(u, q, w):
        t = reduce_row(basis, pot[u] ^ pot[q] ^ w)
        if t:
            basis[1 << (t.bit_length() - 1)] = t

    seen = set()
    for a, z in relations:
        add(a, None, z)
        seen.add(a)
    for U in reversed(incoming):
        for a, L in U.items():
            if a in seen:
                for q, v in L:
                    add(q, a, v)
                    seen.add(q)
    return (
        len(pot) - 1,
        len(basis),
        [{k: reduce_row(basis, v) for k, v in C.items()} for C in charge],
    )


def by_edge(G, M):
    D = {0: {0: (1, ())}}
    for row, U in zip(G, M):
        V = {}
        for y, Q in row.items():
            R = {}
            for x in Q:
                for r, (n, p) in D[x].items():
                    s = r ^ U[x, y]
                    if s in R:
                        R[s] = (R[s][0] + n, R[s][1])
                    else:
                        R[s] = (n, (*p, y))
            V[y] = R
        D = V
    return D[0]
