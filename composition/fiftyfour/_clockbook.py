"""Exact multicover for indivisible packets and independent scalar measurements."""

from functools import cache

from ._principal import SENSORS, lean


def tariffs(cap, mode, fee):
    assert mode in ("leading", "scalar", "whole", "prefix", "separate")
    for s, (j, k) in enumerate(SENSORS):
        if j > cap:
            continue
        if not j or mode == "scalar" or (mode == "leading" and k == 0):
            yield 1 << s, 1
        elif mode in ("prefix", "separate") or (mode == "whole" and k == j):
            yield ((2 << k) - 1) << (s - k), 1 if mode == "whole" else 1 + k + fee


def pay(family, cap, mode, d, fee=0):
    # Allow unlimited independent copies of any instrument.
    instruments = list(tariffs(cap, mode, fee))
    total = 0
    for m, _ in instruments:
        total |= m
    masks = lean(x & total for x in family)
    if 0 in masks:
        return None
    separate = mode == "separate"
    # Build instruments in transposed form. A mask's remaining demand
    # is encoded by membership in the h low bitsets, h=1 to d.
    packs = []
    for m, cost in instruments:
        a = []
        for t in range(1, d + 1):
            a.append(
                sum(
                    1 << i
                    for i, f in enumerate(masks)
                    if (f & m).bit_count() >= t and (t == 1 or separate)
                )
            )
        if not a[0]:
            continue
        if any(
            c <= cost and all(x & ~y == 0 for x, y in zip(a, b)) for c, k, b in packs
        ):
            continue
        packs = [
            (c, k, b)
            for c, k, b in packs
            if not (c > cost and all(y & ~x == 0 for x, y in zip(a, b)))
        ]
        packs.append((cost, m, tuple(a)))
    options = [
        [j for j, (_, _, moves) in enumerate(packs) if moves[0] >> i & 1]
        for i in range(len(masks))
    ]
    ranks = sorted(
        range(len(masks)),
        key=lambda i: (len(options[i]), -min(packs[j][0] for j in options[i]), i),
    )

    @cache
    def solve(state):
        if not state[0]:
            return 0, ()
        i = next(i for i in ranks if state[0] >> i & 1)
        best = None
        for j in options[i]:
            c, m, mov = packs[j]
            if best and c > best[0]:
                continue
            if d == 1:
                y = (state[0] & ~mov[0],)
            else:
                x, y, z = state
                u, v, w = mov
                y = ((x & ~u) | (y & ~v) | (z & ~w), (y & ~u) | (z & ~v), z & ~u)
            price, word = solve(y)
            trial = (price + c, tuple(sorted((*word, m))))
            if best is None or trial < best:
                best = trial
        return best

    price, word = solve(((1 << len(masks)) - 1,) * d)
    calls = solve.cache_info().currsize
    solve.cache_clear()
    assert sum(dict(instruments)[k] for k in word) == price
    assert (
        min(
            sum((x & k).bit_count() if separate else int(bool(x & k)) for k in word)
            for x in family
        )
        >= d
    )
    return [price, list(word), calls]
