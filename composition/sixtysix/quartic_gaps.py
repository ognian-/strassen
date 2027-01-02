"""LXVI. Sign and slice checks on remaining short panels."""

from itertools import combinations_with_replacement

from ..sixtyfive.quartic import CUTS, NEAR, PANEL, balanced, impose, reduce_form
from ..sixtytwo.quartic import modular_rank
from ._write import emit
from .quartic import demands


def near():
    data = []
    for i in range(len(NEAR)):
        req = demands(NEAR[:i] + NEAR[i + 1 :], 0)
        groups = [
            g
            for g in range(1, 256)
            if all(
                (t & g).bit_count() % 2 == 0
                and all(2 * (u & g).bit_count() == (t & g).bit_count() for u, _ in ds)
                for t, _, ds in req
            )
        ]
        # Every nonempty group has to be accompanied by some nonzero solution of all linear conditions.
        rank = modular_rank(
            [[(k, 2 - (t >> k & 1)) for k in range(8)] for t, _, _ in req]
        )
        single = [
            c
            for c in range(128)
            if all(
                2 * (8 - 2 * c.bit_count()) == t.bit_count() - 2 * (c & t).bit_count()
                for t, _, _ in req
            )
        ]
        data.append([rank, groups, single])
    return data


def affine(cuts, req, coverage):
    basis = {}
    saved = []
    for j, (t, _, ds) in enumerate(req):
        if not ds:
            continue
        donors = [i for i, c in enumerate(cuts) if coverage[c] >> j & 1]
        for u, w in ds:
            clause = [
                (t << (8 * i + 1)) ^ ((u & CUTS[cuts[i]]).bit_count() % 2) ^ w
                for i in donors
            ]
            if len(donors) == 1:
                if not impose(basis, clause[0]):
                    return False
            else:
                saved.append(clause)
    while True:
        n = len(basis)
        for clause in saved:
            values = {reduce_form(basis, f) for f in clause}
            if 0 in values:
                continue
            values.discard(1)
            if not values:
                return False
            if len(values) == 1 and not impose(basis, values.pop()):
                return False
        if n == len(basis):
            return True


def supplements():
    req = demands(PANEL, 1)
    assert all(w == 1 for t, w, ds in req)
    coverage = [
        sum(1 << j for j, (t, _, _) in enumerate(req) if balanced(t, c)) for c in CUTS
    ]
    all_bits = (1 << len(req)) - 1
    data = []
    for k in (3, 4):
        ok = []
        count = 0
        for indices in combinations_with_replacement(range(len(CUTS)), k):
            mask = 0
            for i in indices:
                mask |= coverage[i]
            if mask != all_bits:
                continue
            count += 1
            if affine(indices, req, coverage):
                ok.append([CUTS[i] for i in indices])
        data.append([k, count, len(ok), ok[:5]])
    return data


def run():
    return {"near": near(), "supplements": supplements()}


if __name__ == "__main__":
    emit(run)
