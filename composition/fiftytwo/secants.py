"""Common secants of the six-address Walsh patterns after normalizing a singleton."""

from collections import Counter
from functools import cache
from itertools import combinations, product
from math import gcd

from ..fifty.wires import reduce_rows


def wedge(n, k, *vs):
    # Rows for p wedge the supplied vectors.
    p = list(combinations(range(n), k))
    B = [[int(i == j) for j in range(len(p))] for i in range(len(p))]
    for v in vs:
        new = list(combinations(range(n), k + 1))
        C = dict(zip(p, B))
        B = [
            [
                sum(
                    (-1) ** i * v[j] * C[a[:i] + a[i + 1 :]][r] for i, j in enumerate(a)
                )
                for r in range(len(B[0]))
            ]
            for a in new
        ]
        p = new
        k += 1
    return reduce_rows(B)


def normalized(t):
    if not any(t):
        return t
    g = gcd(*t) * (1 if next(x for x in t if x) > 0 else -1)
    return tuple(x // g for x in t)


def append(basis, rows):
    z = dict(basis)
    for r in rows:
        while any(r):
            j = next(j for j, x in enumerate(r) if x)
            if j not in z:
                z[j] = normalized(r)
                break
            u = z[j]
            r = tuple(a * u[j] - b * r[j] for a, b in zip(r, u))
    return z


def kernel(z, m):
    V = []
    for j in set(range(m)) - set(z):
        u = [int(i == j) for i in range(m)]
        for i, v in sorted(z.items(), reverse=True):
            c = -sum(a * b for a, b in zip(u, v))
            if c:
                u = [x * v[i] for x in u]
                u[i] = c
        V.append(normalized(u))
    return V


def patterns(w):
    return [
        b
        for b in product((0, 1), repeat=5)
        if (
            not sum(b[:3]) % 2 and not sum(b[2:]) % 2
            if w == 444
            else not sum(b[:w]) % 2
        )
    ]


def audit(w, observed, inspect=None):
    base = patterns(w)
    samples = base[1:] if observed else [(1, *b) for b in base]
    n = len(samples[0])
    k = n - 3
    keys = list(combinations(range(n), k))
    size = len(keys)
    unit = [tuple(int(i == j) for i in range(n)) for j in range(n)]
    # The kernel plane on the homogeneous-zero slice must use each address.
    uses = [
        [i for i, x in enumerate(keys) if j in x and (observed or 0 in x)]
        for j in range(int(not observed), n)
    ]
    forbid = list(unit[int(not observed) :]) + list(samples)
    target = tuple([1] * n if observed else [2, 1, 1, 1, 1, 1])
    forbid += [target]
    invalid = [wedge(n, k, z) for z in forbid]

    @cache
    def tests(i, j):
        return wedge(n, k, samples[i], samples[j])

    @cache
    def delta(i, j):
        return wedge(n, k, tuple(a - b for a, b in zip(samples[i], samples[j])))

    seen = Counter()
    left = set()

    @cache
    def rejected(V):
        if any(not any(v[i] for v in V for i in supp) for supp in uses):
            return "unused"
        # Specialize if every kernel vector forces the same incidence.
        for rows in invalid:
            if all(not sum(a * b for a, b in zip(v, r)) for v in V for r in rows):
                return "point"

    def visit(ids, groups, rows, omit):
        if not ids:
            if len(omit) == 3:
                rows = append(rows, wedge(n, k, *(samples[i] for i in omit)))
            if len(rows) == size:
                seen["terminal"] += 1
                return
            V = tuple(kernel(rows, size))
            reason = rejected(V)
            if reason:
                seen[reason] += 1
                return
            if any(
                all(
                    not sum(a * b for a, b in zip(v, r)) for v in V for r in delta(i, j)
                )
                for i, j in groups
            ):
                seen["same"] += 1
                return
            if len(V) == 1:
                reason = conic(V[0], n, k)
                if reason:
                    seen[reason] += 1
                    return
            seen["open" + str(len(V))] += 1
            if inspect is not None:
                inspect(V, groups)
            left.add(V)
            return
        i = ids[0]
        if observed and len(omit) < 3:
            visit(ids[1:], groups, rows, omit + (i,))
        if w == 444:
            for j, h in combinations(ids[1:], 2):
                b = append(append(rows, tests(i, j)), tests(i, h))
                if len(b) == size:
                    seen["rank"] += 1
                else:
                    visit(
                        tuple(u for u in ids if u not in (i, j, h)),
                        groups + ((i, j), (i, h), (j, h)),
                        b,
                        omit,
                    )
        for j in ids[1:]:
            b = append(rows, tests(i, j))
            if len(b) == size:
                seen["rank"] += 1
                continue
            if len(b) >= size - 2:
                V = tuple(kernel(b, size))
                reason = rejected(V)
                if reason:
                    seen[reason] += 1
                    continue
                if any(
                    all(
                        not sum(a * b for a, b in zip(v, r))
                        for v in V
                        for r in delta(a, d)
                    )
                    for a, d in groups + ((i, j),)
                ):
                    seen["same"] += 1
                    continue
            visit(tuple(u for u in ids if u not in (i, j)), groups + ((i, j),), b, omit)

    visit(tuple(range(len(samples))), (), {}, ())
    return [w, observed, dict(seen), len(left), sorted(left)[:10]]


@cache
def conic(v, n, k):
    # The kernel plane is recovered from p wedge x = 0.
    I = list(combinations(range(n), k))
    B = [
        [
            (-1) ** t.index(i) * v[I.index(tuple(j for j in t if j != i))]
            if i in t
            else 0
            for i in range(n)
        ]
        for t in combinations(range(n), k + 1)
    ]
    A = reduce_rows(B)
    if len(A) != 3:
        return "exterior"

    def ver(t):
        a, b, c = t
        return (a * a, b * b, c * c, a * b, b * c, a * c)

    columns = [ver(t) for j, t in enumerate(zip(*A)) if n == 5 or j]
    goal = ver([sum(row) + (row[0] if n == 6 else 0) for row in A])
    if len(reduce_rows(columns)) == len(reduce_rows([*columns, goal])):
        return "determinant"


def run(times, inputs):
    result = []
    for observed in (True, False):
        for w in (3, 4, 5) if observed else (3, 4, 5, 444):
            pending = []
            record = audit(
                w, observed, lambda _, groups, pending=pending: pending.append(groups)
            )
            if observed:
                assert record[3] == 0 and not pending
            record.append(pending)
            result.append(record)
    return result
