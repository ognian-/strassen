"""Late fault in a cylinder and irreversible physical commitments."""

from collections import Counter
from itertools import combinations, product
from math import gcd, isqrt
from pathlib import Path

import numpy as np

from ..fiftyseven.calibrations_wires import action, batch, patterns
from ..fiftyseven.nestedwire import cases, groups
from ..fiftyseven.wirecycle import minor, reduced, rows


def decode(n, B, observe):
    """Emit the word and whether we have a certificate that the error is spent."""
    assert B >= 5

    def clean(w, k):
        tail = n - len(w)
        count = min(k, tail)
        blocks, rem = divmod(tail - count, 5)
        for g in [1] * count + [2, 3] * blocks + [1] * rem:
            u = observe(batch(w, g, False))
            w += next(z for z, v in patterns(g).items() if v == u)
        return w, True

    w = ""
    d = s = 0
    t = 1
    while True:
        ending = n - len(w) < 9 * B
        if d and (ending or d >= 3 * B):
            i = len(w) - d
            k = d if ending else B
            panel = tuple(w[:j] + "1" for j in range(i, i + k))
            if observe(panel) != tuple(map(int, w[i : i + k])):
                reserve = 2 * d - s + k
                assert reserve <= n - i and reserve < 8 * B
                return clean(w[:i], max(0, reserve))
            s -= k
            d -= k
        if ending:
            assert d == 0
            break
        k, chain = action(n - len(w), s, d, B, t)
        panel = batch(w, k, chain)
        a = observe(panel)
        assert len(panel) <= s + 1
        t = 1
        if chain:
            if -1 in a or sum(a) > 1:
                return clean(w, 1)
            if not any(a):
                b = "0" * k
                t = min(B, 2 * k)
            else:
                b = "0" * a.index(1) + "1"
        else:
            b = next((v for v in patterns(k) if patterns(k)[v] == a), None)
            if b is None:
                return clean(w, 1)
        w += b
        s += 2 * len(b) - len(panel)
        d = len(b) - b.rfind("1") if "1" in b else d + len(b)
        assert d <= s and d < 4 * B and s >= min(B, len(w))
    # Terminal LV paired logic. Once a mismatch spends the error, all
    # later questions and the four suffix coordinates are truthful.
    while len(w) < n:
        a, b = observe((w + "1", w + "1"))
        if a != b or a < 0:
            return clean(w, n - len(w))
        w += str(a)
    return w, False


def replay(w, B):
    n = len(w)
    out = Counter()
    maximum = 0
    honest = 0
    for pos in range(-1, 2 * n):
        if pos >= honest:
            break
        for invalid in range(1 + (pos >= 0)):
            read = []

            def oracle(panel, pos=pos, invalid=invalid, read=read):
                before = sum(read)
                read.append(len(panel))
                v = [int(w.startswith(x)) for x in panel]
                if before <= pos < before + len(panel):
                    v[pos - before] = -1 if invalid else 1 - v[pos - before]
                return tuple(v)

            actual, spent = decode(n, B, oracle)
            assert actual == w
            if pos == -1:
                honest = sum(read)
            assert sum(read) <= 2 * n + 3 * spent, (w, pos, invalid, read, spent)
            if not spent:
                assert pos < 0
            maximum = max(maximum, len(read))
            out[pos < 0, invalid] += 1
    return maximum, out


def transverse():
    # A nonlinear response x_j xor f(x_<j), then another, with
    # noncoordinate overlapping dependencies. Keep both names fixed.
    out = []
    for a, b in product("01", repeat=2):
        words = []
        for free in map("".join, product("01", repeat=5)):
            u = free[:3] + str(int(a) ^ (int(free[0]) & int(free[2])))
            v = u + free[3:4]
            w = v + str(int(b) ^ (int(v[1]) | int(v[3])) ^ int(v[4])) + free[4:]
            words.append(w)
        family = {
            frozenset(i for i, w in enumerate(words) if w.startswith(t))
            for k in range(1, 8)
            for t in batch("", k, False)
        }
        control = {
            frozenset(i for i in range(32) if format(i, "05b").startswith(t))
            for k in range(6)
            for t in map("".join, product("01", repeat=k))
        }
        assert family - {frozenset()} <= control
        out.append(len(family))
    return out


def offer(G, M, U):
    # All projected primary designations at minimum changes in each budget.
    W = []
    for g in G:
        W.append(sorted({(m, p) for m, p, *_ in g}))
    Z = [(1 << len(z)) - 1 for z in W]
    columns = [
        [sum(1 << j for j, (m, p) in enumerate(group) if m >> k & 1) for group in W]
        for k in range(39)
    ]
    candidates = [
        i
        for i, V in enumerate(columns)
        if all(0 < u < v for u, v in zip(V, Z, strict=True))
    ]

    def families(P):
        for j in range(min(2, len(P)) + 1):
            for D in combinations(P, j):
                slots = []
                for l, z in enumerate(Z):
                    for i in P:
                        z &= ~columns[i][l] if i in D else columns[i][l]
                    if not z:
                        return
                    slots.append(z)
                yield D, slots

    counts = Counter()
    examples = {}
    stack = [()]
    while stack:
        P = stack.pop()
        panels = list(families(P))
        if len(panels) != 1 + len(P) + len(P) * (len(P) - 1) // 2:
            continue
        if P:
            # Price designation before damage and before the budget name.
            pm = sum(1 << r for r in P)
            choices = []
            for D, slots in panels:
                for j, q in enumerate(slots):
                    bits = {}
                    while q:
                        i = (q & -q).bit_length() - 1
                        q &= q - 1
                        m, p = W[j][i]
                        bits.setdefault(p & pm, (m, p))
                    choices.append((pm & ~sum(1 << x for x in D), list(bits.values())))

            def loss(t, choices=choices):
                return max(
                    min(((t ^ p) & s).bit_count() for m, p in A) for s, A in choices
                )

            c, t = min(
                (loss(t), t)
                for mask in product((0, 1), repeat=len(P))
                for t in [sum(b << i for b, i in zip(mask, P, strict=True))]
            )
            counts[len(P), c] += 1
            if (len(P), c) not in examples:
                selected = [
                    min(A, key=lambda v: ((v[1] ^ t) & s).bit_count())
                    for s, A in choices
                ]
                for m, p in set(selected):
                    a = M[rows(p)]
                    d, I = minor(a.tolist())
                    assert d == 1 and (a @ I == np.eye(14, dtype=int)).all()
                    assert all(gcd(*z) == 1 for z in (M[rows(m ^ p)] @ I).T.tolist())
                examples[len(P), c] = [[U[i] for i in P], t, selected]
        stack.extend(P + (i,) for i in candidates if not P or i > P[-1])
    return [[k, c, n, examples[k, c]] for (k, c), n in sorted(counts.items())]


def run(times, inputs):
    hist = Counter()
    maxima = {}
    for n in (7, 49, 81, 120):
        tests = (
            map("".join, product("01", repeat=n))
            if n <= 8
            else ("0" * i + "1" * (n - i) for i in [0, 1, 2, n // 2, n - 1, n])
        )
        b = max(5, isqrt(n) // 2)
        for w in tests:
            m, r = replay(w, b)
            hist += r
            maxima[n] = max(m, maxima.get(n, 0))
    U, V = groups(Path("artifacts/campaign57"))
    _, W, M = reduced()
    assert U == W
    return {
        "withdrawals": {n: offer(g, M, W) for n, g in cases(V)},
        "maxima": maxima,
        "counts": [[*t, v] for t, v in sorted(hist.items())],
        "transverse": transverse(),
    }
