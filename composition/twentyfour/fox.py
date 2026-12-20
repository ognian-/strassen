"""Plane restrictions of the six-mode product measurement."""

from collections import Counter
from itertools import combinations
import json
from math import gcd
from pathlib import Path
from time import perf_counter
from ..campaign23 import ARCHIVE
from ..twentythree import fox as prev
from ..twentythree.fox import image, PRIMES, f


def kernel(rows, p):
    m = len(rows[0])
    mat = [[a % p for a in v] for v in rows]
    pivots = []
    for i in range(m):
        j = len(pivots)
        q = next((k for k in range(j, len(mat)) if mat[k][i]), None)
        if q is None:
            continue
        row = mat[q]
        scale = pow(row[i], -1, p)
        row = [a * scale % p for a in row]
        mat[q], mat[j] = mat[j], row
        for k, r in enumerate(mat):
            if k != j and r[i]:
                mat[k] = [(a - r[i] * b) % p for a, b in zip(r, row)]
        pivots.append(i)
    basis = []
    for j in range(m):
        if j in pivots:
            continue
        h = [int(i == j) for i in range(m)]
        for k, i in enumerate(pivots):
            h[i] = -mat[k][j] % p
        assert all(sum(a * b for a, b in zip(r, h)) % p == 0 for r in rows)
        basis.append(h)
    return pivots, basis


def rank(rows, p):
    # Forward elimination suffices to check a single line.
    piv = {}
    for v in rows:
        t = [x % p for x in v]
        for j in range(len(t)):
            if not t[j]:
                continue
            if j not in piv:
                g = pow(t[j], -1, p)
                piv[j] = [a * g % p for a in t]
                break
            u = piv[j]
            a = t[j]
            for k in range(j + 1, len(t)):
                t[k] = (t[k] - u[k] * a) % p
    return len(piv)


def parameters():
    chains = json.loads((ARCHIVE / "fox.json").read_text())["tube"]["chains"]
    for chain, name in zip(chains, ["fox_path.txt", "fox_opposite.txt"]):
        values = chain["intervals"]
        indices = Counter(
            min(range(len(values)), key=lambda i: values[i][d]) for d in (2, 3)
        )
        pts = [
            list(map(int, r.split()))
            for r in Path(prev.x.__file__).with_name(name).read_text().splitlines()
        ]
        steps = [(p, q) for p, q in zip(pts, pts[1:]) if len(p) > 25]
        for i, k in indices.items():
            left, right = steps[i]
            assert values[i][:2] == [left[0], right[0]]
            third = prev.f.clock_rows(6)[2][16]
            assert prev.certify(left, right, chain["sign"], third) == values[i]
            u = []
            for h in (1, 13, 7):
                t = left[h : h + 6]
                u.append([a // gcd(*t) for a in t])
            yield chain["sign"], values[i], k, u


def full_plane(u, p):
    ext = []
    for i in range(6):
        w = [int(j == i) for j in range(6)]
        if rank(u + ext + [w], p) > 3 + len(ext):
            ext.append(w)
    if len(ext) < 3:
        return {}
    index = [(i, j) for i in range(3) for j in range(i, 6)]
    basis = u + ext
    mat = [
        list(
            map(
                lambda row: sum(a * b for a, b in zip(basis[j], row)),
                zip(*image(basis[i])),
            )
        )
        for i, j in index
    ]
    piv, h = kernel(list(zip(*mat)), p)
    if len(h) != 2:
        return {}

    # Form the pencil of cross blocks, and its normal given by a pair of columns.
    def add(a, b):
        return [(x + y) % p for x, y in zip(a, b, strict=True)]

    def mul(a, b):
        q = [0] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                q[i + j] = (q[i + j] + x * y) % p
        return q

    def sub(a, b):
        return [(x - y) % p for x, y in zip(a, b, strict=True)]

    def cross(a, b):
        return [
            sub(mul(a[i], b[j]), mul(a[j], b[i])) for i, j in [(1, 2), (2, 0), (0, 1)]
        ]

    coeff = dict(zip(index, zip(*h)))
    columns = [[coeff[i, j] for i in range(3)] for j in range(3, 6)]
    a, b, c = columns
    normal = cross(a, b)
    cubic = [0] * 4
    for i in range(3):
        cubic = add(cubic, mul(c[i], normal[i]))
    quintic = [0] * 6
    for i, j in index:
        if j < 3:
            quintic = add(quintic, mul(coeff[i, j], mul(normal[i], normal[j])))
    syl = [
        [0] * i + t + [0] * (8 - i - len(t))
        for t in (cubic, quintic)
        for i in range(9 - len(t))
    ]
    assert len(syl) == 8
    return dict(
        ext=ext, pivots=piv, pencil=h, cubic=cubic, quintic=quintic, rank=rank(syl, p)
    )


def lines(p):
    for a in range(p):
        for b in range(p):
            yield [1, 0, a], [0, 1, b]
        yield [1, a, 0], [0, 0, 1]
    yield [0, 1, 0], [0, 0, 1]


def inspect(sign, point, count, plane):
    images = [image(u) for u in plane]
    tally = []
    witness = None
    drops = []
    for p in PRIMES:
        tested = failed = 0

        def combine(a):
            return [
                [sum(x * y for x, y in zip(a, col)) % p for col in zip(*parts)]
                for parts in zip(*images)
            ]

        def lift(a):
            return [sum(x * y for x, y in zip(a, col)) for col in zip(*plane)]

        for u, v in lines(p):
            tested += 1
            r = rank(combine(u) + combine(v), p)
            if r == 11:
                continue
            assert r < 11
            failed += 1
            mat = image(lift(u)) + image(lift(v))
            exact = rank(mat, 10007)
            if exact < 11:
                exact = f.rank(mat)
            drops.append([p, u, v, r, exact])
        cert = full_plane(plane, p)
        if cert.get("rank") == 8 and not witness:
            witness = dict(p=p, **cert)
        assert tested == p * p + p + 1
        tally.append([p, tested, failed, cert.get("rank")])
    assert f.rank(plane) == 3
    return dict(
        sign=sign,
        point=point,
        selected=count,
        plane=plane,
        tally=tally,
        drops=drops,
        witness=witness,
        same=[f.rank(g) for g in images],
        intersect=[f.rank(images[i] + images[j]) for i, j in combinations(range(3), 2)],
    )


def run(times, inputs):
    result = []
    for param in parameters():
        start = perf_counter()
        result.append(inspect(*param))
        times[str(param[1][0])] = perf_counter() - start
    return dict(planes=result, seven=prev.old.seven())
