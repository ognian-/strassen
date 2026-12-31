"""Physical byte controls for unannounced switches and clean cyclic interval readings."""

import argparse
import json
from fractions import Fraction as Q
from itertools import combinations, product
from math import gcd
from pathlib import Path

from ..fiftynine.publicgaps import G, L, grammar, orbits, price, transitions
from ..fortyseven.common import past


def shifts(n, d):
    assert 3 <= d <= n // 2
    g = gcd(n, d)
    N = n // g
    if g > 1:
        empty = {
            (j + (i % 2 + 2 * t) * d) % n
            for j, i in enumerate(range(g))
            for t in range(N // 2)
        }
        return sorted(set(range(n)) - empty)
    if n % 2 == 0:
        return list(range(1, n, 2))
    t = abs((pow(2 * d, -1, n) + n // 2) % n - n // 2)
    if n // 2 - (d - 1) * t <= 1:
        return sorted(set(range(n)) - {(2 * d * j) % n for j in range(n // 2)})
    B = [0] * (d - 2) + [1, 0]
    line = (B + [1 - x for x in B]) * t
    if n == 2 * d * t + 1:
        line.append(1)
        line[d - 3] = 1
    else:
        assert n == 2 * d * t - 1
        line.pop()
        line[0] = line[d - 1] = 1
    return [i for i, b in enumerate(line) if b]


def tests(n, d):
    return [sum(1 << ((u + j) % n) for j in range(d)) for u in range(n)]


def separates(n, bank):
    mask = 1 << n
    values = [0] * n
    for v in bank:
        for i in range(n):
            values[i] = (values[i] << 1) + (int(v % mask) >> i & 1)
    return len(set(values)) == n


def circle():
    examples = []
    for n in range(6, 49):
        for d in range(3, n // 2 + 1):
            t = shifts(n, d)
            A = tests(n, d)
            assert separates(n, [A[x] for x in t])
            g = gcd(n, d)
            floor = g * ((n // g + 1) // 2)
            if len(t) > floor:
                examples.append([n, d, t])
            if n <= 12:
                assert not any(separates(n, M) for M in combinations(A, len(t) - 1))
    return examples


def edits():
    types = sorted({(b, b - c) for _, _, _, b, c, *_ in past(59, "flush")["visits"]})
    data = {}
    for n in (8, 15, 17, 23, 25):
        d = 4
        S = shifts(n, d)
        O = tests(n, d)
        assert separates(n, [O[z] for z in S])
        live = [sum(1 << r for r in range(n) if (r + b) % n < u) for b, u in types]
        v = len({tuple(t >> r & 1 for t in live) for r in range(n)})
        scalar = [t for (b, p), t in zip(types, live, strict=True) if p == 4]
        m = len({tuple(t >> r & 1 for t in scalar) for r in range(n)})
        data[n] = {"actual": v, "square": m, "free": S}
    return data


def clock():
    out = []
    ledger = past(59, "publicgaps")
    for mode in (L, G):
        S, A = grammar(mode)
        phases = {}
        # No 4 consecutive 9-bit 4-byte zero records, even with arbitrary labels
        for i in range(len(S)):
            j = i
            f = []
            for _ in range(4):
                q = S[j][1]
                f.append(price(q, 0, 4, q))
                j = A[j][q]
            assert max(f) >= 11
            assert (
                min(price(S[i][1], 0, w, q) for w, q in product((1, 2, 4), range(10)))
                >= 8
            )
            for w in (1, 2):
                j = i
                j = A[A[i][1]][2]
                begin = j
                cost = 0
                for label in [1, 2, 1, 2] if mode == L else [1, 6, 1, 2]:
                    cost += price(S[j][1], 0, w, label)
                    j = A[j][label]
                assert cost <= (38 if w == 1 else 42) and begin == j
        bound = [Q(0), Q(0)]
        heights = []
        for z in orbits(mode):
            for i, b in enumerate(z):
                key = (z[i - 1], b)
                assert key not in phases
                phases[key] = z[(i + 1) % len(z)]
            W = transitions(z, (0, 1, 3), False)
            diameter = 0
            for i in range(len(W)):
                reached = {i}
                l = 0
                while len(reached) < len(W):
                    tail = {W[j][1] for j in reached}
                    reached.update(j for j, r in enumerate(W) if r[0] in tail)
                    l += 1
                    assert l <= 22
                diameter = max(diameter, l)
            heights.append(diameter)
            row = next(
                row[3] for row in ledger if row[:3] == [mode, list(z), [0, 1, 3]]
            )
            for i, c in enumerate((0, 2)):
                b = row[c]
                if b[0] == "cap":
                    assert mode == L and c == 2
                    u = next(t for t in past(59, "gaplimit") if not t["lower"])
                    assert u["bound"] <= 300 * 61
                    x = Q(u["rise"], u["period"])
                else:
                    x = Q(b[2], b[1] - b[0])
                bound[i] = max(bound[i], x)
        out.append(
            {
                "chart": mode,
                "phases": [[*k, v] for k, v in sorted(phases.items())],
                "diameter": heights,
                "price": list(map(str, bound)),
            }
        )
    return out


def run():
    return {"circle": circle(), "actual": edits(), "clock": clock()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
