"""Cubic cores of arbitrary-length signed addition diagrams."""

from itertools import combinations, combinations_with_replacement
from math import comb
from subprocess import PIPE, Popen
from tempfile import TemporaryDirectory, TemporaryFile

from sympy import Matrix

from ..fortyseven.common import get
from .closing import compile_solver

REQUIRES = ("chains",)


def skeletons(b):
    n = 2 * b - 2
    assert n >= 2
    remaining = [3] * n
    edges = []

    def visit(i, k):
        if i == n:
            yield tuple(edges)
            return
        if i >= k:
            return
        d = remaining[i]
        choices = [j for j in range(i + 1, k) if remaining[j]]
        for old in range(d + 1):
            for existing in combinations_with_replacement(choices, old):
                if any(existing.count(j) > remaining[j] for j in existing):
                    continue
                new = d - old
                # Multiplicities of the newly discovered neighbours,
                # in nonincreasing order. A vertex receiving three edges
                # can only occur in the initial dipole.
                for part in (
                    ((3,), (2, 1), (1, 1, 1))
                    if new == 3
                    else ((2,), (1, 1))
                    if new == 2
                    else ((1,),)
                    if new
                    else ((),)
                ):
                    if k + len(part) > n:
                        continue
                    target = existing + tuple(
                        k + j for j, r in enumerate(part) for _ in range(r)
                    )
                    for v in target:
                        remaining[v] -= 1
                        edges.append((i, v))
                    yield from visit(i + 1, k + len(part))
                    for v in target:
                        remaining[v] += 1
                        edges.pop()

    yield from visit(0, 1)


def bridgeless(n, E):
    # For each edge test connectivity after its removal.
    for h in range(len(E)):
        seen = 1
        while True:
            prior = seen
            for k, (a, b) in enumerate(E):
                if k != h and (seen >> a & 1 or seen >> b & 1):
                    seen |= (1 << a) | (1 << b)
            if seen == prior:
                break
        if seen + 1 != 1 << n:
            return False
    return True


def colourings(b):
    for V in combinations(range(1, 2 * b - 2), b - 2):
        yield 1 + sum(1 << j for j in V)


def matrix(E, rows, keys=0):
    n = 2 * len(E) // 3
    r = {j: i for i, j in enumerate(j for j in range(n) if rows >> j & 1)}
    c = {j: i for i, j in enumerate(j for j in range(n) if not rows >> j & 1)}
    arcs = []
    for j, (a, b) in enumerate(E):
        value = -1 if keys >> j & 1 else 1
        if a in r and b in r:
            arcs.extend([(r[a], len(c), value), (r[b], len(c), 1)])
            c[n + j] = len(c)
        elif a in c and b in c:
            arcs.extend([(len(r), c[a], value), (len(r), c[b], 1)])
            r[n + j] = len(r)
        elif a in r:
            arcs.append((r[a], c[b], value))
        else:
            arcs.append((r[b], c[a], value))
    assert len(c) == len(r)
    A = [[0] * len(c) for i in r]
    for i, j, v in arcs:
        A[i][j] += v
    return A


def direct(p, A):
    # A nonzero column of the adjugate modulo p. A square determinant
    # of magnitude p has at least one cofactor that survives.
    for i in range(A.rows):
        v = A.inv(method="DM")[:, i] * p
        assert all(x.is_Integer for x in v)
        w = [int(a) % p for a in v]
        if any(w):
            assert all(int(x) % p == 0 for x in A * Matrix(w))
            return w
    raise AssertionError("all cofactors vanished")


def parse(b, lines):
    records = []
    odd = []
    total = 0
    for line in lines.splitlines():
        tag, *row = line.split()
        w = list(map(int, row))
        if tag == "cores":
            m, h = w
            assert h == m * comb(2 * b - 3, b - 2)
        elif tag == "odd":
            odd.append(w)
        else:
            assert tag == "det"
            d, n, C, S, k, *flat = w
            E = list(zip(flat[::2], flat[1::2], strict=True))
            assert len(E) == 3 * (b - 1) and C.bit_count() == b - 1
            assert bridgeless(2 * b - 2, E)
            A = Matrix(matrix(E, C, S))
            assert abs(A.det(method="domain-ge")) == d and (k - d) % 2 == 0 and k >= d
            assert not d % 2 or d <= 1 + (1 << (b - 1))
            records.append([d, n, C, S, k, flat])
            total += n
    assert total == h << b
    return {
        "cycles": b,
        "cores": m,
        "expansions": h,
        "signings": total,
        "odd": odd,
        "witnesses": records,
    }


def data(b, solver):
    with TemporaryFile(mode="w+t") as out:
        with Popen([solver, str(b)], text=True, stdin=PIPE, stdout=out) as job:
            for E in skeletons(b):
                if b > 6 or bridgeless(2 * b - 2, E):
                    job.stdin.write(" ".join(str(x) for e in E for x in e) + "\n")
        assert not job.returncode
        out.seek(0)
        return out.read()


def certify(rows, chains):
    sizes = {}
    all_d = {0: {1}, 1: {1, 2}}
    for b in range(2, len(rows) + 2):
        all_d[b] = set(all_d[b - 1])
        for d, _, C, S, k, f in rows[b - 2]["witnesses"]:
            if not d:
                continue
            all_d[b].add(d)
            if d in sizes or d < 3 or any(not d % i for i in range(2, d)):
                continue
            E = list(zip(f[::2], f[1::2], strict=True))
            A = Matrix(matrix(E, C, S))
            sizes[d] = [b, direct(d, A)]
        for j in range(1, b):
            all_d[b].update(a * c for a in all_d[j] for c in all_d[b - j])
        if b >= 6:
            for p in (v for v in sizes if v > 3 * 2 ** (b - 3) + 1):
                assert p in [2 ** (b - 1) + u for u in (-1, 1)]
    costs = []
    for group in zip(*(z["values"] for z in chains), strict=True):
        p = group[0][0]
        if p < 5:
            continue
        prices = [len(w) - 1 if w else None for q, w, first in group]
        d = sizes.get(p)
        if d:
            assert d[0] >= 1 + (p - 2).bit_length()
            assert d[0] <= (prices[1] or 10)
        costs.append([p, *(d or [None, []]), *prices])
    return {"levels": rows, "all": [sorted(all_d[b]) for b in all_d], "atoms": costs}


def run(times, inputs):
    with TemporaryDirectory() as d:
        solver = compile_solver(d, "_colours")
        rows = [parse(b, data(b, solver)) for b in range(2, 9)]
    return certify(rows, get("chains", inputs))
