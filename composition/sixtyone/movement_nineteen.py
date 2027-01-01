"""Sharp depth and minimum feedback rounds at the latest opening."""

import json
from argparse import ArgumentParser
from itertools import combinations, pairwise, product
from pathlib import Path

import numpy as np

from ..fiftyseven.movement import read
from ..sixty.movement_clashes import ratios, schedules
from ..sixty.movement_fifteen import W, prefix_states
from ..sixty.movement_phase import DIRS, RIVALS, area, quartet

FIVES = (
    (9, 6, 13, 8, 12),
    (7, 11, 2, 0, 1),
    (0, 3, 11, 2, 8),
    (11, 10, 8, 0, 13),
    (11, 10, 3, 8, 0),
    (12, 2, 3, 7, 5),
    (11, 2, 12, 8, 9),
    (2, 6, 9, 3, 8),
    (12, 5, 7, 10, 0),
    (12, 2, 7, 3, 5),
    (6, 3, 9, 7, 8),
)
THREES = ((0, 3, 7), (1, 3, 4), (3, 7, 3))
TWOS = ((0, 3), (1, 2))

Q = [[area(m, p, 13) for m in quartet()] for p in DIRS]
C = ratios()
TAIL = (11, 2, 0, 1, 4)
WORD = W + TAIL


def generate():
    stats = []
    outcomes = []
    # For each possible joint truth set, choose all switch-dates and sides.
    for j, (a, b) in enumerate(RIVALS):
        X = [C[x][j] for x in WORD]
        intervals = [(u, v) for u, v in combinations(range(19), 2) if X[u] == X[v]]
        assert all(v - u >= 3 for u, v in intervals)
        count = joint = paths = 0
        for (u, v), (x, y) in combinations(intervals, 2):
            if v > x or v - u - 1 + y - x - 1 > 8:
                continue
            cost = v - u - 1 + y - x - 1
            assert cost >= 6 and not any(
                l >= y and cost + r - l - 1 <= 8 for l, r in intervals
            )
            count += 1
        for z in combinations(range(19), 11):
            E = [(u, v) for u, v in pairwise(z) if X[u] != X[v]]
            if len(E) > 8:
                continue
            assert len(E) == 8
            joint += 1
            rest = [u for u in range(19) if u not in z]
            mask = np.asarray(
                [[t in w for t in range(14)] for w in combinations(rest, 4)]
            )
            each = []
            for times in product(*(range(u + 1, v + 1) for u, v in E)):
                for side in combinations(range(8), 4):
                    g = pow(Q[WORD[z[0]]][a], -1, 13)
                    h = pow(Q[WORD[z[0]]][b], -1, 13)
                    L = []
                    R = []
                    for t, p in enumerate(W):
                        if t in times:
                            k = times.index(t)
                            q = WORD[E[k][1]]
                            if k in side:
                                g = h * pow(C[q][j], -1, 13) % 13
                            else:
                                h = g * C[q][j] % 13
                        L.append(g * Q[p][a] % 13)
                        R.append(h * Q[p][b] % 13)
                    each.append([L, R])
            Y = np.unique(np.array(each, dtype=np.uint8), axis=0)
            B = np.where(mask[None, :, :], Y[:, 1, None, :], Y[:, 0, None, :])
            inv = np.asarray(
                [0] + [pow(i, -1, 13) for i in range(1, 13)], dtype=np.uint8
            )
            B = B * inv[B[:, :, :1]] % 13
            outcomes.append(
                np.unique(
                    (B.astype(np.uint64) << (np.arange(14, dtype=np.uint64) * 4)).sum(
                        axis=2
                    )
                )
            )
            paths += len(each)
        stats.append([count, joint, paths])
    V = np.unique(np.concatenate(outcomes))
    Y = ((V[:, None] >> (np.arange(14, dtype=np.uint64) * 4)) & 15).astype(np.uint8)
    return Y, stats


def profile(Y, word):
    H = prefix_states(Y, Q, 4, word)
    T = np.empty((6, 5, 5, 13), object)
    T.fill(0)
    for j, (a, b) in enumerate(RIVALS):
        for e in range(5):
            for s in range(5 - e):
                R = T[j, s, e]
                for ds in range(s + 1):
                    for de in range(e + 1):
                        A = H[a][4 - ds][4 - de]
                        B = H[b][4 - s + ds][4 - e + de]
                        if not any(A) or not any(B):
                            continue
                        for g, x in enumerate(A, 1):
                            if not x:
                                continue
                            inv = pow(g, -1, 13)
                            for h, y in enumerate(B, 1):
                                if y:
                                    R[h * inv % 13] |= x & y
                R[0] = np.bitwise_or.reduce(R)
    return T


def residual(T, w):
    n = len(w)
    mask = 0
    for j in range(6):
        seq = [C[x][j] for x in w]
        for e in range(min(n, 4) + 1):
            if e == n:
                mask |= T[j, 0, e, 0]
                continue
            price = 6
            heads = set()
            for v in combinations(seq, n - e):
                s = sum(x != y for x, y in pairwise(v))
                if s < price:
                    price = s
                    heads = {v[0]}
                elif s == price:
                    heads.add(v[0])
            if price + e <= 4:
                if price + e < 4:
                    mask |= T[j, price + 1, e, 0]
                for v in heads:
                    mask |= T[j, price, e, v]
    return mask


def select(Y, mask):
    return Y[
        np.unpackbits(
            np.frombuffer(mask.to_bytes((len(Y) + 7) // 8, "little"), dtype=np.uint8),
            bitorder="little",
            count=len(Y),
        )
        > 0
    ]


def expand(z):
    a = np.repeat(z, 12, axis=0)
    return np.column_stack([a, np.tile(np.arange(1, 13, dtype=np.uint8), len(z))])


def fixed_impossible(T, d):
    # e+1 initial letters with all but e possible ratios payable.
    mask = 0
    for j in range(6):
        ratios = sorted({x[j] for x in C})
        for e in range(d):
            s = d - 1 - e
            for hot in combinations(ratios, len(ratios) - e):
                m = -1 if s else T[j, 1, e - 1, 0]
                for v in hot:
                    m &= T[j, s, e, v]
                mask |= m
    return mask


def step(Y, w, menu):
    H = profile(Y, w)
    live = (1 << len(Y)) - 1
    log = []
    for m in menu:
        block = residual(H, m)
        live &= block
        log.append([m, block.bit_count(), live.bit_count()])
    d = 19 - len(w)
    if d == 5:
        assert log[0][1] == len(Y)
    assert fixed_impossible(H, d) == live
    Z = select(Y, live)
    return Z, {"word": w, "total": len(Y), "failures": log, "example": Z[:1].tolist()}


def fixture(w, j, initial):
    a, b = RIVALS[j]
    low = [*initial, *([1] * 8)]
    out = [g * Q[x][a] % 13 for g, x in zip(low, w[:10], strict=True)]
    h = C[w[9]][j]
    U = prefix_states(np.array([out]), Q, 4, w[:10])[b]
    assert U[4][2][h - 1] and U[3][3][h - 1]
    out.extend(h * Q[x][b] % 13 for x in w[10:])
    seen = [C[x][j] for x in w[9:]]
    free = sorted({q[j] for q in C} - set(seen))
    assert len(set(seen)) == 5 and len(free) == 2
    for t in range(3):
        for tail in product(range(14), repeat=t):
            new = [C[x][j] for x in tail]
            if set(new) & set(seen) or len(set(new)) < t:
                continue
            p = np.array([out + [h * Q[x][b] % 13 for x in tail]])
            T = profile(p, w + tail)
            assert all(T[j, 0, 4 - t, k] for k in seen[2:] + new)
            assert T[j, 1, 3 - t, 0] and fixed_impossible(T, 5 - t)
    return {
        "word": w,
        "replies": out,
        "pair": [a, b],
        "initial": initial,
        "h": h,
        "seen": seen,
        "free": free,
    }


def lower():
    words = []
    counts = schedules(C, 14, 8, words)["visits"]
    assert list(map(list, sorted(words))) == [
        u["word"] for u in read("movement_latest", 60)["openings"]
    ]
    return {
        "visits": counts,
        "receipts": [
            fixture(
                w,
                *{0: (0, (5, 6)), 2: (5, (8, 11)), 4: (0, (8, 9)), 11: (5, (5, 3))}[
                    w[0]
                ],
            )
            for w in sorted(words)
        ],
    }


def run():
    Y, stats = generate()
    assert len(Y) == 549884 and sum(r[2] for r in stats) == 106400
    Z, first = step(Y, W, (TAIL, *FIVES))
    assert len(Z) == 788
    U, second = step(expand(expand(Z)), W + (2, 11), THREES)
    assert len(U) == 134
    A, last = step(expand(U), W + (2, 11, 7), TWOS)
    assert len(A) == 0
    V = read("movement_seventeen_pool", 60)["unresolved"]
    assert len(V) == 36
    return {
        "stats": stats,
        "opening": first,
        "middle": second,
        "final": last,
        "old_in_residual": sum(tuple(x) in set(map(tuple, Z)) for x in V),
        "lower": lower(),
    }


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
