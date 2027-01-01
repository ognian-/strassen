"""Two marginal histograms, both line choices and an outsider counter-control."""

from collections import Counter
from math import comb

from ..sixty import movement_lines as m
from ..sixtythree import movement_cut as f
from ._write import emit


def C(n):
    return comb(max(n, 0), 2)


def model(Q, L, Y, h):
    n = sum(Q + L + Y) + h
    M = sum(L) + h
    T = n - M
    heavy = [r for r in Q + Y if r > 1]
    assert len(heavy) <= 1
    q = sum(heavy)
    x = [w for w in L if w > 1]
    E = sum(C(i) for i in L) + C(h)
    B = sum(Y)
    delta = C(M - 1) + C(q)
    F = C(B) - sum(C(w) for w in Y)
    rows = []
    for i in L:
        rows.extend([(delta + (i - 1) * T, M)] * i)
    if h:
        rows.extend([(delta + (h - 1) * T + F, M)] * h)
    for i in Q:
        rows.extend([(C(q) + E + (i - 1) * (n - 1 - i), i)] * i)
    for i in Y:
        rows.extend(
            [
                (
                    C(B - 1)
                    + E
                    + h * (B - 1)
                    + sum(C(w) for w in Q)
                    + (i - 1) * (n - h - B),
                    i,
                )
            ]
            * i
        )
    assert len(rows) == n and sum(d for d, w in rows) == 3 * (
        comb(M, 3)
        + comb(q, 3)
        + C(q) * (n - q)
        + E * T
        + comb(B, 3)
        - sum(comb(w, 3) + C(w) * (B - w) for w in Y)
        + h * F
    )
    assert tuple(sorted(C(n - 1) - d for d, w in rows)) == m.profile(Q, L, Y, h)
    reported = sorted((C(n - 1) - d, n - w) for d, w in rows)
    restored = f.decode(f.old.anchored(reported, M)[0])
    key = tuple(sorted(d for d, w in rows)), tuple(sorted(w for d, w in rows))
    return key, M, (q, len(x), h), restored


def physical(data, book):
    _, truth, panels = data
    out = []
    for s, _, mass, rows, _ in panels:
        n = len(rows)
        key = (
            tuple(sorted(C(n - 1) - d for d, x in rows)),
            tuple(sorted(n - x for d, x in rows)),
        )
        assert book[key] == (mass, truth)
        out.append([s, mass, list(key[1])])
    return out


def run():
    book = {}
    ledger = []
    for n in range(4, 13):
        count = Counter()
        for Q, L, Y, h in m.models(n):
            if not L or not m.contracts(Q, L, Y, h):
                continue
            for U, V in [(L, Y), (Y, L)] if Y else [(L, Y)]:
                key, M, (q, x, j), truth = model(Q, U, V, h)
                assert book.setdefault(key, (M, truth)) == (M, truth)
                count["trials"] += 1
                count["coincident"] += q == M
                count["larger"] += q > M
                count["exterior"] += bool(q and V and q in Q)
                count["multiple"] += x == 2
                count["shared"] += bool(j)
        ledger.append([n, count, len(book)])
    tally = Counter()
    for jobs in f.boards(3):
        data = f.old.check(jobs)
        if data:
            tally[len(physical(data, book))] += 1
    examples = []
    for a, b, q in [(3, 3, 1), (3, 7, 5), (5, 5, 3), (3, 5, 3)]:
        examples.append([[a, b, q], physical(f.pair(a, b, q), book)])
    for h in (1, 2, 7):
        jobs = [(1, 1)] * 2 + [(h + 1, h + 1)] * 2 + [(1, h + 1)] * h
        examples.append([[h], physical(f.old.check(jobs), book)])
    return {"ledger": ledger, "actual": sorted(tally.items()), "examples": examples}


if __name__ == "__main__":
    emit(run)
