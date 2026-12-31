"""Paying for a common first batch, a literal checkpoint and its return."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftyfour import _signed as s
from ..fiftynine import decisions, passage
from ..fiftynine.gocstepobligations import feasible
from ..fiftyseven.choicesbase import past
from ..fiftysix import paidbase
from .choicesbase import emit


def addresses():
    S, w, _, _ = paidbase.instance()
    root = paidbase.advance(S[2], 0, frozenset(S[0]), ())

    @cache
    def step(state, i):
        return paidbase.take(S[2], state, w[i])

    axis = [s.axis(*s.label(*q[1:])) for q in w]

    def run(word):
        slots = [root]
        dp = [0]
        hits = {}
        assert not s.ledger([w[j] for j in word])
        for j, i in enumerate(word):
            t = step(slots[-1], i)
            assert t is not None and len(t[1]) + len(t[2]) <= 31
            slots.append(t)
            c = dp[-1] + 1
            if j + 1 < len(word):
                for v in hits.get(t, ()):
                    if len({axis[a] for a in word[v : j + 1]}) <= 2:
                        c = min(c, dp[v])
            hits.setdefault(t, []).append(j + 1)
            dp.append(c)
        assert not dp[-1] % 2
        return slots, dp[-1] // 2

    table = []
    for span, W, _ in past(57, "scans")["witnesses"]:
        ref, original = run(W)
        V = W[:]
        if span == 0:
            V.remove(702)
            V.insert(V.index(690), 702)
        if span == 18:
            V.remove(676)
            V.insert(V.index(678) + 1, 676)
            i = V.index(701)
            assert V[i + 1] == 702
            V[i], V[i + 1] = V[i + 1], V[i]
        q, r = V.index(92), V.index(116)
        V[q : q + 6] = [92, 97, 93, 94, 95, 96]
        V[r : r + 6] = [117, 118, 119, 120, 116, 121]
        t = r + 4
        dates = []
        panel = []
        for i, j in product(range(2), repeat=2):
            X = V.copy()
            if i:
                X[q], X[q + 1] = X[q + 1], X[q]
            if j:
                X[t], X[t + 1] = X[t + 1], X[t]
            assert sorted(X) == sorted(W)
            z, p = run(X)
            assert z[-1] == ref[-1]
            if not i + j:
                prior = z
            diff = [l for l, (v, u) in enumerate(zip(z, prior, strict=True)) if v != u]
            assert diff == [q + 1] * i + [t + 1] * j
            detail = []
            for l in diff:
                v, u = prior[l], z[l]
                detail.append(
                    [
                        l,
                        [v[0], u[0]],
                        sorted(v[1] ^ u[1]),
                        sorted((Counter(v[2]) - Counter(u[2])).elements()),
                        sorted((Counter(u[2]) - Counter(v[2])).elements()),
                    ]
                )
            dates.append([z[q + 1], z[t + 1]])
            panel.append([p, detail])
        b = panel[0][0]
        assert [x[0] for x in panel] == [b, b + 1, b + 1, b + 1]
        blur = []
        for a, b in [(0, 3), (1, 2)]:
            blur.append(
                [
                    [
                        int(any(f(x) == f(y) for x in dates[a] for y in dates[b]))
                        for f in (
                            lambda x: x[0],
                            lambda x: x[1],
                            lambda x: x[2],
                            lambda x: x,
                        )
                    ],
                    [[v[0], list(v[2])] for i in [a, b] for v in dates[i]],
                ]
            )
        table.append([span, original, V, q, t, panel, blur])
    step.cache_clear()
    return table


def lost():
    r = passage.rates()[2]
    A, B = passage.clients(r, 2)
    dc = sorted(x for x in r if x[:2] == "DC")
    assert len(dc) == 42 and passage.transfer(r, A, B, 1, 176, dc) is None
    h = passage.transfer(r, A, B, 1, 3)
    J = sorted(set(h["uses"][0][0]) ^ set(h["uses"][1][0]))
    assert len(J) == 2
    return [
        dc,
        J,
        [
            passage.transfer(r, A, B, 1, 3, {v for i, v in enumerate(J) if k >> i & 1})
            for k in range(4)
        ],
    ]


def masks(x):
    return [j for j in range(8) if x >> j & 1]


def blocks(answers, offers):
    # For each deadline cell require a physical opening that remains
    # admissible on all its deadlines at each priority vector.
    labels = sorted({b for q in offers for opt in q.values() for b in opt})
    F = [
        {x: sum(1 << labels.index(b) for b in v) for x, v in q.items()} for q in offers
    ]
    valid = {}
    invalid = []
    for C in range(1, 256):
        J = masks(C)
        heads = {}
        for i, a in enumerate(answers):
            q = (1 << len(labels)) - 1
            for j in J:
                q &= F[j][a[j]]
            if not q:
                invalid.append([C, i])
                break
            heads[tuple(a[j] for j in J)] = q
        else:
            distinct = sorted(set(heads.values()))
            hit = next(
                mask
                for k in range(1, len(labels) + 1)
                for I in combinations(range(len(labels)), k)
                if all((mask := sum(1 << i for i in I)) & x for x in distinct)
            )
            vect = tuple(heads)
            keys = tuple(heads.values())

            @cache
            def slots(rest, keys=keys):
                if not rest:
                    return ()
                i = rest[0]
                candidates = [((i, i), *slots(rest[1:]))]
                for pos, j in enumerate(rest[1:], 1):
                    if keys[i] & keys[j]:
                        candidates.append(
                            ((i, j), *slots(rest[1:pos] + rest[pos + 1 :]))
                        )
                return min(candidates, key=len)

            plans = slots(tuple(range(len(keys))))
            slots.cache_clear()
            valid[C] = [
                hit.bit_count(),
                len(heads),
                hit,
                distinct,
                len(plans),
                [
                    [vect[i], vect[j], (keys[i] & keys[j]) & -(keys[i] & keys[j])]
                    for i, j in plans
                ],
            ]

    def design(which, rate):
        @cache
        def search(R):
            if not R:
                return (0, ())
            return min(
                (rate(pay[which]) + v, (C, *tail))
                for C, pay in valid.items()
                if C & R == C and C & (R & -R)
                for v, tail in [search(R ^ C)]
            )

        result = search(255)
        search.cache_clear()
        return result

    constraints = []
    for C, _i in invalid:
        if all(C ^ (1 << j) in valid for j in masks(C)):
            constraints.append(C)
    return {
        "late": design(4, lambda x: x),
        "valid": sorted(valid.items()),
        "forbidden": constraints,
        "invalid": invalid,
        "labels": labels,
        "all": [
            i
            for i, a in enumerate(answers)
            if any(all(b in offers[q][x] for q, x in enumerate(a)) for b in labels)
        ],
        "plans": [
            [
                design(which, rate)
                for rate in [
                    lambda x: 1,
                    lambda x: x,
                    lambda x: (x + 1) // 2,
                    lambda x: 2 * x,
                ]
            ]
            for which in range(2)
        ],
    }


def boards():
    summary = {}
    groups = {}
    controls = past(58, "choicesgates")["priority"]
    for case, ((_, r), control) in enumerate(
        zip(past(49, "obstructions"), controls, strict=True), 1
    ):
        acts, rate = decisions.purchase(r[-1])
        assert acts == control["actions"]
        keys = tuple(tuple(s[4]) for s in rate.values())
        opens = [v[4] for v in rate.values()]
        support = (
            len(acts),
            keys,
            tuple(tuple(tuple(sorted(H)) for H in q.values()) for q in opens),
        )
        groups.setdefault(support, []).append(case)
        summary[case] = [
            acts,
            [
                [[hist, mask] for hist, mask in sorted(v[3].items())]
                for v in rate.values()
            ],
        ]
    output = []
    for (n, banks, Q), cases in groups.items():
        opens = [dict(zip(k, r, strict=True)) for k, r in zip(banks, Q, strict=True)]
        counts, _, w = feasible(n, banks)
        by = []
        for k in range(1, min(3, n) + 1):
            words = [x for t, x, *_ in w if t <= k]
            assert len(words) == counts[k - 1]
            by.append(blocks(words, opens))
        output.append([cases, counts, by, w])
    return {"groups": output, "physical": summary}


def run():
    return {"scripts": addresses(), "stock": lost(), "questions": boards()}


if __name__ == "__main__":
    emit(run)
