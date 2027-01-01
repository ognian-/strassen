"""A marked packet may replace a fine game address by a larger set of possible games."""

import argparse
import json
from functools import cache
from itertools import product
from pathlib import Path

from composition.sixty.seatcode import Board, fits, masks, triples
from composition.sixty.seatcode_dates import (
    COMPULSORY,
    CORE,
    columns,
    one_letter,
    possible,
    prune,
)


def price(B):
    games = range(148)
    hidden = tuple(
        next(i for i in games if i % 4 < 2 and B.column(i) == v)
        for v in columns(B, [i for i in games if i % 4 < 2])
    )
    early = tuple(range(4))
    cases = []
    for E in triples(B):
        assert all(possible(B, t, E) == [0] for t in COMPULSORY)
        if possible(B, 167, E) == [0]:
            continue
        legal = [possible(B, t, E) for t in CORE]
        cases.append((E, legal))
    assert len(cases) == 6

    @cache
    def rows(e, D):
        # Reuse per-column maxima on just these requests.
        legal = sum(1 << j for j, t in enumerate(CORE) if fits(B.single(t), e))
        out = [legal]
        for c in D:
            out = prune(x & y for x, y in product(out, base(e, c)))
        return tuple(out)

    @cache
    def base(e, c):
        return tuple(one_letter(B, CORE, e, [c]))

    @cache
    def check(family):
        support = [tuple(v for v in family if v >> j & 1) for j in range(len(CORE))]

        @cache
        def can(x, k=5):
            if x.bit_count() <= k:
                return True
            if k == 1:
                return any(v & x == x for v in family)
            if any(v & x == x for v in family):
                return True
            return any(
                can(x & ~v, k - 1) for v in min((support[j] for j in masks(x)), key=len)
            )

        return can

    @cache
    def first(case):
        E, legal = cases[case]
        ok = [check(rows(e, columns(B, early))) for e in E]
        order = sorted(range(len(legal)), key=lambda i: len(legal[i]))
        good = []
        x = [0, 0, 0]

        def extend(k):
            if k == len(order):
                good.append(tuple(x))
                return
            j = order[k]
            for i in legal[j]:
                x[i] |= 1 << j
                if ok[i](x[i]):
                    extend(k + 1)
                x[i] ^= 1 << j

        extend(0)
        return good

    def blocker(D):
        bycase = []
        cols = columns(B, D)
        for i, (E, _) in enumerate(cases):
            ok = [check(rows(e, cols)) for e in E]
            samples = first(i)
            for x in samples:
                if all(test(mask) for test, mask in zip(ok, x, strict=True)):
                    return False, [i, x]
            bycase.append([E[-1], len(samples)])
        return True, bycase

    assert blocker(hidden)[0]
    D = hidden
    ok = []
    for j in hidden:
        smaller = tuple(i for i in D if i != j)
        if blocker(smaller)[0]:
            D = smaller
    for j in D:
        fail, w = blocker(tuple(i for i in D if i != j))
        assert not fail
        ok.append([j, w])
    must = [j for j in D if not blocker(tuple(i for i in hidden if i != j))[0]]
    fail, count = blocker(D)
    smaller_ok, missing = blocker(tuple(must))
    assert len(D) == len(must) + 1 and not smaller_ok
    assert fail
    return {
        "represented": hidden,
        "retained": D,
        "core": CORE,
        "initial": early,
        "cases": count,
        "if_deleted": ok,
        "every_core_witness_needs": must,
        "if_only_mandatory": missing,
    }


def run():
    return price(Board())


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
