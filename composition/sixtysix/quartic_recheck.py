"""LXVI. Necessary mixed support on private word coordinates."""

import json
from itertools import product
from pathlib import Path

from ..sixtyfive.quartic import CUTS, balanced, subsets
from ._write import emit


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

    def support(s, c=None):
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
            else:
                if c >= 0 and not balanced(h, c):
                    continue
                key = (p & ~s, n & ~s, h)
            bits |= 1 << i
            ranks[key] = ranks.get(key, 0) + 1
        if c is None:
            dim = [0, 0, 0, 1, 2, 3, 6, 11, 23][s.bit_count()]
            return bits, sum(min(dim, x) for x in ranks.values())
        return bits, sum(
            min([1, 1, 2, 5, 14][t.bit_count() // 2], x // 2 if s == 255 else x)
            for (a, b, t), x in ranks.items()
        )

    linear = []
    for s in range(256):
        if s.bit_count() < 3:
            continue
        cap = [0, 0, 0, 51, 38, 21, 18, 11, 23][s.bit_count()]
        if cap + 183 < need:
            continue
        vis, r = support(s)
        linear.append((s, cap, vis, r))
    ok = []
    menu = (
        [(255, c, 183) for c in CUTS]
        + [(255, -1, 127)]
        + [(s, c, 133) for s in subsets(255, 4) for c in subsets(s, 2)[:3]]
    )
    for a, c, rc in menu:
        if rc + 51 < need:
            continue
        vis, r = support(a, c)
        for t, tc, v, p in linear:
            if tc + rc < need or v | vis != allbits or p + r < qty:
                continue
            if a == 255 and v != allbits:
                continue
            ok.append([t, a, c])
    return [name, len(ok), ok[:2]]


def run():
    path = (
        Path(__file__).resolve().parents[2] / "artifacts/campaign66/quartic_mixed.json"
    )
    data = json.loads(path.read_text())
    return {
        "survivors": [
            test(record)
            for x in data["mixed"]
            if x["cones"] == 7
            for record in x["candidates"]
        ]
    }


if __name__ == "__main__":
    emit(run)
