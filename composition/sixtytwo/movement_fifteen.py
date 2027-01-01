"""Finite six-drop calendars on an invariant union of closed height intervals."""

import itertools
from fractions import Fraction as Q
from math import ceil

from ..sixtyone import movement_zero as z
from ._write import emit

D = 10000


def atlas():
    lo, hi = Q("1.01"), Q("1.79")
    moves = [
        (D * l, D * h, u, 2 ** len(u), 3 ** u.count("1"), -D * z.old.update(0, 0, u))
        for l, h, u in z.parts(lo, hi)
        if u[0] == "0" and len(u) <= 15
    ]
    cells = [[10100, 17900]]
    trace = []
    for _ in range(10):
        choices = []
        for a, b, u, m, p, r in moves:
            for j, (s, t) in enumerate(cells):
                l, h = max(a, Q(s * m + r, p)), min(b, Q(t * m + r, p))
                if int(l) + 1 < ceil(h) - 1:
                    choices.append((l, h, u, j))
        nxt = []
        for l, h, _, _ in sorted(choices):
            a, b = int(l) + 1, ceil(h) - 1
            if nxt and a <= nxt[-1][1]:
                nxt[-1][1] = max(b, nxt[-1][1])
            else:
                nxt.append([a, b])
        trace.append(len(nxt))
        if nxt == cells:
            break
        cells = nxt
    else:
        raise AssertionError
    proof = []
    for i, (l, h) in enumerate(cells):
        while l < h:
            stop, start, u, j = max(
                (b, a, u, j) for a, b, u, j in choices if a < l and b > l + 1
            )
            r = min(h, ceil(stop) - 1)
            assert l < r
            a, b = (l + start) / 2, (r + stop) / 2
            cuts = [a, b]
            if l == 17380:
                assert r == 17611
                cuts = [Q(173799, 10), Q(173799 + 176111, 20), Q(176111, 10)]
            for left, right in itertools.pairwise(cuts):
                if left != cuts[0]:
                    left -= Q(1, 100)
                if right != cuts[-1]:
                    right += Q(1, 100)
                assert start < left < right < stop
                ev = z.chart(left / D, right / D, u)
                proof.append([i, j, *ev])
            assert cuts[0] < l <= r < cuts[-1]
            l = r
    return cells, trace, proof


def sample(prefix, seed, atlas, first, steps):
    w = prefix
    target, trace = z.old.evolve(w, seed, 39)
    P, M, k, _ = trace[-1]
    track = []
    for step in range(steps):
        n = len(w)
        height = Q(P, 1 << n)
        if not step:
            u, q = first
            t = (q + pow(3, k, 1 << len(u)) * z.library()[u][0]) % (1 << len(u))
        else:
            _, _, lo, hi, u, _, _, rank = next(
                row for row in atlas if Q(row[2]) < height < Q(row[3])
            )
            v = pow(3, k, 1 << len(u))
            comp = z.rivals(Q(lo), Q(hi), u)
            t = next(
                t
                for t in rank
                if all(z.old.weights(j)[(t + v * y) % (1 << j)] < d for j, y, d in comp)
            )
            q = (t - v * z.library()[u][0]) % (1 << len(u))
        c = z.old.code(t, len(u))
        for j, b in enumerate(c, n):
            M = M * 3 if b == "1" else M + (1 << j)
        P = z.old.update(P, n, u)
        target += c
        w += u
        k -= 6
        track.append([u, c, q])
    n = len(w)
    modulus = 1 << n
    value = -M * pow(P, -1, modulus) % modulus
    delta = seed - k
    assert pow(3, k, 1 << 39) == value % (1 << 39)
    for i in range(39, n):
        if pow(3, k, 2 << i) != value % (2 << i):
            k += 1 << (i - 2)
    K = k + delta
    if K < 4 * n + 120:
        K += 1 << (n - 2)
    assert (K - seed) % (1 << 37) == 0
    actual, trace = z.old.evolve(w, K, n)
    assert target == actual
    y = 0
    for h, b in enumerate(reversed(w), 1):
        y = (2 * y - int(b)) * pow(3, -int(b), 1 << h) % (1 << h)
    X = y + modulus
    assert (
        z.old.code(X, n) == w
        and z.old.code(((X + 5) * pow(3, K, modulus) - 1) % modulus, n) == target
    )
    err = 3 ** (2 * n)

    def bounds(j):
        p, m, g, _ = trace[j - 1]
        assert g > 2 * n and m >= 0
        return Q(p, 1 << j), Q(p * err + m, err << j)

    for j in range(1, n + 1):
        a, b = bounds(j)
        assert Q(1, 250) < a <= b < Q("5.45")
    j = len(prefix)
    for u, c, q in track:
        a, b = bounds(j)
        _, _, k, r = trace[j - 1]
        assert (
            r % (1 << len(u)) == q and u[0] == "0" and u.count("1") - c.count("1") == 6
        )
        hits = []
        for v, (x, d, l, h) in z.library().items():
            m = len(v)
            if v[0] != "0" or m > len(u) or b < l or h < a:
                continue
            if z.old.weights(m)[(pow(3, k, 1 << m) * x + q) % (1 << m)] >= d:
                assert l < a and b < h
                hits.append(v)
        assert hits == [u]
        j += len(u)
    return {"K": K, "X": X, "n": n, "trail": track}


def run():
    cells, trace, charts = atlas()
    assert len(cells) == 22 and len(charts) == 60
    src = z.old.read("movement_entry", 58)["entrance"]
    w, _mod, roots = src["progressions"][-1]
    old = z.old.read("movement_zero", 61)["partial"]
    original = z.old.read("movement_collatz", 60)["offers"]
    results = []
    for row, prior in zip(old["starts"], original, strict=True):
        prefix = w + row["first"]
        n = len(prefix)
        P, _, k, r = z.old.evolve(prefix, roots[0][0], 39)[1][-1]
        assert len(roots) == 42 and all(
            (v[0], v[2] % 32768, v[3]) == (P, 7020, 0)
            for root in roots
            for v in [z.old.evolve(prefix, root[0], 39)[1][-1]]
        )
        # All first stops with unrestricted references.
        _, ties = z.old.population(n, P, k, r, 39 - n)
        assert z.old.stats(ties) == prior["ties"]
        assert max(d for u, q, d in ties) == (0 if n == 38 else 4)
        head = row["sample"]["trail"][0]
        u, _c, q = head
        first = Q(z.old.update(P, n, u), 1 << (n + len(u)))
        assert any(l < D * first < h for l, h in cells)

        def short(x):
            return [
                (v, (3 ** v.count("1") * x + z.old.update(0, 0, v)) / (1 << len(v)))
                for v, (_, t, l, h) in z.library().items()
                if len(v) <= 14 and v.count("1") - t == 6 and l < x < h
            ]

        test = short(Q(P, 1 << n))
        assert not any(short(y) for _, y in test)
        results.append(
            {
                "entry": prefix,
                "height": str(first),
                "short": [[v, str(y)] for v, y in test],
                "free": prior["ties"],
                "sample": sample(prefix, roots[0][0], charts, (u, q), 32),
            }
        )
    return {
        "cells": cells,
        "trace": trace,
        "charts": charts,
        "entries": results,
        "rank_cost": sum(len(r[-1]) for r in charts),
    }


if __name__ == "__main__":
    emit(run)
