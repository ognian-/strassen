"""LVI. Exact paid binary questions about idempotent rank on all 2^36 keys."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import permutations
from random import Random
from time import perf_counter

import numpy as np

from ..fiftyfive.paidflag import (
    FRAMES,
    MENU,
    address,
    basis,
    combine,
    direct,
    expand,
    fresh,
    hull,
    mix,
    new_keys,
    physical,
    symbols,
    units,
)
from ..fiftyfour.chartmasks import frame, square, zero_chart
from ..fiftyfour.common import past


def ids():
    return sorted(x for x in zero_chart() if x == square(x))


def grade(x):
    return len(basis(frame(x))).bit_length() if x == square(x) else 0


def atoms():
    # Build all observations on independent sets of passes, then marginalize.
    E = np.array(ids(), dtype=np.int32)
    G = np.zeros(65536, dtype=np.int32)
    G[E] = [grade(int(x)) for x in E]
    assert set(G[E]) == {1, 2, 3, 4}
    totals = {}
    for d in (1, 2, 3):
        H = Counter()
        L = [E.reshape([1] * j + [-1] + [1] * (d - 2 - j)) for j in range(d - 1)]
        for t in E if d == 3 else [None]:
            X = L + [t] if d == 3 else [E[:, None], E[None, :]][:d]
            code = np.int32(0)
            for s in range(1, 1 << d):
                u = 0
                for j, v in enumerate(X):
                    if s >> j & 1:
                        u = u ^ v
                code = code * 5 + G[u]
            H.update(
                {
                    i: int(c)
                    for i, c in enumerate(np.bincount(np.atleast_1d(code).ravel()))
                    if c
                }
            )
        totals[d] = [
            (np.base_repr(u, base=5).zfill((1 << d) - 1), n) for u, n in H.items()
        ]
        assert sum(H.values()) == 177**d
    table = np.zeros((5,) * 7, dtype=np.int64)
    table[(0,) * 7] = 1 << 36
    for m in range(1, 128):
        positions = units(m)
        B = []
        for v in positions:
            if v not in basis(B):
                B.append(v)
        d = len(B)
        coord = {combine(B, v): v - 1 for v in range(1, 1 << d)}
        layout = [(v - 1, coord[v]) for v in positions]
        for grades, n in totals[d]:
            key = [0] * 7
            for j, i in layout:
                if grades[i] == "0":
                    break
                key[j] = int(grades[i])
            else:
                table[tuple(key)] += n * 4096 ** (3 - d)
    # A zero coordinate changes from unobserved to a failed probe.
    for j in range(7):
        a = np.moveaxis(table, j, 0)
        a[0] -= a[1:].sum(0)
    assert table.min() >= 0 and table.sum() == 1 << 36
    return table


def statecounts(H, codes):
    # The untested channel includes failure. Every nonzero mask is a pass.
    out = H
    transform = np.array(
        [[int(not c), *(int(not c or c >> j & 1) for j in range(4))] for c in codes],
        dtype=np.int64,
    )
    for _ in range(7):
        out = np.tensordot(out, transform, axes=([0], [1]))
    return out


@cache
def canonical(d):
    x = np.arange(d**7, dtype=np.int32).reshape((d,) * 7)
    a = x.copy()
    for B in permutations(range(1, 8), 3):
        if len(basis(B)) != 8:
            continue
        y = x.transpose([combine(B, j) - 1 for j in range(1, 8)])
        np.minimum(a, y, out=a)
    return a


def program(H, flags):
    codes = {0, 15}
    for b in flags:
        codes.update(c for a in list(codes) for c in (a & b, a & ~b))
    names = sorted(codes)
    m = len(names)
    label = {c: i for i, c in enumerate(names)}
    allpass = label[15]
    total = statecounts(H, names)
    canon = canonical(m)
    accept = total[
        tuple(
            [
                np.array([allpass, *range(1, m)]).reshape(
                    (1,) * j + (m,) + (1,) * (6 - j)
                )
                for j in range(7)
            ]
        )
    ]
    start = (0,) * 7

    def choices(s):
        n = int(total[s])
        if n == accept[s] or not accept[s]:
            return
        for i, k in enumerate(s):
            if k:
                continue
            yield (i, 0), n, 0, (s[:i] + (allpass,) + s[i + 1 :],)
        for b in flags:
            for i, k in enumerate(s):
                z = names[k]
                if not z & b or not z & ~b:
                    continue
                q = tuple(s[:i] + (label[h],) + s[i + 1 :] for h in (z & b, z & ~b))
                if all(total[v] for v in q):
                    yield (i, b), 0, n, q

    @cache
    def solve(key):
        s = tuple(map(int, np.unravel_index(key, total.shape)))
        options = []
        for _, q, f, dests in choices(s):
            partial = [(q, f, 0)]
            for nxt in dests:
                partial = hull(
                    (a + c, b + d)
                    for a, b, _ in partial
                    for c, d, _ in solve(int(canon[nxt]))
                )
            options.extend((a, b) for a, b, _ in partial)
        return hull(options or [(0, 0)])

    def plan(rate):
        out = {}

        def visit(s):
            options = []
            for a, q, f, dests in choices(s):
                v = (
                    q
                    + rate * f
                    + sum(
                        min(p + rate * u for p, u, _ in solve(int(canon[c])))
                        for c in dests
                    )
                )
                options.append((v, a, dests))
            if not options:
                return bool(accept[s])
            v, (j, b), dest = min(options, key=lambda e: e[0])
            assert v == min(a + rate * c for a, c, _ in solve(int(canon[s])))
            edges = [visit(s0) for s0 in dest]
            if not b:
                edges.append(False)
            i = len(out)
            out[i] = [j, b, *edges]
            return i

        root = visit(start)
        assert root == len(out) - 1
        return list(out.values())

    return solve(0), plan


def charge(actions, grades):
    i = len(actions) - 1
    n = t = 0
    while type(i) is int:
        j, b, y, z = actions[i]
        h = grades[j]
        if b:
            assert h
            t += 1
            i = y if b >> (h - 1) & 1 else z
        else:
            n += 1
            i = y if h else z
    assert i == all(grades)
    return n, t


def trials():
    old, _ = new_keys()
    x, y, *_ = fresh()
    skip = set(old + x + y) | {
        address(physical(i)) for i in range(2 * FRAMES * len(MENU))
    }
    rng = Random(560843)
    high = [x for x in ids() if grade(x) == 4]
    records = []
    for shifted in (False, True):
        cohort = []
        while len(cohort) < 4096:
            v = rng.getrandbits(36)
            if shifted:
                want = high[rng.randrange(len(high))]
                a = len(cohort) % 7 + 1
                j = (a & -a).bit_length() - 1
                change = combine(symbols(v), a) ^ want
                v ^= sum((change >> (4 * i) & 15) << (12 * i + 4 * j) for i in range(3))
                assert combine(symbols(v), a) == want
            if v in skip:
                continue
            cohort.append(v)
            skip.add(v)
        records.append(cohort)
    keys = old + [k for pair in zip(*records, strict=True) for k in pair]
    cohorts = [Counter() for _ in range(4)]
    for i, k in enumerate(keys):
        U = symbols(k)
        G = tuple(grade(combine(U, j)) for j in range(1, 8))
        assert all(G) == direct(basis(mix(expand(k))))
        cohorts[(i // 8192) * 2 + i % 2][G] += 1
    return cohorts, sha256(b"".join(k.to_bytes(5, "little") for k in keys)).hexdigest()


def bill(P, A):
    a = b = 0
    for g, v in A.items():
        p, t = charge(P, g)
        a += p * v
        b += t * v
    return [int(a), int(b)]


def run(times, inputs):
    t0 = perf_counter()
    H = atoms()
    atoms1 = {tuple(map(int, i)): int(H[tuple(i)]) for i in np.argwhere(H > 0)}
    times["atoms"] = perf_counter() - t0
    t0 = perf_counter()
    controls, digest = trials()
    times["trials"] = perf_counter() - t0
    results = []
    for fs in [(i,) for i in range(1, 8)] + [(1, i) for i in range(2, 8)]:
        t0 = perf_counter()
        env, plan = program(H, fs)
        edges = [[p, t, str(r)] for p, t, r in env]
        if fs == (1,):
            assert edges == past(55, "paidflag")["frontier"]
        paths = []
        for fee in (Q(0), Q(1, 16), Q(1), Q(3, 100)):
            tree = plan(fee)
            p, t = bill(tree, atoms1)
            assert p + fee * t == min(a + fee * b for a, b, _ in env)
            paths.append([str(fee), p, t, [bill(tree, c) for c in controls], tree])
        results.append([fs, edges, paths])
        times[str(fs)] = perf_counter() - t0
    canonical.cache_clear()
    return {"masses": sorted(atoms1.items()), "cohorts": digest, "rules": results}
