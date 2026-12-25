"""Ordered ports, signed occurrences, first variations and live registers."""

from collections import Counter
from math import exp, log
from string import ascii_lowercase as letters

import sympy as sp

from .. import jones_degree as jd
from .. import residuals
from ..campaign53_pilot import fixture, rewrite
from ..eml import Graph

NAMES = letters.replace("k", "")


def quadratic():
    """Share a*ell between 9 and 14, and a single square between 13 and 14."""
    g, readings = jd.lift(2)
    A, _, _, _, _, _, _, _, L, _, _, _, _, _, P, old = g
    a, ell, p = jd.a, jd.ell, jd.p
    del g[old]
    g[L] = a * ell
    g[P] = (a - p) ** 2
    F = list(readings)
    F[8] = L**2 - ell**2 + 1 - jd.m**2
    F[12] = jd.q + jd.y * (a - p - 1) + jd.s * (A - P + 2 * a - 2 * p - 2) - jd.x
    F[13] = jd.z + ell * (A - P) - L * p + jd.t * (A - P - 1) - p * jd.m
    expanded = {}
    for symbol, expr in g.items():
        assert expr.free_symbols <= set(jd.INPUTS) | expanded.keys()
        assert symbol == P or min(sp.Poly(expr).coeffs()) >= 0
        expanded[symbol] = expr.xreplace(expanded)
    assert len(g) == 15 and expanded[P] == (a - p) ** 2
    assert all(
        sp.expand(f.xreplace(expanded) - q) == 0
        for f, q in zip(F, jd.ORIGINAL, strict=True)
    )
    eqs = [s - v for s, v in g.items()] + F
    assert max(map(jd.total_degree, eqs)) == 2
    assert jd.total_degree(sp.expand(sum(t**2 for t in eqs))) == 4
    return g, F


def cubic():
    """Recover (a+u^4-a*u^2)^2-1 times T^2 without naming T or any negative value."""
    g, readings = jd.lift(3)
    A, _, U, T, _, V, W = g
    del g[T]
    a, s = jd.a, jd.T0
    g[V] = U * s
    g[W] = U * V + (a + 1) * s
    F = list(readings)
    F[10] = (
        W**2
        + 2 * (1 - a) * V * W
        + (A - 2 * U) * V**2
        - 2 * s * (V + W)
        + 1
        - jd.x**2
        - 2 * jd.x * jd.c * jd.u
        - jd.c**2 * U
    )
    expanded = {}
    for symbol, expr in g.items():
        assert expr.free_symbols <= set(jd.INPUTS) | expanded.keys()
        assert min(sp.Poly(expr).coeffs()) >= 0
        expanded[symbol] = expr.xreplace(expanded)
    assert len(g) == 6
    assert all(
        sp.expand(f.xreplace(expanded) - q) == 0
        for f, q in zip(F, jd.ORIGINAL, strict=True)
    )
    eqs = [z - v for z, v in g.items()] + F
    assert max(map(jd.total_degree, eqs)) == 3
    assert jd.total_degree(sp.expand(sum(t**2 for t in eqs))) == 6
    return g, F


def quartic():
    E, R, T, H = sp.symbols("O1 O2 O3 O4")
    a, e, u = jd.a, jd.e, jd.u
    g = {
        E: e**2 * (a + 1) + a**2,
        R: jd.r * jd.y**2,
        T: jd.T0,
        H: a + u**4 - a * u**2 + E,
    }
    F = list(jd.ORIGINAL)
    C = E - a**2
    F[4] = C * (C + 2 * e * (a + 1)) + 1 - jd.o**2
    F[6] = 16 * R**2 * (a**2 - 1) + 1 - u**2
    F[10] = ((H - E) ** 2 - 1) * T**2 + 1 - (jd.x + jd.c * u) ** 2
    assert (
        sp.expand(
            4 * g[H].subs(E, g[E])
            - 4 * a
            - (2 * u**2 - a) ** 2
            - 3 * a**2
            - 4 * e**2 * (a + 1)
        )
        == 0
    )
    assert all(min(sp.Poly(t).coeffs()) >= 0 for t in (g[E], g[R], g[T]))
    eqs = [s - v for s, v in g.items()] + F
    assert max(map(jd.total_degree, eqs)) == 4
    assert jd.total_degree(sp.expand(sum(t**2 for t in eqs))) == 8
    return g, F


def program(gates, F):
    G = Graph()
    env = {x: G.load(str(x)) for x in jd.INPUTS}

    def convert(t):
        if t in env:
            return env[t]
        if t.is_Integer:
            return G.load(int(t))
        if t.is_Pow:
            return convert(t.base) ** int(t.exp)
        assert t.is_Add or t.is_Mul
        a, *b = map(convert, t.args)
        for u in b:
            a = a + u if t.is_Add else a * u
        return a

    for v, z in gates.items():
        env[v] = convert(z)
    roots = [convert(t).index for t in F]
    return G, roots, [env[s].index for s in gates]


def arithmetic(A, roots):
    # Re-expand each consumer port independently. Equal children remain two ports.
    raw = []
    for op, *p in A.nodes:
        if op == "load":
            x = p[0]
            terms = [(1, x)] if isinstance(x, str) else [(x, "")]
        elif op == "*":
            terms = [(b * c, v + w) for b, v in raw[p[0]] for c, w in raw[p[1]]]
        else:
            terms = raw[p[0]] + [(c if op == "+" else -c, v) for c, v in raw[p[1]]]
        raw.append(terms)

    def collect(i):
        terms = Counter()
        for c, v in raw[i]:
            terms["".join(sorted(v))] += c
        return {v: c for v, c in sorted(terms.items()) if c}

    return [(raw[i], collect(i)) for i in roots]


def single(port, children):
    # Store signed integers with one sign bit, and at least one magnitude bit.
    return children[port] if isinstance(port, str) else port


def memory(g, end, case):
    live = {}
    active = 0
    last = {j: len(g.nodes) for j in end}
    for r in end:
        active |= g.support[r]
    for i, (op, *args) in enumerate(g.nodes):
        if active >> i & 1 and op != "load":
            for j in args:
                last[j] = max(i, last.get(j, 0))
    reg = peak = paid = 0
    trace = []
    for i, (op, *args) in enumerate(g.nodes):
        if not active >> i & 1:
            continue
        if op == "load":
            z = single(args[0], case)
        else:
            p, q = (live[j] for j in args)
            z = p * q if op == "*" else (p + q if op == "+" else p - q)
            paid += 1
        live[i] = z
        b = sum(1 + max(1, abs(t).bit_length()) for t in live.values())
        reg = max(reg, len(live))
        peak = max(peak, b)
        trace.append([i, len(live), b])
        if op != "load":
            for j in set(args):
                if last[j] == i:
                    del live[j]
    assert set(live) == set(end)
    return [paid, reg, peak, trace]


def tangent(g, roots, case):
    # Differentiate the individual gate equations in topological order.
    y = g.run(case)
    J = []
    for op, *p in g.nodes:
        if op == "load":
            J.append([int(p[0] == k) for k in letters])
            continue
        a, b = p
        left, right = (y[b], y[a]) if op == "*" else (1, 1 if op == "+" else -1)
        J.append([left * x + right * z for x, z in zip(J[a], J[b], strict=True)])
    return [J[i] for i in roots], J


def collected(terms):
    g = Graph()
    x = {s: g.load(s) for s in letters}

    def poly(t):
        out = None
        for word, c in t.items():
            z = g.load(c)
            for s in word:
                z = z * x[s]
            out = z if out is None else out + z
        return out.index

    return g, [poly(d) for _, d in terms], []


def original(g, roots, clone):
    # Either expand each arithmetic tree, or split the two ports of a square.
    G = Graph()
    seen = {}

    def add(i, force=False):
        if not force and i in seen:
            return seen[i]
        op, *a = g.nodes[i]
        if op == "load":
            return G.load(a[0]).index
        u = add(a[0])
        v = add(a[1], clone == i)
        if clone is None or force:
            G.ids.pop((op, u, v), None)
        r = G.node(op, u, v)
        if clone is not None and not force:
            seen[i] = r
        return r

    return G, [add(i) for i in roots], []


def measures(name, program, ref, checks, detail=False):
    G, R, aux = program
    terms = arithmetic(G, R)
    assert [t for _, t in terms] == [t for _, t in ref]
    traces = []
    for env, J in checks:
        y = G.run(env)
        V, T = tangent(G, R, env)
        assert J == V and tuple(y[i] for i in R) == residuals.constraints(
            tuple(env[k] for k in letters)
        )
        simple = memory(G, R, env)
        charged = memory(G, R + aux, env)
        assert simple[0] == G.measure(R)["shared"]
        lengths = []
        for c in "aceoux":
            j = letters.index(c)
            lengths.append(
                [
                    c,
                    1 + sum(T[k][j] ** 2 for k in aux),
                    1
                    + sum(
                        T[k][j] ** 2 for k, q in enumerate(G.nodes) if q[0] != "load"
                    ),
                ]
            )
        next_env = env | {"c": env["c"] + 1}
        w = G.run(next_env)
        chord = 1 + sum((w[i] - y[i]) ** 2 for i in aux)
        traces.append([simple[:3], charged[:3], lengths, chord])
    return [name, G.measure(R), aux, traces, charged[-1] if detail else None]


def coefficients(terms, raw):
    F = jd.ORIGINAL
    expected = [*F, (jd.k + 2) * (1 - sum(x * x for x in F))]
    results = []
    for (x, y), z in zip(terms, expected, strict=True):
        p = {
            "".join(str(v) * n for v, n in zip(jd.INPUTS, t, strict=True)): int(q)
            for t, q in sp.Poly(z, *jd.INPUTS).terms()
        }
        assert p == y
        assert sorted({i for i in y if "k" not in i}) == sorted(
            w for w in p if "k" not in w
        )
        weights = Counter(map(len, y))
        # Homogenize by a new slack coordinate. A column is one lattice point.
        D = max(weights)
        absolute = sum(abs(v) for v, _ in x)
        collected = sum(abs(v) for v in y.values())
        results.append(
            [
                len(x),
                len(y),
                len([i for i in y if "k" not in i]),
                sorted(weights.items()),
                D,
                absolute - collected,
            ]
        )
    return results


def eml():
    # The log domain proof is in the report. Record each actual second argument.
    g = Graph()
    u, v = g.load("c"), g.load("u")
    root = (u * v).index
    h, idx = g.lower()
    records = []
    for a, b in [(0, 0), (1, 0), (0, 1), (1 / 4, 1 / 8)]:
        env = {"c": a, "u": b}
        y = h.run(env)
        test = y[idx[root]]
        logs = [y[j] for op, *q in h.nodes if op == "E" for j in [q[1]]]
        assert min(logs) > 0 and abs(test - a * b) < 1e-10
        records.append([a, b, min(logs), max(logs), test])
    for n in (1, 289, 4456449):
        x = exp(log(n) / 2)
        assert abs(x * x - n) < 1e-7
    return records


def run(times, inputs):
    letters_env = dict(zip(letters, jd.INPUTS, strict=True))
    g, R, P = residuals.graph()
    terms = arithmetic(g, [*R, P])
    inventory = coefficients(terms, g)
    checks = []
    symbolic = sp.Matrix(jd.ORIGINAL).jacobian(jd.INPUTS)
    for env in [
        fixture(),
        dict(zip(letters, residuals.almost(False), strict=True)),
        fixture(o=2111),
        fixture(c=17, u=0),
        fixture(c=17),
    ]:
        jac = symbolic.xreplace(
            dict(zip(jd.INPUTS, (env[s] for s in letters), strict=True))
        )
        J = [[int(x) for x in row] for row in jac.tolist()]
        checks.append((env, J))
    h, ports, _ = rewrite(g)
    cu = g.ids["*", g.ids["load", "c"], g.ids["load", "u"]]
    inner = g.ids["+", g.ids["load", "x"], cu]
    sq = g.ids["*", inner, inner]
    schemes = [
        ("shared", (g, list(R), [])),
        ("tree", original(g, R, None)),
        ("duplicate", original(g, R, sq)),
        ("rewrite", (h, [ports[r] for r in R], [])),
        ("collected", collected(terms[:-1])),
    ]
    for d in jd.COUNTS:
        schemes.append((f"D{d}", program(*jd.lift(d))))
    schemes.append(("quartic", program(*quartic())))
    schemes.append(("cubic", program(*cubic())))
    schemes.append(("quadratic", program(*quadratic())))
    schemes.extend((f"rho{i}", program(*jd.lift(8, i))) for i in (1, 17))
    bills = [
        measures(
            name,
            s,
            terms[:-1],
            checks,
            name in {"shared", "quartic", "cubic", "quadratic", "D3", "D2"},
        )
        for name, s in schemes
    ]
    assert [q[1]["shared"] for q in bills[:4]] == [120, 150, 121, 122]
    # The duplicated x+cu adds exactly one squared c derivative at u=1.
    assert bills[2][3][0][2][1][-1] == 1 + bills[0][3][0][2][1][-1]
    genealogy = [
        [i, *q, [j for j in range(i + 1) if g.support[i] >> j & 1]]
        for i, q in enumerate(g.nodes)
    ]
    # For power and multiplication the original node order fixes the port order.
    exact = g.run(letters_env)
    assert all(
        sp.expand(exact[i] - f) == 0 for i, f in zip(R, jd.ORIGINAL, strict=True)
    )
    return {
        "order": letters,
        "parameter": "k",
        "roots": R,
        "final": P,
        "nodes": genealogy,
        "occurrences": terms,
        "inventory": inventory,
        "programs": bills,
        "eml": eml(),
        "cases": [list(v.values()) for v, J in checks],
        "jacobian": [J for v, J in checks],
    }
