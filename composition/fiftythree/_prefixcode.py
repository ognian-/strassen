"""Causal linear registers on labels of completed gates, shared across checkpoints."""

from collections import Counter
from itertools import combinations


def analyze(g, hit):
    labels = sorted({i for H in g.histories for _, w, _ in H for i in w})
    assert len(labels) == 7 and 20 not in labels
    assert [g.bit(x, 20) for x in g.seed] == [1, 0]
    # Both starts are physical. Complementing the initial readiness
    # supplies the seed selector. The other seven labels are the only
    # gates executed on the incoming paths.
    features = []
    for H in g.histories:
        D = {}
        for s, w, i in H:
            row = s + sum(2 << labels.index(j) for j in w)
            assert D.setdefault(i, row) == row
        features.append([D[j] for j in range(7)])
    pairs = [(d, i, j) for d in (0, 1) for i, j in combinations(range(7), 2)]
    target = (1 << len(pairs)) - 1
    separating = []
    price = {}
    choices = {}
    singles = []
    for r in range(1, 256):
        sig = [
            sum(((a & r).bit_count() % 2) << j for j, a in enumerate(h))
            for h in features
        ]
        cover = sum(
            1 << l
            for l, (d, i, j) in enumerate(pairs)
            if (sig[d] >> i ^ sig[d] >> j) & 1
        )
        if all((s).bit_count() in (3, 4) for s in sig):
            separating.append(r)
            choices[r] = cover
        if all(min(s, s ^ 127) in W for s, W in zip(sig, hit, strict=True)):
            singles.append((r.bit_count(), r, sig))

    def verify(register, unseeded=False):
        fields = [20, *labels]
        weights = {
            i: sum((r >> t & 1) << j for j, r in enumerate(register))
            for t, i in enumerate(fields)
        }
        offset = sum(
            1 << j
            for j in range(len(register))
            if sum((g.seed[0] >> i) & (w >> j) & 1 for i, w in weights.items()) % 2
        )

        def signature(x):
            z = offset
            for i, w in weights.items():
                if x >> i & 1:
                    z ^= w
            return z

        for x, i, y in g.edges:
            assert signature(y) == signature(x) ^ weights.get(i, 0)
        costs = []
        for B, H in zip(g.blocks, g.histories, strict=True):
            for s, w, j in H:
                z = 0 if not s else weights[20]
                for i in w:
                    z ^= weights[i]
                assert z == signature(B[j])
                costs.append(sum(weights[i].bit_count() for i in w))
        readings = [[signature(x) for x in b] for b in g.blocks]
        if len(register) == 3 and not unseeded:
            assert all(len(set(a)) == 7 for a in readings)
        elif len(register) == 1:
            assert all(
                min(a, a ^ 127) in W
                for a, W in zip(
                    [sum(y << j for j, y in enumerate(b)) for b in readings],
                    hit,
                    strict=True,
                )
            )
        groups = [
            tuple(
                sorted(
                    tuple(x for x, y in zip(B, code, strict=True) if y == k)
                    for k in set(code)
                )
            )
            for B, code in zip(g.blocks, readings, strict=True)
        ]
        later = [g.bill(p) for p in groups]
        assert max(d for d, _ in later) == max(int(unseeded), 3 - len(register))
        programs = [g.bill(p, True) for p in groups]
        steps = [{x: len(q) for x, q, w in paths} for _, _, _, paths in programs]
        charged = [
            8 * steps[i][B[j]]
            for i, (B, H) in enumerate(zip(g.blocks, g.histories, strict=True))
            for s, w, j in H
        ]
        return {
            "rows": register,
            "weights": sorted((i, w) for i, w in weights.items() if w),
            "later": later,
            "offset": offset,
            "images": readings,
            "writes": [max(costs), sum(costs), costs],
            "programs": programs,
            "worst": max(a + b for a, b in zip(charged, costs, strict=True)),
        }

    counts = Counter()
    for a, b, c in combinations(separating, 3):
        if choices[a] | choices[b] | choices[c] != target:
            continue
        wires = (a | b | c).bit_count()
        cells = a.bit_count() + b.bit_count() + c.bit_count()
        history = tuple(
            sum(((r >> (labels.index(j) + 1)) & 1) for r in (a, b, c) for j in w)
            for H in g.histories
            for _, w, i in H
        )
        key = (wires, cells, max(history))
        counts[key] += 1
        price[key] = min(price.get(key, (999,)), (sum(history), a, b, c))
    best = min(price)
    warm = min([k[2], price[k][0], *k] for k in price)
    flip = tuple(warm[-3:])
    assert min(counts)[0] == best[0]
    doubles = []
    for r, t in combinations(range(1, 256), 2):
        readings = [
            [((r & x).bit_count() % 2) + 2 * ((t & x).bit_count() % 2) for x in S]
            for S in features
        ]
        if any(max(Counter(S).values()) > 2 for S in readings):
            continue
        L = [
            tuple(
                sorted(
                    tuple(x for x, y in zip(B, code, strict=True) if y == k)
                    for k in set(code)
                )
            )
            for B, code in zip(g.blocks, readings, strict=True)
        ]
        if max(g.bill(p)[0] for p in L) != 1:
            continue
        costs = [
            sum((x & k).bit_count() for k in (r & ~1, t & ~1))
            for S in features
            for x in S
        ]
        doubles.append((max(costs), (r | t).bit_count(), sum(costs), r, t))
    assert labels == [27, 30, 35, 44, 45, 49, 55]
    without = verify([12, 20], True)
    triple = verify([4, 8, 16], True)
    one = verify([min(singles)[1]])
    two = verify(min(doubles)[-2:])
    direct = verify(price[best][1:])
    assert [z["worst"] for z in (one, two, without, direct, triple)] == [
        17,
        9,
        10,
        2,
        10,
    ]
    return {
        "columns": [20, *labels],
        "states": features,
        "no_seed": [without, triple],
        "one": [len(singles), one],
        "two": [len(doubles), two],
        "three": [
            len(separating),
            sum(counts.values()),
            sorted(counts.items()),
            direct,
            verify(price[flip][1:]),
        ],
    }
