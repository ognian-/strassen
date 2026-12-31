"""Optimal prefix recovery of an index, with a binary orientation due at the end."""

import argparse
import json
from itertools import combinations, product
from pathlib import Path


def base(d):
    return (3 * d + 1) // 2


def suffix(k, d, h):
    if k == 4:
        return max(0, d - 4 * h)
    z = max(0, d - 6 * h)
    return (z + 1) // 2 + int(z % 4 == 2)


def simplex(groups, chars):
    return [tuple((a & u).bit_count() % 2 for a in range(groups)) for u in chars]


def cofinal(k, d):
    assert (k == 3 and d <= 6) or (k == 4 and d <= 4)
    if d == 6:
        return [
            tuple(int(i in group) for i in range(6))
            for group in combinations(range(6), 3)
            if 0 in group
        ]
    if d == 5:
        return cofinal(3, 6)[1:]
    chars = [[], [1, 2, 4], [1, 2, 4, 7], [1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 6, 7]]
    return simplex(2 * k, chars[d])


def residual(k, d):
    if k == 4:
        cols = simplex(k, [1, 2, 3] * (d // 2) + [1, 2] * (d % 2))
        return [tuple(x for y in c for x in (y, y)) for c in cols]
    C = []
    sizes = [2 * (d // 4)] * 3
    if d % 4 == 3:
        sizes = [x + y for x, y in zip(sizes, (1, 2, 2), strict=True)]
    for i, n in enumerate(sizes):
        for j in range(n):
            col = [0] * 6
            col[2 * i : 2 * i + 2] = [j % 2, 1 - j % 2]
            k2 = (i + 1) % 3
            col[2 * k2 : 2 * k2 + 2] = [1, 1]
            C.append(tuple(col))
    if d % 4 in (1, 2):
        Z = simplex(3, [1, 2, 3][: base(d % 4)])
        C.extend(tuple(a for b in z for a in (b, b)) for z in Z)
    assert len(C) == base(d)
    return C


def scheme(k, d, h):
    q = 6 if k == 3 else 4
    m = min(h, d // q)
    cols = cofinal(k, q) * m
    z = d - m * q
    cols += residual(k, z) if h == m else cofinal(k, z)
    late = [tuple(range(2)) * k] * suffix(k, d, h)
    assert len(cols) <= base(d) + h
    rows = list(zip(*cols, strict=True))
    for i, j in combinations(range(2 * k), 2):
        dist = sum(a != b for a, b in zip(rows[i], rows[j], strict=True))
        assert dist >= d - (len(late) if i // 2 == j // 2 else 0)
    return cols, late


def triple_check():
    data = []
    for k in (3, 4):
        for z in product(range(3), repeat=k):
            mono = 0
            for i, j, r in combinations(range(k), 3):
                mono += z[i] * z[j] * z[r] + (2 - z[i]) * (2 - z[j]) * (2 - z[r])
            v = z.count(1)
            assert mono >= (v - 1 if k == 3 else 2 * v)
            data.append([k, list(z), v, mono])
    return data


def run():
    data = {}
    for k in (3, 4):
        for d in range(1, 33):
            choices = []
            for h in range(d // (6 if k == 3 else 4) + 2):
                _front, late = scheme(k, d, h)
                choices.append([base(d) + h, len(late)])
            entry = {"points": choices}
            if d in (3, 6):
                entry["first"] = [scheme(k, d, h) for h in (0, 1)]
            data[f"{k}/{d}"] = entry
    return {"codes": data, "column": triple_check()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
