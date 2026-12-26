"""Check the whole deficit curve and locate the first order-sensitive contact."""

from collections import Counter
from itertools import permutations, product

from ._renewal import bound, first, prefix, step, surcharge


def check(unit, cycle, b, cap):
    limit = bound(b, unit, cap, cycle)
    Y = (0,) + (11 * unit,) * b
    seq = (cycle * limit)[:-1][::-1]
    result = [0] * (b + 1)
    last = None
    for h, total, K in prefix(seq, b, unit):
        if h > 1:
            Y = step(Y, seq[h - 2], unit, cap)
        V = tuple(surcharge(h, total, K, unit, i, cap) for i in range(b + 1))
        assert Y == V, (unit, cycle, h, cap, Y, V)
        if h % len(cycle) == 0:
            assert last is None or all(x <= y for x, y in zip(last, Y))
            last = Y
            for i, y in enumerate(Y):
                if y == i * unit * (11 + cap * int(any(cycle))) and not result[i]:
                    result[i] = h // len(cycle)
    assert result == [first(i, unit, cap, cycle) for i in range(b + 1)], (
        cycle,
        unit,
        result,
    )
    return result


def encounter():
    # Keep the terminal adjustment, price multiset and number of seams fixed.
    for unit in range(2, 12):
        for size in range(3, 6):
            for v in product(range(1, unit + 1), repeat=size):
                if sorted(v[:-1]) != list(v[:-1]):
                    continue
                for b in range(1, 9):
                    rows = []
                    for x in sorted(set(permutations(v[:-1]))):
                        y = x + v[-1:]
                        rows.append([first(b, unit, 2, y), y])
                    if min(rows)[0] < max(rows)[0]:
                        result = []
                        for h, Y in (min(rows), max(rows)):
                            assert check(unit, Y, b, 2)[b] == h
                            trace = []
                            for l, t, K in prefix((Y * h)[:-1][::-1], b, unit):
                                trace.append(
                                    [l, t, K[b], surcharge(l, t, K, unit, b, 2)]
                                )
                            result.append([h, Y, trace])
                        return [unit, b, result]
    raise AssertionError


def run(times, inputs):
    hist = []
    for unit in range(1, 10):
        for length in (1, 2, 3):
            C = Counter()
            for v in product(range(unit + 1), repeat=length):
                for cap in range(3):
                    H = check(unit, v, 7, cap)
                    C[cap, H[-1], int(H[-1] == bound(7, unit, cap, v))] += 1
            hist.append([unit, length, sum(C.values()), sorted(C.items())])
    sharp = []
    for unit in (1, 2, 3, 7, 8, 19, 32, 31, 101, 1024):
        for cap in (1, 2):
            B = 14 if unit < 100 else 4
            H = check(unit, (1,), B, cap)
            assert H[1:] == [
                1 + unit * b + (unit // 2 if cap == 2 else 0) for b in range(1, B + 1)
            ]
            sharp.append([unit, cap, H])
    return {"periods": hist, "tight": sharp, "order": encounter()}
