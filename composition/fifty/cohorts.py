"""Paired prefixes, new labelled trees and the A27 acquisition ledger."""

from collections import Counter
from itertools import combinations
from random import Random

from ..fortynine.collatz import word
from .common import old, past


def prefix():
    out = []
    for at, k, a, b, u, v, *_ in old("collatz"):
        for odd in (False, True):

            def lift(j, *, k=k, odd=odd):
                z = k + 2187 * j
                return word(2 * z + 1 if odd else z)[2]

            assert [lift(0), lift(1)] == ([u[2], v[2]] if odd else [a[2], b[2]])
            rows = []
            for n in (2, 3, 9, 27, 81):
                W = [lift(i) for i in range(n)]
                l = next(
                    (i for i, t in enumerate(zip(*W)) if len(set(t)) > 1),
                    min(map(len, W)),
                )
                rows.append(
                    [
                        n,
                        W[0][:l],
                        len(set(map(tuple, W))),
                        [
                            sorted(Counter(tuple(w[: l + 1]) for w in W[j::3]).values())
                            for j in range(3)
                        ],
                    ]
                )
            out.append([at, k, odd, rows])
    return out


def phylo():
    bank = old("pins")[-1][-1][-1]
    forest = [[[*t[1]] for t in p["trees"]] for p in past(43, "pins").values()]
    forest += [[t[1] for t in s] for s in past(44, "pins")["trees"]]
    mask = max(forest[0][0], key=int.bit_count)
    assert mask.bit_count() == 95
    leaves = [1 << i for i in range(mask.bit_length()) if 1 << i & mask]

    def profile(T):
        def query(q):
            if type(q) == int:
                return q in T
            a, b, c = q
            return any(a & t and b & t and not c & t for t in T)

        return sum(1 << j for j, q in enumerate(bank) if query(q))

    def score(F):
        z = [profile(T) for T in F]
        return [z, min((a ^ b).bit_count() for a, b in combinations(z, 2))]

    original = list(map(score, forest))
    assert min(t[1] for t in original) >= 3
    rng = Random(50095)

    def draw():
        cur = leaves[:]
        T = []
        while len(cur) > 1:
            a = cur.pop(rng.randrange(len(cur)))
            b = cur.pop(rng.randrange(len(cur)))
            T.append(a | b)
            cur.append(a | b)
        return T

    new = [[draw() for i in range(5)] for j in range(32)]
    assert all(len(set(map(tuple, F))) == len(F) for F in new)
    # A cherry interchange loses just one clade bit when no purchased triplet changes.
    return {"original": original, "fresh": list(map(score, new)), "first": new[0][:2]}


def founders():
    out = []
    for reward, tests, ref in past(48, "founders"):
        rows = []
        for (i, h, k, bill, all_in, second, keep), r in zip(
            tests, past(47, "founders")["rows"], strict=True
        ):
            x = r[-1][0]
            assert i == r[0] and all_in == reward * x[1] - x[3] - x[5]
            assert bool(second) == (x[-1][k] <= h) and bool(keep) == (max(x[-1]) <= h)
            # If stopped after the first feature, admit every still live action.
            prefix = second * all_in - 1
            assert keep * all_in - 1 - second == bill
            rows.append(
                [i, prefix, bill, max(0, all_in) - prefix, max(0, all_in) - bill]
            )
        out.append([reward, [sum(t) for t in zip(*(r[1:] for r in rows))], rows])
    return out


def run(times, inputs):
    return {"prefix": prefix(), "trees": phylo(), "fallback": founders()}
