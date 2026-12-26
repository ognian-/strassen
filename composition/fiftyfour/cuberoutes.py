"""Convert paths through projective bases into elementary updates of the actual products."""

import numpy as np

from ..fiftythree.rigidboxes import evaluation
from ..fortyseven.common import get
from ._heightpaths import common, local
from ._heights import compress, eliminate, equations, expand
from ._paired import act, canonical, check, factors, groups, height
from .framegraphs import LABELS, adjacency, catalog, lengths, options
from .heightaudit import obstruction, replay
from .ternary import binary, code, inverse, normal

C = (0, 0, 0)
ORDER = (14, 2, 4, 10, 12, 15)
BY_M = (10, 12, 15)


def construct(X, Y, D):
    E = act(canonical(C), X, Y)
    F = list(E)
    for s, k in groups(E).items():
        T = D[s]
        U, d = inverse(T)
        assert abs(d) == 1
        W = np.column_stack([E[i][2] for i in k]) @ T
        B = d * U @ np.vstack([E[i][1] for i in k])
        for r, i in enumerate(k):
            F[i] = (E[i][0], B[r], W[:, r])
    check(C, F)
    return F


def assignment(good, T, v, k, mod=0):
    X, Y = map(np.array, T["frames"][k])
    ids = [tuple(t) for t in T["binary"]]
    assert binary(X.T) == ids[v[0]]
    sets = options(X, Y, good)[mod]
    D = {}
    for s, j in zip(ORDER, v[1:], strict=True):
        for r in sorted(sets[LABELS.index(s)]):
            A = good[r][0]
            N = Y @ A if s in BY_M else A
            if binary(N) == ids[j]:
                D[s] = N.copy()
                break
        assert s in D
    return X, Y, D


def travel(A, B, I, index, adj):
    """Shortest path of column operations to the projective class of B."""
    goal = index[code(normal(B))]
    dist = lengths(adj, I, [goal])
    k = index[code(normal(A))]
    A = A.copy()
    while k != goal:
        dest = next(j for j in adj[k] if j in dist and dist[j] == dist[k] - 1)
        i, j, z = adj[k][dest]
        T = normal(A)
        # Match the normalized columns back to physical addresses.
        a, b = [
            next(q for q, r in enumerate(A.T) if np.array_equal(abs(r), abs(T[:, p])))
            for p in (i, j)
        ]
        for sign in (z, -z):
            N = A.copy()
            N[:, a] += sign * N[:, b]
            if index.get(code(normal(N))) == dest:
                yield a, b, sign
                A = N
                k = dest
                break
        else:
            raise AssertionError("unrealized basis edge")


def itinerary(X, Y, D, good):
    adj = adjacency(good)
    index = {code(A): i for i, (A, B) in enumerate(good)}
    F = construct(X, Y, D)
    G = groups(F)
    assert height(F) == 1
    route = []
    for T in (D[14].copy(), np.eye(3, dtype=int)):
        exact = options(X, Y, good)[0]
        for s, I in zip(LABELS, exact, strict=True):
            left = X if s in BY_M else np.eye(3, dtype=int)
            for i, j, z in travel(left @ D[s], left @ T, I, index, adj):
                a, b = G[s][i], G[s][j]
                D[s][:, i] += z * D[s][:, j]
                local(F, a, b, z)
                route.append((1, a, b, z))
        for i, j, z in travel(
            (X @ T).T, np.eye(3, dtype=int), range(len(good)), index, adj
        ):
            X[i] += z * X[j]
            Y[:, j] -= z * Y[:, i]
            common(F, i, j, z)
            route.append((0, i, j, z))
    return route


def matched(T, v):
    return next(t[2:] for t in T["choices"] if t[:2] == v[:2])


def resolve(T, G, v):
    e = G["frames"]

    def ok(k):
        return all(m >> j & 1 for m, j in zip(e[k][1], v[2:6], strict=True))

    return [k for k in matched(T, v) if ok(k)]


def route(T, G, v):
    good = catalog(T)
    choices = resolve(T, G, v)
    k = min(choices, key=lambda a: G["frames"][a][0])
    X, Y, D = assignment(good, T, v, k)
    F = construct(X, Y, D)
    saved = compress(F)
    path = itinerary(X, Y, D, good)
    bill = replay(C, F, path, 1)
    return {
        "instance": v,
        "compatible": choices,
        "frame": k,
        "list": saved,
        "path": path,
        "bill": bill,
    }


def bad_modular(T, G):
    for i, j, *K in T["choices"]:
        for k in K:
            _, A, B, _ = G["frames"][k]
            if A == B:
                continue
            r = next(q for q, (x, y) in enumerate(zip(A, B, strict=True)) if x != y)
            diff = A[r] ^ B[r]
            v = [i, j, j, j, j, j, j]
            v[2 + r] = (diff & -diff).bit_length() - 1
            X, Y, D = assignment(catalog(T), T, v, k, 1)
            F = construct(X, Y, D)
            short = [tuple((x + 1) % 4 - 1 for x in t) for t in F]
            bad = evaluation(short) - evaluation(F)
            assert height(short) == 1 and bad.any() and not (bad % 4).any()
            good = route(T, G, v)

            assert k not in good["compatible"] and factors(short) == factors(
                expand(good["list"], 3)
            )
            return {
                "modular": k,
                "list": compress(short),
                "errors": int(np.count_nonzero(bad)),
                "price": int(np.max(abs(bad))),
                "resolved": good,
            }
    raise AssertionError("all local sign choices lifted")


def one_change(T, G, v):
    """Use a failed one-label test to certify an actual tensor obstruction."""
    assert not resolve(T, G, v)
    ids = [tuple(t) for t in T["binary"]]
    bases = catalog(T)
    A, B = next((X, Y) for X, Y in bases if binary(X) == ids[v[0]])
    D = {
        s: next(X for X, Y in bases if binary(X) == ids[j])
        for s, j in zip(ORDER, v[1:], strict=True)
    }
    F = construct(A.T, B.T, D)
    n, cells, _, rows = equations(F)
    _, proof = eliminate(n, rows)
    assert proof
    Z = [tuple(x % 2 for x in t) for t in F]
    S = [list(u) for j, u in enumerate(cells) if j in proof]
    obstruction(Z, S)
    return {"instance": v, "binary": compress(Z), "cells": S}


def run(times, inputs):
    T = get("ternary", inputs)
    G = get("framegraphs", inputs)
    H = get("heights", inputs)
    rows = {(n, c): v for n, c, v in H["examples"]}
    return {
        "forced": route(T, G, rows[4, 1]),
        "obstructed": one_change(T, G, rows[1, 2]),
        "modular": bad_modular(T, G),
    }
