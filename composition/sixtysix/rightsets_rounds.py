"""Repetitions, appointment vetoes, and sequential budget tests."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..sixtyfive import rightsets_lock as k
from ..sixtyfive import rightsets_slots as s
from ..sixtyfive import rightsets_tickets as q
from ._write import emit


def rounds():
    H = q.read("rightsets_clients", 61)["clients"]
    A = tuple(sorted(t[0] for t in H if len(t) == 1))
    pairs = list(combinations(A, 2))
    E = [1 << H.index(list(e)) for e in pairs]
    bands = list(q.matchings(A))
    F = q.read("rightsets_quotas", 62)["clients"]["competitors"]
    P = []
    for degree in (4, 6):
        trials = (
            combinations(range(15), 4) if degree == 4 else [(i,) for i in range(15)]
        )
        B = Counter()
        first = {}
        for L in trials:
            H0 = Counter(
                (pairs if degree == 6 else []) + [e for i in L for e in bands[i]]
            )
            plates = [
                sum(E[pairs.index(e)] for e, n in H0.items() if n >= v)
                for v in range(1, 1 + max(H0.values()))
            ]

            def costs(row, plates=plates):
                return [
                    (
                        (plates[0] & m).bit_count(),
                        sum((w & m).bit_count() for w in plates),
                        m,
                    )
                    for m in row
                ]

            rows = [costs(R) for h, z, R in F]
            gaps = [min(y[1] for y in row) - min(row)[0] for row in rows]
            a, b = max(H0.values()), sum(H0.values()) - len(H0)
            if min(gaps) > 0:
                common = set.intersection(
                    *[{m for h, v, m in row if h == min(row)[0]} for row in rows]
                )
                edge = set.intersection(
                    *[
                        {
                            tuple(e for e in sorted(H0) if E[pairs.index(e)] & m)
                            for h, v, m in row
                            if h == min(row)[0]
                        }
                        for row in rows
                    ]
                )
                key = (a, b, bool(common), bool(edge))
                B[key] += 1
                first.setdefault(key, [L, sorted(edge), sorted(common), gaps])
        P.append([[key, n, first[key]] for key, n in sorted(B.items())])
    return {"pairs": pairs, "rounds": bands, "gaps": P, "hidden": q.hidden()}


def calendar():
    old = s.dates()
    paid = s.lx.Board().order
    dates = [[27 + 3 * i, 28 + 3 * i] for i in range(7)]
    paths = [m for i, j, m, e, w in old["paths"] if i == 0]
    schedules = [[v[int(i < h)] for i, v in enumerate(dates)] for h in range(8)]
    assert all(min(sum(m >> u & 1 for u in g) for m in paths) == 2 for g in schedules)
    pair = [(u, v) for i, (_, u) in enumerate(dates) for v, _ in dates[i:]]
    hist = Counter()
    for b in range(1 << 14):
        veto = {dates[j // 2][j % 2] for j in range(14) if b >> j & 1}
        h = sum(not veto.intersection(g) for g in schedules)
        assert bool(h) == all(not {u, v} <= veto for u, v in pair)
        hist[len(veto), h] += 1
    rows = []
    for order in [paid, paid[::-1]]:
        for offset in (0, 21):
            cut = [
                [order[u - offset - 1], order[v - offset - 1]]
                for u, v in pair
                if 1 <= u - offset <= 32 and 1 <= v - offset <= 32
            ]
            rows.append([offset, order, cut])
    return {
        "tests": old["previous"],
        "fees": len(s.lx.read("rightsets_announced", 62)["rows"]),
        "paths": old["paths"],
        "schedules": schedules,
        "counts": sorted(hist.items()),
        "orders": rows,
    }


def quote():
    raw = q.clock()

    @cache
    def move(M, s, L):
        vals = []
        for i, n in enumerate(M):
            if not n:
                continue
            R = list(M)
            R[i] -= 1
            r = tuple(R)
            h = i + 1
            z = move(r, s, L)
            if s + h <= L:
                z += 1
                if s + h <= 2:
                    z = min(z, move(r, s + h, L))
            vals.append(z)
        return max(vals, default=0)

    tab = []
    for L in [3, 4]:
        for m in range(1, 11):
            n = (m, m, m)
            tab.append(
                [
                    L,
                    m,
                    move(n, 0, L),
                    max(
                        move((i, j, h), 0, L)
                        for i in range(m + 1)
                        for j in range(m + 1)
                        for h in range(m + 1)
                    ),
                ]
            )
    return {"control": [(v["f"], v["states"]) for v in raw["results"]], "tab": tab}


def cards():
    old = k.retraction()
    cases = []
    for m in range(1, 10):
        for j, T in [(1, (0, 1, 2)), (3, (1, 2, 3, 4))]:
            B = T[:-1]
            for i in B:
                U = tuple(v for v in T if v != i)
                D = [v for v in B if v in U and k.dual(j, B, v) != k.dual(j, U, v)]
                assert len(D) == len(B) - 1
                cases.append(
                    [m, j, i, D, [m + n * (m - 1) for n in range(1, len(D) + 1)]]
                )
    return {"retraction": old, "cases": cases}


def run():
    return {
        "rounds": rounds(),
        "dates": calendar(),
        "quotes": quote(),
        "cards": cards(),
    }


if __name__ == "__main__":
    emit(run)
