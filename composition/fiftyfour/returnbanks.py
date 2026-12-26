"""Exact lower bounds after the first named erasure, with or without a new label."""

from itertools import chain, combinations

from ..fiftythree._duals import lower
from ..fiftytwo.banks import sizes
from ._reserve import (
    GROUPS,
    MASKS,
    TABLE,
    P,
    bits,
    feasible,
    mask,
    near,
    quote,
    replacements,
    sums,
    triangle,
)

# Upper candidates from the LIII banks. Independently validate against
# the whole flat catalogue in returnflats, including every tied bank.
FRESH = [3363, 3377, 3615, 3617, 3615, 3617, 3618, None]


def peak():
    # A four-hit bank of minimum width uses all slots on the five groups.
    # Any competing bank with lower maximum tariff would use rows 0..33.
    codes = [mask(g) for g in GROUPS]
    assert codes[0] == MASKS[80] and codes[1] == MASKS[6]
    assert sum(codes).bit_count() == sum(map(len, GROUPS))
    assert {codes[i] | codes[j] for i, j in combinations(range(2, 5), 2)} == {
        MASKS[i] for i in [0, 1, 51]
    }
    cutoff = max(P[j] for j in TABLE["chosen"][3][1])
    assert [i for i, p in enumerate(P) if p < cutoff] == list(range(34))
    pools = [
        [mask(x) for x in combinations([j for j in g if j < 34], k)]
        for g, k in zip(GROUPS, [4, 4, 2, 2, 2], strict=True)
    ]
    from itertools import product

    count = 0
    rejects = {}
    for choices in product(*pools):
        b = sum(choices)
        k = next(i for i, t in MASKS.items() if (b & t).bit_count() < 4)
        rejects[k] = rejects.get(k, 0) + 1
        count += 1
    return [count, sorted(rejects.items())]


def small(q, budget):
    if q == 3:
        return chain.from_iterable(triangle(ns, budget - min(P)) for ns in sizes)
    return near(q, budget - min(P) - TABLE["prices"][q - 1][-1])


def pullback(q, budget, tariff):
    # Erase an installed row of largest price. The q-hit survivors
    # (including the new purchase) cost at most budget-tariff.
    U = set()
    n = passed = 0
    for A in near(q, budget - tariff - TABLE["prices"][q - 1][-1]):
        n += 1
        if not feasible(A, q, MASKS.values()):
            continue
        passed += 1
        left = budget - sums(A)
        U.add(A)  # covers erased label bought again
        for x, p in enumerate(P):
            if tariff <= p <= left and not A >> x & 1:
                for y in bits(A):
                    B = (A ^ (1 << y)) | (1 << x)
                    if P[B.bit_length() - 1] <= p:
                        U.add(B)
    return [n, passed], sorted(U)


def run(times, inputs):
    dual, par = lower(P, MASKS)
    assert [[q, w, v] for q, w, v, *_ in dual] == TABLE["prices"][2:]
    assert par == TABLE["parity"][-1]
    assert P == sorted(P)
    summary = []
    tested = peak()
    low = list(bits(MASKS[6]))
    assert len(low) == 8
    for q, w, price in TABLE["prices"]:
        bank = TABLE["chosen"][q - 1][1]
        assert len(bank) == w and sums(mask(bank)) == price
        top = P[max(bank)]
        if q >= 5:
            assert P[low[q - 1]] == top
        cap = price + (FRESH[q - 1] or top)
        # No purchase at all needs q+1 hits. If there is a purchase
        # and the starting width exceeds w, that branch alone is too costly.
        assert q == 8 or TABLE["prices"][q][-1] > cap
        if q >= 3:
            wide = price + dual[q - 3][-1][1] // 2
        else:
            wide = sum(P[: w + 1])
        assert wide + min(P) > cap
        stats = []
        if q <= 3:
            seq = small(q, cap)
        else:
            stats, seq = pullback(q, cap, top)
        n = a = 0
        test = [[], []]
        policy = [price + top, cap if q < 8 else None]
        for b in seq:
            n += 1
            if not feasible(b, q, MASKS.values()):
                continue
            a += 1
            actions = replacements(b, q, MASKS.values())
            assert actions and all(
                t == 1 << len(P) or t >> j & 1 for j, t in actions.items()
            )
            for i, limit in enumerate(policy):
                bill = quote(b, actions, bool(i))
                if bill is not None and (limit is None or bill <= limit):
                    test[i].append([b, bill])
        assert all(test[i] for i in range(1 + (q < 8)))
        for i, k in enumerate(policy):
            if k is None:
                assert q == 8 and not test[i]
            else:
                assert [mask(bank), k] in test[i] or q == 1
        summary.append(
            {
                "q": q,
                "w": w,
                "price": price,
                "max": top,
                "target": policy,
                "wide": wide,
                "post": stats,
                "initial": [n, a],
                "candidates": [sorted(rows) for rows in test],
            }
        )
    return {"lower": summary, "cheap_four": tested, "narrow": low}
