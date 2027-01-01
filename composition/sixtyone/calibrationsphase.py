"""LXI. A booked disclosure can be withdrawn after one actual dispatch."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftyeight import calibrations_banks as bm
from ..fiftynine.cohort import three
from ..fiftythree.overlaps import edit
from ..fiftytwo.protocols import codes
from .calibrations import old, save


def profiles():
    cases = old(53, "overlaps")["cases"]
    work = old(55, "latebank")["fronts"]
    previous = old(60, "calibrationsphase")["cases"]
    ids = [i for c in previous if c["kind"] != "stable" for i in c["ids"]]
    assert len(ids) == 106
    for stop in (0, 1):
        g = bm.Profiles()
        keys = {}
        for i in ids:
            k, u, v, f, d, pad, *_ = work[i]
            if f != stop:
                continue
            h, r, w, _, E, _ = cases[k]
            keys[i] = tuple(
                g.identify(h | 32, edit(r, w), E, bank, stop, d, pad) for bank in (u, v)
            )
        tables = {i: [] for i in keys}
        for A, B in product(codes(3 + stop), codes(3)):
            fees = g.fees(A, B)
            for i, (p, q) in keys.items():
                actions = [
                    (x, y, r + s, j if j == l else -1)
                    for (j, x, r), (l, y, s) in product(fees[p], fees[q])
                ]
                early = tuple(three((x, y, c) for x, y, c, _ in actions))
                roots = tuple(
                    (j, tuple(three((x, y, c) for x, y, c, h in actions if j == h)))
                    for j in range(3)
                    if any(h == j for *_, h in actions)
                )
                late = tuple(three(t for j, bills in roots for t in bills))
                assert early and late
                tables[i].append((A, B, early, late, roots))
        yield from tables.items()


INF = 10**30


@cache
def frontier(E, D, j, l):
    if not (j or l):
        return ((0, 0, 0),)
    A = frontier(E, D, j - 1, l) if j else frontier(E, D, 0, l - 1)
    return three((x + a, y + b, c + k) for x, y, c in A for a, b, k in (D if j else E))


def horizon(h, books):
    steps = {}
    for b, (_, _, E, D, R) in enumerate(books):
        assert len(R) == 1 and R[0][1] == D
        for j in range(1, h + 1):
            for P, c in bm.front(
                (max(x, y), c) for x, y, c in frontier(E, D, j, h - j)
            ):
                steps.setdefault(P, []).append((j - 1, b, c))
    W = [[INF] * len(books) for j in range(h)]
    found = {}
    for P, L in sorted(steps.items()):
        for j, b, c in L:
            W[j][b] = c
        m = list(map(min, W))
        assert m == sorted(m)
        w = m.index(INF) if INF in m else h
        if w < h:
            found.setdefault("feasible", [P, w])
        if w < 2:
            continue
        choice = [
            sum(1 << l for l, a in enumerate(Y) if a == v)
            for Y, v in zip(W[:w], m[:w], strict=True)
        ]
        if m[w - 1] != m[0]:
            found.setdefault("price", [P, m[:w]])
        meet = choice[0]
        for t in choice[1:]:
            meet &= t
        if meet:
            continue
        bad = []
        for j, k in combinations(range(w), 2):
            if choice[j] & choice[k]:
                continue
            val, b = min(
                (max(x - m[j], y - m[k]), l)
                for l, (x, y) in enumerate(zip(W[j], W[k], strict=True))
            )
            assert val > 0
            bad.append((j + 1, k + 1))
            proof = [
                P,
                j + 1,
                k + 1,
                m[j],
                m[k],
                val,
                b,
                W[j][b],
                W[k][b],
                choice[j],
                choice[k],
            ]
            found.setdefault("split", proof)
            if val > found.get("worst", [-1] * 6)[5]:
                found["worst"] = proof
            if (j, k) == (0, h - 1):
                found.setdefault("ends", proof)
        if not bad:
            found.setdefault("higher", [P, m[:w], choice])
        if choice[0] & choice[w - 1]:
            found.setdefault("inside", [P, m[:w], choice, bad])
    return found


def run():
    oldcases = {c["ids"][0]: c for c in old(60, "calibrationsphase")["cases"]}
    bysize = {h: Counter() for h in range(1, 14)}
    data = {}
    for i, books in profiles():
        _u, v, w, _, T = oldcases[i]["total"]
        assert bm.front(
            (min(c for *_, c in E), min(c for *_, c in D)) for _, _, E, D, _ in books
        ) == tuple(map(tuple, T))
        a = min(x for x, y in T if y == v)
        threshold = min(((y - v) // (a - x) + 2 for x, y in T if x < a), default=None)
        assert bool(threshold) == bool(w)
        H = {}
        for h, count in bysize.items():
            report = horizon(h, books)
            if report:
                H[h] = report
            count.update(report.keys())
            if not w and "split" in report:
                count.update(["peak_only"])
        data[i] = {
            "books": [[x, y, R[0][0]] for x, y, E, D, R in books],
            "total_first": threshold,
            "claims": H,
        }
        frontier.cache_clear()
    return {"by_size": bysize, "receipts": data}


if __name__ == "__main__":
    save(run())
