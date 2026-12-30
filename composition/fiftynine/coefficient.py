"""Critical gain budgets, first distinguishing prefixes and common demands."""

import json
from collections import Counter
from fractions import Fraction as F
from itertools import pairwise

from ..fiftyeight.priority import decode
from ..fiftyseven.contextdate import LINES, SETS, labels

REQUIRES = ("poles",)
THREE = [t for t in SETS if t.bit_count() == 3]
TWO = [t for t in SETS if t.bit_count() == 2]
TRIPLES = {decode(t): t for t in LINES}


def tables(record, phase):
    n = record["denominator"]
    endpoints = {}
    positions = {}
    for line, info in record["lines"].items():
        for h, x in info["residues"]:
            for j in "-" + line:
                options = [
                    (w, t)
                    for w, t in x.items()
                    if w[0] == j and (w == "-" or int(w[-1]) < phase)
                ]
                # At an axial line the two opposite angular points of
                # each radius have equal absolute distances to the line.
                index = (
                    line,
                    j,
                    str((ord(h) - 97) % 3) if line in ("abc", "def", "ghi") else h,
                )
                for repeat, k in enumerate(map(F, record["gain"])):
                    lo, hi = [max(t[m] for w, t in options) * k / n for m in (0, 1)]
                    sig = index + (repeat,)
                    if sig in endpoints:
                        assert endpoints[sig] == (lo, hi)
                    endpoints[sig] = lo, hi
                    positions[line, j, decode(h), repeat] = sig

    def critical(T, s):
        x = [l for l in TRIPLES if not T & ~l]
        if not x:
            return None
        assert len(x) == 1
        line = TRIPLES[x[0]]
        j = "-" if not s else labels(x[0] ^ T)
        if s and not (x[0] & s):
            return None
        choices = [
            v
            for (l, t, h, b), v in positions.items()
            if l == line and t == j and b == bool(h & s and phase == 4)
        ]
        sig = max(choices, key=endpoints.get)
        assert all(w == sig or endpoints[w][1] < endpoints[sig][0] for w in choices)
        return sig

    offers = {
        s: {T: critical(T, s) for T in (TWO if s else THREE) if not T & s} for s in SETS
    }
    ranked = sorted(
        {x for entries in offers.values() for x in entries.values() if x},
        key=endpoints.get,
    )
    assert all(endpoints[x][1] < endpoints[y][0] for x, y in pairwise(ranked))
    rank = {None: 0}
    rank.update({key: i + 1 for i, key in enumerate(ranked)})
    ordered = {s: {T: rank[x] for T, x in terms.items()} for s, terms in offers.items()}
    return [(v, *endpoints[v]) for v in ranked], ordered


def observe(record, phase):
    bank, orders = tables(record, phase)
    sentinel = len(bank) + 1
    winners = {}
    histogram = Counter()
    all_at_once = 0
    pair_rank = {}
    details = {}
    for s, entries in orders.items():
        first = min(entries.values(), default=sentinel)
        if len(entries) == 1:
            (t,) = entries
            pair_rank[labels(t)] = first
        all_at_once += int(first == 0)
        if not entries:
            continue

        # A question has just one switch, the cheapest eligible omission.
        def calendar(p, entries=entries):
            return min((v for t, v in entries.items() if not t & p), default=sentinel)

        for p in SETS:
            if p.bit_count() > 6:
                continue
            k = calendar(p)
            if not 0 < k < sentinel:
                continue
            d = p.bit_count()
            histogram[k, d] += 1
            if k not in winners or d < winners[k][0]:
                winners[k] = [d, labels(s), labels(p)]
        if phase == 4 and labels(s) in ("adefi", "cdefghi", "cdeghi", "cdefgh"):
            details[labels(s)] = {labels(t): v for t, v in entries.items()}
    assert len(bank) == len(winners)
    cases = []
    for i, (tag, lo, hi) in enumerate(bank, 1):
        cases.append(
            [
                i,
                tag,
                round(float(lo), 6),
                round(float(hi), 6),
                winners[i],
                [histogram[i, d] for d in range(7)],
            ]
        )
    census = [sum(d <= i for d, _, _ in winners.values()) + 1 for i in range(7)]
    violations = []
    for j in range(len(bank) + 1):
        ok = {s for s, z in orders.items() if any(k <= j for k in z.values())}
        drops = [
            (s, s ^ (1 << i))
            for s in sorted(ok)
            for i in range(9)
            if s >> i & 1 and s ^ (1 << i) not in ok
        ]
        if drops:
            violations.append([j, len(drops), [labels(x) for x in drops[0]]])
    return {
        "phases": phase,
        "steps": cases,
        "seen": census,
        "radius_and_cross": pair_rank,
        "stable": all_at_once,
        "inversions": violations,
        "examples": details,
    }


def run(times, inputs):
    record = json.loads((inputs / "poles.json").read_text())
    return [observe(record, p) for p in (3, 4)]
