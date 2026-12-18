"""Keep signed, positioned faces and transport their two paths across bases."""

import argparse
import json
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from struct import pack

from ..digit_pilot import CENTRE, GROUPS, WIDTH, edits, small_divisor, walsh
from ..prime_search import sieve

BASES = (2, 4, 8, 10, 12, 16)


def digits(n, b):
    v = []
    while n:
        n, d = divmod(n, b)
        v.append(d)
    return v


def carries(n, u, b):
    # Signed digits of u (no modular wrap). Positive for addition, negative
    # for subtraction. Set bit i if the edge carries out of position i.
    if b < 2 or n + u < 0:
        raise ValueError("invalid edge")
    sign = 1 if u >= 0 else -1
    v = abs(u)
    state = mask = 0
    bit = 1
    while v or state:
        n, d = divmod(n, b)
        v, e = divmod(v, b)
        state = (d + sign * e + state) // b
        if state:
            mask |= bit
        bit *= 2
    return sign * mask


def change(n, m, b):
    a = digits(n, b)
    d = digits(m, b)
    if len(d) != len(a):
        return 0
    return sum(i != j for i, j in zip(a, d))


def circulation(r):
    # Encoding carries in base four prevents accidental cancellation of
    # nonzero coefficients when the two length-two paths are compared.
    return sum(
        (1 if mask > 0 else -1)
        * sum(1 << (2 * j) for j in range(abs(mask).bit_length()) if abs(mask) >> j & 1)
        * orient
        for mask, orient in zip(r, (1, 1, -1, -1))
    )


def faces(n, b, primes):
    axes = []
    old = digits(n, b)
    for i, axis in enumerate(edits(n, b)):
        axes.append([(old[i] + u // b**i, u, small_divisor(n + u, primes)) for u in axis])
    return axes


def chart(n, b, primes, stream=None):
    if small_divisor(n, primes):
        raise ArithmeticError("composite centre")
    axes = faces(n, b, primes)
    result = {k: Counter() for k in BASES}
    digest = sha256()
    spectrum = Counter()
    prime_bits = 0
    index = 0
    examples = {}
    first = {(k, u): carries(n, u, k) for k in BASES for axis in axes for _, u, _ in axis}
    position = {k: {u: i for i, row in enumerate(edits(n, k)) for u in row} for k in BASES}
    for i, j in combinations(range(len(axes)), 2):
        for (x, u, p), (y, v, q) in product(axes[i], axes[j]):
            z = n + u + v
            prime = int(not small_divisor(z, primes))
            prime_bits |= prime << index
            f = [1, int(not p), int(not q), prime]
            h = walsh(f)
            if walsh(f[1::-1] + f[:1:-1]) != [h[0], -h[1], h[2], -h[3]] or walsh(
                [f[2], f[3], f[0], f[1]]
            ) != [h[0], h[1], -h[2], -h[3]]:
                raise ArithmeticError("axis reversal")
            if walsh([f[0], f[2], f[1], f[3]]) != [h[0], h[2], h[1], h[3]]:
                raise ArithmeticError("axis swap")
            spectrum[h[3]] += 1
            for k in BASES:
                a, c = first[k, u], first[k, v]
                steps = (a, carries(n + u, v, k), c, carries(n + v, u, k))
                # Both paths have the same total at every carry position.
                if circulation(steps):
                    raise ArithmeticError("carry cancellation")
                lengths = [abs(r).bit_count() for r in steps]
                diff = sum(lengths[:2]) - sum(lengths[2:])
                dist = change(n, z, k)
                # The diagonal can have length two even when its original
                # intermediate vertices no longer define independent edits.
                pos = position[k]
                face = u in pos and v in pos and pos[u] != pos[v]
                if face and (dist != 2 or any(steps)):
                    raise ArithmeticError("independent substitutions")
                if k == b and not face:
                    raise ArithmeticError("source geometry")
                if face:
                    result[k]["faces"] += 1
                if h[3] == 2:
                    result[k]["returns"] += 1
                    if face:
                        result[k]["return_faces"] += 1
                    result[k][
                        "edge"
                        if dist == 1
                        else "length"
                        if not dist
                        else "two"
                        if dist == 2
                        else "longer"
                    ] += 1
                    if diff:
                        result[k]["unequal_return"] += 1
                if diff:
                    result[k]["unequal"] += 1
                digest.update(pack("<6i", k, index, *steps))
                if stream is not None or (h[3] == 2 and (dist == 1 or diff)):
                    record = [
                        n,
                        b,
                        i,
                        x,
                        j,
                        y,
                        [n, n + u, n + v, z],
                        f,
                        h,
                        k,
                        dist,
                        steps,
                        diff,
                        face,
                    ]
                    if stream is not None:
                        stream.write(json.dumps(record) + "\n")
                    if h[3] == 2 and dist == 1:
                        examples.setdefault("edge", record)
                    if h[3] == 2 and diff:
                        examples.setdefault("unequal", record)
            index += 1
    return dict(
        centre=n,
        base=b,
        axes=axes,
        squares=index,
        prime_bits=hex(prime_bits),
        spectrum=spectrum,
        charts=result,
        carry_hash=digest.hexdigest(),
        examples=examples,
    )


def support_sets(width, k):
    return [
        sum(int(bool(x & (((1 << k) - 1) << j))) << (j // k) for j in range(0, width, k))
        for x in range(1 << width)
    ]


def counts(powers, k):
    # Evaluate all exact changed-position sets via a two-state transform
    # per digit. The two rows represent equality and inequality.
    v = powers.copy()
    step = 1
    while step < len(v):
        for start in range(0, len(v), 2 * step):
            for i in range(start, start + step):
                a, b = v[i], v[i + step]
                v[i], v[i + step] = a + b, ((1 << k) - 1) * a - b
        step *= 2
    return v


def suffix():
    flags = bytearray(1 << 20)
    for p in sieve(len(flags) - 1):
        flags[p] = 1
    tables = {k: support_sets(WIDTH, k) for k in GROUPS}
    size = 1 << WIDTH
    out = []
    for j in (18, 19):
        for_k = {k: [0] * (1 << (WIDTH // k)) for k in GROUPS}
        delta = [0] * size
        for start in range(1 << j, 2 << j, size):
            f = flags[start : start + size]
            v = [x * x for x in walsh(f)]
            for k in GROUPS:
                a = for_k[k]
                for h, y in zip(tables[k], v):
                    a[h] += y
            for i, x in enumerate(walsh(v)):
                delta[i] += x
        for k, a in for_k.items():
            direct = [0] * len(a)
            for i, v in zip(tables[k], delta):
                direct[i] += v
            if counts(a, k) != direct or any(x % size for x in direct):
                raise ArithmeticError("autocorrelation")
            pairs = [x // size for x in direct]
            if any(x % 2 for x in pairs[1:]):
                raise ArithmeticError("asymmetry")
            out.append(dict(lo=1 << j, base=1 << k, power=a, ordered_pairs=pairs))
    return out


def charts(inputs, stream=None):
    centres = [
        CENTRE,
        *sorted(map(int, json.loads((inputs / "isolation.json").read_text())["boundaries"])),
    ]
    primes = sieve(8192)
    return [chart(n, b, primes, stream) for n in centres for b in BASES]


def run(times, inputs):
    return dict(suffix=suffix(), full=charts(inputs))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    opt = parser.parse_args()
    with opt.destination.open("x") as stream:
        charts(Path(__file__).resolve().parents[2] / "artifacts" / "campaign9", stream)
