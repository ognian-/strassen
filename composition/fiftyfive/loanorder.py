"""Price new signed order choices after moving a walk or adding a single loan."""

import json
from collections import Counter
from itertools import groupby, pairwise
from math import prod

from ..fiftyfour import _signed as s
from ..fiftyfour.signedorder import graph, inversion_pairs, verify
from ..fortyseven.common import past
from .pricecut import take


def relocations(X, P, loops, pairs):
    """Move one whole indicated loop, retaining the relative order of all others."""
    slots = s.history(*P, X)["slots"]
    tests = 0
    feasible = []
    for j, (i, v) in enumerate(loops):
        for h, (k, live, debt) in enumerate(slots[1:], 1):
            if k == X[i][0]:
                continue
            others = loops[:j] + loops[j + 1 :]
            before = [q for q in others if q[0] < h]
            same = [q for q in others if q[0] == h]
            after = [q for q in others if q[0] > h]
            tests += len(same) + 1
            state = k, frozenset(live), tuple(debt)
            root = state
            for z in v:
                state = take(P[2], state, s.decode(pairs, k, z))
                if state is None or state[0] != k:
                    break
            if state != root:
                continue
            for index in range(len(same) + 1):
                order = before + same[:index] + [[h, v]] + same[index:] + after
                W, marks = s.insert(X, order, pairs)
                assert not s.ledger(W) and s.history(*P, W, marks)["slots"] == slots
                proof = s.history(*P, W)
                summaries = []
                for date in (X[i][0], k):
                    Y = [t for t in W if t[0] == date]
                    a = W.index(Y[0])
                    info, D = graph(Y, proof["slots"][a], P[2])
                    rev, sq = inversion_pairs(D)
                    summaries.append(
                        [date, len(Y), len(info["classes"]), len(rev - sq)]
                    )
                feasible.append([j, i, h, index, summaries])
    return tests, feasible


def signatures(D, locks):
    """These bits are additive arc readings. Their attainable vectors must separate."""
    signs = {}
    for i, (a, c, b, d) in enumerate(locks):
        A, C, B, H = [1 << j for j in (a, c, b, d)]
        assert all(not (v & A and v & B and not v & C and not v & H) for v in D)
        signs.setdefault(A, []).append((B, 1 << i))
    labels = {0: {0}}
    for v, U in D.items():
        if v:
            out = set()
            for e in U:
                mask = sum(bit for t, bit in signs.get(e, ()) if v & t)
                out.update(j | mask for j in labels[v ^ e])
            labels[v] = out
    return sorted(labels[max(D)])


def enlarge(W, slot, T, g):
    """Change one common contiguous pair by adding one opening and its inverse."""
    P = g["common"]
    Y = [W[t] for t in P]
    offsets = [x[0] for x in g["flips"]]
    result = []
    for index, i in enumerate(offsets):
        for off in (0, 2):
            h = i + off
            k, n, x, y, u = Y[h]
            assert n == 2
            U = Y[:h] + [Y[h], (k, 1, u, x, y)] + Y[h:]
            assert s.ledger(U) == s.ledger(Y)
            info, D = graph(U, slot, T)
            old = [
                tuple(v + (2 if v >= h else 0) for v in range(a, a + 4))
                for a in offsets
            ]
            a, c, b, d = old[index]
            extra = (h, h + 1, b, d) if off == 0 else (a, c, h, h + 1)
            ids = signatures(D, old + [extra])
            m = 1 << len(old)
            assert len(ids) == len(info["classes"]) == m + m // 2
            assert len({q % m for q in ids}) == m
            rev, sq = inversion_pairs(D)
            assert len(rev - sq) == 4 * (len(old) + 1)
            # Original locks and the added pair can each be crossed in four
            # adjacent swaps if a forced read may wait for one payment.
            # Put all three loans at this site in their three allowed orders.
            V = list(range(len(U)))
            if off == 0:
                orders = [
                    V[i : i + 6],
                    [i, i + 1, i + 4, i + 5, i + 2, i + 3],
                    [i + 4, i + 5, i, i + 1, i + 2, i + 3],
                ]
            else:
                orders = [
                    V[i : i + 6],
                    [i + 2, i + 3, i, i + 1, i + 4, i + 5],
                    [i + 2, i + 3, i + 4, i + 5, i, i + 1],
                ]
            for first, second in pairwise(orders):
                pos = next(t for t in range(6) if first[t] != second[t])
                Z = V[:i] + first + V[i + 6 :]
                group = first[pos : pos + 4]
                assert group[2:] + group[:2] == second[pos : pos + 4]
                v = sum(1 << j for j in Z[: i + pos])
                # verify checks every listed representative and the delayed
                # three intermediate schedules with the physical guard.
                verify(D, [(v, group)], Z, U, T, slot)
            result.append([i, off, len(D), len(info["classes"]), len(rev - sq), ids])
    return result


def run(times, inputs):
    S = past(54, "stock")
    previous = past(54, "signedorder")["words"]
    words = s.source()
    p = json.loads(s.FILE.read_text())
    tested = 0
    moved = []
    locks = []
    baseline = []
    for key, loops in p["circuits"].items():
        k = int(key)
        X = words[k]
        P = s.from_inputs(S["inputs"], k)
        n, rows = relocations(X, P, loops, p["pairs"])
        tested += n
        moved.extend([k, *q] for q in rows)
        W, marks = s.insert(X, loops, p["pairs"])
        H = s.history(*P, W)
        assert not s.ledger(W) and len(marks) == len(loops)
        for (d, indices), g in zip(
            groupby(range(len(W)), lambda i, W=W: W[i][0]),
            previous[key]["groups"],
            strict=True,
        ):
            Y = [W[j] for j in indices]
            slot = H["slots"][g["start"]]
            v, D = graph(Y, slot, P[2], g["start"] == 0)
            assert all(
                v[t] == g[t]
                for t in (
                    "length",
                    "accepted",
                    "arcs",
                    "squares",
                    "classes",
                    "index",
                    "peak",
                )
            )
            baseline.append([k, d, len(v["classes"]), len(D)])
            if len(v["classes"]) > 1:
                assert len(signatures(D, [Q for _, Q, _ in g["flips"]])) == len(
                    v["classes"]
                )
                additions = enlarge(Y, slot, P[2], g)
                locks.extend([k, d, *row] for row in additions)
    assert len(baseline) == 168 and prod(v[2] for v in baseline) == 1024
    coupled = {(k, d) for k, d, c, _ in baseline if c > 1}
    assert all(
        c == 1 and (k, d) not in coupled
        for k, *_, parts in moved
        for d, n, c, h in parts
    )
    assert len(locks) == 20
    return {
        "baseline": [len(baseline), sum(v[3] for v in baseline), 1024],
        "tests": tested,
        "relocated": moved,
        "enlarged": locks,
        "new_counts": sorted(Counter(row[5] for row in locks).items()),
    }
