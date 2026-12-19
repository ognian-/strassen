"""Independent audit of Copying the direction in Theory 150 and a partial-mark extension."""

import argparse
import json
from itertools import accumulate, product
from math import comb, isqrt, prod
from pathlib import Path

from .ten.digits import smith

OLD = Path(__file__).resolve().parents[1] / "artifacts" / "campaign13"


def multiply(a, b):
    if len(a[0]) != len(b):
        raise ValueError("matrix shapes")
    cols = list(zip(*b, strict=True))
    return [[sum(x * y for x, y in zip(row, col)) for col in cols] for row in a]


def identity(n):
    return [[int(i == j) for j in range(n)] for i in range(n)]


def exact(x, d):
    q, r = divmod(x, d)
    if r:
        raise ArithmeticError("nonintegral quotient")
    return q


def transform(m, axes, inverse=False):
    words = list(product(range(m), repeat=axes))
    return [
        [
            prod(comb(i, j) * (1 if inverse or (i - j) % 2 == 0 else -1) for i, j in zip(u, v))
            for v in words
        ]
        for u in words
    ]


def left_modulo(c, p, mod):
    """Eliminate using unit pivots, tracking the row operations."""
    n = len(c[0])
    rows = [v + e for v, e in zip(c, identity(len(c)))]
    for j in range(n):
        pos = next(i for i in range(j, len(rows)) if rows[i][j] % p)
        rows[j], rows[pos] = rows[pos], rows[j]
        scale = pow(rows[j][j], -1, mod)
        pivot = [(z * scale) % mod for z in rows[j]]
        rows[j] = pivot
        for i, row in enumerate(rows):
            if i == j or not row[j]:
                continue
            k = row[j]
            rows[i] = [(a - k * b) % mod for a, b in zip(row, pivot)]
    return [v[n:] for v in rows[:n]]


def corrected(c, r, p, mod):
    """Use the exact scaled inverse to lift a modular left inverse."""
    unit = identity(len(c[0]))
    if multiply(r, c) != [[a * mod for a in v] for v in unit]:
        raise ArithmeticError("scaled inverse")
    l0 = left_modulo(c, p, mod)
    error = [[exact(a - b, mod) for a, b in zip(u, v)] for u, v in zip(unit, multiply(l0, c))]
    left = [[x + y for x, y in zip(u, v)] for u, v in zip(l0, multiply(error, r))]
    if multiply(left, c) != unit:
        raise ArithmeticError("integer left inverse")
    return left


def marked(p):
    # Evaluate a marked direction at all p possible level values.
    m = p - 1
    a = [[p * int(i == j) - 1 for j in range(m)] for i in range(p)]
    f = transform(m, 1)
    v = multiply(a, list(zip(*f)))
    c = [[exact(x, 1 if j == 0 else p) for j, x in enumerate(row)] for row in v]
    perm = [0, *reversed(range(1, m))]
    rows = [[c[i][j] for j in perm] for i in range(m, 0, -1)]
    inv = identity(m)
    for i in range(m):
        sign = rows[i][i]
        if abs(sign) != 1:
            raise ArithmeticError("marked diagonal")
        for t in (rows, inv):
            t[i] = [x * sign for x in t[i]]
        for k in range(i + 1, m):
            z = rows[k][i]
            for t in (rows, inv):
                t[k] = [x - z * y for x, y in zip(t[k], t[i])]
    left = [[0, *reversed(inv[perm.index(i)])] for i in range(m)]
    if multiply(left, c) != identity(m) or multiply(v, list(zip(*transform(m, 1, True)))) != a:
        raise ArithmeticError("marked recovery")
    return left


def weights(p, axes):
    m = p - 1
    return [
        [(sum(row) + h + m - 1) // m for h in range(m)] for row in product(range(m), repeat=axes)
    ]


def grid(p, axes):
    if p < 3 or any(p % i == 0 for i in range(2, isqrt(p) + 1)) or axes < 1:
        raise ValueError("odd prime and positive dimension")
    m = p - 1
    keys = list(product(range(1, p), repeat=axes))
    w = weights(p, axes)
    scales = [p**j for v in w for j in v]
    f = transform(m, axes + 1)
    inverse = transform(m, axes + 1, True)
    packet = []
    for x, *y in product(range(p), repeat=axes + 1):
        lv = [(x + sum(a * b for a, b in zip(key, y))) % p for key in keys]
        packet.append([p * int(s == h) - 1 for s in lv for h in range(m)])
    v = multiply(packet, list(zip(*f)))
    if multiply(v, list(zip(*inverse))) != packet:
        raise ArithmeticError("change of basis")
    c = [[exact(x, s) for x, s in zip(row, scales)] for row in v]
    # R^T = A (I tensor (I+J)) F_*^{-1} D_w.
    plus = []
    for row in packet:
        plus.append(
            [z + sum(row[i : i + m]) for i in range(0, len(row), m) for z in row[i : i + m]]
        )
    r = [[s * x for x in v] for s, v in zip(scales, zip(*multiply(plus, inverse)))]
    left = corrected(c, r, p, p ** (axes + 2))
    if multiply(left, v) != [[s * x for x in row] for row, s in zip(identity(len(scales)), scales)]:
        raise ArithmeticError("forward map")
    for row in w:
        if not all(row[0] <= x <= row[0] + (h > 0) for h, x in enumerate(row)):
            raise ArithmeticError("row bounds")
    return dict(
        p=p,
        axes=axes,
        shape=[len(packet), len(scales)],
        packet=hist([j for row in w for j in row]),
        directions=hist([row[0] for row in w]),
        max_entry=max(abs(x) for row in left for x in row),
        marked_inverse=marked(p),
    )


def hist(values):
    return [values.count(j) for j in range(max(values) + 1)]


def convolution(u, v):
    a = [0] * (len(u) + len(v) - 1)
    for i, x in enumerate(u):
        for j, y in enumerate(v):
            a[i + j] += x * y
    return a


def power(v, n):
    out = [1]
    for _ in range(n):
        out = convolution(out, v)
    return out


def ceil_ratio(x, y):
    return (x + y - 1) // y


def costs(rows, source, target, b):
    if b < 0:
        raise ValueError("nonnegative allowance required")
    a = list(accumulate(source))
    cap = sum(rows[: b + 1])
    fused = max(
        ceil_ratio(count, a[min(b + j, len(a) - 1)]) for j, count in enumerate(accumulate(target))
    )
    return dict(b=b, usable=cap, separate=ceil_ratio(sum(rows), cap), fused=fused)


def table(n):
    if n < 1:
        raise ValueError("positive copy count required")
    d = power([1, 25, 10], n)
    a = power([1, 80, 125, 10], n)
    t = power([36, 180], n)
    return [costs(d, a, t, b) for b in range(2 * n + 1)]


def assignments(n, b):
    """The three-site maps on normal-form slots. Wire labels start at zero."""
    w = weights(7, 2)
    usable = [r for r in product(range(36), repeat=n) if sum(w[i][0] for i in r) <= b]
    for k in range(36**n):
        wire, index = divmod(k, len(usable))
        yield k, usable[index], wire


def slots(n):
    w = weights(7, 2)
    # Construct the fused matching independently by expanding the lists.
    words = list(product(range(36), repeat=n))
    levels = list(product(range(6), repeat=n))
    exponents = {r: [sum(w[i][h] for i, h in zip(r, H)) for H in levels] for r in words}
    actual = sorted(v for row in exponents.values() for v in row)
    goal = [sum(h != 0 for h in H) for H in levels]
    wanted = sorted(goal * len(words))
    data = table(n)
    for rec in data:
        b = rec["b"]
        seen = set()
        count = 0
        for k, r, label in assignments(n, b):
            if k != len(seen) or (r, label) in seen:
                raise ArithmeticError("slot collision")
            seen.add((r, label))
            for a, q in zip(exponents[r], goal):
                extra = b + q - a
                if extra < 0 or 7**a * 7**extra != 7**b * 7**q:
                    raise ArithmeticError("coefficient")
                count += 1
        if (
            count != 216**n
            or label + 1 != rec["separate"]
            or (rec["separate"] - 1) * rec["usable"] >= 36**n
        ):
            raise ArithmeticError("separate capacity")

        def fits(s):
            return all(actual[i // s] <= b + v for i, v in enumerate(wanted))

        s = rec["fused"]
        if not fits(s) or s > 1 and fits(s - 1):
            raise ArithmeticError("fused matching")
    return data


def partial(groups):
    """Zero-level Smith data with the full grid of Newton rows at X."""
    points = list(product(range(1, 7), repeat=2))
    basis = transform(6, 2, True)
    w = weights(7, 2)
    if sorted(k for g in groups for k in g) != points:
        raise ValueError("partition")
    rows = [0, 0, 0]
    for group in groups:
        projected = [[7 ** w[i][0] * basis[points.index(k)][i] for k in group] for i in range(36)]
        diag = smith(projected)
        if len(diag) != len(group) or any(t not in (1, 7, 49) for t in diag):
            raise ArithmeticError("zero slice")
        for j in range(3):
            rows[j] += diag.count(7**j)
    return rows


def archived():
    src = json.loads((OLD / "wires.json").read_text())
    single = {}
    for name, r in src["partitions"].items():
        groups = [[tuple(k) for k in block["keys"]] for block in r["blocks"]]
        rows = partial(groups)
        records = [costs(rows, r["source"], [36, 180], b) for b in range(3)]
        if any([v[tag] for v in records] != r[tag] for tag in ("separate", "fused")):
            raise ArithmeticError(name)
        single[name] = rows
    mixed = []
    for rec in src["copies"]:
        n = rec["n"]
        rows = convolution(single["strips"], power(single["pairs"], n - 1))
        values = [costs(rows, rec["source"], rec["target"], b) for b in range(n + 2)]
        if [v["fused"] for v in values] != rec["fused"] or any(
            values[int(k)]["separate"] != v for k, v in rec["exact"].items()
        ):
            raise ArithmeticError("mixed product")
        mixed.append(dict(n=n, rows=rows, values=values))
    return dict(zero_slice=single, mixed=mixed)


def run():
    grids = [grid(p, d) for p, d in ((7, 2), (3, 1), (3, 2), (3, 3), (5, 2), (11, 1))]
    old = json.loads((OLD / "label_pilot.json").read_text())
    if grids[0]["packet"] != old["joint"]["packet"] or grids[0]["directions"] != [1, 25, 10]:
        raise ArithmeticError("pilot")
    middle = [table(n)[n] for n in range(1, 41)]
    if not all(r["fused"] == 2 for r in middle):
        raise ArithmeticError("one bit")
    return dict(grids=grids, one=slots(1), two=slots(2), middle=middle, partial=archived())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--copies", type=int, help="print only the exact tradeoff at this length")
    args = cli.parse_args()
    print(json.dumps(run() if args.copies is None else table(args.copies), indent=2))
