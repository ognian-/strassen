"""Mix two-draw receipt selection with a flagged loss of the public signal."""

from collections import Counter
from fractions import Fraction as Q

from ..fiftythree.receipts import frequencies, prices, schedules, verify
from ._receivers import LAWS, menus
from .public import envelope


def local(s):
    rows = frequencies(s)
    for law in LAWS:
        freq = Counter()
        for v, m, w in rows:
            freq[m] += w[law]
        group = prices(freq, 1)
        if not group[7]:
            continue
        for cap in (2, 3, 7):
            if group[cap]:
                value, book = group[cap]
                assert verify(rows, {0: book}, 1, law, lambda v, m: 0)[0] == value
                yield law, cap, value, book


def run(times, inputs):
    logs = {}
    for s in schedules():
        branches = {}
        best = {}
        for mode in (0, 1):
            rows = frequencies(s)
            for U, a, b, high in menus(rows, mode):
                k = U.bit_count()
                for law in LAWS:
                    tag = mode, k, b.bit_count(), law
                    if tag not in best or b.bit_count() > int(bool(a)):
                        bill = sum(
                            w[law] * (b.bit_count() if high >> v & 1 else int(bool(a)))
                            for v, m, w in rows
                        )
                        z = bill, U, a, b
                        best[tag] = min(best.get(tag, z), z)
        if best:
            for law, cap, value, book in local(s):
                branches.setdefault(law, []).append((cap, value, book))
        for tag, (bill, U, a, b) in best.items():
            for cap, value, book in branches[tag[-1]]:
                # survival probability is the parameter
                record = (value, value - bill, s, U, a, b, book)
                mode, k, h, law = tag
                for ceiling in range(h, 3):
                    logs.setdefault((mode, k, ceiling, law, cap), []).append(record)
    result = []
    for key, rows in sorted(logs.items()):
        env = envelope(rows)
        for x, *z in env:
            t = Q(x)
            assert z[0] - t * z[1] == min(v - t * g for v, g, *_ in rows)
        result.append([*key, env])
    return result
