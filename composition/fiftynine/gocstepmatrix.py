"""First changed predecessor and universal late bits on actual clients."""

from collections import Counter
from functools import cache
from itertools import product

from ..fiftyseven.choicesbase import normalized, past


def census():
    row = past(54, "gapprices")["graphs"][1]
    P = tuple(
        j + 16 * int(q == "block")
        for q, j, t in row["routes"][-1]["replay"]["commands"]
    )
    E = row["edges"]
    M = [[] for i in P]
    for i, j in E:
        b = 1 << (j + 16 * len(M[j + 16]))
        M[i].append(b)
        M[j + 16].append(b)
    stars = [sum(w) for w in M]
    moves = [[u | v for u in w[1:] for v in (0, w[0])] for w in M[:16]]

    def mixed(t):
        return (((t ^ (t >> 16)) | (t ^ (t >> 32))) & 65535).bit_count()

    @cache
    def left(L, x, y):
        return 36 + min(mixed(L ^ u ^ v) for u in moves[x] for v in moves[y])

    @cache
    def price(x, L):
        return min(
            left(L & ~a, min(x, y), max(x, y))
            for y, a in enumerate(stars[:16])
            if x != y
        )

    @cache
    def right(x, L, R):
        return 34 + min(
            (L ^ u ^ R ^ v).bit_count() for u in moves[x] for v in [0, *stars[16:]]
        )

    def labels(W):
        L = R = 0
        T = {}
        for j in W:
            if j < 16:
                T[j] = L, R
                L |= stars[j]
            else:
                R |= stars[j]
        return T

    def replay(w):
        A = P
        peak = 0
        for i in w:
            x, y = A[i : i + 2]
            s = 0
            for z in A[:i]:
                s ^= stars[z]

            def choices(j):
                return moves[j] if j < 16 else (0, stars[j])

            h = (
                32
                + 2 * ((x < 16) + (y < 16))
                + min((s ^ u ^ v).bit_count() for u in choices(x) for v in choices(y))
            )
            peak = max(peak, h)
            A = A[:i] + (y, x) + A[i + 2 :]
        return A, peak

    start = labels(P)
    old = past(57, "rightsets")["matrix"]["swaps"]["transpositions"]
    out = []
    for i, j, H, f, e, u, w in old:
        X = list(P)
        X[i], X[j] = X[j], X[i]
        assert e <= H - 4 and u <= H
        if (i, j) == (20, 23):
            H, w = 40, [20, 21, 22, 20, 21, 20, 21]
        final = labels(X)
        assert replay(w) == (tuple(X), H)
        A = []
        for x in range(16):
            L, R = start[x]
            K, Q = final[x]
            if (L, R) == (K, Q):
                continue
            R0, R1 = right(x, L, R), right(x, K, Q)
            a, b = price(x, L), price(x, K)
            if L != K:
                # The last left change can have a different earlier set.
                before = a
                back = b
                fee = max(a, b, R0, R1)
            else:
                before = back = 0
                fee = max(R0, R1)
            A.append([x, before, back, R0, R1, fee])
        low = max([f] + [t[1] for t in A])
        ret = max([low] + [t[2] for t in A])
        bound = max([ret] + [t[-1] for t in A])
        if bound > H:
            raise AssertionError((i, j, H, bound, A))
        out.append([i, j, H, f, low, ret, bound, A])
    tables = [sorted(Counter(t[2] - t[j] for t in out).items()) for j in (3, 4, 5, 6)]
    return {"hist": tables, "rows": out, "orders": P}


def late():
    from ..fiftyfour._writecost import bases, junction
    from ..fiftysix.earlysplit import labels

    row = next(r for r in past(54, "splitduals")["cases"] if r["corners"] == "000")
    ctl = next(r for r in past(56, "earlysplit") if r["corners"] == "000")
    L, G, h = labels(row, 1)
    assert h == 27 and L[1].start == (9, 19)
    B = bases(3)[0]
    slots = junction(3)[0]
    out = {}
    for kind in ("sorted", "fixed"):
        records = ctl["prices"][1][kind]["dated"]
        target, g, plan = records[3]
        assert target == 2645120 and records[5][0] > target

        def penalty(i, r, way, kind=kind, g=g):
            label = L[i]
            z = B[r]
            value = 0
            for j in way:
                a, b = slots[j]
                u = tuple(sorted(z))
                index = slots.index((u.index(z[a]), u.index(z[b])))
                value += int(label.toll[B.index(u), index])
                q = list(z)
                q[a] ^= z[b]
                z = tuple(sorted(q) if kind == "sorted" else q)
            return value + int(label.target[B.index(tuple(sorted(z))), G[g][i]])

        @cache
        def fee(i, path, p=penalty):
            return tuple(p(i, r, path) - p(i, r, ()) for r in L[i].start)

        pref = []
        for i in range(6):
            choices = [()]
            for v in choices:
                if len(v) < 3:
                    for j in range(6):
                        f = fee(i, v + (j,))
                        assert min(f) >= 0
                        if not any(f):
                            choices.append(v + (j,))
            pref.append(choices)
        Q = list(product(*(range(len(t.start)) for t in L)))
        allrows = (1 << len(Q)) - 1
        log = []
        for common in product(*pref):
            if sum(map(len, common)) != 3:
                continue
            groups = {}
            for (i, u), (j, v) in product(product(range(6), repeat=2), repeat=2):
                if i > j:
                    continue
                a, b = (
                    (fee(i, common[i] + (u, v)), None)
                    if i == j
                    else (fee(i, common[i] + (u,)), fee(j, common[j] + (v,)))
                )
                if min(a) > 0 or b and min(b) > 0:
                    continue
                mask = sum(
                    1 << l
                    for l, x in enumerate(Q)
                    if a[x[i]] == 0 and (b is None or b[x[j]] == 0)
                )
                groups.setdefault(mask, [[i, u], [j, v], a, b])
            rows = sorted(groups)

            @cache
            def cover(mask, R=tuple(rows)):
                if not mask:
                    return ()
                b = mask & -mask
                return min(
                    ((q, *cover(mask & ~q)) for q in R if q & b),
                    key=len,
                    default=(0,) * 100,
                )

            answer = cover(allrows)
            if len(answer) > 99:
                answer = ()
            cover.cache_clear()
            sides = []
            for j, T in enumerate(L):
                for l, v in enumerate(T.start):
                    yes = sum(1 << k for k, x in enumerate(Q) if x[j] == l)
                    a = next((m for m in rows if yes & ~m == 0), 0)
                    b = next((m for m in rows if (allrows ^ yes) & ~m == 0), 0)
                    if a and b:
                        sides.append([j, v, a, b])
            log.append([common, answer, sides, [[m, groups[m]] for m in rows]])
        assert min(z[0] for z in records) == target
        allg = [
            sum(
                int(t.target[r, H[i]]) * b
                for i, t in enumerate(L)
                for r, b in zip(t.start, t.weights, strict=True)
            )
            for H in G
        ]
        assert [j for j, t in enumerate(allg) if t == target] == [g]
        out[kind] = [g, plan, [records[t][0] for t in (3, 4, 5)], log, allg]
    return out


def run(times=None, inputs=None):
    return normalized({"pairs": census(), "policies": late()})
