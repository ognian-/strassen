"""Block prices at fixed operating tariffs, with explicit storage layouts."""

import json
from fractions import Fraction as Q
from math import ceil, floor

from ._gates import fold, minimum

N = {"uniform": 1100, "burst": 2900, "early": 38500}
GLOBAL = {"uniform": (1884, 3), "burst": (4944, 3), "early": (60466, 4)}


def prices(records, rate, global_price):
    # A line is an installed cost plus H times a recurring cost.
    edges = {}
    for name, w, p, setup, reads, gates, lookups in records:
        slope = p + rate * (reads + gates + lookups)
        edges.setdefault((setup, slope), []).append(name)
    envelope = []
    for (a, b), labels in edges.items():
        lo, hi = Q(1), None
        for c, d in edges:
            if b < d:
                lo = max(lo, (a - c) / (d - b))
            elif b > d:
                t = (c - a) / (b - d)
                hi = t if hi is None else min(hi, t)
            elif c < a:
                hi = Q(0)
        if hi is None or ceil(lo) <= floor(hi):
            envelope.append(
                [ceil(lo), None if hi is None else floor(hi), a, str(b), sorted(labels)]
            )
    envelope.sort()
    assert envelope and envelope[0][0] == 1 and envelope[-1][1] is None

    # Earliest strict victory, allowing a competitor to overtake later.
    def first(choices, rivals):
        intervals = []
        for a, b in choices:
            lo, hi = 1, None
            for c, d in rivals:
                if d > b:
                    lo = max(lo, floor((a - c) / (d - b)) + 1)
                elif b > d:
                    t = ceil((c - a) / (b - d)) - 1
                    hi = t if hi is None else min(t, hi)
                elif a >= c:
                    hi = 0
            if hi is None or lo <= hi:
                intervals.append([lo, hi, a, str(b)])
        return min(intervals, key=lambda r: r[0], default=None)

    def kind(*labels):
        return [
            r for r, l in edges.items() if any(x.split("/")[0] in labels for x in l)
        ]

    g = [(0, global_price)]
    direct = g + kind("direct")
    compact = direct + kind("folded")
    lower = kind("forced", "tree", "compiled")
    return [
        envelope,
        first(lower, direct),
        first(lower, compact),
        first(kind("forced", "tree"), compact),
        first(lower, compact + kind("sender", "source")),
    ]


def check_projection(k):
    # A discrepancy certifies that the only fault has occurred.
    for x in range(1 << k):
        for fault in range(-1, 2 * k + 1):
            t = 0
            fixed = False
            result = 0
            for j in range(k):
                bit = x >> j & 1
                first = bit ^ (t == fault)
                t += 1
                if not fixed:
                    second = bit ^ (t == fault)
                    t += 1
                    if first != second:
                        first = bit ^ (t == fault)
                        t += 1
                        fixed = True
                result |= first << j
            assert x == result and t <= 2 * k + 1


def tables(data):
    entries = []
    circuits = {}
    for persistent, k, h, law, [(start, bill, gain, s, U, a, b, t)] in data["menu"]:
        if not k:
            continue
        tag = str([persistent, s, U, a, b, t])
        high = data["replays"][tag][0]
        assert all(U ^ x in high for x in high)
        table = sum(1 << fold(x, U) for x in high if not x & (U & -U))
        assert len(high) == 2 * table.bit_count()
        assert all(((table >> fold(x, U)) & 1) == (x & U in high) for x in range(512))
        assert gain == 0 and start == "0"
        entries.append([persistent, k, h, law, bill, U, table])
        if k <= 4 and not persistent and h == 2:
            L, R = ([x for x in range(512) if (x & U in high) == i] for i in (0, 1))
            answer = minimum(L, R, U, 2)
            assert answer
            circuits[law, k] = answer
    return entries, circuits


def charge(k, r, arity=1):
    # All gates have linear inputs. One constant per output.
    return 2 * k * r + r * (r - 1) + arity * (k + r + 1)


def plans(data, law, mode, shift):
    freq = N[law]
    p, w = GLOBAL[law]
    yield ["global", w, Q(p, freq), 0, 0, 0, 0]
    yield ["plain", 2, Q(2), 0, 0, 0, 0]

    def reads(k):
        return 2 * k + 1 if mode == "transient" else k

    ix = int(mode == "persistent")
    for e, k, h, l, bill, U, table in data["tables"]:
        if e != ix or law != l:
            continue
        if k == 9:
            yield [f"direct/{h}", h, Q(bill, freq), 512, reads(k), 0, 1]
        setup = (9 if k < 9 else 0) + 2 ** (k - 1)
        yield [f"folded/{h}/{k}", h, Q(bill, freq), setup, reads(k), 0, 1]
        if not ix and k <= 4 and h == 2:
            r = data["programs"][law, k][0]
            yield [
                f"compiled/{h}/{k}",
                h,
                Q(bill, freq),
                9 + charge(k - 1, r),
                reads(k),
                r,
                0,
            ]
    if not ix:
        for i, row in enumerate(data["circuits"]):
            for r, U, *_ in row[-1]:
                k = U.bit_count()
                yield [f"forced/{i}/{k}", 1, Q(1), 9 + charge(k - 1, r), reads(k), r, 0]
        for i, row in enumerate(data["rereads"]["forced"]):
            for h, m, *_ in row[-1 if mode == "transient" else -2][1]:
                yield [f"tree/{i}/{h}", 1, Q(1), 7 * m + 2, h, 0, 0]
    # Sensor faults in this comparison occur at the site computing
    # the extra signal. A persistent sensor fault is tested separately.
    if ix:
        return
    for i, (_, book, _, front, _) in enumerate(data["sourcebits"]["books"]):
        if i not in ((2, 3) if shift else (0, 1)):
            continue
        p = Q(29, 20) if shift else Q(3, 2)
        for U, g, *_ in front:
            k = len(U)
            yield [
                f"sender/{i}/{k}",
                2,
                p,
                6 + charge(k, len(g), 2),
                reads(k),
                len(g),
                0,
            ]
        for h, m, *_ in data["rereads"]["sender"][i][-1 if mode == "transient" else -2][
            1
        ]:
            yield [f"source/{i}/{h}", 2, p, 7 * m + 3, h, 0, 0]


def run(times, inputs):
    data = {
        name: json.loads((inputs / f"{name}.json").read_text())
        for name in ("public", "rereads", "sourcebits", "circuits")
    }
    data["tables"], data["programs"] = tables(data["public"])
    for k in range(1, 10):
        check_projection(k)
    cases = {}
    for law, norm in N.items():
        for mode in ("reliable", "transient", "persistent"):
            for shift in range(1 if mode == "persistent" else 2):
                rows = list(plans(data, law, mode, shift))
                tag = f"{law}/{mode}/{shift}"
                a = Q(GLOBAL[law][0], norm)
                cases[tag] = {
                    "costs": [
                        [n, w, str(p), s, d, r, z] for n, w, p, s, d, r, z in rows
                    ],
                    "prices": {
                        str(t): prices(rows, t, a)
                        for t in (Q(0), Q(1, 64), Q(1, 32), Q(1, 16), Q(1, 8))
                    },
                }
    return {
        "tables": data["tables"],
        "compiled": [[law, k, *v] for (law, k), v in data["programs"].items()],
        "cases": cases,
    }
