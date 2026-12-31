"""What must be known to price a cycle and what must be known to read it?"""

from collections import Counter
from itertools import combinations, product
from math import prod

from ..fiftyeight.exterior import Basis, multiply
from ._installed import Modular, N, base, large
from ._relations import verify
from ._signs import FULL, S, W, bits, edge, label, positions, profiles, rows


def free():
    # Keep both orientations before choosing the signs.
    A = Modular()
    A.include(base)
    B = Modular()
    B.include(large)
    x = Basis()
    x.include(large)
    inside = []
    for t, (i, j) in enumerate(zip(W, W[1:] + W[:1], strict=True)):
        for a, b in ((i, j), (j, i)):
            f = multiply(N[a][0], N[b][1])
            assert A.add(f)
            if a % 4 == b % 4:
                assert not x.add(f)
                inside.append([t, a, b])
            else:
                assert B.add(f)
    return [len(A.rows) - 77, len(B.rows) - 176, inside]


def panel():
    local, hist, rare = profiles()
    x = next(x for x in rare if edge(x) == S)
    assert rare[x] == 273
    masks = [sum(1 << j for j in c) for c in positions()]
    preserving = {sum(a) for i in range(5) for a in combinations(masks, i)}
    assert len(preserving) == 16
    assert {x ^ z for z in preserving if z & 1 == 0} == {
        w for w in rare if rare[w] == 273
    }
    assert all(label(w ^ z) == l for w, l in rare.items() for z in preserving)
    switches = Counter()
    for i, j in combinations(range(24), 2):
        flipped = ((1 << j) - (1 << i)) << 1
        g = label(x ^ flipped)
        switches[g, S[i] == S[j]] += 1
        assert g == 1
    # In each scalar readout the unknown signs are relative to an anchor.
    support = [sum((1 << j) for j, a in enumerate(r) if a) for r in rows()]
    assert all(len(list(bits(u))) <= 13 for u in support)
    panels = [
        [i, j] for i, j in combinations(range(16), 2) if support[i] | support[j] == FULL
    ]
    direct = [verify([0, 20, 24], list(z)) for z in product([1, -1], repeat=3)]
    pair = [verify([0, 1], list(z)) for z in product([1, -1], repeat=2)]
    assert all(v["loss"] == 1 for v in pair)
    assert all(prod(w["signs"]) == (8 - w["order"]) for w in direct)
    return {
        "reference": verify(W, S),
        "directed": free(),
        "controls": [pair, direct],
        "per_color": local,
        "counts": hist,
        "rare": sorted(rare.items()),
        "switches": [[k, b, t] for (k, b), t in sorted(switches.items())],
        "support": [list(bits(x)) for x in support],
        "full_pairs": panels,
    }


def run(times, inputs):
    return panel()
