"""Linear sign constraints on a proposed ternary lift, including the zero cells."""

from itertools import product

import numpy as np


def equations(F):
    """Fix the two harmless signs by making the first short and first input entry positive."""
    n = 0
    cells = {}
    variables = []
    for term in F:
        slots = []
        for i, v in enumerate(term):
            factors = []
            for j in np.flatnonzero(v % 2):
                x = 0 if i < 2 and not factors else (1 << n)
                n += int(bool(x))
                factors.append((int(j), x))
            slots.append(factors)
        variables.append(slots)
        for (i, u), (j, v), (k, w) in product(*slots):
            cells.setdefault((i, j, k), []).append(u ^ v ^ w)
    rows = []
    for terms in cells.values():
        z = (len(terms) // 2 % 2) << n
        for t in terms:
            z ^= t
        rows.append(z)
    return n, cells, variables, rows


def eliminate(n, rows):
    """Return original row indices proving a contradiction or an echelon system."""
    P = {}
    for i, z in enumerate(rows):
        bits = 1 << i
        while z:
            p = (z & -z).bit_length() - 1
            if p == n:
                return None, [k for k in range(i + 1) if bits >> k & 1]
            if p not in P:
                P[p] = (z, bits)
                break
            v, u = P[p]
            z ^= v
            bits ^= u
    return {i: x for i, (x, _) in P.items()}, None


def projected(n, P, cells):
    """Enumerate only directions affecting cells of multiplicity at least three."""
    tests = [t for t in cells.values() if len(t) >= 3]
    coords = list(
        dict.fromkeys(r ^ (t[0] if len(t) % 2 == 0 else 0) for t in tests for r in t)
    )

    def solve(i):
        v = 1 << i
        for k in sorted(P, reverse=True):
            if (v & P[k]).bit_count() % 2:
                v ^= 1 << k
        return v

    basis = {}
    for i in range(n):
        if i in P:
            continue
        v = solve(i)
        z = sum(((v & t).bit_count() % 2) << j for j, t in enumerate(coords))
        while z:
            k = z.bit_length() - 1
            if k not in basis:
                basis[k] = (z, v)
                break
            x, y = basis[k]
            z ^= x
            v ^= y
    v = solve(n)
    actions = [u for z, u in basis.values()]
    for i in range(1 << len(actions)):
        if i:
            v ^= actions[(i & -i).bit_length() - 1]
        if all(sum((u & v).bit_count() % 2 for u in t) == len(t) // 2 for t in tests):
            return v, len(actions), i
    return None, len(actions), 2 ** len(actions)


def sign(F, ref):
    n, cells, variables, rows = equations(F)
    _, cert = eliminate(n, rows)
    if cert is not None:
        return None, {"cells": [list(k) for i, k in enumerate(cells) if i in cert]}
    for (slots, _, _), (s, _, _) in zip(variables, ref, strict=True):
        for i, z in slots:
            rows.append(z ^ (int(s[i] != s[slots[0][0]]) << n))
    P, conflict = eliminate(n, rows)
    if conflict:
        raise ValueError("the canonical short signs are infeasible modulo four")
    v, k, j = projected(n, P, cells)
    if v is None:
        raise ValueError("no exact lift with fixed short signs")
    out = []
    for t, slots in zip(F, variables, strict=True):
        term = []
        for a, b in zip(t, slots, strict=True):
            x = np.zeros_like(a)
            for i, z in b:
                x[i] = (-1) ** ((z & v).bit_count() % 2)
            term.append(x)
        out.append(tuple(term))
    return out, {"projection": [k, j]}


def compress(F):
    """A ternary or height-two list, digits offset by two."""
    return ["".join(str(int(v) + 2) for x in t for v in x) for t in F]


def expand(F, h):
    def row(s):
        return np.array([int(a) - 2 for a in s])

    return [(row(s[:4]), row(s[4 : 4 + 4 * h]), row(s[4 + 4 * h :])) for s in F]
