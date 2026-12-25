"""Cost of deleting a direction inside an installed space of Jones coordinates."""

from collections import Counter
from itertools import combinations_with_replacement

import sympy as sp

from .. import jones_degree as jd
from ..fiftythree.atlas import cubic, quadratic, quartic


def system(kind):
    if kind == "quartic":
        return 4, "ERTH", *quartic()
    if kind == "cubic":
        return 3, "AEURVW", *cubic()
    if kind == "quintic":
        return 5, "AYH", *jd.lift(5)
    old, readings = quadratic()
    labels = "AEUTBYRSLJNPHFG"
    A, E, U, T, B, Y, R, S, L, J, N, P, H, F, G = sp.symbols(" ".join(labels))
    a, e, u, r, c, b, n, p = jd.a, jd.e, jd.u, jd.r, jd.c, jd.b, jd.n, jd.p
    common = [
        a**2,
        e**2,
        u**2,
        jd.T0,
        E * (E + 2 * e),
        jd.y**2,
        r * Y,
        R**2,
        a * jd.ell,
        c * u,
        b * n,
        (a - p) ** 2,
    ]
    base = dict(zip((A, E, U, T, B, Y, R, S, L, J, N, P), common, strict=True))
    D = a + U**2 - a * U
    if kind == "old":
        tail = [U * T, a * H, a * T + U * H]
    elif kind in ("aa", "tt"):
        tail = [
            a * T if kind == "aa" else T**2,
            D + A * (1 + T),
            F + T * F - A * T - (H**2 if kind == "aa" else A * H),
        ]
    elif kind == "uu":
        tail = [u * T, (U - a + 1) * H + A * T, F + u * (F - H) - A * H + a * T]
    else:
        raise ValueError(kind)
    assert [str(v) for v in old] == ["v" + str(i) for i in [*range(1, 15), 15]]
    ren = dict(zip(old, [A, E, U, T, B, Y, R, S, L, H, G, F, J, N, P], strict=True))
    readings = [q.xreplace(ren) for q in readings]
    assert readings[10] == (G - F) ** 2 - T**2 + 1 - (jd.x + J) ** 2
    return 2, labels, {**base, H: tail[0], F: tail[1], G: tail[2]}, readings


def expand(kind):
    cap, labels, gates, reads = system(kind)
    env = {}
    for s, expr in gates.items():
        assert expr.free_symbols <= env.keys() | set(jd.INPUTS)
        env[s] = sp.expand(expr.xreplace(env))
        assert jd.total_degree(expr) <= cap
    assert len(env) == len(labels)
    for f, q in zip(reads, jd.ORIGINAL, strict=True):
        assert jd.total_degree(f) <= cap and sp.expand(f.xreplace(env) - q) == 0
    values = list(env.values())
    if cap == 2:
        # Use the signed value at the last slot for linear algebra.
        values[-1] -= values[-2]
        assert sp.expand(values[-1] - (jd.a + jd.u**4 - jd.a * jd.u**2) * jd.T0) == 0
    return cap, labels, values


def add(u, f, v):
    for i, x in v.items():
        z = u.get(i, 0) + f * x
        if z:
            u[i] = z
        else:
            u.pop(i, None)


class Basis:
    """Sparse column operations over the rationals, with optional lifts."""

    def __init__(self):
        self.rows = {}

    def reduce(self, v, aux=None):
        rem = {}
        v = v.copy()
        while v:
            i = max(v)
            if i not in self.rows:
                rem[i] = v.pop(i)
            else:
                r, a = self.rows[i]
                f = -v[i]
                add(v, f, r)
                if aux is not None:
                    add(aux, f, a)
        return rem

    def insert(self, v, aux=None):
        rem = self.reduce(v, aux)
        if not rem:
            return False
        m = max(rem)
        f = sp.S.One / rem[m]
        self.rows[m] = (
            {i: f * x for i, x in rem.items()},
            {i: f * x for i, x in (aux or {}).items()},
        )
        return True

    def kernels(self, d):
        free = [j for j in range(d) if j not in self.rows]
        ans = []
        for j in free:
            v = {j: 1}
            for p, (r, _) in sorted(self.rows.items()):
                z = -sum(t * v.get(k, 0) for k, t in r.items())
                if z:
                    v[p] = z
            ans.append(v)
        return ans


def poly(v, axes):
    return {
        tuple(i for i, m in enumerate(w) for _ in range(m)): x
        for w, x in sp.Poly(v, *axes).as_dict().items()
    }


def multiply(x, y):
    joined = Counter()
    for i, s in x.items():
        for j, t in y.items():
            joined[tuple(sorted(i + j))] += s * t
    return {i: x for i, x in joined.items() if x}


def relations(kind):
    d, letters, values = expand(kind)
    axes = [v for v in jd.INPUTS if v != jd.k and (d == 2 or str(v) in "aernduy")]
    rest = {v: 0 for v in jd.INPUTS if v not in axes}
    x = [*axes, *values]
    vv = [poly(v.xreplace(rest), axes) for v in x]
    basis = Basis()
    K = []
    count = 0
    for degree in range(d + 1):
        for word in combinations_with_replacement(range(len(x)), degree):
            count += 1
            q = {(): sp.S.One}
            for i in word:
                q = multiply(q, vv[i])
            witness = {word: 1}
            if not basis.insert(q, witness):
                assert degree > 1
                K.append(witness)
    read = {}
    for j, q in enumerate(jd.ORIGINAL, 1):
        if d == 2 or j in (5, 7, 11):
            lift = {}
            assert not basis.reduce(poly(-q.xreplace(rest), axes), lift)
            read[j] = lift
    assert len(K) == count - len(basis.rows)
    return letters, len(axes), K, read, count


def contract(g, b):
    # Constant term of the derivative is excluded.
    z = {}
    for w, c in g.items():
        if len(w) <= 1:
            continue
        for i, k in enumerate(w):
            if k >= b:
                v = w[:i] + w[i + 1 :]
                z.setdefault(k - b, {})[v] = c * w.count(k)
    return z


def along(M, v):
    y = {}
    for j, x in v.items():
        add(y, x, M.get(j, {}))
    return y


def restrict(V, Z, Q):
    R = Basis()
    for M in Z:
        for v in V:
            R.insert(along(M, v))
    constraints = Basis()
    for M in Q:
        p = {}
        for i, v in enumerate(V):
            for w, h in R.reduce(along(M, v)).items():
                p.setdefault(w, {})[i] = h
        for r in p.values():
            constraints.insert(r)
    W = []
    for z in constraints.kernels(len(V)):
        y = {}
        for j, c in z.items():
            add(y, c, V[j])
        W.append(y)
    return W, len(R.rows)


def erosion(kind):
    names, b, K, read, m = relations(kind)
    line = Basis()
    Z = []
    h = len(names)
    for g in K:
        l = {i - b: g[(i,)] for i in range(b, b + h) if (i,) in g}
        lift = g.copy()
        if not line.insert(l, lift):
            Z.append(contract(lift, b))
    assert len(line.rows) == h
    all_derivatives = [contract(g, b) for g in K + list(read.values())]
    V = [{j: 1} for j in range(h)]
    trace = []
    while V:
        W, r = restrict(V, Z, all_derivatives)
        trace.append([r, [{names[j]: str(x) for j, x in sorted(v.items())} for v in W]])
        if len(W) == len(V):
            break
        V = W
    return {
        "columns": m,
        "relations": len(K),
        "zero_linear": len(Z),
        "axes": b,
        "names": names,
        "readings": list(read),
        "trace": trace,
    }


def run(times, inputs):
    result = {
        k: erosion(k) for k in ("old", "aa", "tt", "uu", "cubic", "quartic", "quintic")
    }
    assert result["old"]["trace"][-1][1] == [{s: "1"} for s in "BSHF"]
    return result
