"""Critical endpoint antichains under simultaneous announcement penalties."""

from functools import cache
from itertools import permutations

from ..fortyseven.common import past


def minimal(F):
    return tuple(
        sorted(x for x in set(F) if not any((y & x) == y and y != x for y in F))
    )


def combine(family, owner):
    value = (min if owner else max)(v for v, U in family)
    alternatives = [U for v, U in family if v == value]
    if owner:
        return value, minimal([x for S in alternatives for x in S])
    P = (0,)
    for Q in alternatives:
        P = minimal([a | b for a in P for b in Q])
    return value, P


def profiles(case):
    w, h, a, b, f = case
    origin = "A" * a + "B" * b + "F" * f + "W"
    seats = range(len(origin))

    @cache
    def legal(t, state):
        letters = w[max(0, t + 1 - h) : t + 1]
        return [
            v
            for v in permutations(seats, len(letters))
            if all(state[y] in (x, "F", "W") for x, y in zip(letters, v, strict=True))
        ]

    @cache
    def step(t, old, state, mask):
        if t == len(w):
            return 0, (1 << mask,)
        old = old[-(h - 1) :]
        offers = []
        for serving in legal(t, state):
            if not mask and serving[:-1] != old:
                continue
            due = sum(x != y for x, y in zip(old, serving[:-1], strict=True))
            options = [step(t + 1, serving, state, mask)]
            if mask < 3:
                for j, seat in enumerate(state[:-1]):
                    if not mask and seat != "F":
                        continue
                    for k, replacement in enumerate(("_",) if mask else ("A", "B")):
                        idx = (
                            3
                            + 4 * (mask - 1)
                            + (3 if origin[j] != seat else "ABF".index(seat))
                            if mask
                            else 1 + k
                        )
                        change = state[:j] + replacement + state[j + 1 :]
                        repairs = []
                        for nxt in legal(t, change):
                            cost = sum(
                                x != y for x, y in zip(serving, nxt, strict=True)
                            )
                            v, U = step(t + 1, nxt, change, idx)
                            repairs.append((cost + v, U))
                        options.append(combine(repairs, True))
            high, T = combine(options, False)
            offers.append((high + due, T))
        return combine(offers, True)

    v, F = step(0, (), origin, 0)
    # Minimum positive surcharge sets. A unit tariff triggers exactly the
    # same excess as any strictly positive surcharge smaller than a unit.
    H = (0,)
    for X in F:
        H = minimal([z | 1 << j for z in H for j in range(11) if X >> j & 1])
    out = [v, F, H]
    step.cache_clear()
    return out


def panels():
    rows = []
    for i, case in enumerate(past(56, "armrepair")["cases"]):
        law = []
        for mode in ("hidden", "told"):
            a = case[mode]
            for j in range(2):
                v = a[j]
                assert v >= 0
                forced = a[3 + j]
                known = {m: z[j] for m, _, _, z in case["endpoints"]}
                anchors = [m for m in forced if known[m] == v]
                law.append(
                    [
                        mode,
                        j,
                        v,
                        forced,
                        anchors,
                        sorted(set(forced) ^ set(case["static_failed"])),
                    ]
                )
        extra = []
        if i in (0, 6, 7, 16):
            extra = profiles(case["case"])
            assert extra[0] == law[0][2]
            assert [j for j in range(11) if (1 << j) in extra[-1]] == sorted(law[0][3])
        rows.append([case["case"], law, extra])
    return rows
