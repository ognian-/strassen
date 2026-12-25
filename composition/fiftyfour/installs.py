"""Reprice every prefix, including the incomplete index at the last layer."""

from collections import defaultdict

from ..fortyseven.common import get


def load(A):
    a, b = A["start"], A["end"]
    return [b[0] - a[0], b[1] - a[1], b[2] - a[2], a[3], b[3]]


def account(n, L, rows, wait):
    used = paid = 0
    peak = 0
    earned = 0
    for _, x, c, g, p, h in rows:
        used += x
        assert used == min(L, paid // 4) if wait else used == L
        if wait:
            # At unit installation price count every paid map read
            # plus every claim and reject as part of the one attempt.
            peak = max(peak, used - earned)
            assert used * 4 <= paid
        assert g + c <= x and p + h <= used
        paid += 8 * n - p - h
        earned += p + h
    assert used + paid <= 8 * n * len(rows) + L
    if wait:
        assert 4 * (used + paid) <= 5 * 8 * n * len(rows)
    return [
        paid,
        used,
        sum(z[2] for z in rows),
        sum(z[3] for z in rows),
        sum(z[4] for z in rows),
        sum(z[5] for z in rows),
        L - used,
        peak,
    ]


def sums(rows):
    return [sum(c) for c in zip(*rows, strict=True)]


def run(times, inputs):
    S = get("direct", inputs)
    T = get("arrivals", inputs)
    O = get("obligations", inputs)["graphs"]
    early = defaultdict(list)
    terminal = defaultdict(list)
    gates = []
    for (a, l, A), (b, m, R, B), (c, k, miss, Z) in zip(
        S["graphs"], T["graphs"], O, strict=True
    ):
        assert a == b == c and l == m == k and not miss
        fees = []
        for j, ((n, s, Q, H, I), (v, D, Y, C, P)) in enumerate(zip(A, B, strict=True)):
            assert n == v and not any(H)
            for cap, X in I:
                for name, conf, log, bills in X:
                    sorted_cache = name == "sorted"
                    for h, t, y, f, full, u, tiny in bills:
                        assert t == sum(Q[:h])
                        if sorted_cache:
                            count = [
                                8 * n * h - conf[3] * h,
                                0,
                                0,
                                conf[2],
                                0,
                                conf[3] * h,
                                0,
                                0,
                            ]
                        else:
                            count = account(n, conf[0], log[:h], name == "wait")
                        early[n, cap, h, name].append(
                            [t, y, full, tiny, y < t, full < t, tiny < t, f, u, *count]
                        )
            bfs = R[0]
            direct = sum(D)
            wait = bfs + sum(Y)
            gate = wait + sum(D[22:])
            calendar = wait + C[1] + sum(row[0] for row in C[2])
            cal = C[2]
            winners = sum(row[4] for row in cal)
            assert cal[0][4] == sum(
                row[4] for row in Z if row[0] == j and row[2] == 255
            )
            if l == 27:
                assert winners == sum(row[4] for row in Z if row[0] == j)
            packed = [wait + alloc + sum(row[0] for row in log) for _, alloc, log in P]
            charges = [account(n, n * 8, log, i) for i, (_, alloc, log) in enumerate(P)]
            bill = [direct, gate, calendar, *packed]
            counters = [
                direct > gate,
                gate > calendar,
                gate > packed[0],
                gate > packed[1],
                bfs,
                8 * n * (m - 22),
                sum(r[1] for r in cal),
                sum(r[3] for r in cal),
                winners,
                C[1],
            ]
            terminal[n, l].append([*bill, *counters, *charges[0], *charges[1]])
            fees.append(bill)
        gates.append([a, R[0], fees])
    Z = sums([bill for _, _, G in gates for bill in G])
    one = sum(g[1] for g in gates)
    return {
        "early": [[list(g), len(V), sums(V)] for g, V in sorted(early.items())],
        "late": [[list(g), len(V), sums(V)] for g, V in sorted(terminal.items())],
        "bills": gates,
        "standalone": Z,
        "per_graph": [Z[0]] + [v - one for v in Z[1:]],
        "shared": [Z[0]] + [v - 2 * one + gates[0][1] for v in Z[1:]],
        "host": [load(S), load(T)],
    }
