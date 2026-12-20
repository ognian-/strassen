"""XI clock transitions, hard tails, signed recompilation and Pascal controls."""

import json
from collections import Counter
from fractions import Fraction as Q
from itertools import accumulate
from math import comb, factorial
from pathlib import Path
from subprocess import check_output

from .. import wire_powers as w
from ..campaign21 import ARCHIVE
from ..eleven import fox as x

M = 10**33
W = 10**14
U = [0, 0, 2**26, -49 * 2**22, 51 * 2**22, -19 * 2**22, 2**22]


def polynomials(c, r, k):
    f = [1, r - 1, c - r]
    peak = [1, r - 1 + k, c - r]
    a = w.convolution(f, f)
    b = w.convolution(f, peak)
    d = w.convolution(peak, peak)
    return [a, b, d, [2 * y - x for x, y in zip(a, b)]]


def linear(p, m):
    return [sum(c * v[side ^ (c < 0)] for c, v in zip(p, m)) for side in range(2)]


def mul(a, b):
    v = [x * y for x in a for y in b]
    return min(v), max(v)


def divided(a, b, unit):
    return [unit * a // b[1], unit * a // b[0] + 1]


def model(c, r, k, moments):
    # All laws share their one-copy marginal.
    base = [1, r - 1, c - r]
    full = [1, r + k - 1, c - r]
    f = linear(base, moments)
    g = linear(full, moments)
    single = [
        mul(f, f),
        mul(f, g),
        mul(g, g),
        [x * (x + 2 * k * y) for x, y in zip(f, moments[1])],
    ]
    polys = polynomials(c, r, k)
    shared = [[v * M for v in linear(p, moments)] for p in polys]
    laws = []
    for numerator in (0, 1, 2):
        cap = [
            [a * (2 - numerator) + b * numerator for a, b in zip(i, j)]
            for i, j in zip(single, shared)
        ]
        ratios = [divided(2 * M * M * sum(p), q, W) for p, q in zip(polys, cap)]
        winner = max(range(4), key=lambda j: ratios[j][0])
        assert all(ratios[j][1] < ratios[winner][0] for j in range(4) if j != winner)
        prices = []
        for a, b in ratios:
            assert a // W == b // W
            prices.append(a // W + 1)
        laws.append(dict(peak=winner, ratios=ratios, prices=prices))
    hard = [[w.ceil_ratio(sum(p), sum(p[: b + 1])) for p in polys] for b in range(5)]
    return dict(params=[c, r, k], laws=laws, hard=hard)


def invert(p, tail):
    p = p + [0] * (7 - len(p))
    obs = [linear(p, tail["moments"][::i] if i else [[M, M]] * 7) for i in range(7)]
    answers = []
    # Count one interval pair as one slot. Stream the readings once over
    # the seven accumulators, retaining one product and the current input.
    cost = {"multiplications": 49, "additions": 42, "peak_with_table": 49 + 7 + 2}
    for j, (row, target) in enumerate(zip(tail["weights"], accumulate(p))):
        products = [mul(z, v) for z, v in zip(row, obs)]
        low, high = map(sum, zip(*products))
        assert low <= M * W * target <= high
        assert (high - low) * 2 < M * W
        answers.append((low + high + M * W) // (2 * M * W))
    assert answers == list(accumulate(p))
    return dict(poly=p, observations=obs, answers=answers, stream=cost)


def inverses(tail):
    examples = {"union": U}
    for i, p in enumerate(polynomials(28, 24, 1)):
        examples["cell" + str(i)] = p
    pascal = []
    for n in (35, 49, 60, 65):
        labels = [x.valuation(comb(n, j)) for j in range(n + 1)]
        h = [labels.count(i) for i in range(7)]
        moments = [sum(e**j for e in labels) for j in range(1, 7)]
        direct = x.reconstruct([n + 1] + moments)
        jet = x.reconstruct(
            [n + 1]
            + [
                sum(x.leading(e)[j] for e in labels)
                * (-1) ** j
                * factorial(j)
                / x.RATE**j
                for j in range(1, 7)
            ]
        )
        assert direct == jet == h
        swap = next(i for i, e in enumerate(labels) if e != labels[0])
        pascal.append([n, swap, labels[0], labels[swap]])
        examples["row" + str(n)] = h
    # Compare against an exact polynomial inverse at seven equally spaced q.
    nodes = [Q(i, 6) for i in range(7)]
    cols = [list(accumulate(x.interpolate(nodes, row))) for row in w.identity(7)]
    norm = max(sum(map(abs, row)) for row in zip(*cols))
    records = {}
    for key, p in examples.items():
        masses = [sum(v * q**i for i, v in enumerate(p)) for q in nodes]
        assert x.interpolate(nodes, masses) == p + [0] * (7 - len(p))
        records[key] = invert(p, tail)
    gain = tail["gain"][1]
    places = next(j for j in range(50) if 10 ** (6 + j) > 2 * gain)
    return dict(records=records, swaps=pascal, geometric=str(norm), places=places)


def gamma():
    pos, neg = x.G, x.M
    inv = (1, -1)
    # Include reciprocal cancellations in both orientations and a distinct branch.
    raw = [
        *x.CASES,
        (pos, neg, inv, x.R),
        (neg, pos, inv, neg, pos, neg),
        (neg, x.R, x.R, pos, pos),
    ]

    def reduced(case):
        def letters(d):
            count = sum(s for t, s in case if t == d)
            return [(d, 1 if count > 0 else -1)] * abs(count)

        return tuple(letters(1) + letters(-1))

    refs = [x.regular(c + (x.BRANCH,)) for c in raw]
    inputs = {k: x.regular((k,)) for k in (pos, neg, x.R, inv, x.BRANCH)}
    normalized = [reduced(c) for c in raw]
    assert all(x.regular(c + (x.BRANCH,)) == r for c, r in zip(normalized, refs))

    def schedule(cases, shared):
        # Output sent to a sink immediately. Keep parents until their last edge.
        plan = []
        known = set()
        sinks = []
        for i, c in enumerate(cases):
            key = c + (x.BRANCH,)
            for j in range(2, len(key) + 1):
                tag = (0 if shared else i, key[:j])
                if tag in known:
                    continue
                known.add(tag)
                parent = (tag[0], key[: j - 1]) if j > 2 else key[0]
                plan.append((tag, parent, key[j - 1]))
            sinks.append((i, (0 if shared else i, key) if len(key) > 1 else x.BRANCH))
        uses = Counter(v for t, v, b in plan)
        sink = Counter(v for i, v in sinks)
        live = inputs.copy()
        cost = Counter()
        peak = held = sum(map(x.slots, live.values()))

        def check(tag):
            if sink[tag]:
                for i, v in sinks:
                    if v == tag:
                        assert live[v] == refs[i]

        check(x.BRANCH)
        for tag, parent, letter in plan:
            live[tag] = x.convolve(live[parent], inputs[letter], cost)
            cost["convolutions"] += 1
            held += x.slots(live[tag])
            peak = max(peak, held)
            check(tag)
            uses[parent] -= 1
            for v in (parent, tag):
                if not uses[v] and v not in inputs:
                    held -= x.slots(live.pop(v))
        assert live == inputs
        return dict(cost, peak=peak)

    return dict(
        occurrences=raw,
        normalized=normalized,
        orders=[sum(s for d, s in c) for c in raw],
        direct=schedule(raw, False),
        shared=schedule(raw, True),
        cancel=schedule(normalized, True),
    )


def run(times, inputs):
    # Use Sage's real balls in a separate process. Read only the pinned local helper.
    source = Path(__file__).with_suffix(".sage")
    cert = json.loads(
        check_output(["sage", "-c", f"exec(open({str(source)!r}).read())"], text=True)
    )
    menu = json.loads((ARCHIVE / "wires.json").read_text())["menu"]
    moments = cert["tail"]["moments"]
    panels = [model(*v, moments) for v, h in menu]
    law = linear(U, moments)
    independent = linear(
        U, [[x**j * M ** (6 - j) for x in moments[1]] for j in range(7)]
    )
    # Positive scaling denominator M^6 for independent draws.
    union = [
        [a * M**5 * k + b * (2 - k) for a, b in zip(law, independent)]
        for k in (0, 1, 2)
    ]
    return dict(
        bounds=cert,
        panels=panels,
        union=union,
        inverse=inverses(cert["tail"]),
        gamma=gamma(),
    )
