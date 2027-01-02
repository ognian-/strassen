"""LXVI. Restriction of two diagonal purchases to missed linear words."""

import json
from itertools import combinations_with_replacement, product
from math import comb, prod
from pathlib import Path

from ..sixtyfive.quartic import balanced, subsets
from ._write import emit

CAT = [1, 1, 2, 5, 14]
OUT = [1, 1, 3, 7, 19, 51, 141]


def caps():
    upper = []
    for n in range(1, 8):
        scores = {}
        for p in range(n + 1):
            for a in range(p + 1):
                for b in range(n - p + 1):
                    if (a + b) & 1:
                        continue
                    k = p, a - b
                    scores[k] = (
                        scores.get(k, 0)
                        + comb(p, a) * comb(n - p, b) * CAT[(a + b) // 2]
                    )
        upper.append(max(scores.values()))
    motzkin = [1, 1, 2, 4, 9, 21, 51, 127, 323]
    multi = []
    for n in range(3, 9):
        choices = []
        for k in range(2, n + 1):
            for g in combinations_with_replacement(range(1, n), k):
                if sum(g) == n:
                    choices.append(
                        min(
                            upper[t - 1]
                            * prod(motzkin[u] for j, u in enumerate(g) if i != j)
                            for i, t in enumerate(g)
                        )
                    )
        multi.append(max(choices) * OUT[8 - n])
    return [upper, multi]


def test(record):
    name, need, qty = record
    g = list(zip(*[iter(map(int, name))] * 2, strict=True))
    miss = []
    for w in product((-1, 0, 1), repeat=8):
        if sum(w) or any(w[i] + w[j] == 0 for i, j in g):
            continue
        miss.append(
            (
                sum(1 << j for j, x in enumerate(w) if x > 0),
                sum(1 << j for j, x in enumerate(w) if x < 0),
            )
        )
    assert qty == len(miss)
    allbits = (1 << qty) - 1

    def support(s, c):
        bits = 0
        ranks = {}
        for i, (p, n) in enumerate(miss):
            h = (p | n) & s
            if (p & s).bit_count() != (n & s).bit_count():
                continue
            if c is None:
                if s.bit_count() == 3 and not h:
                    continue
                key = (p & ~s, n & ~s)
                dim = 1 if s.bit_count() == 3 else 2
            else:
                if not balanced(h, c):
                    continue
                key = (p & ~s, n & ~s, h)
                dim = CAT[h.bit_count() // 2]
            bits |= 1 << i
            ph = tuple(sorted([p & s, n & s]))
            if key not in ranks:
                ranks[key] = [dim, set()]
            ranks[key][1].add(ph)
        return bits, sum(min(dim, len(x)) for dim, x in ranks.values())

    linear = []
    full = []
    sparse = []
    for t, price in [(8, 183), (4, 133), (6, 99)]:
        if price + 183 < need and t != 8:
            continue
        for a in subsets(255, t):
            for c in subsets(a, t // 2):
                if c > a ^ c:
                    continue
                v, r = support(a, c)
                if r + min(qty, 183) + 51 < qty:
                    continue
                rec = (price, v, r, a, c)
                (full if t == 8 else sparse).append(rec)
    if len(g) == 5:
        for t, price in [(3, 51), (4, 38)]:
            if price + 366 < need:
                continue
            for a in subsets(255, t):
                v, r = support(a, None)
                linear.append((price, v, r, a))
    else:
        linear = [(0, 0, 0, 0)]
    ok = []
    for e, v, r, s in linear:
        options = [q for q in full if v | q[1] == allbits]
        for (f, w, z, a, c), (g0, x, y, b, d) in combinations_with_replacement(
            options, 2
        ):
            if f + g0 + e >= need and r + z + y >= qty:
                ok.append([s, [a, c], [b, d]])
    if len(g) == 6:
        for f, w, z, a, c in sparse:
            for g0, x, y, b, d in full + sparse:
                if a > b or (a == b and c > d):
                    continue
                if f + g0 < need or z + y < qty or w | x != allbits:
                    continue
                if b == 255 and w != allbits:
                    continue
                ok.append([0, [a, c], [b, d]])
    return [name, len(ok), ok[:2]]


def run():
    path = (
        Path(__file__).resolve().parents[2] / "artifacts/campaign66/quartic_mixed.json"
    )
    data = json.loads(path.read_text())
    return {
        "cap": caps(),
        "survivors": [
            test(record)
            for x in data["mixed"]
            if x["quadrics"] == 2
            for record in x["candidates"]
        ],
    }


if __name__ == "__main__":
    emit(run)
