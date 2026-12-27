"""One catalogue of entire maps, several clocks and simultaneous guarded dimensions."""

from collections import Counter
from fractions import Fraction as Q
from itertools import pairwise

from ..fiftyfour import metric
from ..fiftyfour.common import past
from ..liv_pilot.flows import chart, crossing

LO = Q(3141592653589793, 10**15)
HI = LO + Q(1, 10**15)


def proofpi():
    def bounds(m):
        total = sum(Q((-1) ** k, m ** (2 * k + 1) * (2 * k + 1)) for k in range(24))
        return total, total + Q(1, 49 * m**49)

    a, b = bounds(5)
    c, d = bounds(239)
    assert LO < 16 * a - 4 * d < 16 * b - 4 * c < HI


def cubic(powers):
    # For H_(2**p,0) the cubic is C-K*a, K=8*(1+pi**2/2).
    A = Q(1)
    U = V = Q(0)
    for p in powers:
        a = Q(2) ** p
        U += A * A / a
        V += A * A
        A *= a
    assert A == 1
    return U, V


def interval(uv):
    u, v = uv
    k = 8 + 4 * LO**2
    K = 8 + 4 * HI**2
    low = u * (k * (1 + LO / 2) - HI**3 / 12) - v * K
    high = u * (K * (1 + HI / 2) - LO**3 / 12) - v * k
    return (low * 1000).__floor__(), (high * 1000).__ceil__()


def turns(w):
    return [w[i:] + w[:i] for i in range(len(w))]


def coupling(p, kind):
    centres = chart((1, 2, 14, 28, 29), (0, p, 0, 3))
    edges = list(pairwise((*centres, centres[0])))
    if kind == "wind":
        return tuple(crossing(a, b, (3, 2)) - crossing(a, b, (5, 2)) for a, b in edges)
    # gamma=pi/log 2 on 1,2 and 1,4,2, respectively.
    signs = (1, -1) if kind == "short" else (1, 1, -1)
    powers = tuple(
        (b[0] - a[0]) * signs[i % len(signs)]
        for i, (a, b) in enumerate(edges * len(signs))
    )
    assert sum(powers) == 0
    return powers


def phase(kind):
    result = []
    bands = []
    for p in range(2):
        bits = coupling(p, kind)
        germs = [cubic(w) for w in turns(bits)]
        prices = [interval(pair) for pair in germs]
        average = tuple(sum(v) / len(v) for v in zip(*germs))
        bands.append(prices)
        result.append(
            {
                "powers": bits,
                "first": list(map(str, germs[0])),
                "millis": prices,
                "mean": list(map(str, average)),
                "mean_millis": interval(average),
            }
        )
    overlaps = [
        [i, j]
        for i, (a, b) in enumerate(bands[0])
        for j, (c, d) in enumerate(bands[1])
        if not (b < c or d < a)
    ]
    return {"clock": kind, "placements": result, "overlaps": overlaps}


def labels():
    words = {}
    for kind in ("wind", "short", "ordinary"):
        for p in range(2):
            w = coupling(p, kind)
            words[kind, p] = w
    prev = {}
    sizes = []
    for n in range(1, metric.MEM + 1):
        prev = {}
        for w in words.values():
            for z in turns(w):
                prev.setdefault((z * (1 + n // len(z)))[:n], set()).add(z[-1])
        sizes.append([n, len(prev), sum(len(s) > 1 for s in prev.values())])
    assert len(prev) == sum(map(len, words.values())) and not any(
        s[2] for s in sizes[-1:]
    )
    binary = metric.run({}, None)
    faces = binary["faces"] + [
        metric.check((Q(1, 2), Q(1, 3), Q(2, 3)), 70),
        metric.check((Q(4, 5), Q(7, 10), Q(9, 10)), 94),
    ]
    letters = sorted({b for w in words.values() for b in w})
    assert Q(2 * len(letters), 2**128) < Q(1, 4096)
    return {
        "powers": letters,
        "contexts": sizes,
        "wind": [coupling(i, "wind") for i in range(2)],
        "lifted_vertices": [len(prev) * binary[k][0] for k in ("left", "right")],
        "faces": faces,
    }


def neighborhoods():
    # Crude integer bounds on |W|, its derivative and Hermite coefficients.
    M = 4096
    inner = Q(1, 8192)
    assert M * (2 * inner + inner**2) < 2
    # H-F on the two strips, z* base value and derivative, log derivative of L.
    b = 80
    assert 80 * 36 * 140 * 1000 < 2**112
    H0 = 100 + 3000 * 24**8 * b
    H1 = 400 + 3000 * 24**8 * b * (16 + 32 + 2)
    assert H0 < 10**17 and H1 < 10**20
    assert (10**17 + 32) * (4 + 2 * M + 32) + 10**20 + 2 < 10**26
    assert (2 * M + 50) * 4 * 10**27 < 10**32
    # Disk bound uses |sin|, |cos|<55 and |u|<2.
    assert 10**4 + (3**32 * 4 * b + 8 * 16 * 15 * 10**27) * 55**8 < 10**52
    assert 10**32 < 2**M // 10**1100
    assert 2 * 10**52 * 8192**2 < 10**61
    old = Counter()
    for _, _, counts, _ in past(54, "portraits")["subdivide"]:
        old.update(counts)
    return {
        "jet": 7,
        "M": M,
        "disk_radius": "1e-65",
        "coefficient_upper": "1e27",
        "real_C1_upper": "1e-1100",
        "old": dict(old),
    }


def run(times, inputs):
    proofpi()
    return {
        "rotations": [phase(c) for c in ("short", "ordinary")],
        "labels": labels(),
        "disk": neighborhoods(),
    }
