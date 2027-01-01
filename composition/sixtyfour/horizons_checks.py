"""Finite slope and incidence checks on both transfer directions."""

import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path

from ._write import emit


def old(k, name):
    return json.loads(
        (
            Path(__file__).parents[2] / f"artifacts/campaign{k}/horizons_{name}.json"
        ).read_text()
    )


def plane(t):
    S = tuple(product(range(3), repeat=t))
    W = []
    for h in range(1, 1 << (2 * t)):
        for y in range(2):
            W.append(
                {
                    x
                    for x in S
                    if (sum(x[i] << (2 * i) for i in range(t)) & h).bit_count() % 2 == y
                }
            )
    if t == 2:
        return [max(map(len, W)), max(len(x & y) for x, y in combinations(W, 2))]
    boxes = [
        set(product(*q)) for q in product(list(combinations(range(3), 2)), repeat=3)
    ]

    def inc(Q):
        return sum(b <= Q for b in boxes)

    A = Counter()
    for P in W:
        if len(P) == 15:
            assert inc(P)
        if len(P) != 18:
            continue
        for Q in W:
            if P == Q:
                continue
            R = P & Q
            bound = (
                len(R) * 32 + (len(P) - len(R)) * 16 + 2 * len(Q - P) + 27 - len(Q | P)
            )
            k = inc(R)
            A[(len(Q), len(R), k, bound)] += 1
            if bound >= 461:
                assert len(R) in (10, 12) and k
                assert min(len(R - B) for B in W if R - B) >= 2
                if len(R) == 12:
                    assert min(len(R - B) for B in W if R - B) >= 4
                    assert all(inc(R - {i}) for i in R)
    return [[*z, n] for z, n in sorted(A.items())]


def clocks():
    T = old(63, "axes")["small"]
    for s, path in T["programs"].items():
        assert path[0] == 1 and path[-1] == int(s) and len(path) <= 12 and all(path)
        for i, k in enumerate(path[1:], 1):
            assert any(k in (u + v, abs(u - v)) for u, v in product(path[:i], repeat=2))
    missing = T["miss"]
    assert all((2**k + e) % p for p in missing for k in range(1, 11) for e in (-1, 1))
    assert min(min(p % 32, 32 - p % 32) for p in missing) == 11
    return {
        "squares": plane(2),
        "triple": plane(3),
        "unpriced": missing,
        "paths": len(T["programs"]),
    }


def side(t, n, src):
    h = n // 2

    def at(j):
        return src[j % n] * t ** (j // n)

    V = {l: [at(i) * at(i + l) for i in range(n)] for l in range(0, n, 2)}

    def corr(j, k):
        return [
            sum(a * V[k][(i + l) % n] for i, a in enumerate(V[j])) for l in range(n)
        ]

    if t == -1:
        assert V[4][:h] != V[4][h:]
        assert V[h][:h] == [-x for x in V[h][h:]]

        def conv(a, b):
            return [sum(r * b[(l - i) % n] for i, r in enumerate(a)) for l in range(n)]

        for k in range(0, n, 2):
            assert conv(corr(h, k), corr(4, 4)) == conv(corr(h, 4), corr(4, k))
    day = []
    for u in range(1, n // 4, 2):
        bad = {u, n - u, h - u, h + u}
        ct = Counter()
        for j, k in product(range(2, n, 2), repeat=2):
            L = bad & {(x + j) % n for x in bad}
            M = [i for i in L if (i + k) % n in L]
            if not M:
                continue
            assert h in (j, k) and 4 not in (j, k)
            if t == 1:
                z = corr(j, k)
                assert len(M) * z[M[0]] == sum(V[j]) * sum(V[k]) - sum(
                    x for i, x in enumerate(z) if i not in M
                )
            ct[len(M)] += 1
        day.append([u, sorted(ct.items())])
    return day


def erased():
    def hidden(rows):
        masks = [{v[:i] + v[i + 1 :] for i in range(len(v))} for v in rows]
        return min(
            sum(u != v for u, v in zip(x, y, strict=True))
            for a, b in combinations(masks, 2)
            for x, y in product(a, b)
        )

    out = []
    for d in range(1, 17):
        t = (d + 1) // 2
        a, b, c = t + 1, t, d + 2 - (t + 1)
        prefix = ["1" * (a + b) + "0" * c, "0" * a + "1" * (b + c), "0" * (a + b + c)]
        w = (d + 2) // 2
        rep = [w, d + 2 - w, d + 2 - w]
        suffix = [
            "".join(str((k & i).bit_count() % 2) * r for i, r in enumerate(rep, 1))
            for k in range(4)
        ]
        u, v = hidden(prefix), hidden(suffix)
        assert min(u, v) >= d
        out.append([d, len(prefix[0]), len(suffix[0]), u, v])
    test = []
    for d, h, s, W in old(63, "menu")["tests"]:
        if (d, h) not in ((9, 3), (10, 2), (11, 0), (11, 1), (11, 2)):
            continue
        n = (3 * d + 1) // 2 + h
        P = [f"{w >> s:0{n}b}" for w in W]
        G = [{v[:i] + v[i + 1 :] for i in range(n)} for v in P]
        a = min(
            sum(x != y for x, y in zip(i, j, strict=True))
            for k, l in combinations(range(12), 2)
            if k // 4 != l // 4
            for i, j in product(G[k], G[l])
        )
        test.append([d, h, n, s, a])
    return {"one": out, "previous": test}


def swaps():
    moves = []
    for x, y, r, u in product(range(4), repeat=4):
        if len({x, y, r, u}) != 4:
            continue
        a = [(x, y), (y, r), (r, x), (u, u)]
        states = [a.copy()]
        for i, j in ((0, 3), (1, 2), (0, 2), (2, 3)):
            a[i], a[j] = (a[i][0], a[j][1]), (a[j][0], a[i][1])
            assert sum(s == t for s, t in a) <= 1
            states.append(a.copy())
        assert a == [(x, r), (y, x), (r, y), (u, u)]
        moves.append(states)
    return moves


def run():
    return {
        "incidence": clocks(),
        "moons": [
            [n, t, side(t, n, word)]
            for n, t in product((16, 32), (1, -1))
            for word in (
                [1] * n,
                [1 - 2 * (((i * 19 + 3) ^ (i * i + 17)) >> 3 & 1) for i in range(n)],
            )
        ],
        "loss": erased(),
        "detours": swaps(),
    }


if __name__ == "__main__":
    emit(run)
