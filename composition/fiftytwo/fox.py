"""Reopen the whole purchase universe. Protect a maximizer and lose two others."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations

import numpy as np

from ..fortysix._cover import certify
from ..fortysix.fox import ins, vertex
from .common import old


@cache
def table(x, y, i):
    H, _, banks = ins.covers()
    w = ins.direction(x, y)

    def read(row):
        return abs(ins.old.f.x.x.dot(row, w))

    S = banks[i]
    bank = sorted(map(read, ins.old.f.bank() + ins.old.extra(sorted(S))))[-7:]
    additions = [read(ins.old.extra([j])[0]) if j not in S else F(0) for j in H]
    values = sorted(set(bank + additions))
    ids = {v: j for j, v in enumerate(values)}
    base = np.array([ids[v] for v in bank], dtype=np.uint8)
    extra = np.array([ids[v] for v in additions], dtype=np.uint8)
    # Check every deletion on deterministic test purchases before using the shortcut.
    for j in range(len(H)):
        p = [extra[(j + 5 * r) % len(H)] for r in range(7)]
        truth = min(
            F(values[q[-5]], values[q[-1]])
            for z in combinations(p, 5)
            if (q := sorted([*base, *z]))
        )
        num = max(sorted([*base, *p])[-7], base[-4] if max(p) > base[-1] else base[-5])
        assert truth == values[num] / values[max(base[-1], max(p))]
    return base, extra, values


def run(times, inputs):
    H, _, _ = ins.covers()
    pool = np.fromiter(combinations(range(len(H)), 7), dtype=(np.uint8, 7))
    forbidden = [15, 23, 26]
    keep = {j: ~(pool == j).any(axis=1) for j in forbidden}
    bounds = np.zeros(len(pool), np.int32)
    prices = [F(1)]
    records = []

    def add(pt, i):
        nonlocal bounds, prices
        base, extra, values = table(*map(F, pt), i)
        ratios = sorted(
            set(prices)
            | {v / u for u in values if u >= values[base[-1]] for v in values if v <= u}
        )
        ranks = {v: j for j, v in enumerate(ratios)}
        costs = np.array(
            [[ranks.get(v / u, -1) if u else -1 for u in values] for v in values]
        )
        mapper = np.array([ranks[v] for v in prices], dtype=np.int32)
        for start in range(0, len(pool), 300000):
            s = slice(start, start + 300000)
            a = extra[pool[s]]
            a.sort(axis=1)
            # Seventh largest of the union via all splits of seven.
            z = np.full(len(a), base[-7])
            for k in range(1, 7):
                np.maximum(z, np.minimum(a[:, -k], base[k - 7]), out=z)
            np.maximum(z, a[:, 0], out=z)
            np.maximum(z, np.where(a[:, -1] > base[-1], base[-4], base[-5]), out=z)
            den = np.maximum(base[-1], a[:, -1])
            score = costs[z, den]
            assert score.min() >= 0
            bounds[s] = np.minimum(mapper[bounds[s]], score)
        prices = ratios
        records.append(
            [
                list(map(str, pt)),
                i,
                [str(prices[bounds[ok].max()]) for ok in keep.values()],
            ]
        )

    for pt, i, *_ in old("fox")["log"]:
        add(pt, i)
    answers = []
    for j in forbidden:
        attempts = []
        for _ in range(200):
            ok = keep[j]
            level = bounds[ok].max()
            ties = np.flatnonzero(ok & (bounds == level))
            index = ties[0]
            p = pool[index].tolist()
            price = prices[level]
            proof = certify(p, price)
            attempts.append([len(records), len(ties), proof])
            if proof[3] is None:
                break
            _, x, y, *_ = vertex(proof[1], proof[2])
            add((x, y), proof[1])
            if prices[bounds[index]] == price:
                (a, b, c), _ = proof[3]
                add((F(b, a), F(c, a)), proof[1])
            assert prices[bounds[index]] < price
        assert proof[3] is None
        cells = []
        for k, (pt, i, *_) in enumerate(records):
            base, extra, v = table(*map(F, pt), i)
            for t in combinations(p, 5):
                scores = sorted([*base, *extra[list(t)]])
                if v[scores[-5]] / v[scores[-1]] == price:
                    cells.append([k, i, t])
        assert cells
        answers.append(
            {
                "missing": j,
                "best": p,
                "price": str(price),
                "attempts": attempts,
                "critical": cells,
            }
        )
    return {
        "purchases": len(pool),
        "restricted": int(keep[15].sum()),
        "answers": answers,
        "points": records,
    }
