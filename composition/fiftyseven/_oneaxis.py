"""Conditional normalization by one singleton and one two-letter reading."""

from functools import cache
from itertools import combinations

from ._plane import factors, meet, x, y
from ._singlecell import apply, group, sign


@cache
def orbits(k):
    # Translation on the row side changes the signs of the installed coefficients.
    pairs = [(u, v) for u, v in combinations(range(16), 2) if (u ^ v) & 3]
    assert len(pairs) == 96
    todo = {A for A in combinations(pairs, k) if len(set(sum(A, ()))) == 2 * k}
    Z = {}
    for A in sorted(todo):
        if A not in todo:
            continue
        L = {apply(tuple(e ^ i for e in mat), A) for mat in group() for i in range(16)}
        assert L <= todo
        todo -= L
        Z[A] = len(L)
    return Z


def setup(A, s=x, t=y):
    # s and t are the sum and difference of the two weights.
    T = (s, -t, t, -s) * 4
    K = (-t, -s, s, t) * 4
    data = []
    for a, b in A:
        ka = 1 - T[a]
        kb = 1 - T[b]
        v = ka - kb
        g = [ka * sign(b, Y) - kb * sign(a, Y) for Y in range(16)]
        f = [ka * sign(a, Y) + kb * sign(b, Y) for Y in range(16)]
        u = ka * K[a] + kb * K[b]
        assert g[0] == v and f[1] * (s - t) - f[2] * (s + t) == 2 * u
        data.append((v, g, f, u))
    return data


def conditions(A):
    D = setup(A)
    v, g, f, u = D[0]
    assert u
    W = [[v * d - r * a for d, a in zip(h, g, strict=True)] for r, h, _, _ in D[1:]]
    L = [[u * d - w * a for d, a in zip(h, f, strict=True)] for _, _, h, w in D[1:]]
    return L, W


BAD = frozenset((x, y, x - 1, y - 1, x + 1, y + 1, x + y, x - y))


def prime(p):
    z = p.primitive()[1]
    return z if z.LC > 0 else -z


@cache
def parts(p):
    return frozenset(factors(p)) - BAD


def system(G, W, Y):
    v = [sum(g[z] * w[z] for z in Y) for g in G for w in W]
    for e in (G, W):
        for a, b in combinations(e, 2):
            v.append(a[Y[0]] * b[Y[1]] - b[Y[0]] * a[Y[1]])
    return tuple(sorted({prime(t) for t in v if t}, key=lambda p: (len(p), str(p))))


@cache
def value(t, a, b):
    if not hasattr(t, "items"):
        return t
    return sum(int(z) * a**i * b**j for (i, j), z in t.items())


def restrictions(ps):
    if not ps:
        return None, None
    F = []
    for p in ps:
        h = parts(p)
        if not h:
            return set(), set()
        F.append(h)
    F.sort(key=len)
    lines = set.intersection(*map(set, F))
    trials = set()
    for f in F[0] - lines:
        G = next(o for o in F if f not in o)
        for g in G:
            for a, b in meet(f, g):
                if not any(value(w, a, b) for w in ps) and all(
                    value(w, a, b) for w in BAD
                ):
                    trials.add((a, b))
    return lines, trials


def legal(A, Y, D, G, W, s, t, nz, chosen):
    T = (s, -t, t, -s) * 4
    for (a, b), (m, n) in combinations(A, 2):
        if a ^ b == m ^ n and (
            not nz((1 - T[a]) * (1 - T[n]) - (1 - T[b]) * (1 - T[m]))
            or not nz((1 - T[a]) * (1 - T[m]) - (1 - T[b]) * (1 - T[n]))
        ):
            return False
    L, R = Y
    # q is parallel to each corrected reading and perpendicular to each difference.
    pp = [(g[L], g[R]) for g in G] + [(w[R], -w[L]) for w in W]
    q = next(((a, b) for a, b in pp if nz(a) or nz(b)), None)
    r, u = D[0][1][L], D[0][1][R]
    if q is None:
        return nz(r) or nz(u)
    a, b = q
    chosen.append(q)
    if not (nz(a) and nz(b) and nz(a * r + b * u)):
        return False
    if L ^ R == 3:
        for i, j in [(a, b), (b, a)]:
            if not nz(2 * i * D[0][0] - (s + t) * (a * r + b * u)) and not nz(
                2 * j * D[0][0] - (s - t) * (a * r + b * u)
            ):
                return False
    return True


def narrow(A, Y, G, W, D, curves, T):
    keep = set()
    todo = [None] if curves is None else list(curves)
    T = set() if T is None else set(T)
    while todo:
        f = todo.pop()
        chosen = []

        def alive(v, f=f):
            return bool(v) and (f is None or f not in parts(prime(v)))

        if legal(A, Y, D, G, W, x, y, alive, chosen):
            assert f is not None, ("unrestricted family", A, Y)
            keep.add(f)
        elif chosen:
            # At any specialization where this representative remains
            # nonzero the same failed equality still holds. Repeat on the
            # whole locus where both entries vanish.
            a, b = chosen[0]
            tests = tuple(prime(w) for w in (a, b) if w)
            G1, T1 = restrictions(tests + ((f,) if f is not None else ()))
            assert f not in G1
            todo.extend(G1)
            T.update(T1)

    def test(t):
        return legal(A, Y, D, G, W, x, y, lambda v: bool(value(v, *t)), [])

    return keep, {t for t in T if test(t)}


def cases(A):
    G, W = conditions(A)
    D = setup(A)
    for Y in combinations(range(3, 16), 2):
        ps = system(G, W, Y)
        curves, T = restrictions(ps)
        if curves is not None and not curves and not T:
            continue
        F, V = narrow(A, Y, G, W, D, curves, T)
        if F or V:
            yield Y, F, V
