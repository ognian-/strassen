"""Triple projections on three scalar pairs. Perfect matchings and saturation."""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import sympy as sp

from .moments import signs, types


def mult(x, y):
    return tuple(a * b for a, b in zip(x, y))


@cache
def group(r):
    A = tuple(dict.fromkeys(signs(r)))
    G = set()
    for p in permutations(range(6)):
        if any(p[i] // 2 != p[i + 1] // 2 for i in (0, 2, 4)):
            continue
        T = [tuple(x[j] * x[p[0]] for j in p) for x in A]
        if all(v in A for v in T):
            for y in A:
                G.add(tuple(A.index(mult(x, y)) for x in T))
    return sorted(G)


def run_orbits():
    jobs = types("222")
    inputs = []
    for r in jobs:
        G = group(r)
        inputs.append(f"{len(G[0])} {len(G)}")
        inputs.extend(" ".join(map(str, g)) for g in G)
    with TemporaryDirectory() as d:
        exe = Path(d) / "orbits"
        check_output(
            ["g++", "-std=c++20", "-O3", Path(__file__).with_suffix(".cpp"), "-o", exe]
        )
        lines = check_output([exe], input="\n".join(inputs), text=True)
    data = []
    n = 0
    for s in lines.splitlines():
        chars, *items = s.split()
        if chars == "+":
            data.append(tuple(map(int, items)))
        else:
            yield jobs[n], data, list(map(int, items))
            n += 1
            data = []
    assert n == len(jobs)


Z = sp.symbols("Z")
w = (sp.Integer(1), *sp.symbols("b c d e f"))
mon = [a * b for a, b in combinations_with_replacement(w, 2)]


def check(r, K, uv):
    _, j, *rows = map(int, uv.split())
    assert len(rows) == 21 * j
    E = [
        sum(q * v for q, v in zip(rows[t : t + 21], mon))
        for t in range(0, len(rows), 21)
    ]
    G = sp.groebner(E, *w[1:], domain=sp.QQ)
    if G.contains(sp.Integer(1)):
        return "void"
    for v in w[1:]:
        n = G.reduce(v)[1]
        if n == 0:
            return "unit"
        if n.is_number:
            continue
        polys = [p.as_expr() for p in G.polys]
        G = sp.groebner(polys + [n * Z - 1], Z, *w[1:], domain=sp.QQ)
        if G.contains(sp.Integer(1)):
            return "sat"
        G = sp.groebner(
            [p.as_expr() for p in G.polys if not p.as_expr().has(Z)],
            *w[1:],
            domain=sp.QQ,
        )
    A = signs(r)

    def ev(x, i):
        return sum(a * b for a, b in zip(w[2 * i : 2 * i + 2], x[2 * i : 2 * i + 2]))

    for k in K:
        v = A[k // 16]
        u = A[k % 16]
        if all(
            G.reduce(sp.expand(ev(v, i) * ev(u, j) - ev(v, j) * ev(u, i)))[1] == 0
            for i, j in [(0, 1), (0, 2), (1, 2)]
        ):
            return "coincident"
    b, c, d, e, f = w[1:]
    if len(r) == 1:
        P = G.polys[-1].as_expr()
        assert P.free_symbols == {f} and not sp.ground_roots(P, f)
        return ["noRoot", str(P)]
    assert r == (15, 51, 60)
    assert G.contains((e + f) * ((e - 1) ** 2 + (e - 1) * (f - 1) + (f - 1) ** 2))
    for J in [[e + f], [e - 1, f - 1]]:
        H = sp.groebner([p.as_expr() for p in G.polys] + J, *w[1:], domain=sp.QQ)
        assert H.contains(b * b - 1) and H.contains(c * c - d * d)
    return "balanced"


def lift(rows):
    parts = []
    for r, vs, _ in rows:
        parts.append(str(len(vs)))
        parts.extend(" ".join(map(str, v)) for v in signs(r))
        parts.extend(" ".join(map(str, v)) for v in vs)
    with TemporaryDirectory() as d:
        exe = Path(d) / "pairs"
        check_output(
            [
                "g++",
                "-std=gnu++20",
                "-O3",
                "-fsanitize=signed-integer-overflow",
                "-fno-sanitize-recover=all",
                Path(__file__).with_name("_pairlift.cpp"),
                "-o",
                exe,
            ]
        )
        lines = check_output([exe], input="\n".join(parts), text=True)
    records = iter(lines.splitlines())
    for r, vs, info in rows:
        count = Counter()
        tests = []
        for v in vs:
            uv = next(records)
            count[uv[0]] += 1
            if uv[0] != "0":
                continue
            if len(r) == 1 or r == (15, 51, 60):
                tests.append([v, check(r, v, uv)])
            else:
                tests.append([v, "open"])
        yield [r, info, len(vs), count, tests]
    assert next(records, None) is None


def example():
    r = (23, 45, 58)
    weights = (1, -2, -2, -1, -1, -1)
    A = signs(r)
    F = [
        tuple(
            sum(a * b for a, b in zip(weights[t : t + 2], x[t : t + 2]))
            for t in (0, 2, 4)
        )
        for x in A
    ]
    assert all(len(set(v)) > 1 for v in F)
    pairs = []
    for off in (0, 8):
        for i, j in [(0, 2), (1, 5), (3, 7), (4, 6)]:
            x, y = F[i + off], F[j + off]
            s, t = next(
                (s, t)
                for s, t in combinations(range(3), 2)
                if x[s] * y[t] != x[t] * y[s]
            )
            D = x[s] * y[t] - x[t] * y[s]
            a, b = sp.Rational(y[t] - y[s], D), sp.Rational(x[s] - x[t], D)
            assert a * b and all(a * u + b * v == 1 for u, v in zip(x, y))
            pairs.append([i + off, j + off, str(a), str(b)])
    return {"relations": r, "weights": weights, "readings": F, "group": pairs}


def run(times, inputs):
    return {"negative": list(lift(list(run_orbits()))), "positive": example()}
