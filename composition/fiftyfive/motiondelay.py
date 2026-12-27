"""Immediate single-byte regret on both inherited charts, with machine-checkable policies."""

from pathlib import Path
from time import perf_counter

import numpy as np

from ..fiftyfour.lagproof import pilot_patch, rewrite
from ..liv_pilot.frames import START, G, L, change, decode, emit, record


def autom(mode):
    states = [START]
    for s in states:
        for j in range(10):
            t = change(mode, s, j)
            if t not in states:
                states.append(t)
    nxt = np.array(
        [[states.index(change(mode, s, j)) for j in range(10)] for s in states],
        dtype=np.int16,
    )
    C = np.array(
        [
            [[len(record(s[1], x, j)) for j in range(10)] for s in states]
            for x in range(256)
        ],
        dtype=np.int16,
    )
    assert C[55:, :, 1:].min() >= 15
    return states, nxt, C


def caps(mode, n):
    lines = Path(__file__).with_name("_delaycaps.txt").read_text().splitlines()
    rows = lines[:16] if mode == L else lines[16:]
    assert len(rows) == n
    values = [
        np.array([list(map(int, t)) for t in s.split()], dtype=np.int16) for s in rows
    ]
    assert all(v.shape[1] == n and v.min() >= 0 and v.max() <= 7 for v in values)
    assert values[0][0, 0] == 0
    assert max(t[0] - t.min() for v in values for t in v) <= 3
    return values


def policy(mode, N, C):
    """For every bank entry and source byte, find one legal action and next entry."""
    W = caps(mode, len(N))
    rows = [np.max(Z[:, N][None, :, :, :] - C[:55, None, :, :], axis=3) for Z in W]
    policy = []
    fees = []
    for a, P in enumerate(W):
        data = np.full((55, len(P), 3), 1000, dtype=np.int16)
        # One identical vector safely compares all 201 high bytes using a literal.
        assert max(p.max() - p.min() for p in P) <= 7
        for j in range(10):
            T = rows[N[a, j]]
            for x in np.flatnonzero(C[:55, a, j] <= C[:55, a, :].min(axis=1) + 9):
                # If c exceeds the local minimum by ten, it cannot be selected here.
                Z = C[x, a, j] + T[x] - 2
                good = (P[:, None, :] >= Z).all(axis=2)
                # Additional fee permitting a rival restart to state 0 before this byte.
                fee = np.where(
                    good, np.maximum(0, Z[None, :, 0] - P.min(axis=1)[:, None]), 1000
                )
                k = np.argmin(fee, axis=1)
                f = fee[np.arange(len(P)), k]
                active = f < data[x, :, 0]
                data[x, active, 0] = f[active]
                data[x, active, 1] = j
                data[x, active, 2] = k[active]
        assert data.max() < 1000
        fees.append(int(data[:, :, 0].max()))
        policy.append(data[:, :, 1:])
    return W, policy, max(fees)


def subgame(C, N, price, den, fee):
    """A lower game which even discloses the rival's state before each step."""
    n = len(N)
    cost = C[:55] * den
    H = np.zeros((n, n), dtype=np.int16)
    for _ in range(80):
        after = (H[:, N][None, :, :, :] - cost[:, None, :, :]).max(axis=3)
        scores = (after[:, N, :] + cost[:, :, :, None]).min(axis=2)
        scores = np.minimum(scores, scores[:, :1, :] + den * fee)
        V = np.minimum(H, scores.max(axis=0) - price)
        if np.array_equal(V, H):
            x = scores.argmax(axis=0)
            assert np.all(scores.max(axis=0) >= H + price)
            return H, x
        H = V
    raise AssertionError("no lower game certificate")


def periodic(mode, C, N, H, forced, policy):
    a = b = r = 0
    seen = {}
    moves = []
    while (a, b, r) not in seen:
        seen[a, b, r] = len(moves)
        x = int(forced[a, b])
        j, z = map(int, policy[a][x, r])
        y = int(N[a, j])
        k = int(np.argmax(H[y, N[b]] - C[x, b]))
        moves.append((x, j, k, int(C[x, a, j]), int(C[x, b, k])))
        a, b, r = y, int(N[b, k]), z
    start = seen[a, b, r]
    cycle = moves[start:]
    gain = sum(v - w for _, _, _, v, w in cycle)
    assert gain == 2 * len(cycle)
    rows = []
    for copies in [1, 2, 17]:
        actions = moves[:start] + cycle * copies
        x = bytes(row[0] for row in actions)
        actual = []
        for j in (1, 2):
            blob, sizes = emit(mode, x, [row[j] for row in actions])
            assert decode(blob) == x
            actual.append(sum(sizes))
        f = np.zeros(len(N), dtype=int)
        for t in x[::-1]:
            f = np.min(C[t] + f[N], axis=1)
        rows.append([len(x), *actual, int(f[0])])
    return {"start": start, "bytes_and_actions": moves, "replay": rows}


def backward(C, N, word, end=None):
    f = np.zeros(len(N), dtype=int) if end is None else end
    for x in reversed(word):
        f = (C[x] + f[N]).min(axis=1)
    return f


def repeat_certificate(states, C, N, trace):
    steps = trace["bytes_and_actions"]
    k = trace["start"]
    prefix, cycle = [tuple(row[0] for row in s) for s in (steps[:k], steps[k:])]
    assert prefix == (18, 1) and cycle == (7, 18, 1)
    v = backward(C, N, cycle)
    assert v.tolist() == [19 - 3 * (q == 4) for _, q in states]
    assert (backward(C, N, cycle, v) == v + 16).all()
    a = int(backward(C, N, prefix)[0])
    b = int(backward(C, N, prefix, v)[0])
    assert (a, b) == (13, 29)
    return {"period_values": v.tolist(), "shift": 16, "prefix_values": [a, b]}


def restart(mode, C, N):
    left, right = ((11, 23), (3, 2)) if mode == G else ((3, 7), (4, 5))
    bills = [int(backward(C, N, w)[0]) for w in (left + right, left, right)]
    assert bills[0] - sum(bills[1:]) == 6
    return {"source": [left, right], "combined_then_pieces": bills}


def suffix(C, N):
    g = np.zeros(len(N), dtype=np.int16)
    best = (0, 0, 0, 0)
    for x in range(26):
        for y in range(26):
            g = (C[x] + C[y].min(axis=1)[N]).min(axis=1)
            best = max(best, (int(g.max() - g[0]), x, y, int(g.argmax())))
    return best


def two(C, N):
    costs = C[:, 0, None, :] + C.min(axis=2)[:, N[0]][None, :, :]
    return int((costs - costs.min(axis=2, keepdims=True)).max(axis=1).min(axis=1).max())


def control(C, N):
    # Terminal values when the current byte and rival state are both disclosed.
    A = np.zeros((len(N), len(N)), dtype=np.int16)
    first = []
    cache = {}
    for i in range(64):
        key = (A - A[0, 0]).tobytes()
        if key in cache:
            j = cache[key]
            return first, [j, i - j, int(A[0, 0]) - first[j]]
        cache[key] = i
        first.append(int(A[0, 0]))
        B = (A[:, N][None, :, :, :] - C[:55, None, :, :]).max(axis=3)
        A = (B[:, N, :] + C[:55, :, :, None]).min(axis=2).max(axis=0)
    raise AssertionError


def two_paths(C, N):
    """Integer rate-15/8 adversary with at most two actual rival parses per prefix."""
    m = np.loadtxt(Path(__file__).with_name("_delayrivals.txt"), dtype=int)
    assert tuple(m[0, :4]) == (0, 0, 0, 0)
    assert m[:, 4].max() == 0 and m[:, 3].min() >= 0
    Y = [m[m[:, 0] == a] for a in range(len(N))]
    moves = []
    for a, b, c, g, h in m:
        direct = np.full((55, len(N)), 1000, dtype=int)
        for t, slack in ((b, 0), (c, g)):
            for j, u in enumerate(N[t]):
                direct[:, u] = np.minimum(direct[:, u], slack + C[:55, t, j])
        bad = np.zeros(55, dtype=bool)
        for j, u in enumerate(N[a]):
            _, v, w, d, q = Y[u].T
            fee = np.maximum(direct[:, v], direct[:, w] - d)
            value = (q - 8 * fee).max(axis=1) + 8 * C[:55, a, j]
            bad |= value < 15 + h
        assert (~bad).any()
        moves.append(int(np.argmax(~bad)))
    return [len(m), int(m[0, 4]), int(m[:, 4].min()), sorted(set(moves))]


def run(times, inputs):
    result = {}
    for m in (L, G):
        stamp = perf_counter()
        states, N, C = autom(m)
        W, choices, cost = policy(m, N, C)
        rate, den, fee = (2, 1, 1) if m == G else (5, 3, 0)
        H, X = subgame(C, N, rate, den, fee)
        report = {
            "states": states,
            "bank_sizes": list(map(len, W)),
            "rival_reset_price": cost,
            "lower_rate": [rate, den, fee],
            "lower_initial": int(H[0, 0]),
            "terminal_control": control(C, N),
            "reset_saving": suffix(C, N),
            "whole_stream_reset": restart(m, C, N),
            "two_bytes": two(C, N),
            "hidden_run": [rewrite(m, 3, h) for h in (4, 32, 3000)],
        }
        if m == L:
            report["two_paths"] = two_paths(C, N)
        if m == G:
            report["periodic"] = periodic(m, C, N, H, X, choices)
            report["repeat_certificate"] = repeat_certificate(
                states, C, N, report["periodic"]
            )
            report["early_patch"] = pilot_patch(3003)
        result["square" if m == G else "line"] = report
        times[str(m)] = perf_counter() - stamp
    return result
