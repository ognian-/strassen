"""One, two and three units of delay including singleton chart cuts."""

from collections import Counter, defaultdict
from itertools import combinations, product

from ..sixtyone.horizons_prices import code
from ._write import emit

T = (3, 5, 6)
S3 = (
    119,
    187,
    221,
    238,
    287,
    497,
    559,
    754,
    1103,
    1268,
    1799,
    1904,
    828,
    963,
    972,
    1641,
    1686,
    1689,
    1370,
    1445,
    1450,
)


def words(prefix, suffix):
    return [
        int("".join(str((v[i // 4] >> (i % 4)) & 1) for v in prefix + suffix), 2)
        for i in range(12)
    ]


def check(rows, d, h, s):
    assert max(rows) < 1 << ((3 * d + 1) // 2 + h + s)
    return all(
        ((rows[i] ^ rows[j]) >> (s if i // 4 != j // 4 else 0)).bit_count() >= d
        for i, j in combinations(range(12), 2)
    )


def singly():
    types = {}
    triples = list(product(range(4), repeat=3))
    for u in product(range(16), repeat=3):
        if u[0] & 1 or sum(x.bit_count() for x in u) != 6:
            continue
        mask = sum(
            1 << j
            for j, s in enumerate(triples)
            if len({x >> i & 1 for x, i in zip(u, s, strict=True)}) == 1
        )
        if mask:
            assert mask not in types
            types[mask] = u
    pool = defaultdict(list)
    for mask in types:
        for j in range(64):
            if mask >> j & 1:
                pool[j].append(mask)

    def trial(prefix, m):
        add = []
        tails = []
        for i in range(3):
            singles = Counter()
            e = [0] * 4
            b = [0] * 3
            for col in prefix:
                a = col[i]
                z = col[(i + 1) % 3]
                t = a.bit_count()
                if t == 2:
                    b[T.index(a if a < 8 else a ^ 15)] += 1
                if t in (1, 3):
                    singles[a if t == 1 else 15 ^ a] += 1
                for y in range(4):
                    e[y] += (4 - 2 * z.bit_count()) * (a >> y & 1)
            if len({singles[1 << w] for w in range(4)}) > 1:
                return
            f = [sum(v * (-1) ** (z >> j & 1) for j, v in enumerate(e)) for z in T]
            if any(x % 8 for x in f):
                return
            p = singles[1]
            for t, x in enumerate(f):
                # Variable in one group, zero and full in the others.
                # 4 [chart cut] has signed Walsh coefficient two.
                unit = [0] * 3
                unit[(i + 2) % 3] = 15
                unit[i] = T[t] if x > 0 else 15 ^ T[t]
                add.extend([unit] * (abs(x) // 8))
                b[t] += abs(x) // 8
            if max(b) + p > m:
                return
            deficit = m + 3 - 3 * p - sum(b)
            if deficit < 0 or deficit % 2:
                return
            for j in range(deficit // 2):
                k = next((v for v in range(3) if b[v] + 2 + p <= m), None)
                if k is None:
                    return
                b[k] += 2
                for label in (T[k], T[k] ^ 15):
                    unit = [0] * 3
                    unit[(i + 2) % 3] = 15
                    unit[i] = label
                    add.append(unit)
            tails.append([v for j, v in enumerate(T) for _ in range(m - p - b[j])])
        suffix = list(zip(*tails, strict=True))
        assert len(prefix + add) == 3 * m + 1 and len(suffix) == 2 * m - 3
        q = words(prefix + add, suffix)
        assert check(q, 2 * m, 1, len(suffix))
        return q

    def dfs(mask, path, valid):
        if not mask:
            yield path
            return
        j = (mask & -mask).bit_length() - 1
        for z in pool[j]:
            if z & mask == z and z.bit_count() in valid:
                yield from dfs(mask ^ z, path + [types[z]], valid)

    rows = []
    win = {}
    for k, valid in [(12, (4, 12, 16)), (16, (4, 16)), (4, (4,))]:
        root = next(t for t in types if t.bit_count() == k)
        full = list(dfs(((1 << 64) - 1) ^ root, [types[root]], valid))
        counts = []
        for m in (3, 4, 6, 8):
            passed = [q for p in full if (q := trial(p, m))]
            if passed:
                win.setdefault(m, passed[0])
            counts.append(len(passed))
        rows.append([k, len(full), counts])
    return {"cover": rows, "win": win}


def plain(d, h, s):
    # Residual cells after the (6,2,0) and (4,0,4) reductions.
    m = d // 2
    P = []
    B = [[0] * 3 for _ in range(3)]

    def cut(i, t):
        u = [0] * 3
        u[i] = t
        u[(i + 2) % 3] = 15
        P.append(u)

    for j in range(h):
        for r in range(4):
            q = []
            for i in range(3):
                if (d, h) == (5, 1) and not i:
                    t = T[r // 2]
                    q.append(t ^ (15 * (r % 2)))
                    B[i][r // 2] += 1
                else:
                    t = T[j]
                    x = (
                        (i & r).bit_count() % 2
                        if (d, h) != (5, 1)
                        else int(i == 2 and r >= 2)
                    )
                    q.append(t ^ (15 * x))
                    B[i][j] += 1
            P.append(q)
    a = m - h
    if not d % 2:
        varying = [a - a % 2] * 3
        fixed = 3 * (a % 2)
    elif a % 2:
        varying = [a, a + 1, a + 1]
        fixed = 0
    else:
        varying = [a] * 3
        fixed = 2
    for i in range(fixed):
        P.append([15 * int(j == i) for j in range(3)])
    tails = []
    for i, k in enumerate(varying):
        C = [m, m + (d % 2), m + (d % 2)]
        if (d, h) == (5, 1):
            C = [3, 2, 3] if i == 0 else [4, 2, 3]
        elif d == 10 and h == 3:
            C = [6, 5, 5]
        elif d % 2 and h:
            C = C[::-1]
        for j in range((k + 1) // 2):
            r = min(2, k - 2 * j)
            v = next(x for x in range(3) if C[x] - B[i][x] >= r)
            B[i][v] += r
            cut(i, T[v])
            if r == 2:
                cut(i, T[v] ^ 15)
        tail = [v for j, v in enumerate(T) for _ in range(C[j] - B[i][j])]
        assert len(tail) <= s, (d, h, s, B, C)
        tails.append(tail + [0] * (s - len(tail)))
    return words(P, list(zip(*tails, strict=True)))


def assemble(d, h, d16):
    m = d // 2
    raw = d + d % 2 - 3 * h
    if raw <= 0:
        q = code(12, d)
        assert max(q) < 1 << ((3 * d + 1) // 2 + h)
        return 0, q

    if d == 3 and h == 1:
        return 2, [0, 225, 98, 131, 28, 47, 53, 58, 204, 215, 217, 254]
    if d == 8 and h == 2:
        return 2, plain(8, 2, 2)
    if h == 3 and d in (10, 12, 14):
        if d == 12:
            q = words(
                [[v >> (4 * i) & 15 for i in range(3)] for v in S3],
                [[t] * 3 for t in T],
            )
            return 3, q
        return (2, plain(10, 3, 2)) if d == 10 else (5, plain(14, 3, 5))
    if h >= 2:
        if not d % 2 and h == 2 and raw % 4 == 2:
            return attach4(d, 8, 2, 2, plain(8, 2, 2))
        if not d % 2 and h == 3 and raw % 4 == 1:
            return attach4(d, 14, 3, 5, plain(14, 3, 5))
        s, q = assemble(d - 6, h - 2, d16)
        n = (3 * d + 1) // 2 + h - 11 + s
        return s, [x | (y << n) for x, y in zip(q, code(12, 6), strict=True)]
    if h == 1 and not d % 2 and m % 2 == 0 and m >= 8:
        return attach4(d, 16, 1, 13, d16)
    s = raw + int((not d % 2 and h == 0 and m % 2) or (h == 1 and d in (6, 8, 12)))
    return s, plain(d, h, s)


def attach4(d, d0, h, s, q):
    for t in range(d0, d, 4):
        q = [
            (x << 4) | (y & 15) | ((y >> 4) << ((3 * t + 1) // 2 + h + s + 4))
            for x, y in zip(q, plain(4, 0, 4), strict=True)
        ]
        s += 4
    return s, q


def run():
    data = singly()
    tests = []
    for d in range(7, 33):
        for h in range((d + d % 2 + 2) // 3 + 1):
            s, q = assemble(d, h, data["win"][8])
            assert len(q) == 12 and check(q, d, h, s), (d, h, s, q)
            tests.append([d, h, s, q])
    return {"one": data, "tests": tests}


if __name__ == "__main__":
    emit(run)
