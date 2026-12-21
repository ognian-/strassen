"""Orbit observations and a first test installed across price regimes."""

from collections import Counter
from itertools import combinations, product
from math import comb

from ..twentyeight import chiral
from ..twentynine.readings import p
from .common import earlier, old


def optical():
    v = next(r["counts"] for r in old("jones")["results"] if r["counts"])
    letters = chiral.fibres.LETTERS
    assert len(v) == 639
    contexts = []
    for i, x in enumerate(v):
        for e, s in product(range(2), repeat=2):
            z = Counter()
            for a, b in zip(letters, x, strict=True):
                z[a % 256] += b
            z[8] += e
            contexts.append((s, tuple(z[k] for k in (0, 1, 2, 4, 8, 16, 32, 64, 128))))
    reduced = sorted(set(contexts))
    hist = sorted(Counter(Counter(contexts).values()).items())

    def evaluate(f):
        parity = [
            sum(f[j] for j in range(256) if j.bit_count() % 2 == s) for s in (0, 1)
        ]
        return tuple(
            abs(
                parity[s]
                + sum(u * f[j] for j, u in zip((0, 1, 2, 4, 8, 16, 32, 64, 128), x))
            )
            for s, x in reduced
        )

    def score(i, p):
        bits = [i >> ((j + p) % 8) & 1 for j in range(8)]
        return -sum(
            comb(bits[j + 1 :].count(0) + 6, 7) for j, b in enumerate(bits) if b
        )

    probes = {}

    def add(name, cost, f):
        q = evaluate(f)
        probes.setdefault(q, (cost, name))

    for j in range(8):
        add(f"mark{j}", 9, [score(i, j) for i in range(256)])
    add("cyclic8", 8, [int(i.bit_count() == 1) for i in range(256)])
    # On a single-bit addition only the projected nine entries matter.
    seen = set()
    for i, (tag, cost, f) in enumerate(chiral.readers()):
        if cost > 9:
            continue
        key = tuple(f[j] for j in (0, 1, 2, 4, 8, 16, 32, 64, 128)), sum(f)
        if key in seen:
            continue
        seen.add(key)
        add(str(i), cost, f)
    singles = sorted([[-len(set(q)), *t] for q, t in probes.items()])
    pairs = min(
        (-len(set(zip(a, b))), u[0] + v[0], u[1], v[1])
        for (a, u), (b, v) in combinations(probes.items(), 2)
    )
    return dict(
        raw=len(contexts),
        distinct=len(reduced),
        classes=hist,
        cyclic=len(set((s, x[0], sum(x[1:])) for s, x in reduced)),
        menu=len(probes),
        singles=singles,
        pair=pairs,
        all=len(set(zip(*probes))),
    )


def phase():
    panel = earlier("phase")
    clocks, *_ = p.source()

    def choose(points, sgn):
        return p.old.maximum(points, clocks, sgn)["polynomial"]

    out = []
    for fee in (0, 1, 16, 128, 4096):
        for masks in ([15], [7, 8]):
            regimes = []
            for segment in p.p.SEGMENTS:
                table = {
                    (r["stage"], r["signs"], r["first"]): r["price"]
                    for r in panel["orders"]
                    if tuple(r["segment"]) == tuple(segment)
                }
                values = []
                for preset in range(14):
                    points = []
                    for stage, m in product(range(2), masks):

                        def price(i):
                            t, a, b, c = table[stage, m, i]
                            return (
                                t,
                                a
                                + 9 * panel["observed"]["records"][0][stage]
                                + int(len(masks) > 1)
                                + fee * (i != preset),
                                b,
                                c,
                            )

                        points.append(choose([price(i) for i in range(14)], -1))
                    values.append(choose(points, 1))
                opt = choose(values, -1)
                regimes.append(
                    [
                        segment,
                        opt,
                        [j for j, z in enumerate(values) if list(z) == list(opt)],
                        values,
                    ]
                )
            out.append(
                [
                    fee,
                    masks,
                    sorted(set.intersection(*(set(z[2]) for z in regimes))),
                    regimes,
                ]
            )
    return out


def run(times, inputs):
    return dict(optical=optical(), phase=phase())
