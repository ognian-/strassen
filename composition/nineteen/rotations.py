"""Measure flags and false alarms on adjacent ordered trees, fitting only on four shapes."""

from functools import reduce
from itertools import combinations
from operator import xor

from ..chiral_pilot import interval_currents, rotations
from .trees import cases, solve


def sidon():
    # Prefix letters (x,x^3) in the binary field with modulus t^4+t+1.
    def mul(a, b):
        z = 0
        while b:
            if b & 1:
                z ^= a
            a = (a << 1) ^ (19 if a & 8 else 0)
            b >>= 1
        return z

    a = [i + (mul(mul(i, i), i) << 4) for i in range(15)]
    prefixes = [0, *a, 0]
    if any(i ^ j ^ k ^ h == 0 for i, j, k, h in combinations(prefixes, 4)):
        raise ArithmeticError("undetected quadruple")
    return [
        sum((((x ^ y) >> k) & 1) << i for i, (x, y) in enumerate(zip(prefixes, prefixes[1:])))
        for k in range(8)
    ]


def masks(t):
    return [s for i, j, s in interval_currents(t)[:-1]]


def run(times, inputs):
    probes = sidon()
    panel = []
    changes = []
    for h, x, y, t in cases():
        panel.append((h, x, y, t))
        raw = masks(t)
        sig = reduce(xor, raw)
        for u in rotations(t):
            new = masks(u)
            a, b = set(raw) ^ set(new)
            if (sig ^ a ^ b) != reduce(xor, new):
                raise ArithmeticError("update")
            code = sum((((a ^ b) & q).bit_count() % 2) << j for j, q in enumerate(probes))
            if not code:
                raise ArithmeticError("miss")
            changes.append(code)
            panel.append((h, x, y, u))
    result = solve(panel, 1)
    stats = []
    for i, code in enumerate(changes):
        k = 15 * (i // 14)
        a, b = result[k], result[k + 1 + i % 14]
        if len(a) != 2450 or len(b) != 2450:
            raise ArithmeticError("targets")
        stats.append([code, sum(x != y for x, y in zip(a, b))])

    def tally(rows, m):
        skipped = [c for code, c in rows if not code & m]
        return dict(
            skipped=2450 * len(skipped),
            missed=sum(skipped),
            ties=2450 * len(skipped) - sum(skipped),
        )

    fit, hold = stats[:112], stats[112:]
    curve = []
    for d in range(9):

        def score(m):
            r = tally(fit, m)
            return r["missed"], -r["ties"], m

        m = min((m for m in range(256) if m.bit_count() == d), key=score)
        curve.append(dict(bits=d, mask=m, train=tally(fit, m), test=tally(hold, m)))
    return dict(
        probes=probes,
        edges=stats,
        train_changes=sum(x for c, x in fit),
        held_changes=sum(x for c, x in hold),
        curve=curve,
    )
