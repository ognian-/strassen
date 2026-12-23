"""Enumerate signings by parity equations on individual product cells."""

from collections import Counter
from itertools import product

from .common import get, past


def run(times, inputs):
    target = get("boxes")
    good = set(past(45, "boxes4")["singletons"] + past(45, "boxes4")["corrections"])
    out = {}
    hist = Counter()
    shared = {}
    for E, boxes, _ in target["solutions"]:
        # A product must fan in or fan out on at least one leg.
        if all(x.bit_count() == 1 for b in boxes for x in b):
            continue
        # Gauge: the first factor and the second start positive.
        hubs = [
            sum(abs(i - h) for box in boxes for i in range(4) if box[2] >> i & 1)
            for h in range(4)
        ]
        local = sum(
            min(sum(abs(i - h) for i in range(4) if b[2] >> i & 1) for h in range(4))
            for b in boxes
        )
        bits = 0
        cells = {}
        length = 0
        for box in boxes:
            ids = [[j for j in range(4) if m >> j & 1] for m in box]
            length += sum(min(sum(abs(t - i) for i in q) for t in q) for q in ids)
            labels = []
            for k, axis in enumerate(ids):
                col = []
                for j, i in enumerate(axis):
                    if k < 2 and not j:
                        col.append((i, 0))
                    else:
                        col.append((i, 1 << bits))
                        bits += 1
                labels.append(col)
            for (i, u), (j, v), (k, w) in product(*labels):
                cells.setdefault(i * 16 + j * 4 + k, []).append(u ^ v ^ w)
        assert set(E) <= good
        # Test all cells against the original tensor, including the three defects.
        key = tuple(E)
        base = out.setdefault(key, [0, 0, None])
        base[0] += 1
        pivots = {}
        test = []
        for i, v in cells.items():
            wanted = int(i in good)
            if len(v) == 1 and i not in E:
                assert wanted
                row = v[0]
                while row:
                    j = row.bit_length() - 1
                    if j not in pivots:
                        pivots[j] = row
                        break
                    row ^= pivots[j]
            else:
                test.append((i, v, wanted))
        count = 0
        # Positive products impose even parity, including double negatives.
        space = [0]
        for j in range(bits):
            if j in pivots:
                space = [m | (((m & pivots[j]).bit_count() % 2) << j) for m in space]
            else:
                space += [m | 1 << j for m in space]
        for m in space:
            cost = 0
            for i, v, b in test:
                w = sum(1 - 2 * ((u & m).bit_count() % 2) for u in v)
                if i not in E and w != b:
                    break
                cost += abs(w - b)
            else:
                cost += sum(i not in cells for i in E)
                count += 1
                # Produce one box at a time, deliver before freeing it.
                negative = sum(
                    (m & u).bit_count() % 2 for v in cells.values() for u in v
                )
                cand = [length + cost, negative, boxes, m, bits]
                common = [
                    length + cost - local + min(hubs),
                    hubs.index(min(hubs)),
                    boxes,
                    m,
                ]
                if key not in shared or common < shared[key]:
                    shared[key] = common
                if not base[2] or cand < base[2]:
                    base[2] = cand
        hist[count] += 1
        base[1] += count
    return dict(
        shared=sorted(shared.items()),
        by_support=sorted(out.items()),
        hist=sorted(hist.items()),
    )
