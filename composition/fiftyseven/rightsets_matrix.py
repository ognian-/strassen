"""Projection tests for paid torus swaps and the two-step disclosure."""

from functools import cache
from itertools import combinations

from ..fiftysix.toruslocks import Board, switch
from .rightsets import read


def swaps():
    b = Board()
    P = b.order
    earlier = read("toruslocks")
    assert [a[0] for a in earlier["first"]["extra"]] == [17, 43]
    head = (12, 15, *P[2:])
    paid = (1 << 17) | (1 << 43)
    path = (2, 1, 0, 2, 1, 0, 2, 1, 0, 2, 1)
    assert b.witness(head, 0, path, paid) == 36
    w = head
    headcost = []
    for i in path:
        h, u, v, d = b.cross(w, i, paid)
        headcost.append([i, w[i], w[i + 1], h, u, v, d])
        w = switch(w, i)
    assert w == P

    @cache
    def grid(x, y, s):
        floor = 32 + 2 * ((x < 16) + (y < 16))
        h = floor + min((s ^ u ^ v).bit_count() for u in b.moves[x] for v in b.moves[y])
        return h, floor

    data = []
    for i, j in combinations(range(32), 2):
        left, right = P[i], P[j]
        interval = P[i + 1 : j]
        length = j - i - 1
        cuts = [b.cut(P[:t]) for t in range(i + 1, j + 1)]

        def grow(
            x, y, length=length, i=i, j=j, left=left, cuts=cuts, interval=interval
        ):
            T = {(0, 0): (0, ())}
            for p in range(length + 1):
                for q in range(length - p + 1):
                    h, w = T[p, q]
                    if p + q == length:
                        continue
                    for a, b1, z, u, v, s in (
                        (p + 1, q, i + p, x, interval[p], cuts[p] ^ b.star[left]),
                        (
                            p,
                            q + 1,
                            j - q - 1,
                            interval[length - 1 - q],
                            y,
                            cuts[length - 1 - q] ^ b.star[left] ^ b.star[x],
                        ),
                    ):
                        c, _ = grid(u, v, s)
                        T[a, b1] = min(T.get((a, b1), (100, ())), (max(h, c), w + (z,)))
            return [T[p, length - p] for p in range(length + 1)]

        A = grow(left, right)
        B = grow(right, left)
        H, W = min(
            (
                max(t, u, grid(left, right, cuts[p] ^ b.star[left])[0]),
                (*X, i + p, *Y[::-1]),
            )
            for p, ((t, X), (u, Y)) in enumerate(zip(A, B, strict=True))
        )
        w = P
        peak = floor = extra = 0
        for k in W:
            x, y = w[k : k + 2]
            s = b.cut(w[:k])
            c, f = grid(x, y, s)
            # Pay a conservative script change at each outer boundary.
            extra = max(
                extra, 24 + max(s.bit_count(), (s ^ b.star[x] ^ b.star[y]).bit_count())
            )
            peak = max(peak, c)
            floor = max(floor, f)
            w = switch(w, k)
        assert peak == H and w == P[:i] + (right,) + interval + (left,) + P[j + 1 :]
        data.append([i, j, H, floor, extra, b.endpoint(w), list(W)])
    return {"head": headcost, "transpositions": data}


def partial():
    import numpy as np

    from ..fiftyfive.blindwrites import Fixed, Label
    from ..fiftysix.earlysplit import labels

    def segment(L, limit, src, targets):
        F = {src: 0}
        out = []
        for _ in range(limit + 1):
            if targets:
                out.append(
                    {
                        g: min(c + L.remainder(x, g) for x, c in F.items())
                        for g in targets
                    }
                )
            else:
                out.append(F)
            G = {}
            for x, c in F.items():
                for y, a in L.edges(x):
                    G[y] = min(G.get(y, 10**18), a + c)
            if not G:
                break
            F = G
        return out

    def frame(L, G, H, kind):
        @cache
        def panel(i, U, v):
            K = L[i]
            T = Label(
                K.toll, K.target, [(K.start[k], w) for k, w in zip(U, v, strict=True)]
            )
            if kind:
                T = Fixed(T)
            return T

        @cache
        def tail(i, U, v, x):
            return [trail(i, U, v, x, n) for n in range(H + 1)]

        @cache
        def trail(i, U, v, x, n):
            K = panel(i, U, v)
            if n == 0:
                return {q[i]: K.remainder(x, q[i]) for q in G}
            possible = [(trail(i, U, v, y, n - 1), cost) for y, cost in K.edges(x)]
            return {q[i]: min(A[q[i]] + cost for A, cost in possible) for q in G}

        rows = []
        for i, k in enumerate(L):
            p = panel(i, tuple(range(len(k.start))), k.weights)
            rows.append(segment(p, H, p.start, ()))
        out = []
        for split in range(3):
            sets = [(split,), tuple(i for i in range(3) if i != split)]
            answer = {}
            for g, q in enumerate(G):
                joint = np.full((H + 1,) * 3, 10**9, dtype=np.int64)
                joint[0, 0, 0] = 0
                for i, K in enumerate(L[:6]):
                    assert (i == 0) == (len(K.start) == 3)
                    fees = {}
                    for d, s in enumerate(rows[i]):
                        for x, c in s.items():
                            post = []
                            for S in sets:
                                U = S if i == 0 else (0,)
                                v = (
                                    tuple(K.weights[k] for k in U)
                                    if i == 0
                                    else (sum(L[0].weights[k] for k in S),)
                                )
                                post.append(
                                    tail(i, U, v, tuple(x[k] for k in U))[: H - d + 1]
                                )
                            for j, a in enumerate(post[0]):
                                for k, b in enumerate(post[1]):
                                    key = d, j, k
                                    fees[key] = min(
                                        fees.get(key, 10**18), c + a[q[i]] + b[q[i]]
                                    )
                    joined = np.full_like(joint, 10**9)
                    for (d, j, k), cost in fees.items():
                        piece = joined[d:, j:, k:]
                        np.minimum(
                            piece,
                            joint[: H + 1 - d, : H + 1 - j, : H + 1 - k] + cost,
                            out=piece,
                        )
                    joint = joined
                assert all(len(K.target) == 1 for K in L[6:])
                for d in range(H + 1):
                    for j in range(H + 1 - d):
                        cost = int(joint[d, j, j])
                        answer[d, d + j] = min(
                            answer.get((d, d + j), (10**18,)), (cost, g)
                        )
            out.append(
                [[d, e, *answer[d, e]] for e in range(H + 1) for d in range(e + 1)]
            )
        return out

    out = []
    for row, hist in zip(
        (r for r in read("splitduals", 54)["cases"] if r["dual"]),
        read("earlysplit"),
        strict=True,
    ):
        if row["corners"] not in ("001", "002"):
            continue
        for frameidx in range(2):
            A, G, h = labels(row, frameidx)
            for k, name in enumerate(("sorted", "fixed")):
                old = hist["prices"][frameidx][name]["dated"]
                cases = frame(A, G, len(old) - 1, k)
                assert all(
                    cost == old[d][0] if d == e else old[d][0] <= cost <= old[e][0]
                    for lines in cases
                    for d, e, cost, g in lines
                )
                out.append([row["corners"], h, name, cases])
    return out


def run():
    return {"swaps": swaps(), "partial": partial()}
