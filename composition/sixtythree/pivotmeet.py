"""Re-cutting a minimum list when its opposite group also returns."""

from collections import defaultdict
from itertools import combinations, product

from ._write import emit
from .pivotpaired import Q, encode, frame, np, pair, past, sign_tables, walsh


def decode(t):
    J, a, b = t
    return [J, list(map(Q, a)), list(map(Q, b))]


def repartition(masks, allset, k, goal):
    pairs = {}
    by = defaultdict(list)
    for i, j in combinations(masks, 2):
        a, b = i[0], j[0]
        if a == allset ^ b:
            continue
        u = a | b
        v = a & b
        h = i[1] + j[1]
        pairs[u, v, h] = [i, j]
        by[u, v].append((h, i, j))
    if k == 4:
        for (u, v, h), l in pairs.items():
            r = pairs.get((allset ^ u, 0, 2 * goal - h))
            if not v and r:
                return [2, l + r]
        for (u, v, h), l in pairs.items():
            for e in range(-3, 4, 2):
                a = (allset ^ u, e)
                b = (u ^ v, goal - 2 * e - h)
                if a in masks and b in masks:
                    return [1, l + [a, a, b]]
        return None
    # Five signed coefficients, exactly two mismatches on every row.
    for a, h in masks:
        for (u, v), possibles in by.items():
            if a & v:
                continue
            R = by.get((allset ^ (v | (a & u)), allset ^ (a | u)))
            if R:
                for q, i, j in possibles:
                    for p, r, s in R:
                        if h + q + p == goal:
                            return [1, [(a, h), i, j, r, s]]


def solve(C, I, W, F, available, H, k):
    y = frame(C, I, W).astype(int)
    a, b, c = F
    assert b[0] == 1
    extra = np.array([int(t) for t in c]) @ H[a]
    z = sum(int(extra[i]) * v for i, v in zip(I, W))
    assert abs(z) == 1 and (abs(y) == 4).all() and (abs(C) == 4).all()
    assert abs(extra).max() == 3
    masks = {}
    for i, s in product(available, (-1, 1)):
        mask = sum(1 << int(j) for j in np.flatnonzero(s * C[:, i] != y))
        masks.setdefault((mask, int(s * extra[i])), (i, s))
    found = repartition(masks, (1 << len(C)) - 1, k, int(z))
    if found:
        d, choices = found
        v = defaultdict(int)
        for tag in choices:
            i, s = masks[tag]
            v[i] += s
        assert all(v.values())
        ans = [
            I + list(v),
            W + [Q(0)] * len(v),
            [Q(0)] * 4 + [Q(x, d) for x in v.values()],
        ]
        assert tuple(frame(C, ans[0], ans[2])) == tuple(y)
        assert pair(H, F, ans) == [[z, z], [z, z]]
        return encode(ans)


def run():
    T = sign_tables()
    H = walsh(256)

    def marks(s, i, j):
        return [16 * a + b for a, b in product(T[s][i], T[s][j])]

    mixed = []
    for n, rows, cols, wins in past(63, "pivotpaired")["mixed"]:
        if wins:
            continue
        old = past(61, "pivotmixed")["masks"][n]
        R, S = old["groups"]
        C = np.array([np.asarray(v) @ H[marks(0, i, j)] for i, j, v in R])
        available = sorted(
            set(range(256)) - {k for i, j, v in S for k in marks(1, i, j)}
        )
        K = decode(cols[0])
        I = K[0][:4]
        W = K[1][:4]
        cost = len(K[0]) - 4
        for i, s in enumerate(rows):
            F = decode(s)
            new = solve(C, I, W, F, available, H, cost)
            print(n, i, cost, len(new[0]) - 4 if new else None, flush=True)
            mixed.append([n, i, [[str(v) for v in x] for x in pair(H, F, K)], new])
    return mixed


if __name__ == "__main__":
    emit(run)
