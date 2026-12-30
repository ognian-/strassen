"""Two dates of seam uncertainty and return to installed digit faces."""

from fractions import Fraction as Q
from functools import cache, reduce
from itertools import combinations
from operator import or_

from ..fiftyfive.rayjoins import fit
from ..fiftysix.raystrip import strip
from ..fortyseven.common import past


def kernel(F):
    return tuple(sorted(x for x in set(F) if not any(x != y and x & y == y for y in F)))


@cache
def side(F, i):
    b = 1 << i
    return tuple(x for x in F if not x & b), kernel([x & ~b for x in F])


def axes(m):
    while m:
        yield (m & -m).bit_length() - 1
        m &= m - 1


def support(F):
    return reduce(or_, F, 0)


@cache
def individual(F):
    if not support(F):
        return 0, 0
    costs = [
        (1024 + sum(individual(C)[0] for C in side(F, i)) // 2, i)
        for i in axes(support(F))
    ]
    v = min(costs)[0]
    return v, sum(1 << i for w, i in costs if w == v)


@cache
def good(C, d):
    if not d or len(C) <= 1 or not any(map(support, C)):
        return True
    b = 1023
    for F in C:
        b &= individual(F)[1]
    return any(
        all(good(tuple(sorted({side(F, i)[x] for F in C})), d - 1) for x in (0, 1))
        for i in axes(b)
    )


def cover(L, d):
    opts = [[] for _ in L]

    def more(m, start):
        for i in range(start, len(L)):
            u = m | 1 << i
            if good(tuple(L[j] for j in axes(u)), d):
                for j in axes(u):
                    opts[j].append(u)
                more(u, i + 1)

    more(0, 0)

    @cache
    def solve(m):
        if not m:
            return ()
        i = next(axes(m))
        return min(
            ((v, *solve(m ^ v)) for v in opts[i] if v & m == v),
            key=lambda q: (len(q), q),
        )

    return solve((1 << len(L)) - 1)


def family(points, p):
    failures = []
    for a in range(5):
        group = [j for j, row in enumerate(points) if row[3] % 5 == a]
        for s in range(2, len(group) + 1):
            for U in combinations(group, s):
                m = sum(1 << i for i in U)
                if any(m & b == b for b in failures):
                    continue
                if not fit([points[i][3] for i in U], [points[i][4] for i in U], p)[0]:
                    failures.append(m)
    return tuple(sorted(failures))


def degree(F):
    a = {}
    for b in F:
        for i, v in list(a.items()):
            a[i | b] = a.get(i | b, 0) - v
        a[b] = a.get(b, 0) + 1
    return max([i.bit_count() for i, x in a.items() if x] + [0])


def price(L):
    # Fair unknown cuts. Reveal after the first or second binary reply.
    def one(C, d):
        v = sum(individual(F)[0] for F in C)
        if not d or not v:
            return v, -1
        return min(
            (
                1024 * len(C)
                + sum(one(tuple(side(F, i)[x] for F in C), d - 1)[0] for x in (0, 1))
                // 2,
                i,
            )
            for i in axes(reduce(or_, map(support, C)))
        )

    return [[str(Q(v, 1024 * len(L))), i] for v, i in [one(L, d) for d in range(3)]]


def run():
    old = past(57, "northgame")["games"]["1"]["rows"]
    data = []
    for p in (1, 2, 3, 4):
        rows = []
        A = []
        for row in old:
            P = strip(row["cuts"])
            F = family(P, p)
            assert all(not x & 64 for x in F)
            if p == 4:
                assert set(row["triggers"]) == set(F)
            A.append(F)
            v, b = individual(F)
            if p == 4:
                assert Q(v, 1024) == Q(row["price"][1])
            rows.append([row["cuts"], F, degree(F), support(F).bit_count(), v, b])
        L = sorted(set(A))
        data.append(
            {
                "rows": rows,
                "classes": [L.index(F) for F in A],
                "menus": [cover(L, d) for d in (1, 2, 3, 10)],
                "uniform": price(A),
            }
        )
    return data


def edit(data):
    src = past(56, "jointread")["tests"][:2]
    pair = past(57, "jointnorth")["readers"][0]
    assert pair[:3] == [189, 190, 1024]
    paths = past(56, "returnface")["path"]
    out = []
    for cuts, F, *_ in data[-1]["rows"]:
        points = strip(cuts)
        for t in F:
            if t.bit_count() != 4 or t < 32 or not t & 31:
                continue
            bits = list(axes(t))
            activations = [
                [src[i // 5]["slot"], src[i // 5]["patches"][i % 5]] for i in bits
            ]
            raw = []
            for v in range(16):
                J = [bits[j] for j in axes(v)]
                raw.append(
                    int(
                        not fit(
                            [points[i][3] for i in J], [points[i][4] for i in J], 4
                        )[0]
                    )
                )
            assert raw == [0] * 15 + [1]
            n = sum(i < 5 for i in bits)
            out.append([cuts, t, bits, activations, str(1 + Q(1, 2 ** max(n, 4 - n)))])
    assert out
    corrections = []
    for x in paths:
        if x["k"] != 4:
            continue
        y = x["raw"]["values"]
        terms = x["raw"]["lower"]
        assert [
            u ^ (sum(v & m == m for m in terms) & 1) for v, u in enumerate(y)
        ] == raw
        # The signed branch on the next three bits is evaluated only
        # on the enable=1 face.
        assert raw[8:] == [0] * 7 + [1]
        corrections.append(
            [x["normalized"], x["extra"], x["width"], x["axes"], x["bit"], terms]
        )
    return {"sources": out, "receiver": corrections}


def nested(A):
    L = sorted({r[1] for r in A["rows"]})
    first, second, third, _ = A["menus"]

    def units(S):
        return tuple(L[j] for j in axes(S))

    def common(S):
        v = 1023
        if not any(map(support, S)):
            return [-1]
        for x in S:
            v &= individual(x)[1]
        return list(axes(v))

    def act(Y, i, k):
        return Y if i < 0 else tuple(side(x, i)[k] for x in Y)

    @cache
    def partitions(S, n, d):
        if not n:
            return [()] if not S else []
        if n > S.bit_count():
            return []
        if n == 1:
            return [(S,)] if good(units(S), d) else []
        m = S
        ans = []
        while m:
            if m & (S & -S) and good(units(m), d):
                ans.extend((m, *r) for r in partitions(S ^ m, n - 1, d))
            m = (m - 1) & S
        return ans

    @cache
    def compatible(B, J, i, x):
        D = act(units(B), i, x)
        for j in common(D):
            if all(
                good(act(act(units(T), i, x), j, y), 1) for y in range(2) for T in J
            ):
                return j
        return None

    @cache
    def options(B, i):
        for h in range(1, B.bit_count() + 1):
            for J in partitions(B, h, 3):
                w = [compatible(B, J, i, x) for x in (0, 1)]
                if None not in w:
                    return h, J, w
        return None

    @cache
    def split(S, m):
        best = None
        for B in partitions(S, m, 2):
            for i in common(units(S)):
                Z = [options(t, i) for t in B]
                if None in Z:
                    continue
                ans = [sum(q[0] for q in Z), i, B, Z]
                if best is None or ans[0] < best[0]:
                    best = ans
        return best

    @cache
    def solve(S, a, b):
        if not a:
            return [0, []] if S == b == 0 else None
        best = None
        for F in partitions(S, a, 1):
            t = F[0]
            for m in range(1, b - a + 2):
                k = split(t, m)
                if k is None:
                    continue
                rest = solve(S ^ t, a - 1, b - m)
                if rest is None:
                    continue
                q = [k[0] + rest[0], [[t, k], *rest[1]]]
                if best is None or q[0] < best[0]:
                    best = q
                if a == len(first) and best[0] == len(third):
                    return best
        return best

    return solve((1 << len(L)) - 1, len(first), len(second))
