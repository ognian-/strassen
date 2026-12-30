"""Literal low-cost primary searches with a common persistent ceiling."""

from functools import cache

from ..fiftysix.momentguard import ORDER, encode, family, move, protect, registers


def candidates():
    W, priors, books = family(ORDER)
    p = priors[1]
    goal = books[1]
    labels = [
        sum(1 << j for j, t in enumerate(goal) if t == x) for x in sorted(set(goal))
    ]
    C = [encode(v) for v in registers(W).values()]
    full = (1 << len(goal)) - 1

    @cache
    def names(u):
        return sum(bool(u & m) for m in labels)

    @cache
    def mass(u):
        return sum(y for i, y in enumerate(p) if 1 << i & u)

    def cut(x, pos, limit):
        for i, col in enumerate(C):
            for j in range(pos[i], min(len(col), pos[i] + limit)):
                if 0 < x & col[j] < x:
                    yield (
                        i,
                        x & ~col[j],
                        x & col[j],
                        pos[:i] + (j + 1,) + pos[i + 1 :],
                        j + 1 - pos[i],
                    )
                    break

    @cache
    def lower(x, pos, d):
        if names(x) == 1:
            return 0
        if d == 0:
            return 10000
        return min(
            (
                c * mass(x) + lower(l, n, d - c) + lower(r, n, d - c)
                for i, l, r, n, c in cut(x, pos, d)
            ),
            default=10000,
        )

    def permissible(x, u, d):
        return names(x) + d * names(u) <= 1 << d

    @cache
    def test(x, u, pos, d):
        if names(x) == 1:
            return True
        if d == 0:
            return False
        for i, l, r, n, c in cut(x, pos, d):
            q = C[i][n[i] - 1]
            a = move(x, u, ~q)
            b = move(x, u, q)
            if (
                permissible(*a, d - c)
                and permissible(*b, d - c)
                and test(*a, n, d - c)
                and test(*b, n, d - c)
            ):
                return True
        return False

    count = [0, 0]

    def seek(x, u, pos, d, limit):
        if names(u) == 1:
            count[0] += 1
            if test(x, u, pos, d + 4):
                return 0, (0,)
            count[1] += 1
            return 10000, None
        if not d:
            return 10000, None
        best = (10000, None)
        for cost, i, l, r, n, c in sorted(
            (c * mass(u) + lower(l, n, d - c) + lower(r, n, d - c), i, l, r, n, c)
            for i, l, r, n, c in cut(u, pos, d)
        ):
            if cost >= limit:
                break
            if c > 1:
                count.append([cost, i, n, c])
                continue
            q = C[i][pos[i]]
            a = move(x, u, ~q)
            b = move(x, u, q)
            v, L = seek(*a, n, d - 1, limit - mass(u) - lower(r, n, d - 1))
            if v == 10000:
                continue
            w, R = seek(*b, n, d - 1, limit - mass(u) - v)
            if w == 10000:
                continue
            limit = v + w + mass(u)
            best = limit, (i, 1, L, R)
        return best

    start = (0,) * len(C)
    v, T = seek(full, full, start, 4, 156)
    return [v, T, count, lower(full, start, 4)]


def replay(T):
    W, p, b = family(ORDER)
    A = [encode(v) for v in registers(W).values()]
    return [
        protect(A, p[1], b[1], T, scenario)[:3]
        for scenario in ("clean", "transient", "persistent")
    ]


def ten():
    from ..fiftyseven.marktails import replay as physical
    from ..fiftysix.switchdegree import reducible, values

    w = [1673, 761, 225, 239, 7, 3, 15, 11, 7, 3]
    assert not reducible(values(w, 11), 4)[0]
    return [w, physical(w, 5)]


def run():
    v, T, c, k = candidates()
    assert v == 135 and k == 131 and len(c) == 2
    checks = replay(T)
    assert checks[2][0] == 8 and checks[0][:2] == [4, 135]
    return {
        "primary": [v, T, c, k, checks],
        "ten": ten(),
        "projected": [deficits(k, 10000) for k in (2, 3)],
    }


def deficits(k, limit):
    from math import comb

    from ..fiftysix.facetreset import FACES, c, witness
    from ..fiftysix.momentfaces import V, det

    I = [i for i in range(6) if i != k]
    R = [[v[i] for i in I] for v in V]
    J = dict(FACES)[k]
    h = [(-1) ** i * det([R[j][:i] + R[j][i + 1 :] for j in J]) for i in range(len(I))]
    z = [c.dot(v, h) for v in R]
    H = witness(208)
    n = 3 if k == 2 else 2
    P = [89, 13] if k == 2 else [29, 13]
    maps = []
    for p in P:
        scores = [[-(10**300)] * p]
        scores[0][0] = 0
        for i in range(1, 209):
            a = scores[-1]
            v = V[i][n]
            scores.append(
                [
                    max(a[j], a[(j - v) % p] + z[i], a[(j + v) % p] - z[i])
                    for j in range(p)
                ]
            )
        maps.append(scores)
    T = [(H[n], c.dot(h, [H[i] for i in I]), *H[4:])]
    counts = []
    for i in range(208, 100, -1):
        m = i - 1
        bounds = c.support(z[1:i])
        b = comb(i, [3, 9, 26, 89][n] + 1)
        v = V[i][n]
        U = []
        seen = pruned = 0
        for x, y, a, d in T:
            for j in (-1, 0, 1):
                u = x - j * v
                q = y - j * z[i]
                e = a - j * V[i][4]
                o = d - j * V[i][5]
                if abs(u) > b or abs(e) > m // 2 or abs(o) > i // 2:
                    continue
                if not c.keep(q, bounds, e, o, 0):
                    continue
                seen += 1
                if any(
                    q > L[m][u % p] or -q > L[m][-u % p]
                    for p, L in zip(P, maps, strict=True)
                ):
                    pruned += 1
                else:
                    U.append((u, q, e, o))
        T = U
        counts.append([i, seen, pruned, len(T)])
        if not T or len(T) > limit:
            break
    return counts
