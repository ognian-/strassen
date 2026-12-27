"""LV. Exact value of a paid zero flag on the normalized product chart."""

import itertools
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from random import Random

from ..fiftyfour.chartfresh import address, fresh
from ..fiftyfour.chartlearn import mix, normalized, signature
from ..fiftyfour.chartmasks import power_mask
from ..fiftyfour.common import past
from ..fiftythree._frames import FRAMES, MENU, basis, direct, expand, physical
from ..fiftythree.pencils import combine, units

OLD = past(54, "chartmasks")


@cache
def population(P, Z, N):
    # Inclusion-exclusion handles mandatory nonzero values.
    if N:
        i = N & -N
        return population(P, Z, N - i) - population(P, Z | i, N - i)
    kernel = basis(units(Z))
    if len(kernel) == 1:
        return OLD["allPass"][P]
    # Quotient dimension at most two. Count which nonzero cosets survive.
    hits = len({min(i ^ v for v in kernel) for i in units(P)} - {0})
    free = 3 - (len(kernel).bit_length() - 1)
    if hits == 3:
        return OLD["line"]
    return OLD["one"] ** hits * 4096 ** (free - hits)


def hull(lines):
    # Retain exactly the open pieces for nonnegative flag price. Order by
    # decreasing flag count, so successive break points must increase.
    ans = []
    for q, f in sorted(set(lines), key=lambda p: (-p[1], p[0])):
        if ans and f == ans[-1][1]:
            continue
        while ans:
            a, b, s = ans[-1]
            p = Q(q - a, b - f)
            if p > s:
                break
            ans.pop()
        ans.append((q, f, p if ans else Q(0)))
    return ans


@cache
def transitions(P, Z, N):
    total = population(P, Z, N)
    if not total or total == population(127, Z, N):
        return []
    actions = []
    for a in range(1, 8):
        b = 1 << (a - 1)
        if P & b:
            continue
        v = (P | b, Z, N)
        if population(*v) != total:
            actions.append((a, (total, 0), [v]))
        else:
            # This probe gives no new pass/fail information but might unlock
            # a flag. Keep it when both flag outcomes still occur.
            if 0 < population(P | b, Z | b, N) < total:
                actions.append((a, (total, 0), [v]))
    for a in range(1, 8):
        b = 1 << (a - 1)
        if P & b and not (Z | N) & b and 0 < population(P, Z | b, N) < total:
            actions.append((-a, (0, total), [(P, Z | b, N), (P, Z, N | b)]))
    assert actions
    return actions


@cache
def frontier(state):
    candidates = []
    for _, (q, f), dest in transitions(*state):
        partial = [(q, f, 0)]
        for child in dest:
            partial = hull(
                (a + c, b + d) for a, b, _ in partial for c, d, _ in frontier(child)
            )
        candidates.extend((a, b) for a, b, _ in partial)
    return hull(candidates or [(0, 0)])


def policy(fee):
    out = {}

    def assign(state):
        if state in out:
            return
        options = []
        for a, (q, f), dest in transitions(*state):
            value = (
                q
                + fee * f
                + sum(min(p + fee * g for p, g, _ in frontier(c)) for c in dest)
            )
            options.append((value, a, dest))
        if not options:
            out[state] = 0
            return
        price, a, dest = min(options, key=lambda c: c[0])
        assert price == min(v + fee * w for v, w, _ in frontier(state))
        out[state] = a
        for c in dest:
            assign(c)

    assign((0, 0, 0))
    return out


def charge(table, mask, kernel):
    P = Z = N = probes = flags = 0
    while a := table[P, Z, N]:
        b = 1 << (abs(a) - 1)
        if a > 0:
            probes += 1
            if not mask & b:
                return probes, flags, False
            P |= b
        else:
            flags += 1
            if kernel & b:
                Z |= b
            else:
                N |= b
    return probes, flags, True


def symbols(k):
    U = normalized(mix(expand(k)))
    return [
        sum(((x >> (4 * i)) & 15) << (4 * j) for j, x in enumerate(U)) ^ 0x8421
        for i in (1, 2, 3)
    ]


def new_keys():
    x, y, _, _ = fresh()
    skip = set(x + y) | {address(physical(i)) for i in range(2 * FRAMES * len(MENU))}
    rng = Random(550843)
    panels = []
    rejects = Counter()
    for forced in (False, True):
        keys = []
        while len(keys) < 4096:
            v = rng.getrandbits(36)
            if forced:
                a = len(keys) % 7 + 1
                j = (a & -a).bit_length() - 1
                correction = combine(symbols(v), a)
                v ^= sum(
                    (correction >> (4 * i) & 15) << (12 * i + 4 * j) for i in range(3)
                )
                assert combine(symbols(v), a) == 0
            if v in skip:
                rejects[int(forced)] += 1
                continue
            skip.add(v)
            keys.append(v)
        panels.append(keys)
    return [v for pair in zip(*panels, strict=True) for v in pair], sorted(
        rejects.items()
    )


def run(times, inputs):
    prices = frontier((0, 0, 0))
    rates = sorted(
        {Q(0), Q(1, 16), Q(1)}
        | {p for q, f, p in prices}
        | {(a[2] + b[2]) / 2 for a, b in itertools.pairwise(prices)}
    )
    tables = [policy(x) for x in rates]
    keys, rejects = new_keys()
    frozen = past(54, "chartlearn")["known"]["best"][1]
    orders = [[1, 2, 3, 4, 5, 6], [1, 2, 4, 7, 3, 5], frozen]
    fixed = [[0] * len(orders) for _ in range(2)]
    traffic = [Counter(), Counter()]
    for i, v in enumerate(keys):
        j = i % 2
        x = symbols(v)
        mask = power_mask(x)
        zero = sum((combine(x, d) == 0) << (d - 1) for d in range(1, 8))
        assert mask == signature(mix(expand(v)))
        assert (mask == 127) == direct(basis(mix(expand(v))))
        traffic[j][mask, zero] += 1
        for h, seq in enumerate(orders):
            fixed[j][h] += next(
                (k for k, u in enumerate(seq, 1) if not mask >> (u - 1) & 1), 6
            )
    results = []
    for fee, table in zip(rates, tables, strict=True):
        bills = []
        for rows in traffic:
            a = b = 0
            for (m, z), cnt in rows.items():
                p, f, yes = charge(table, m, z)
                assert yes == (m == 127)
                a += cnt * p
                b += cnt * f
            bills.append([a, b, str(a + fee * b)])
        results.append([str(fee), bills, sorted(table.items())])
    return {
        "frontier": [[q, f, str(p)] for q, f, p in prices],
        "orders": orders,
        "fixed": fixed,
        "adaptive": results,
        "histograms": [sorted(t.items()) for t in traffic],
        "duplicates": rejects,
        "keys": sha256(b"".join(v.to_bytes(5, "little") for v in keys)).hexdigest(),
    }
