"""Minimum additional observations with hidden common dilation."""

import json
from collections import Counter
from itertools import product
from math import gcd
from time import perf_counter

from ..twentysix import jets
from ..twentysix import witness as prior
from . import marks
from .common import get


def changed(a, b, j, k, t, dilate):
    ans = []
    for p in (2, 3):
        u = (6 // p) ** (k + dilate)
        v = jets.predicted(a * 6**dilate, b * 6**dilate, j, p, k + dilate, t[0] * u, t[1] * u)[1:]
        ans.append(v)
    return tuple(zip(*ans))


def physical(a, b, j, k):
    L, R = prior.old.prior.tangent(a, b, j)
    g = gcd(*L, *R)
    A, B = ([t // g for t in s] for s in (L, R))
    q = 6**k
    data = []
    for x, y, z in product(range(6), range(6), range(2)):
        pool = tuple((u * x + v * y) % q for u, v in zip(A, B))
        wanted = changed(a, b, j, k, (x, y), z)
        info = (x % 2) + (y % 2) * 2 + 4 * z
        data.append((pool, wanted, info, x == y, (x, y, z)))
    out = []
    for repeated in (False, True):
        records = [t for t in data if not repeated or t[3]]
        rows = []
        by_key = {}
        sig = {}
        all_masks = 255
        for i in range(1, j + 1):
            classes = {}
            for pool, wanted, info, eq, actual in records:
                classes.setdefault(pool[:i], []).append((wanted[:i], info, actual))
            valid = 255
            worst = 0
            for vals in classes.values():
                count = len({w for w, q, t in vals})
                worst = max(worst, count)
                if count <= 1:
                    continue
                if count not in sig:
                    sig[count] = [i, [t for w, q, t in vals]]
                for mask in range(8):
                    if not valid >> mask & 1:
                        continue
                    row = {}
                    if any(row.setdefault(c & mask, w) != w for w, c, t in vals):
                        valid ^= 1 << mask
                        by_key.setdefault(
                            mask,
                            [
                                i,
                                *next(
                                    (
                                        [t1, t2]
                                        for A1, m1, t1 in vals
                                        for A2, m2, t2 in vals
                                        if (m1 ^ m2) & mask == 0 and A1 != A2
                                    )
                                ),
                            ],
                        )
            all_masks &= valid
            assert worst <= 4 and valid >> 7
            rows.append([i, worst, valid])
        out.append(
            [all_masks, max(t[1] for t in rows), rows, sorted(sig.items()), sorted(by_key.items())]
        )
    return out


def signed():
    previous = get("marks")
    strict = [
        h
        for h in previous["history"]
        if (lambda q: q[1][0][0] < q[2][0][0])(previous["reports"][h["job"]]["results"][2])
    ]
    assert len(strict) == 77
    data = []
    for h in strict:
        a, b, j, *_ = h["jet"]
        options = []
        for t in h["digits"]:
            z = marks.bipolar(a, b, j, t)
            for change in range(3):
                u = tuple(v + (1, 6, 0)[change] for v in t)
                v = changed(a, b, j, 1, u, int(change == 2))
                h0 = jets.raw(a, b, j, 2, 1)[1][2]
                assert z[change] == v[1][0] ^ (h0 if change != 2 else 0)
                options.append((z[change], t, change, v))
        # Each old pair has an actual signed action conflict on some candidate
        # even at equal price. Distinct initial digits cannot share an answer.
        assert h["conflicts"]
        sub = []
        for now in range(2):
            possible = [(t, c, v) for p, t, c, v in options if p == now]
            assert len({tuple(t) for t, c, v in possible}) == 2
            classes = {}
            available = []
            for t, c, v in possible:
                classes.setdefault((tuple(t), v), []).append(c)
                old = jets.raw(a + 6 * t[0], b + 6 * t[1], j, 2, 1)[1][2]
                available.append((old, int(c == 2), int(c == 0)))
            masks = []
            for mask in range(8):
                q = {}
                if all(
                    q.setdefault(sum(u << i for i, u in enumerate(row)) & mask, (t, v)) == (t, v)
                    for row, (t, c, v) in zip(available, possible)
                ):
                    masks.append(mask)
            assert 7 in masks
            sub.append([now, possible, len(classes), masks])
        data.append(
            dict(
                job=h["job"],
                jet=h["jet"],
                digits=h["digits"],
                strict=h["conflicts"][0],
                posterior=sub,
            )
        )
    return data


def run(times, inputs):
    t = perf_counter()
    expected = get("witness")
    assert json.loads(json.dumps(prior.run({}, inputs))) == expected
    times["controls"] = perf_counter() - t
    trials = []
    all_masks = [255, 255]
    for j in (3, 9, 27):
        t = perf_counter()
        for k in (1, 2, 4):
            counts = Counter()
            witnesses = {}
            examples = {}
            for a, b in product(jets.old.old.VALUES, repeat=2):
                for repeated, (all0, worst, rows, sig, lacks) in enumerate(physical(a, b, j, k)):
                    all_masks[repeated] &= all0
                    counts[repeated, all0, worst] += 1
                    for n, t0 in sig:
                        witnesses.setdefault((repeated, n), [a, b, t0])
                    for mask, t0 in lacks:
                        examples.setdefault((repeated, mask), [a, b, t0])
            trials.append(
                dict(
                    j=j,
                    k=k,
                    hist=sorted(counts.items()),
                    cells=sorted(witnesses.items()),
                    lacks=sorted(examples.items()),
                )
            )
        times[str(j)] = perf_counter() - t
    t = perf_counter()
    actions = signed()
    times["actions"] = perf_counter() - t
    return dict(global_masks=all_masks, checks=trials, actions=actions, old=expected["controls"])
