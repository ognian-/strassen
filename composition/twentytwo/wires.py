"""Short star ideals and an all-length sign obstruction to heterogeneous nullities."""

from collections import Counter
from itertools import combinations_with_replacement as cwr
from itertools import product
from math import comb
from pathlib import Path
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..nine.matrix import build
from ..twentyone import wires as x

# Nine lower-size and seven higher-size factors. Use every multiset through
# eleven background coordinates. Distinguish the two ranks at size 30.
STAR = [(n, n) for n in (3, 4, 5, 6, 7, 8, 10, 12, 16)] + [
    (30, 24),
    (30, 26),
    (31, 26),
    (33, 26),
    (34, 26),
    (35, 26),
    (36, 26),
]


def factors(v, i):
    a, b = [j for j in range(3) if j != i]

    def F(j):
        return ([0, 1, 0], [1, v[j][1], v[j][0]])

    for p, q in product(F(a), F(b)):
        A, B, C, D, E, G = x.w.multiply(x.w.multiply(p, q), [1, -v[i][0]])
        assert min(A, B, C) >= 0 and max(D, E, G) <= 0
        yield A, B, C, D, E, G


def sign_proof(choices):
    types = sorted({(c - r, r - 1) for c, r, k in choices})
    records = []
    for v in cwr(types, 3):
        if v[0][0] == v[2][0]:
            continue
        # The all-cyclic section cannot belong to L minus R, the all-coloop
        # section cannot belong to R for an essential ideal.
        low = list(factors(v, 0))[:-1]
        high = list(factors(v, 2))[1:]

        def lower(k, j, s):
            return min(
                (B * j + C * s) * k**3 + D * s**2 * k**2 + E * s**3 * k + G * s**4
                for A, B, C, D, E, G in low
            )

        def upper(k, j, s):
            return max(
                ((A * j + B * s) * j + C * s**2) * k + D * s**3
                for A, B, C, D, E, G in high
            )

        for k in range(1, 49):
            if lower(k, 0, 4) >= 0 and upper(k, k, 4) <= 0:
                records.append([v, k])
                break
        else:
            assert lower(12, 0, 1) >= 0
            counts = [0, 0]
            for i in range(96):
                for j in range(i + 1):
                    if i and lower(i, j, 8) >= 0:
                        counts[0] += 1
                    else:
                        assert upper(i + 1, j + 1, 8) <= 0
                        counts[1] += 1
            records.append([v, 0, *counts])
    return records


def directed(seeds, types=STAR, mode=0):
    assert all((*v, 0) in seeds for v in types)
    with TemporaryDirectory(prefix="xxii-math-") as tmp:
        raw = check_output(
            [build(tmp, "wires", Path(__file__).parent)],
            input=str(mode) + "\n" + "".join(f"{c} {r}\n" for c, r in types),
            text=True,
        )
    records = [list(map(int, index.split())) for index in raw.splitlines()]
    winners = []
    for n, num, passed, hits, leaves, *indices in records:
        assert num == comb(len(types) + n - 4, n - 3)
        if hits:
            bg = tuple((*types[i], 0) for i in indices[3:])
            free = tuple((18, 17, v) for v in indices[:3])
            cert = x.certify(bg, free, seeds)
            assert all(p <= 2 for ideal, k, p, *_ in cert["ideals"] if k)
            assert cert["flow"]["price"] > 2
            winners.append(cert)
    return dict(types=types, records=records, winners=winners)


def backgrounds(seeds):
    seen = set()
    for c in [*x.BACKGROUNDS, (30, 33, 34, 34, 36, 36, 5, 6, 8, 10, 11, 12)]:
        bg = tuple(sorted((j, 24 if j in (29, 30) else min(j, 26), 0) for j in c))
        for v in [bg, *[bg[:i] + bg[i + 1 :] for i in range(len(bg))]]:
            if v not in seen:
                seen.add(v)
                yield "historical", v
    rng = Random(22003)
    fixed = sorted(t for t in seeds if not t[2])
    for n in range(3, 15):
        yield "held", tuple(sorted(rng.choices(fixed, k=n - 3)))


def run(times, inputs):
    seeds = x.menu()
    choices = sorted(t for t in seeds if t[2])
    proof = sign_proof(choices)
    counts = Counter(len({c - r for c, r, k in v}) for v in cwr(choices, 3))
    start = perf_counter()
    star = directed(seeds)
    base = [(c, c) for c in range(2, 27)]
    extra = [
        directed(seeds, base + suffix, 1)
        for suffix in (
            [(c, 26) for c in range(29, 37)],
            [(29, 26), (30, 24), *[(c, 26) for c in range(33, 37)]],
        )
    ]
    times["directed"] = perf_counter() - start
    start = perf_counter()
    panels = []
    witnesses = []
    for source, bg in backgrounds(seeds):
        result = x.scan(bg, choices, 3)
        gaps = Counter()
        for v, prices in result["wins"]:
            k = len({c - r for c, r, _ in v})
            gaps[k] += 1
            if prices[0] > max(prices[1:]):
                assert k == 1
                cert = x.certify(bg, v, seeds)
                witnesses.append([len(panels), cert])
        panels.append(
            dict(
                source=source,
                background=bg,
                gaps=[gaps[k] for k in (1, 2, 3)],
                winners=result["wins"],
            )
        )
    times["all"] = perf_counter() - start
    return dict(
        star=star,
        extra=extra,
        signs=proof,
        denominator=[counts[k] for k in (1, 2, 3)],
        panels=panels,
        essential=witnesses,
    )
