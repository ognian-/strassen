"""Supplementary triples on the unique remaining marked pair."""

from functools import cache
from itertools import combinations

from ._oneaxis import conditions, parts, prime, restrictions, setup, value, x, y
from ._singlecell import cross


def equations(F, V, Y):
    v = [sum(f[j] * g[j] for j in Y) for f in F for g in V]
    for a, b in combinations(F, 2):
        v.extend(a[i] * b[j] - a[j] * b[i] for i, j in combinations(Y, 2))
    for a, b, c in combinations(V, 3):
        q = cross([a[i] for i in Y], [b[i] for i in Y])
        v.append(sum(c[i] * t for i, t in zip(Y, q, strict=True)))
    return tuple(sorted({prime(t) for t in v if t}, key=lambda p: (len(p), str(p))))


@cache
def plane(A):
    G, W = conditions(A)
    return G, W, setup(A)


def triple(A, Y):
    G, W, D = plane(A)
    ps = equations(G, W, Y)
    curves, T = restrictions(ps)
    if curves is not None and not curves and not T:
        return None
    F = [[a[j] for j in Y] for a in G]
    V = [[a[j] for j in Y] for a in W]
    R = [D[0][1][i] for i in Y]
    H = (x, -y, y, -x) * 4
    forbid = []
    for (a, b), (m, n) in combinations(A, 2):
        if a ^ b == m ^ n:
            forbid.extend(
                (
                    (1 - H[a]) * (1 - H[n]) - (1 - H[b]) * (1 - H[m]),
                    (1 - H[a]) * (1 - H[m]) - (1 - H[b]) * (1 - H[n]),
                )
            )

    def check(nz, chosen):
        if not all(map(nz, forbid)):
            return False
        for g in F + [cross(a, b) for a, b in combinations(V, 2)]:
            if any(map(nz, g)):
                chosen.append(g)
                return all(map(nz, g)) and nz(
                    sum(a * b for a, b in zip(g, R, strict=True))
                )
        return any(map(nz, R)) and not any(sum(map(nz, w)) == 1 for w in V)

    keep = set()
    todo = [None] if curves is None else list(curves)
    T = set() if T is None else T
    while todo:
        f = todo.pop()
        chosen = []
        if check(
            lambda p, f=f: bool(p) and (f is None or f not in parts(prime(p))), chosen
        ):
            keep.add(f)
        elif chosen:
            tests = tuple(prime(w) for w in chosen[0] if w)
            G1, T1 = restrictions(tests + ((f,) if f is not None else ()))
            assert f not in G1
            todo.extend(G1)
            T.update(T1)
    pts = {t for t in T if check(lambda v, t=t: bool(value(v, *t)), [])}
    if keep or pts:
        return (sorted(map(str, keep)), sorted(pts))
