"""Two unmarked sides. Channel signs, a common complementary pivot and scalar lifts."""

from collections import Counter
from math import comb, factorial
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from sympy import QQ, ZZ, Symbol, groebner
from sympy.polys.rings import ring

from ._magnitudes import cells, equations, magnitude, signed_graph, supplement
from .closing import compile_solver

SIZES = ((3, 3), (5, 3), (4, 4))


def matchings(n):
    return comb(16, 2 * n) * factorial(2 * n) // (factorial(n) * 2**n)


def prove(n, k, w):
    assert sum(t for _, _, _, t in cells(n, w)[1].values()) == k
    logs, rank = magnitude(n, w)
    assert logs == "possible"
    _, U, dim = signed_graph(n, w)
    assert dim in (2, 3, 4, 5)
    R, *gens = ring(",".join("abcd"[: dim - 1]), ZZ)
    eq, avoid, _, _, _, _ = equations(n, w, R, gens)
    bad = {t for p in avoid for t, _ in p.factor_list()[1]}
    ineq = R.one
    for v in bad:
        ineq *= v
    system = set()
    for v in eq:
        if not v:
            continue
        p = R.one
        for t, _ in v.factor_list()[1]:
            if t not in bad:
                p *= t
        system.add(p.as_expr())
    h = Symbol("H")
    G = groebner(
        sorted(system, key=str) + [h * ineq.as_expr() - 1], h, *R.symbols, domain=QQ
    )
    info = [k, w, dim, len(U), rank]
    if list(G) == [1]:
        return info + ["empty"]
    for term in G:
        if len(term.free_symbols) == 1 and not term.as_poly().ground_roots():
            a = next(iter(term.free_symbols))
            assert term in [a * a + 4 * a - 1, a * a - 4 * a - 1]
            return info + ["quadratic", str(term)]
    assert n == 4 and not k and dim == 2
    return info + ["family", supplement(w)]


def audit(log):
    data = []
    pending = []
    for line in log.splitlines():
        if line.startswith("trace "):
            k, *w = map(int, line.split()[1:])
            pending.append((k, w))
        elif line.startswith("profile "):
            n, m, count, total = map(int, line.split()[1:])
            assert (n, m) == SIZES[len(data)] and total == matchings(n)
            cases = [prove(n, k, w) for k, w in pending]
            freq = Counter((k, c) for k, _, _, _, _, c, *_ in cases)
            data.append(
                {
                    "n": n,
                    "m": m,
                    "orbits": count,
                    "total": total,
                    "stages": [],
                    "cases": cases,
                    "outcomes": [[k, c, r] for (k, c), r in sorted(freq.items())],
                }
            )
            pending = []
        else:
            k, *t = map(int, line.split())
            A = t[:4]
            assert A == sorted(A, reverse=True)
            assert len(t) == (n + m if A[-1] else 0) + 4
            if A[-1]:
                assert sum(r for _, _, _, r in cells(n, t[4:])[1].values()) == k
            data[-1]["stages"].append([k, A, t[4:]])
    assert not pending and len(data) == len(SIZES)
    for (n, m), row in zip(SIZES, data, strict=True):
        assert sum(vals[0] for _, vals, _ in row["stages"]) == matchings(n) * matchings(
            m
        )
        if n > 3:
            assert {k for k, _, _ in row["outcomes"]} == {
                k for k, v, _ in row["stages"] if k <= 3 and v[-1]
            }
    return data


def run(times, inputs):
    begin = perf_counter()
    with TemporaryDirectory() as d:
        solver = compile_solver(d, "_singular")
        text = check_output(
            [solver], input="".join(f"{n} {m}\n" for n, m in SIZES), text=True
        )
    times["placements"] = perf_counter() - begin
    return audit(text)
