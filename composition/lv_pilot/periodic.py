"""LV scope pilot. Compatible switches at a periodic sequence of square rings."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import pairwise, product
from math import acosh, log, log2

from ..campaign28 import render
from ..liv_pilot.flows import dist, switches

UP = ((1, 0), (1, 1))
DOWN = ((1, 1), (0, 1))


def geometry():
    records = []
    anchors = {}
    for r in (2, 3, 4):
        for s in (-1, 1):
            ids, parents, z = switches((s,), r)
            anchors[r, s] = z[2]
            assert z[2] == (r + s, r)
            line = [0]
            for j, h in enumerate(parents, 1):
                line.append(line[h] + ids[j] - ids[h])
            assert line[2] == (2 * r - 1) ** 2 + 2 * r
            records.append([r, s, ids, parents, z, line])
    for r, t in product((2, 3, 4), repeat=2):
        if abs(r - t) == 1:
            edge = tuple(
                tuple(int(dist(anchors[r, a], anchors[t, b]) <= 1) for b in (-1, 1))
                for a in (-1, 1)
            )
            assert edge == (UP if t > r else DOWN)
    return records


def rings(short):
    # The omitted 3 between each two outer rings is forced.
    return tuple(i for r in short for i in (r, 3))


def primitive(k):
    for w in product((2, 4), repeat=k):
        if all(w < w[j:] + w[:j] for j in range(1, k)):
            yield w


def pairs(w, size):
    return tuple(sorted(Counter((w + w)[i : i + size] for i in range(len(w))).items()))


def power(w):
    return tuple(
        sum(a * b for a, b in zip(w, w[j:] + w[:j])) for j in range(len(w) // 2 + 1)
    )


def pressure(w):
    """Trace coefficients by number of positive choices on a closed labelled lap."""
    a, b, c, d = [1], [0], [0], [1]

    def add(x, y):
        return [i + j for i, j in zip(x, y, strict=True)]

    for x, y in pairwise(w + w[:1]):
        assert abs(x - y) == 1
        # Right multiplication by diag(1,z), then by the move matrix.
        a, c = a + [0], c + [0]
        b, d = [0] + b, [0] + d
        if y > x:
            a, c = add(a, b), add(c, d)
        else:
            b, d = add(a, b), add(c, d)
    return tuple(add(a, d))


def root(poly, steps=40):
    """Bracket z=2**(-d) at the unit Perron eigenvalue with dyadic endpoints."""
    n = len(poly) - 1

    def before(t):
        # Sign of 1 - z^(3n) P(z) + z^(7n) with denominators cleared.
        a, b = t.numerator, t.denominator
        p = sum(c * a**i * b ** (n - i) for i, c in enumerate(poly))
        return b ** (7 * n) + a ** (7 * n) > a ** (3 * n) * p * b ** (3 * n)

    lo, hi = Q(0), Q(1)
    assert before(lo) and not before(hi)
    for _ in range(steps):
        mid = (lo + hi) / 2
        if before(mid):
            lo = mid
        else:
            hi = mid
    assert before(lo) and not before(hi)
    return lo, hi


def guard():
    readings = []
    for block in ("011", "0111"):
        heights = [Q(10)]
        for bit in block[::-1]:
            q = heights[-1]
            heights.append((2 * q + 1) / 3 if bit == "1" else 2 * q)
        assert max(heights) <= 10
        readings.append([block, list(map(str, heights))])
    return readings


def details(short):
    w = rings(short)
    poly = pressure(w)
    lo, hi = root(poly)
    t = sum(poly)
    return {
        "outer": "".join(map(str, short)),
        "trace": t,
        "coefficients": poly,
        "trace_half": str(sum(c * Q(1, 2) ** i for i, c in enumerate(poly))),
        "planar": round(acosh(t / 2) / (len(w) * log(1.5)), 10),
        "binary": round(-log2((lo + hi) / 2), 10),
        "z_bracket": [str(lo), str(hi)],
    }


def group(words, with_power):
    classes = defaultdict(list)
    for w in words:
        seq = rings(w)
        classes[pairs(seq, 2), power(seq) if with_power else ()].append(w)
    splits = []
    for (_, power_list), members in classes.items():
        by_size = defaultdict(list)
        for w in members:
            by_size[sum(words[w])].append(w)
        if with_power:
            assert len({words[t] for t in members}) == len(by_size)
        if len(by_size) > 1:
            record = [min(by_size[t]) for t in sorted(by_size)]
            if with_power:
                assert len(by_size) == 2
                assert len({words[t] for t in members}) == 2
            left, right = record[0], record[-1]
            u, v = rings(left), rings(right)
            delta = [i - j for i, j in zip(words[right], words[left])]
            if with_power:
                assert (
                    delta == [0] * 6 + [1, 1, 2, 3, 4, 5, 4, 5, 4, 3, 2, 1, 1] + [0] * 6
                )
            splits.append(
                {
                    "representatives": [details(left), details(right)],
                    "first_distinct_window": next(
                        k for k in range(3, len(u) + 1) if pairs(u, k) != pairs(v, k)
                    ),
                    "power": power_list,
                }
            )
    return len(classes), splits


def run():
    rows = []
    first = {}
    for k in range(1, 13):
        words = {w: pressure(rings(w)) for w in primitive(k)}
        row = [2 * k, len(words)]
        for with_power in (False, True):
            count, splits = group(words, with_power)
            if splits:
                name = "pairs_and_power" if with_power else "pairs"
                first.setdefault(name, splits)
            row.extend((count, len(splits)))
        rows.append(row)
    assert next(t[0] for t in rows if t[3]) == 10
    assert next(t[0] for t in rows if t[5]) == 24
    return {
        "local_geometry": geometry(),
        "guard": guard(),
        "counts": rows,
        "first": first,
    }


if __name__ == "__main__":
    print(render(run()))
