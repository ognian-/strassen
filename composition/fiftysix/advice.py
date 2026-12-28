"""Profile advice without a cost table, with or without one unavailable arrival."""

from collections import Counter
from itertools import accumulate, combinations

import numpy as np

from ..fiftyfive import primestops
from ..fiftyfive.ringhistory import allrows, observations
from ..liv_pilot.chronology import DELTA, event, replay


def intervals(run, h, k, w):
    # t=h means choosing no replacement, possible at every interruption.
    i = np.arange(h - 1, dtype=int)[:, None]
    t = np.arange(h + 1, dtype=int)[None, :]
    rows = np.array([P[:h] for P in run])
    P = np.column_stack([rows, rows[:, -1]])
    E = P[:, i] - P[:, np.where(i >= k, k, 0)]
    U = np.where(t > i + 1, P[:, t - 1] - P[:, np.where(i >= k, k, 0)], 0)
    V = P[:, h, None, None] - P[:, t]
    R = E + np.maximum(U, V)
    R[:, (t < i)] = 99999
    W = np.partition(R, w, axis=2)[:, :, w].max(1)
    H = R <= W[:, None, None]
    lo = H.argmax(2)
    hi = h - H[:, :, ::-1].argmax(2)
    assert np.array_equal(H.sum(2), hi - lo + 1)
    return W, lo, hi


def partition(U, L):
    edges = (U[:, None, :] < L[None, :, :]).any(2)
    edges |= edges.T
    graph = [set(np.flatnonzero(row).tolist()) for row in edges]
    todo = set(range(len(graph)))
    colors = []
    while todo:
        i = max(
            sorted(todo),
            key=lambda j: (sum(bool(c & graph[j]) for c in colors), len(graph[j])),
        )
        todo.remove(i)
        for c in colors:
            if not (c & graph[i]):
                c.add(i)
                break
        else:
            colors.append({i})
    clique = []
    todo = set(range(len(graph)))
    while todo:
        i = max(sorted(todo), key=lambda j: len(graph[j] & todo))
        clique.append(i)
        todo &= graph[i]
    assert len(clique) == len(colors)
    assert all(edges[i, j] for i, j in combinations(clique, 2))
    plans = []
    for group in colors:
        q = sorted(group)
        a = L[q].max(0)
        assert np.all(a <= U[q])
        plans.append((q, a.tolist()))
    return plans, clique


def meet(lo, hi):
    dates = []
    for i, (l, u) in enumerate(zip(lo.T, hi.T, strict=True)):
        hits = []
        bound = -1
        for j in np.argsort(u, kind="stable").tolist():
            if l[j] > bound:
                bound = int(u[j])
                hits.append([j, bound])
        assert all(any(a <= h <= b for j, h in hits) for a, b in zip(l, u, strict=True))
        dates.append([len(hits), i, hits])
    return max(dates), sorted(Counter(t[0] for t in dates).items())


def migration(U, L, plans):
    return int(
        np.logical_or.reduce([((L <= x) & (U >= x)).all(1) for _, x in plans]).sum()
    )


def policy(W):
    out = []
    prev = {}
    for off in [8192, 24576]:
        runs = [
            list(accumulate(W[i : i + 128], initial=0))
            for i in range(off, off + 16384, 128)
        ]
        for h, k in [(64, 33), (128, 64)]:
            row = {"offset": off, "h": h, "frozen": k, "prices": [], "actions": []}
            for j in (0, h // 2, k):
                charges = [primestops.hold(P, h, j, 2) for P in runs]
                row["prices"].append(
                    [j, sum(v for v, _, _ in charges), sum(c for _, c, _ in charges)]
                )
            for missing in range(2):
                wt, L, U = intervals(runs, h, k, missing)
                # With a missing write, offer t and t+1.
                U -= missing
                plans, clique = partition(U, L)
                data = {
                    "missing": missing,
                    "sum": int(wt.sum()),
                    "plans": plans,
                    "clique": clique,
                    "late": meet(L, U),
                }
                if off == 8192:
                    prev[h, missing] = plans
                else:
                    data["reused"] = migration(U, L, prev[h, missing])
                row["actions"].append(data)
            out.append(row)
    return out


def changes(W, A, R):
    assert len(set(DELTA)) == 14
    masks = [sum((x != 0) << j for j, x in enumerate(v)) for v in DELTA]
    count = Counter(masks)
    assert sorted(count.values()) == [1] * 12 + [2] and masks[9] == masks[10]
    traces = []
    for offset in (8192, 24576):
        starts = range(offset, offset + 16384, 128)
        answers, words, times, totals = set(), set(), set(), set()
        unsigned = Counter()
        rewrites = 0
        collision = None
        seen = {}
        for pos in starts:
            visits = []
            before = R[pos]
            tape = []
            for j in range(128):
                h = pos + j
                bits = masks[W[h] - 1]
                row = [v for v, x in enumerate(masks, 1) if x == bits]
                if len(row) > 1:
                    unsigned[W[h]] += 1
                    digit = 10 if before[5] else 11
                else:
                    digit = row[0]
                assert digit == W[h]
                before = tuple(
                    v + a for v, a in zip(before, DELTA[digit - 1], strict=True)
                )
                assert before == R[h + 1]
                tape.append(digit)
                rewrites += bits.bit_count()
                if event(before):
                    visits.append((j + 1, before[0]))
            assert visits == [(j + 1, a) for j, a in enumerate(A[pos : pos + 128]) if a]
            ans = tuple(visits)
            answers.add(ans)
            words.add(tuple(tape))
            times.add(tuple(a for a, _ in ans))
            total = tuple(x - y for x, y in zip(before, R[pos], strict=True))
            totals.add(total)
            if total in seen and seen[total][1] != tape and collision is None:
                collision = [seen[total][0], pos, total]
            seen[total] = (pos, tape)
        traces.append(
            {
                "offset": offset,
                "words": len(words),
                "events": len(answers),
                "dates": len(times),
                "net": len(totals),
                "collision": collision,
                "ambiguous": sorted(unsigned.items()),
                "token_changes": rewrites,
            }
        )
    return traces


def guard_join():
    bad = (3, 2, 1, 3, 0)
    answers = []
    for clock in (False, True):
        _, cells, _, excepts = allrows((0, 0, 0, 0), clock, 2, 4)
        rows = cells | set(excepts)
        assert bad not in rows
        for i in range(2, 5):
            assert any(
                all(
                    j == i or x == y
                    for j, (x, y) in enumerate(zip(t, bad, strict=True))
                )
                for t in rows
            )
        turn = bad[1:] + bad[:1]
        assert turn in rows
        n = 32
        while observations(n, 4, clock, 2, 4) != turn:
            n += 16
        answers.append([clock, n, turn])
    return answers


def run(times, inputs):
    _, R, W, A = replay(40960)
    assert len(set(R)) == len(R)
    return {
        "axes": [max(x).bit_length() for x in zip(*R)],
        "events": [[i + 1, a] for i, a in enumerate(A) if a],
        "policy": policy(W),
        "tape": changes(W, A, R),
        "join": guard_join(),
    }
