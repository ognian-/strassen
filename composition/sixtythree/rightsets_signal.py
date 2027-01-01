"""Prices for the protected command and for information about a compulsory release."""

from collections import Counter
from itertools import combinations, combinations_with_replacement

from ..sixtytwo.rightsets_receipt import checks, lock, rates, read
from ._write import emit


def command(i, j, A):
    D = set(range(6, 17)) - {i, j}
    F = {
        r: [t for t, q in enumerate(A, 6) if (r ^ q).bit_count() <= 1]
        for r in range(32)
    }
    F = {r: set(a[:-1]) for r, a in F.items() if a}
    assert set.union(*F.values()) == D
    clean = set.union(*(F[r] for r in A))
    pair = next(
        p
        for p in combinations(sorted(D), 2)
        if all(not f.issuperset(p) for f in F.values())
    )
    out = []
    for shared in (False, True):
        best = None
        for b in (1, 2):
            # A flip reaches either all two or three of four received words.
            # A tainted receipt in the shared experiment leaves no further flip.
            for palette in combinations_with_replacement(sorted(D), 1 << b):
                if all(
                    sum(u in f for u in palette)
                    <= (len(palette) - 1 if shared and r not in A else b - 1)
                    for r, f in F.items()
                ):
                    best = palette
                    break
            if best:
                break
        else:
            b = 3
            best = tuple(pair[int(w.bit_count() > 1)] for w in range(8))
        table = []
        for r, f in F.items():
            closed = () if shared and r not in A else tuple(1 << j for j in range(b))
            send = next(
                w
                for w in range(1 << b)
                if all(best[w ^ y] not in f for y in (0, *closed))
            )
            table.append([r, send])
        erase = 1 if shared and clean != D else 2
        if erase == 1:
            donor = min(D - clean)
            assert all(donor not in F[r] for r in A)
        out.append([b, erase, list(best), table])
    both = [0, 28, 19, 15]
    seen = {}
    for t, target in enumerate((17, 18)):
        for r, f in F.items():
            u = next(a for a, d in enumerate(pair) if d not in f)
            for e in (0, 1, 2, 4, 8, 16):
                w = both[2 * t + u] ^ e
                act = [target, pair[u]]
                assert seen.setdefault(w, act) == act
    return {
        "holes": [i, j],
        "clean": len(clean),
        "family": len(F),
        "policies": out,
        "pair": pair,
    }


def parts(S):
    if not S:
        yield ()
        return
    a = S[0]
    for T in parts(S[1:]):
        yield ((a,), *T)
        for j in range(len(T)):
            yield (*T[:j], (a, *T[j]), *T[j + 1 :])


def reactive():
    _, _, raw, tapes, ids = next(v for v in read("swapstreams") if v[0] == "burst")
    data = [(len(w), bytes.fromhex(v)) for w, v in raw]
    T = [checks(data, v, True) for v in tapes]
    prices = sorted({rates(k, True)[0] for k in range(4)})
    assert prices == [1, 2, 3, 6]
    groups = Counter(ids)
    assert sum(groups.values()) == 144
    out = []
    for posted in (False, True):
        face = max(
            4 + (4 if posted else q) - b for v in T for _, _, _, q, b, _, _ in v[:3]
        )
        assert face == 8 + posted
        # A fixed quote throughout already gives the lower bound. Construct a causal
        # rule on every partition using pessimistic values in each cell.
        rows = []
        for v in T:
            need = 0
            choices = []
            for d, (_, _, _, q, b, e, p) in enumerate(v, 1):
                need = max(need, 4 + (4 if posted else q) - b)
                if d >= 3 and need <= face:
                    choices.append(
                        [
                            d,
                            e,
                            [max(0, lock(e, h if p else 0, face) - e) for h in prices],
                        ]
                    )
            rows.append(choices)
        edited = [i for i, v in enumerate(T) if v[2][-2] == -1]
        assert edited and all(all(s[-2] <= -9 for s in T[i][3:]) for i in edited)
        assert all(rows[i][0][2][2] == 8 for i in edited)
        programs = []
        for partition in parts(prices):
            # Private quote can be refreshed on declining. No foresight needed.
            policy = []
            for V in rows:
                t = next(i for i, (_, _, pay) in enumerate(V) if max(pay) <= 8)
                policy.append(
                    [
                        [
                            i + 3,
                            [
                                int(max(pay[prices.index(h)] for h in g) <= 8)
                                for g in partition
                            ],
                        ]
                        for i, (_, _, pay) in enumerate(V[: t + 1])
                    ]
                )
            programs.append([partition, policy])
        assert len(programs) == 15
        # Minimum fixed grant when a specified set of prices must be accepted.
        bills = []
        for n in range(1, 5):
            for U in combinations(range(4), n):
                priceset = [prices[h] for h in U]
                bound = max(min(max(c[h] for h in U) for d, e, c in V) for V in rows)
                bills.append([priceset, bound])
        out.append(
            {
                "face": face,
                "edits": sum(groups[i] for i in edited),
                "profiles": sorted(Counter((a[0][1], *a[0][2]) for a in rows).items()),
                "cells": programs,
                "restricted": bills,
            }
        )
    return out


def run():
    old = read("rightsets_receipt", 62)
    records = [command(i, j, A) for i, j, A, _ in old["cuts"]["records"]]
    return {
        "old": [
            (v["name"], v["changing"], [r["front"][0][:2] for r in v["results"]])
            for v in old["prices"]
        ],
        "labels": records,
        "counts": sorted(
            Counter(
                (w["clean"], *(r[k] for r in w["policies"] for k in (0, 1)))
                for w in records
            ).items()
        ),
        "reactive": reactive(),
    }


if __name__ == "__main__":
    emit(run)
