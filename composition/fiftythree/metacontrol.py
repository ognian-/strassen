"""Replay the old ordered control and pressure the window funding rules."""

from collections import OrderedDict

from ._frames import FRAMES, basis, direct, hot, key, old_queries, physical
from ._recency import action
from .common import old


def dictionary(P, n):
    A = {}
    cuts = 0
    for u in P:
        if u in A or len(A) < n:
            A[u] = A.get(u, 0) + 1
        else:
            A = {k: x - 1 for k, x in A.items() if x > 1}
            cuts += n
    return A, cuts


def decisions(seq, capacity, quota):
    banks = [OrderedDict(), OrderedDict()]
    hits = []
    hotHits = 0
    for i, (tag, u) in enumerate(seq):
        q = int(tag and quota > 0)
        b = banks[q]
        if u in b:
            hits.append(i)
            hotHits += tag
            b.move_to_end(u)
        else:
            b[u] = i
            if len(b) > (quota if q else capacity - quota):
                b.popitem(last=False)
    return set(hits), hotHits


def legacy():
    P = []
    H = []
    for d, _, s in old_queries():
        (P if d < 3 else H).append(tuple(sorted(s)))
    out = []
    for cap, _, winner, trials in old("meta")["prices"]:
        n = cap // 144
        D, fees = dictionary(P, n)
        report = []
        for header in (0, 128):
            a = (cap - header) // 41
            b = (cap - header - 36 * n) // 41
            q = b - 3 * b // 4
            seq = [(k in D, k) for k in H]
            y, _ = decisions(seq, a, 0)
            v, hits = decisions(seq, b, q)
            if not header:
                assert len(y) == next(t[1][0] for t in trials if t[0] == [0, "all", 1])
                if winner[0]:
                    assert len(v) == trials[0][1][0]
            report.append(
                [header, a, b, q, len(y), len(v), hits, len(v - y), len(y - v)]
            )
        out.append([cap, len(D), fees, winner, report])
    return out


def pressure():
    from itertools import cycle, islice

    h = []
    c = []
    for j in [77, 0]:
        D = {}
        for i in range(2 * FRAMES):
            X = physical(2 * FRAMES * j + i)
            S = basis(X)
            D.setdefault(key(S), [hot(X), key(S), direct(S)])
            if len(D) >= 73:
                break
        if j == 0:
            c = sorted(D.values())
        elif not h:
            h = sorted(D.values())
    assert len(c) == 73 and all(not z for z, k, y in c)
    h = h[:24]
    assert len(h) == 24 and all(z for z, k, y in h)
    record = []
    for seq in [h + c, c]:
        W = list(islice(cycle([(z, k) for z, k, y in seq]), 4096))
        a, x = decisions(W, 96, 0)
        b, y = decisions(W, 96, 24)
        record.append([4096, len(a), len(b), len(b - a), len(a - b), x, y])
    assert record == [[4096, 0, 1006, 1006, 0, 0, 1006], [4096, 4023, 0, 0, 4023, 0, 0]]
    out = []
    for n in (1, 2, 10, 32):
        cols = [action(record * n, mode, 24) for mode in (5, 6, 7, 8, 9)]
        assert all(t[0] == 0 for t in cols[2:4])
        assert cols[0][0] == 4023 * n and cols[1][0] == 1006 * n
        assert action([record[0]] * n, 9, 24)[0] == 0
        out.append([n, cols])
    return {"words": [h, c], "windows": record, "counts": out}


def run(times, inputs):
    return {"legacy": legacy(), "stress": pressure()}
