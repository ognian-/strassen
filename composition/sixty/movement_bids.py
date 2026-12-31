"""When identical unfilled gaps and outstanding sums admit different starts."""

import json
from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from ..fiftynine.jacobiforest import paths
from ..fiftyseven.rightsets import read
from ..fiftysix.tailguard import palettes


def mask(a):
    return sum(1 << j for j in a)


def unpack(d):
    return [i for i in range(d.bit_length()) if d >> i & 1]


def compare(prior, inner, ends, left, pal):
    a, b = prior

    # Split by a new contiguous sum. Try actual endpoint starts before
    # allowing internal windows that may never reach either endpoint.
    def prefix(path, available, used, limit, local):
        if len(path) == limit:
            if bool(used & a[0]) != bool(used & b[0]):
                return path, bool(used & b[0])
            return None
        x = path[-1]
        hops = available & ((left & ~used) >> x)
        while hops:
            lowbit = hops & -hops
            hops -= lowbit
            y = lowbit.bit_length() - 1
            z = x + y
            reserved = used | (1 << z)
            for f in reversed(path[:-1]):
                z += f
                if (reserved | pal) >> z & 1:
                    break
                reserved |= 1 << z
            else:
                if local and sum(path) + y > 126:
                    continue
                if reserved & a[0] and reserved & b[0]:
                    continue
                v = prefix((*path, y), available ^ lowbit, reserved, limit, local)
                if v:
                    return v
        return None

    def show(local):
        for size in range(3, 8):
            for x in unpack(inner if local else ends):
                result = prefix((x,), inner & ~(1 << x), 0, size, local)
                if result:
                    return result
        return None

    start = show(False)
    return [
        [[x, y, unpack(w)] for w, x, y in prior],
        start,
        show(True) if not start else None,
    ]


def batch(d, s, m, n):
    def records(k):
        return [
            (mask(w), mask(a[: k - 1]), mask(a[k - 1 :]), w) for w, a in paths(d, s, k)
        ]

    endpoints = mask(i for i, t in enumerate(d, 1) if t == 1)
    gaps = mask(i for i, t in enumerate(d, 1) if t)
    pal = mask(s)
    groups = defaultdict(list)
    P, Q = records(m), records(n)
    for i, (u, v, w, x) in enumerate(P):
        for j, (a, b, c, y) in enumerate(Q):
            if (m != n or i < j) and not (u & a or v & b or w & c):
                groups[u | a, v | b].append((w | c, x, y))
    small = len({(u & endpoints, v) for u, v in groups})
    shapes = Counter()
    deeper = []
    witness = None
    for (u, v), prior in groups.items():
        assert len({w for w, _, _ in prior}) == len(prior)
        if len(prior) == 1:
            continue
        # A local triple oriented out of an endpoint. Only internal gaps
        # can appear in the next two positions of the residual long path.
        a = gaps & ~u
        left = pal & ~v
        inner = a & ~endpoints
        sig = [0] * len(prior)
        example = None
        for p in unpack(a & endpoints):
            for q in unpack(inner & (left >> p)):
                for r in unpack(inner & (left >> q)):
                    t = p + q + r
                    if q == r or pal >> t & 1:
                        continue
                    active = [not (w >> t & 1) for w, _, _ in prior]
                    if any(active) and not all(active):
                        if example is None:
                            example = [p, q, r, t, active]
                        for i, j in enumerate(active):
                            sig[i] = (sig[i] << 1) + j
        shapes[len(prior), len(set(sig))] += 1
        if len(set(sig)) < len(prior):
            for i, j in combinations(range(len(prior)), 2):
                if sig[i] == sig[j]:
                    deeper.append(
                        compare([prior[i], prior[j]], inner, a & endpoints, left, pal)
                    )
        if example and witness is None:
            witness = {
                "residual": unpack(a),
                "sums": unpack(left),
                "letters": example,
                "prior": [[x, y, unpack(w)] for w, x, y in prior],
            }
    return [
        m,
        n,
        sum(map(len, groups.values())),
        small,
        len(groups),
        [[a, b, c] for (a, b), c in sorted(shapes.items())],
        witness,
        deeper,
    ]


def run(index):
    prior = read("jacobiforest", 59)["records"]
    results = []
    for j, (d, s) in enumerate(palettes(3)):
        if j // 3 != index:
            continue
        for m, n in [(3, 3), (3, 4), (4, 4)]:
            row = batch(d, s, m, n)
            assert next(a[3] for a in prior if a[:3] == [m, n, j]) == row[2]
            results.append([j, *row])
    return results


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--index", required=True, type=int, choices=range(3))
    a = p.parse_args()
    Path(a.out).write_text(json.dumps(run(a.index), sort_keys=True, indent=2) + "\n")
